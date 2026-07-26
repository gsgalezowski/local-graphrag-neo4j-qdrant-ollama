# Architektura laboratorium

Laboratorium łączy trzy warstwy.

## Qdrant

Qdrant przechowuje fragmenty dokumentów jako punkty wektorowe. W tym projekcie wektor jest demonstracyjny: powstaje przez haszowanie tokenów i bigramów. Dzięki temu przykład jest mały i powtarzalny, ale w projekcie produkcyjnym warto zastąpić `embed()` modelem embeddingowym.

## Neo4j

Neo4j przechowuje graf:

- `Document`
- `Chunk`
- `Entity`
- relacje `HAS_CHUNK`
- relacje `MENTIONS`
- relacje `CO_OCCURS_WITH`
- proste relacje domenowe, np. `REPRESENTS`, `DELIVERS`, `USES_ASSET`

Graf pomaga odpowiedzieć na pytania o powiązania, ale nie zastępuje audytu źródeł.

## Ollama

Ollama udostępnia lokalny model językowy przez HTTP. Skrypt `ask.py` może przekazać do modelu fragmenty zwrócone przez Qdrant i Neo4j, a następnie wydrukować odpowiedź modelu oraz audyt źródeł.

Model językowy jest warstwą redakcyjną. Źródła i identyfikatory fragmentów pozostają ważniejsze niż sama odpowiedź modelu.
