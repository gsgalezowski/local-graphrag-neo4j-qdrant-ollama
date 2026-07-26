from __future__ import annotations

import json
import subprocess
import sys


def main() -> None:
    data = json.loads(
        subprocess.check_output(
            [sys.executable, "src/report_data.py"],
            text=True,
            encoding="utf-8",
        )
    )
    counts = data["graph_counts"]
    print("PODSUMOWANIE LABORATORIUM")
    print(f"Qdrant: {data['qdrant_points']} punkty w kolekcji document_chunks")
    print(
        f"Neo4j: {counts['docs']} dokumenty, {counts['chunks']} fragmenty, "
        f"{counts['entities']} encji, {counts['relations']} relacji"
    )
    print("")
    print("PRZYKLADOWE ENCJE")
    for entity in data["entities"]:
        if entity["type"] in {"PERSON", "ORGANIZATION", "PLACE", "PROJECT", "ASSET", "INCIDENT"}:
            links = [link["name"] for link in entity["links"] if link["name"]][:3]
            print(f"- {entity['type']}: {entity['name']} -> {', '.join(links)}")


if __name__ == "__main__":
    main()
