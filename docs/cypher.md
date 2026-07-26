# Zapytania Cypher

## Graf wokół projektu

```cypher
MATCH p=(n)-[r]-(m)
WHERE n.name IN ["projekt Alfa", "INC-2024-077", "Acme Sp. z o.o.", "Nowak Data Services"]
RETURN p
LIMIT 80;
```

## Dokumenty i fragmenty dla wybranych encji

```cypher
MATCH p=(d:Document)-[:HAS_CHUNK]->(:Chunk)-[:MENTIONS]->(e:Entity)
WHERE e.name IN ["projekt Alfa", "router R-17", "INC-2024-077", "Jan Kowalski"]
RETURN p
LIMIT 80;
```

## Relacje domenowe

```cypher
MATCH p=(a:Entity)-[r]->(b:Entity)
WHERE type(r) <> "CO_OCCURS_WITH"
RETURN p
LIMIT 80;
```

## Dokumenty łączące dwie encje

```cypher
MATCH (a:Entity)<-[:MENTIONS]-(c:Chunk)-[:MENTIONS]->(b:Entity)
MATCH (d:Document)-[:HAS_CHUNK]->(c)
WHERE a.name = "Jan Kowalski" AND a.type = "PERSON"
  AND b.name = "Acme Sp. z o.o." AND b.type = "ORGANIZATION"
RETURN DISTINCT d.id AS document_id, c.id AS chunk_id, c.text AS text, c.source AS source
ORDER BY d.id, c.id;
```
