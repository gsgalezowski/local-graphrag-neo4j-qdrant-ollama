from __future__ import annotations

from itertools import combinations

from neo4j import GraphDatabase
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, PointStruct, VectorParams

from common import COLLECTION, DOCUMENTS, QDRANT_PORT, VECTOR_SIZE, chunk_text, embed, extract_entities, stable_point_id

LABELS = {
    "PERSON": "Person",
    "ORGANIZATION": "Organization",
    "PLACE": "Place",
    "DATE": "Date",
    "PROJECT": "Project",
    "ASSET": "Asset",
    "INCIDENT": "Incident",
}


def main() -> None:
    qdrant = QdrantClient("localhost", port=QDRANT_PORT)
    if qdrant.collection_exists(COLLECTION):
        qdrant.delete_collection(COLLECTION)
    qdrant.create_collection(
        collection_name=COLLECTION,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )

    driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password"))
    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")

    points: list[PointStruct] = []
    graph_rows: list[dict] = []

    for path in sorted(DOCUMENTS.glob("*.txt")):
        document_id = path.stem
        text = path.read_text(encoding="utf-8")
        for idx, chunk in chunk_text(text):
            chunk_id = f"{document_id}/chunk_{idx:04d}"
            entities = extract_entities(chunk)
            graph_rows.append(
                {
                    "document_id": document_id,
                    "chunk_id": chunk_id,
                    "source": str(path.relative_to(DOCUMENTS.parent)),
                    "text": chunk,
                    "entities": entities,
                }
            )
            points.append(
                PointStruct(
                    id=stable_point_id(chunk_id),
                    vector=embed([chunk])[0],
                    payload={
                        "document_id": document_id,
                        "chunk_id": chunk_id,
                        "source": str(path.relative_to(DOCUMENTS.parent)),
                        "text": chunk,
                        "entities": entities,
                    },
                )
            )

    qdrant.upsert(collection_name=COLLECTION, points=points)

    with driver.session() as session:
        for row in graph_rows:
            session.run(
                """
                MERGE (d:Document {id: $document_id})
                MERGE (c:Chunk {id: $chunk_id})
                SET c.text = $text, c.source = $source
                MERGE (d)-[:HAS_CHUNK]->(c)
                """,
                **row,
            )
            for entity in row["entities"]:
                label = LABELS.get(entity["type"], "Entity")
                session.run(
                    f"""
                    MERGE (e:Entity:{label} {{name: $name, type: $type}})
                    MERGE (c:Chunk {{id: $chunk_id}})
                    MERGE (c)-[:MENTIONS]->(e)
                    """,
                    chunk_id=row["chunk_id"],
                    **entity,
                )
            for a, b in combinations(row["entities"], 2):
                session.run(
                    """
                    MATCH (a:Entity {name: $a_name, type: $a_type})
                    MATCH (b:Entity {name: $b_name, type: $b_type})
                    WHERE elementId(a) < elementId(b)
                    MERGE (a)-[r:CO_OCCURS_WITH]-(b)
                    ON CREATE SET r.count = 1
                    ON MATCH SET r.count = r.count + 1
                    """,
                    a_name=a["name"],
                    a_type=a["type"],
                    b_name=b["name"],
                    b_type=b["type"],
                )

            names = {entity["name"]: entity for entity in row["entities"]}
            relation_specs = [
                ("Acme Sp. z o.o.", "projekt Alfa", "OWNS_CONTEXT"),
                ("Nowak Data Services", "projekt Alfa", "DELIVERS"),
                ("Jan Kowalski", "Acme Sp. z o.o.", "REPRESENTS"),
                ("Anna Nowak", "Nowak Data Services", "REPRESENTS"),
                ("Piotr Zielinski", "Nowak Data Services", "REPRESENTS"),
                ("projekt Alfa", "Poznan", "LOCATED_IN"),
                ("projekt Alfa", "router R-17", "USES_ASSET"),
                ("projekt Alfa", "zasilacz UPS", "USES_ASSET"),
                ("projekt Alfa", "firewall", "USES_ASSET"),
                ("projekt Alfa", "VPN", "USES_ASSET"),
                ("INC-2024-077", "router R-17", "AFFECTS"),
                ("INC-2024-077", "VPN", "AFFECTS"),
                ("INC-2024-077", "projekt Alfa", "OCCURRED_IN"),
            ]
            for left, right, rel_type in relation_specs:
                if left in names and right in names:
                    session.run(
                        f"""
                        MATCH (a:Entity {{name: $left}})
                        MATCH (b:Entity {{name: $right}})
                        MERGE (a)-[r:{rel_type}]->(b)
                        ON CREATE SET r.count = 1
                        ON MATCH SET r.count = r.count + 1
                        """,
                        left=left,
                        right=right,
                    )

    with driver.session() as session:
        stats = session.run(
            """
            MATCH (d:Document)
            WITH count(d) AS docs
            MATCH (c:Chunk)
            WITH docs, count(c) AS chunks
            MATCH (e:Entity)
            RETURN docs, chunks, count(e) AS entities
            """
        ).single()
    driver.close()

    print(
        f"Zaindeksowano {stats['docs']} dokumenty, {stats['chunks']} fragmentow "
        f"i {stats['entities']} encji. Qdrant: {len(points)} punktow."
    )


if __name__ == "__main__":
    main()
