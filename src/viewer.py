from __future__ import annotations

import html
import json
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str]) -> str:
    return subprocess.check_output(command, cwd=ROOT, text=True, encoding="utf-8", errors="replace")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/ask":
            content = run([sys.executable, "src/ask.py", "Ktore dokumenty lacza Acme z Janem Kowalskim?"])
            self.page("Odpowiedz GraphRAG", f"<pre>{html.escape(content)}</pre>")
            return
        if self.path == "/graph":
            data = json.loads(run([sys.executable, "src/report_data.py"]))
            rows = []
            for entity in data["entities"]:
                links = ", ".join(
                    f"{link['name']} ({link['count']})"
                    for link in entity["links"]
                    if link["name"]
                )
                rows.append(
                    f"<tr><td>{html.escape(entity['type'])}</td><td>{html.escape(entity['name'])}</td>"
                    f"<td>{html.escape(links)}</td></tr>"
                )
            body = (
                f"<div class='metrics'><b>Qdrant:</b> {data['qdrant_points']} punktow "
                f"<b>Neo4j:</b> {data['graph_counts']['docs']} dokumenty, "
                f"{data['graph_counts']['chunks']} fragmentow, "
                f"{data['graph_counts']['entities']} encji</div>"
                "<table><thead><tr><th>Typ</th><th>Encja</th><th>Najblizsze powiazania</th></tr></thead>"
                f"<tbody>{''.join(rows)}</tbody></table>"
            )
            self.page("Graf encji", body)
            return
        if self.path == "/":
            compose = run(["docker", "compose", "ps"])
            self.page("Lokalne laboratorium GraphRAG", f"<pre>{html.escape(compose)}</pre>")
            return
        self.send_error(404)

    def page(self, title: str, body: str) -> None:
        markup = f"""<!doctype html>
<html lang="pl">
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
body {{ margin: 0; font-family: Arial, sans-serif; background: #f5f7f8; color: #172126; }}
main {{ max-width: 1120px; margin: 32px auto; padding: 0 24px; }}
h1 {{ font-size: 30px; margin: 0 0 18px; }}
pre {{ background: #101820; color: #d6f7e7; padding: 20px; border-radius: 6px; overflow: auto; line-height: 1.45; white-space: pre-wrap; word-break: break-word; }}
table {{ border-collapse: collapse; width: 100%; background: white; }}
th, td {{ padding: 12px 14px; border-bottom: 1px solid #d8dee3; text-align: left; vertical-align: top; }}
th {{ background: #e9eef2; }}
.metrics {{ margin: 0 0 18px; padding: 14px 16px; background: white; border-left: 4px solid #167c80; }}
</style>
<main><h1>{html.escape(title)}</h1>{body}</main>
</html>"""
        encoded = markup.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8088), Handler).serve_forever()
