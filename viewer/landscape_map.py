"""Reviewed tools and milestones by lane. No executable data or remote fetches."""
import hashlib
from html import escape
import json
import re
from urllib.parse import urlsplit
from capabilities import date, fields, indexed, refs, require

FILE = "database/landscapes.json"
SECTIONS = (
    ("Ranked experiment harnesses · by use case", ("experiment-harness",)),
    ("Choose a search policy", ("comparison-benchmark", "parallel-search", "prompt-search")),
    ("Preserve and review experiment evidence", ("evidence-ledger",)),
    ("Platform-specific implementations", ("platform-port",)),
    ("Generate examples", ("generator", "teacher-filter")),
    ("Verify and curate", ("curation",)),
    ("Package traces or executable tasks", ("dataset", "packaging")),
    ("Find tasksets", ("catalog", "directory")),
    ("Run and score", ("runtime", "interface", "domain-suite", "verifier", "workflow")),
    ("Train", ("trainer",)),
    ("Create environments and methods", ("research-method",)),
)
KINDS = {kind for _, kinds in SECTIONS for kind in kinds}
EVENT_TYPES = {"research","release","distribution","published-experiment","interface","integration","regression","correction","roadmap"}


def safe_url(value):
    require(isinstance(value, str) and not re.search(r"[\s\\\x00-\x1f\x7f]", value), "Invalid landscape URL")
    u = urlsplit(value)
    require(u.scheme=="https" and u.hostname and not u.username and not u.password, "Landscape URLs require HTTPS")


def load(root, approved, lanes):
    path = root / FILE
    require(path.resolve()==path and path.is_file(), "Invalid landscape file")
    raw = path.read_bytes()
    if approved is not None:
        require(approved.get(FILE)==hashlib.sha256(raw).hexdigest(), "Unreviewed landscapes")
    entries = {}
    for entry in json.loads(raw):
        lane = entry["lane_id"]
        require(entry["schema_version"]==1 and lane in lanes and lane not in entries, "Invalid or duplicate landscape lane")
        fields(entry,"title summary")
        date(entry["reviewed_on"])
        tools = indexed(entry["tools"])
        require(tools, "Empty tool landscape")
        for tool in tools.values():
            fields(tool,"name purpose scope")
            date(tool["reviewed_on"])
            require(tool["kind"] in KINDS and tool["reviewed_on"]<=entry["reviewed_on"], "Invalid tool kind or date")
            safe_url(tool["url"])
            safe_url(tool["source"])
        events = indexed(entry["milestones"])
        for event in events.values():
            fields(event,"title change")
            date(event["date"])
            require(event["kind"] in EVENT_TYPES and event["date"]<=entry["reviewed_on"], "Invalid landscape milestone kind or date")
            refs(event["tools"], tools, "landscape milestone tool", True)
            safe_url(event["source"])
        entries[lane] = (entry, tools, events)
    return entries


def external(url, text):
    return f'<a rel="noreferrer noopener" href="{escape(url)}">{escape(text)}</a>'


def tools_html(lane, entry, tools):
    tables = []
    for group, kinds in SECTIONS:
        rows = []
        for tool in tools.values():
            if tool["kind"] not in kinds:
                continue
            evidence = (" " + external(tool["source"], "Evidence")) if tool["source"] != tool["url"] else ""
            rows.append(f'<tr id="tool-{lane}-{tool["id"]}"><th scope="row">{external(tool["url"],tool["name"])}'
                        f'<small>{escape(tool["kind"].replace("-"," "))}</small></th><td data-label="Role">{escape(tool["purpose"])}</td>'
                        f'<td data-label="What to know">{escape(tool["scope"])}{evidence}</td></tr>')
        if rows:
            tables.append(f'<h4>{escape(group)}</h4><div class="table"><table class="tool-table">'
                          '<thead><tr><th scope="col">Tool</th><th scope="col">Role</th>'
                          '<th scope="col">What to know</th></tr></thead><tbody>'
                          + ''.join(rows) + '</tbody></table></div>')
    return (f'<section id="tools-{lane}"><h3>Tools &amp; ecosystems</h3><p>Reviewed {entry["reviewed_on"]}</p>'
            + ''.join(tables) + '</section>')


def milestones_html(events, legacy):
    items = [(m["date"], m["id"],
              f'<time>{m["date"]}</time> · {escape(m["kind"].replace("-"," "))} · '
              f'{external(m["source"], m["title"])}<p>{escape(m["change"])}</p>')
             for m in events.values()]
    items.extend((d,i,link) for d,i,link in legacy)
    return ('<ol class="milestones"><li>' + '</li><li>'.join(
        x[2] for x in sorted(items, key=lambda x:(x[0],x[1]), reverse=True)) + '</li></ol>'
        if items else '<p>No sourced development recorded for this topic yet.</p>')
