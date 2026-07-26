from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = ROOT / "documents"
COLLECTION = "document_chunks"
VECTOR_SIZE = 384
QDRANT_PORT = 6335


def chunk_text(text: str, size: int = 850, overlap: int = 120) -> list[tuple[int, str]]:
    normalized = re.sub(r"\n{3,}", "\n\n", text.strip())
    chunks: list[tuple[int, str]] = []
    start = 0
    while start < len(normalized):
        end = min(start + size, len(normalized))
        chunks.append((len(chunks), normalized[start:end]))
        if end == len(normalized):
            break
        start = max(0, end - overlap)
    return chunks


def embed(texts: list[str]) -> list[list[float]]:
    vectors: list[list[float]] = []
    for text in texts:
        vector = [0.0] * VECTOR_SIZE
        tokens = re.findall(r"[\w.-]+", text.lower(), flags=re.UNICODE)
        features = tokens + [f"{a} {b}" for a, b in zip(tokens, tokens[1:])]
        for feature in features:
            digest = hashlib.sha1(feature.encode("utf-8")).digest()
            index = int.from_bytes(digest[:2], "big") % VECTOR_SIZE
            vector[index] += 1.0
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        vectors.append([value / norm for value in vector])
    return vectors


def stable_point_id(value: str) -> int:
    return int(hashlib.sha1(value.encode("utf-8")).hexdigest()[:15], 16)


ENTITY_PATTERNS = {
    "PERSON": {
        "Jan Kowalski": ["jan kowalski", "jana kowalskiego", "janem kowalskim", "kowalski", "kowalskiego", "kowalskim"],
        "Anna Nowak": ["anna nowak", "anny nowak", "anna nowak"],
        "Piotr Zielinski": ["piotr zielinski", "piotra zielinskiego", "zielinski", "zielinskiego"],
    },
    "ORGANIZATION": {
        "Acme Sp. z o.o.": ["acme", "acme sp. z o.o."],
        "Nowak Data Services": ["nowak data services"],
    },
    "PLACE": {
        "Poznan": ["poznan", "poznaniu"],
        "ulica Glogowska": ["ulica glogowska", "ulicy glogowskiej"],
    },
    "PROJECT": {
        "projekt Alfa": ["projekt alfa", "projekcie alfa", "projektu alfa"],
    },
    "ASSET": {
        "router R-17": ["router r-17", "routera r-17", "routerze r-17"],
        "zasilacz UPS": ["zasilacz ups", "zasilacza ups", "przegladem ups"],
        "firewall": ["firewall", "firewalla"],
        "VPN": ["vpn"],
    },
    "INCIDENT": {
        "INC-2024-077": ["inc-2024-077"],
    },
}

DATE_RE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")


def alias_matches(text: str, alias: str) -> bool:
    pattern = rf"(?<!\w){re.escape(alias)}(?!\w)"
    return re.search(pattern, text, flags=re.IGNORECASE | re.UNICODE) is not None


def extract_entities(text: str) -> list[dict[str, str]]:
    found: list[dict[str, str]] = []
    for entity_type, names in ENTITY_PATTERNS.items():
        for name, aliases in names.items():
            if any(alias_matches(text, alias) for alias in sorted(aliases, key=len, reverse=True)):
                found.append({"type": entity_type, "name": name})
    for date in sorted(set(DATE_RE.findall(text))):
        found.append({"type": "DATE", "name": date})
    return found
