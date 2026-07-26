#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

docker compose --profile llm up -d ollama

python3 - <<'PY'
import time
import urllib.request

for attempt in range(120):
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=2) as response:
            print(response.read().decode("utf-8")[:500])
            break
    except Exception:
        if attempt == 119:
            raise
        time.sleep(1)
PY

docker compose exec ollama ollama pull qwen2.5:0.5b

source .venv/bin/activate
python src/ask.py "Ktore dokumenty lacza Acme z Janem Kowalskim?" --model qwen2.5:0.5b
