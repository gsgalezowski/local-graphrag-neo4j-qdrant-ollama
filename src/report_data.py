from __future__ import annotations

import json

from neo4j import GraphDatabase
from qdrant_client import QdrantClient

from common import COLLECTION, QDRANT_PORT


def main() -> None:
    qdrant = QdrantClient("localhost", port=QDRANT_PORT)
    collection = qdrant.get_collection(COLLECTION)
    driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password"))
    with driver.session() as session:
        graph = session.run(
            """
            MATCH (e:Entity)
            OPTIONAL MATCH (e)-[r:CO_OCCURS_WITH]-(other:Entity)
            RETURN e.type AS type, e.name AS name,
                   collect({name: other.name, type: other.type, count: r.count})[0..5] AS links
            ORDER BY e.type, e.name
            """
        )
        entities = [dict(row) for row in graph]
        counts = session.run(
            """
            MATCH (d:Document)
            WITH count(d) AS docs
            MATCH (c:Chunk)
            WITH docs, count(c) AS chunks
            MATCH (e:Entity)
            WITH docs, chunks, count(e) AS entities
            MATCH ()-[r]->()
            RETURN docs, chunks, entities, count(r) AS relations
            """
        ).single()
    driver.close()
    print(
        json.dumps(
            {
                "qdrant_points": collection.points_count,
                "graph_counts": dict(counts),
                "entities": entities,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
