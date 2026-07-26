from __future__ import annotations

import json
import urllib.request

with urllib.request.urlopen("http://127.0.0.1:7474") as response:
    data = json.load(response)

for key in ("bolt_routing", "transaction", "bolt_direct"):
    print(f"{key}: {data.get(key)}")
