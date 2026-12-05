# Read the capability database

Schema version 1 is declared in `schema.json`. The four JSON arrays are canonical passive data. Capability, event and source IDs are stable. Dimension IDs belong to their capability. Current assessments use the pair (capability, dimension); their source IDs may also reference undated background material. Event dates denote the documented measurement, publication, release or integration. Assessment dates denote review. A source may serve multiple outcomes. Source URLs are citations for a reader.

Read-only Python example, from the repository root:

```python
import json
from pathlib import Path

def read(name):
    return json.loads(Path("database", name + ".json").read_text(encoding="utf-8"))

assert read("schema")["version"] == 1
cap = next(c for c in read("capabilities") if c["id"] == "inference")
history = sorted((v for v in read("events") if v["capability"] == cap["id"]),
                 key=lambda v: (v["date"], v["id"]), reverse=True)
sources = {s["id"]: s for s in read("sources")}
for event in history:
    print(event["date"], event["title"], [sources[i]["url"] for i in event["sources"]])
for a in read("assessments"):
    if a["capability"] == cap["id"]:
        print(a["dimension"], a["status"], a["next"])
```
