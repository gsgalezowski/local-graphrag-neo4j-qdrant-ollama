# Szybkie uruchomienie

Ten plik prowadzi przez najkrótszą ścieżkę uruchomienia laboratorium na Ubuntu.

## 1. Start usług

```bash
docker compose --profile llm up -d
docker compose --profile llm ps
```

Powinny działać trzy usługi:

- `qdrant`
- `neo4j`
- `ollama`

## 2. Środowisko Pythona

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Indeksowanie dokumentów

```bash
python src/ingest.py
python src/lab_summary.py
```

Oczekiwane liczby:

```text
Qdrant: 8 punkty w kolekcji document_chunks
Neo4j: 8 dokumenty, 8 fragmenty, 24 encji, 171 relacji
```

## 4. Model w Ollamie

```bash
docker compose exec ollama ollama pull qwen2.5:0.5b
```

## 5. Pytanie kontrolne

```bash
python src/ask.py "Ktore dokumenty lacza Acme z Janem Kowalskim?" --model qwen2.5:0.5b
```

Wynik powinien zawierać listę źródeł i audyt dokumentów.
