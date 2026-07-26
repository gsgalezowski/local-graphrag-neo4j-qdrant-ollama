from __future__ import annotations

import argparse
import json
import os
from textwrap import shorten

import requests
from neo4j import GraphDatabase
from qdrant_client import QdrantClient

from common import COLLECTION, QDRANT_PORT, embed, extract_entities


NEGATIVE_MARKERS = ("nie wspomina", "brak wzmianki")
POSITIVE_MARKERS = (
    "reprezent",
    "podpis",
    "akcept",
    "potwierdz",
    "uzgodn",
    "protokol",
    "umow",
    "aneks",
    "harmonogram",
)


def ask_ollama(prompt: str, model: str, base_url: str) -> str | None:
    try:
        response = requests.post(
            f"{base_url.rstrip('/')}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.0, "num_predict": 260},
            },
            timeout=90,
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except requests.RequestException:
        return None


def evidence_answer(question: str, rows: list[dict]) -> str:
    if not rows:
        return "Brak danych w zindeksowanych dokumentach."
    lines = ["Na podstawie znalezionych fragmentów:"]
    for row in rows:
        text = row["text"].replace("\n", " ")
        lines.append(f"- {shorten(text, width=240)} [{row['chunk_id']}]")
    positive, neutral, negative = classify_rows(rows)
    parts = []
    if positive:
        parts.append(f"potwierdzające: {', '.join(positive)}")
    if neutral:
        parts.append(f"neutralne do sprawdzenia: {', '.join(neutral)}")
    if negative:
        parts.append(f"ślady negatywne: {', '.join(negative)}")
    lines.append(
        "Wniosek: system zwrócił fragmenty, w których pytane encje występują razem; "
        + "; ".join(parts)
        + ". Współwystąpienie jest tropem do weryfikacji, a nie automatycznym dowodem relacji biznesowej."
    )
    return "\n".join(lines)


def classify_rows(rows: list[dict]) -> tuple[list[str], list[str], list[str]]:
    buckets = {"positive": set(), "neutral": set(), "negative": set()}
    for row in rows:
        document_id = row.get("document_id") or row["chunk_id"].split("/", 1)[0]
        text = row["text"].lower()
        if any(marker in text for marker in NEGATIVE_MARKERS):
            buckets["negative"].add(document_id)
        elif any(marker in text for marker in POSITIVE_MARKERS):
            buckets["positive"].add(document_id)
        else:
            buckets["neutral"].add(document_id)
    return (
        sorted(buckets["positive"]),
        sorted(buckets["neutral"] - buckets["positive"] - buckets["negative"]),
        sorted(buckets["negative"]),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("question", nargs="?", default="Które dokumenty łączą Acme z Janem Kowalskim?")
    parser.add_argument("--model", default="llama3.2:latest")
    parser.add_argument("--ollama-url", default=os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434"))
    parser.add_argument("--brief", action="store_true")
    args = parser.parse_args()

    qdrant = QdrantClient("localhost", port=QDRANT_PORT)
    vector = embed([args.question])[0]
    hits = qdrant.search(collection_name=COLLECTION, query_vector=vector, limit=5)
    vector_rows = [hit.payload for hit in hits]

    entities = extract_entities(args.question)
    graph_rows: list[dict] = []
    if len(entities) >= 2:
        left = entities[0]
        right = entities[1]
        driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password"))
        with driver.session() as session:
            result = session.run(
                """
                MATCH (a:Entity)<-[:MENTIONS]-(c:Chunk)-[:MENTIONS]->(b:Entity)
                MATCH (d:Document)-[:HAS_CHUNK]->(c)
                WHERE a.name = $left_name AND a.type = $left_type
                  AND b.name = $right_name AND b.type = $right_type
                RETURN DISTINCT d.id AS document_id, c.id AS chunk_id, c.text AS text, c.source AS source
                ORDER BY d.id, c.id
                """,
                left_name=left["name"],
                left_type=left["type"],
                right_name=right["name"],
                right_type=right["type"],
            )
            graph_rows = [dict(row) for row in result]
        driver.close()

    merged: dict[str, dict] = {}
    for row in graph_rows + vector_rows:
        merged[row["chunk_id"]] = row
    rows = list(merged.values())[:10]

    context = "\n\n".join(f"[{row['chunk_id']}]\n{row['text']}" for row in rows)
    audit = evidence_answer(args.question, rows)
    prompt = (
        "Jesteś asystentem analizującym dokumenty. Odpowiedz po polsku wyłącznie na podstawie "
        "podanych fragmentów źródłowych. Nie dodawaj zaleceń, których nie ma w danych. "
        "Wymień dokumenty, które łączą wskazane encje, i zaznacz, jeśli fragment jest śladem negatywnym. "
        "Przy każdym stwierdzeniu podaj identyfikator chunku.\n\n"
        f"Pytanie: {args.question}\n\nFragmenty:\n{context}"
    )
    model_answer = ask_ollama(prompt, args.model, args.ollama_url)
    answer = model_answer or audit

    if args.brief:
        print("PYTANIE")
        print(args.question)
        print("\nENCJE Z PYTANIA")
        for entity in entities:
            print(f"- {entity['type']}: {entity['name']}")
        print("\nWNIOSEK")
        for line in audit.splitlines():
            if line.startswith("Wniosek:"):
                print(line)
                break
        print("\nZRODLA")
        for row in rows:
            print(f"- {row['chunk_id']} ({row['source']})")
    else:
        print("PYTANIE")
        print(args.question)
        print("\nENCJE Z PYTANIA")
        print(json.dumps(entities, ensure_ascii=False, indent=2))
        if model_answer:
            print("\nODPOWIEDŹ MODELU")
            print(model_answer)
            print("\nAUDYT ŹRÓDEŁ")
            print(audit)
        else:
            print("\nODPOWIEDŹ")
            print(answer)
        print("\nZRODLA")
        for row in rows:
            print(f"- {row['chunk_id']} ({row['source']})")


if __name__ == "__main__":
    main()
