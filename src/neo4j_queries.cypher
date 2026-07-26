// Główny widok grafu do Neo4j Browser
MATCH p=(n)-[r]-(m)
WHERE n.name IN ["projekt Alfa", "INC-2024-077", "Acme Sp. z o.o.", "Nowak Data Services"]
RETURN p
LIMIT 80;

// Dokumenty i fragmenty prowadzące do encji
MATCH p=(d:Document)-[:HAS_CHUNK]->(:Chunk)-[:MENTIONS]->(e:Entity)
WHERE e.name IN ["projekt Alfa", "router R-17", "INC-2024-077", "Jan Kowalski"]
RETURN p
LIMIT 80;

// Relacje domenowe bez współwystąpień
MATCH p=(a:Entity)-[r]->(b:Entity)
WHERE type(r) <> "CO_OCCURS_WITH"
RETURN p
LIMIT 80;
