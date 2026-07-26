#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "SRODOWISKO"
docker --version
docker compose version
python3 --version

docker compose --profile llm down >/dev/null 2>&1 || true
if [[ -n "${SUDO_PASSWORD:-}" ]]; then
  printf '%s\n' "$SUDO_PASSWORD" | sudo -S rm -rf data/qdrant data/neo4j .venv
else
  rm -rf data/qdrant data/neo4j .venv
fi

docker compose --profile llm up -d

echo "OCZEKIWANIE NA USLUGI"
for _ in {1..60}; do
  if curl -fsS http://127.0.0.1:6335/ >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

for _ in {1..90}; do
  if docker compose exec -T neo4j cypher-shell -u neo4j -p password "RETURN 1;" >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

for _ in {1..120}; do
  if python3 - <<'PY' >/dev/null 2>&1
import urllib.request
urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=2).read()
PY
  then
    break
  fi
  sleep 1
done

python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt

python src/ingest.py
python src/lab_summary.py
python src/ask.py "Ktore dokumenty lacza Acme z Janem Kowalskim?" --brief
docker compose exec ollama ollama pull qwen2.5:0.5b
python src/ask.py "Ktore dokumenty lacza Acme z Janem Kowalskim?" --model qwen2.5:0.5b --brief

python - <<'PY'
import sys
sys.path.insert(0, "src")
from common import DOCUMENTS, chunk_text, extract_entities

print("")
print("ENCJE PER DOKUMENT")
for path in sorted(DOCUMENTS.glob("*.txt")):
    text = path.read_text(encoding="utf-8")
    for _, chunk in chunk_text(text):
        print(path.stem, [entity["name"] for entity in extract_entities(chunk)])
PY

echo ""
echo "KONTENERY"
docker compose --profile llm ps
