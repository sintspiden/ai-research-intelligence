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

## Topic coverage extension, version 1

The original capability schema remains version 1. The additive schema in `coverage-schema.json` indexes three more tables. In `crosswalk.json`, section → group → ordered original label is the immutable coverage contract. Join a group ID and its one-based, two-digit item position to find the stable record in `lanes.json` (for example `assets-06` for Hair generation). Each lane records its original placement, role, exact research question, next proof, direct sources and dated event IDs, assessment state, and related links. Related lanes and outcome summaries supply context only. Reviewed evidence may establish a method or implementation without establishing hardware readiness. A criterion expresses a preference, and a pending lane has no current evidence claim.

`papers.json` records first-submission date and provenance, original title/URL, summary, and exact lane IDs. Section and group paper views take the union of descendant tags and sort newest first. For a read-only query:

```python
lanes = {v["id"]: v for v in read("lanes")}
lane = lanes["assets-06"]
history = {v["id"]: v for v in read("events")}
print(lane["state"], lane["promotion"], [history[i] for i in lane["history"]])
for paper in sorted(read("papers"), key=lambda p: p["date"], reverse=True):
    if lane["id"] in paper["lanes"]:
        print(paper["date"], paper["title"], paper["summary"])
```

For scheduled research, select a small number of pending lanes or dated assessments with material new evidence. Update the exact lane and its direct sources, append genuinely dated events or corrections, tag reviewed papers once, and refresh only changed public manifest hashes. Leave other lanes and their dates intact. A build validates the complete crosswalk, direct references, dates and reviewed hashes before publication.

### Tool landscapes (additive schema v1)

`landscapes.json` is an additive table keyed by `lane_id` in `lanes.json`. Each row contains a current summary, reviewed tool records, and dated milestone records. Tool IDs are stable within a lane; each milestone lists its tool IDs. Tool kinds distinguish discovery, runtime/evaluation, training, and research methods. The reviewed dates, evidence links, and narrow `scope` field matter: an integration does not establish a speed or quality improvement. The viewer joins existing papers and direct evidence without changing their identifiers. Old question/promotion fields remain readable by v1 consumers but are not a public editorial requirement.

Read-only lookup: load this file, filter on `lane_id == "training-01"`, then sort `milestones` by `date` descending. Resolve each milestone's `tools` through the matching row's `tools[].id`. The file contains data only; reading it has no side effects.

Owner-added tracks are listed separately in `coverage-schema.json` under `owner_added_groups`. Their records share the existing lane, landscape and paper schemas. The original crosswalk remains fixed at 149 entries. Use lane ID `autoresearch` to join its reviewed tools, milestones and papers. Journal articles use the publisher’s publication date; preprints retain their first arXiv submission date.
