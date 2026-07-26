# Lokalne laboratorium GraphRAG: Neo4j + Qdrant + Ollama

Praktyczne laboratorium pokazujące, jak zbudować lokalny system RAG z grafem wiedzy. Projekt indeksuje mały zbiór dokumentów, zapisuje fragmenty w Qdrant, buduje graf encji w Neo4j i pozwala zadać pytanie kontrolne z użyciem lokalnego modelu przez Ollamę.

Repozytorium jest materiałem towarzyszącym artykułowi do Linux Magazine.

## Co pokazuje projekt

- lokalny stos uruchamiany przez Docker Compose,
- indeks wektorowy w Qdrant,
- graf wiedzy w Neo4j,
- lokalny model językowy w Ollamie,
- odpowiedź z listą źródeł,
- rozróżnienie między współwystąpieniem encji a dowodem relacji,
- prosty, powtarzalny przykład bez usług chmurowych.

## Architektura

```text
documents/*.txt
        |
        v
  src/ingest.py
        |
        +--> Qdrant: wektory i metadane fragmentów
        |
        +--> Neo4j: dokumenty, fragmenty, encje i relacje

pytanie użytkownika
        |
        v
  src/ask.py
        |
        +--> Qdrant: podobne fragmenty
        +--> Neo4j: powiązania encji
        +--> Ollama: odpowiedź językowa
```

## Wymagania

- Ubuntu albo inna dystrybucja Linuksa,
- Docker z obsługą `docker compose`,
- Python 3.10 lub nowszy,
- kilka GB wolnego miejsca na obrazy kontenerów i model Ollamy.

Laboratorium było testowane na Ubuntu z Dockerem, Neo4j, Qdrant i kontenerową Ollamą.

## Szybki start

```bash
git clone https://github.com/TWOJ_LOGIN/lokalny-graphrag-neo4j-qdrant-ollama.git
cd lokalny-graphrag-neo4j-qdrant-ollama

docker compose --profile llm up -d

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/ingest.py
python src/lab_summary.py

docker compose exec ollama ollama pull qwen2.5:0.5b
python src/ask.py "Ktore dokumenty lacza Acme z Janem Kowalskim?" --model qwen2.5:0.5b
```

## Oczekiwany wynik

Po indeksowaniu wynik powinien wyglądać tak:

```text
Zaindeksowano 8 dokumenty, 8 fragmentow i 24 encji. Qdrant: 8 punktow.
```

Podsumowanie grafu:

```text
Qdrant: 8 punkty w kolekcji document_chunks
Neo4j: 8 dokumenty, 8 fragmenty, 24 encji, 171 relacji
```

Pytanie kontrolne:

```text
python src/ask.py "Ktore dokumenty lacza Acme z Janem Kowalskim?" --brief
```

System powinien wskazać dokumenty: `aneks_008`, `email_007`, `harmonogram_006`, `incydent_005`, `notatka_003`, `protokol_odbioru_002`, `umowa_001` oraz negatywny ślad w `raport_serwisowy_004`.

## Zrzuty ekranu

Usługi działające lokalnie:

![Usługi Docker Compose](assets/screenshots/01-services.png)

Podsumowanie indeksowania:

![Podsumowanie grafu](assets/screenshots/02-summary.png)

Ollama i pytanie kontrolne:

![Ollama](assets/screenshots/03-ollama.png)

Graf w Neo4j Browser:

![Graf projektu w Neo4j](assets/screenshots/04-neo4j-project.png)

Relacje domenowe:

![Relacje domenowe](assets/screenshots/05-neo4j-relations.png)

## Neo4j Browser

Po uruchomieniu usług otwórz:

```text
http://localhost:7474/browser/
```

Dane logowania dla laboratorium:

```text
login: neo4j
hasło: password
```

To hasło jest wyłącznie demonstracyjne. Nie używaj go w środowisku produkcyjnym.

Przykładowe zapytanie:

```cypher
MATCH p=(n)-[r]-(m)
WHERE n.name IN ["projekt Alfa", "INC-2024-077", "Acme Sp. z o.o.", "Nowak Data Services"]
RETURN p
LIMIT 80;
```

Więcej zapytań znajduje się w `docs/cypher.md` oraz `src/neo4j_queries.cypher`.

## Pełna walidacja

Skrypt walidacyjny odtwarza środowisko od początku:

```bash
chmod +x tools/*.sh
tools/vm_validate.sh
```

Jeżeli katalog `data/` zawiera pliki utworzone przez kontenery i zwykłe usunięcie nie działa, zatrzymaj usługi i usuń dane z użyciem `sudo`:

```bash
docker compose --profile llm down
sudo rm -rf data/qdrant data/neo4j data/ollama
```

## Ważne ograniczenia

To jest laboratorium edukacyjne, nie gotowy system produkcyjny.

- Funkcja `embed()` używa demonstracyjnego wektora leksykalnego, a nie pełnego modelu embeddingowego.
- Ekstrakcja encji jest słownikowa.
- Relacja `CO_OCCURS_WITH` oznacza wspólny fragment tekstu, a nie faktyczną relację biznesową.
- Model językowy może streścić wynik, ale audyt źródeł pozostaje ważniejszy od samej odpowiedzi.
- Katalog `data/` zawiera indeksy oraz przetworzone dane i nie powinien trafiać do repozytorium.

## Struktura repozytorium

```text
.
|-- docker-compose.yml
|-- documents/
|-- src/
|   |-- ask.py
|   |-- common.py
|   |-- ingest.py
|   |-- lab_summary.py
|   |-- report_data.py
|   `-- viewer.py
|-- tools/
|   |-- run_ollama_check.sh
|   `-- vm_validate.sh
`-- assets/screenshots/
```

## Licencja

Kod jest udostępniony na licencji MIT. Dane demonstracyjne są fikcyjne i służą wyłącznie do odtworzenia laboratorium.
