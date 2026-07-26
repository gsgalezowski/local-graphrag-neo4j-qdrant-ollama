# Rozwiązywanie problemów

## Port jest już zajęty

Jeżeli Docker zgłasza, że port `6335`, `7474`, `7687` albo `11434` jest zajęty, sprawdź uruchomione kontenery:

```bash
docker ps
docker compose --profile llm ps
```

Zatrzymaj poprzedni przebieg laboratorium:

```bash
docker compose --profile llm down
```

## Nie można usunąć katalogu data

Pliki w `data/` mogą należeć do użytkownika kontenera. Najpierw zatrzymaj usługi:

```bash
docker compose --profile llm down
```

Potem usuń dane:

```bash
sudo rm -rf data/qdrant data/neo4j data/ollama
```

## Neo4j Browser nie pokazuje grafu

Sprawdź, czy Neo4j działa:

```bash
docker compose --profile llm ps neo4j
```

Adres przeglądarki:

```text
http://localhost:7474/browser/
```

Dane logowania w laboratorium:

```text
neo4j / password
```

## Model Ollamy nie jest dostępny

Pobierz model:

```bash
docker compose exec ollama ollama pull qwen2.5:0.5b
```

Sprawdź listę modeli:

```bash
docker compose exec ollama ollama list
```
