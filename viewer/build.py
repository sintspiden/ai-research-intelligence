"""Build one self-contained research reader. Run from any directory."""
import argparse
import base64
import hashlib
import html
from itertools import groupby
import json
import os
from pathlib import Path
import posixpath
import re
import tempfile
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "viewer"
SECTIONS = ("briefings", "investigations", "landscape", "research", "watchlists", "evidence")
esc = html.escape


def key(path):
    return "doc-" + base64.urlsafe_b64encode(path.encode()).decode().rstrip("=")


def slug(title):
    return re.sub(r"[^\w -]", "", title.lower()).strip().replace(" ", "-")


def anchor(path, fragment=""):
    return key(path) + ("--" + fragment if fragment else "")


def inline(line, path, docs, targets):
    pieces = []
    last = 0
    for m in re.finditer(r"!?\[([^\]]+)\]\(([^)]+)\)|\*\*(.+?)\*\*|`([^`]+)`", line):
        pieces.append(esc(line[last:m.start()]))
        last = m.end()
        label, url, bold, code = m.groups()
        if url is None:
            tag = "strong" if bold else "code"
            pieces.append(f"<{tag}>{esc(bold or code)}</{tag}>")
            continue
        parts = urlsplit(url)
        href = None
        if not m[0].startswith("!") and not re.search(r"[\s\\\x00-\x1f]", url):
            if parts.scheme in ("http", "https") and parts.hostname and not parts.username and not parts.password:
                href = url
            elif not parts.scheme and not parts.netloc and not url.startswith("/") and not parts.query:
                dest = posixpath.normpath(posixpath.join(posixpath.dirname(path), unquote(parts.path))) if parts.path else path
                if dest not in docs:
                    raise ValueError(f"{path}: unresolved research link {url}")
                dest_id = anchor(dest, unquote(parts.fragment))
                targets.add(dest_id)
                href = "#" + dest_id
        pieces.append(f'<a href="{esc(href)}" rel="noreferrer noopener">{esc(label)}</a>' if href else esc(label))
    return "".join(pieces) + esc(line[last:])


def render(path, raw, docs, ids, targets):
    if path.endswith(".json"):
        return "<pre>" + esc(json.dumps(json.loads(raw), indent=2, ensure_ascii=False)) + "</pre>"
    out = []
    fence = False
    lines = []
    for line in raw.splitlines():
        if line.startswith("```"):
            fence = not fence
            lines.append(("literal", "<pre><code>" if fence else "</code></pre>"))
        elif fence:
            lines.append(("literal", esc(line) + "\n"))
        elif line.startswith("|"):
            lines.append(("table", line))
        elif re.match(r"^\d+\. ", line):
            lines.append(("ol", line.split(". ", 1)[1]))
        elif line.startswith(("- ", "* ")):
            lines.append(("ul", line[2:]))
        else:
            lines.append(("text", line))
    if fence:
        raise ValueError(f"{path}: unclosed code fence")
    for kind, group in groupby(lines, lambda row: row[0]):
        rows = [v for _, v in group]
        def fmt(s):
            return inline(s, path, docs, targets)
        if kind == "literal":
            out.extend(rows)
        elif kind == "table":
            out.append('<div class="table"><table>')
            for i, row in enumerate(rows):
                cells = row.strip("|").split("|")
                if all(re.fullmatch(r"\s*:?-+:?\s*", c) for c in cells):
                    continue
                tag = "td" if i else "th"
                out.append("<tr>" + "".join(f"<{tag}>{fmt(c.strip())}</{tag}>" for c in cells) + "</tr>")
            out.append("</table></div>")
        elif kind in ("ul", "ol"):
            out.append(f"<{kind}>" + "".join("<li>" + fmt(s) + "</li>" for s in rows) + f"</{kind}>")
        else:
            for s in rows:
                h = re.match(r"^(#{1,6}) (.+)", s)
                if h:
                    level = len(h[1])
                    ident = anchor(path, slug(h[2]))
                    suffix = 0
                    original = ident
                    while ident in ids:
                        suffix += 1
                        ident = f"{original}-{suffix}"
                    ids.add(ident)
                    out.append(f'<h{level} id="{esc(ident)}">{fmt(h[2])}</h{level}>')
                elif s.strip():
                    out.append("<p>" + fmt(s) + "</p>")
    return "".join(out)


def build(public=False):
    import sys
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(HERE))
    import capabilities
    import coverage as topic_coverage
    import landscape_map
    paths = list(ROOT.glob("*.md"))
    for section in SECTIONS:
        paths.extend((ROOT / section).rglob("*.md"))
    paths.extend((ROOT / "evidence").rglob("*.json"))
    approved = {}
    if public:
        approved = json.loads((HERE / "public-sources.json").read_text())
        available = {p.relative_to(ROOT).as_posix(): p for p in paths}
        paths = [available[name] for name in approved if not name.startswith("database/")]
    docs = {}
    for p in paths:
        if p.resolve() != p or not p.is_file():
            raise ValueError(f"Unsupported source: {p}")
        name = p.relative_to(ROOT).as_posix()
        data = p.read_bytes()
        if public and hashlib.sha256(data).hexdigest() != approved[name]:
            raise ValueError(f"Review changed public source: {name}")
        docs[name] = data.decode("utf-8")
    def date(path):
        match = re.search(r"\d{4}-\d\d-\d\d", Path(path).stem)
        return match[0] if match else ""
    order = sorted(docs, key=lambda p: (date(p), p), reverse=True)
    latest = next((p for p in order if p.startswith("briefings/daily/") and date(p)), order[0])
    ids = {key(p) for p in docs}
    targets = set()
    nav, articles, topics = [], [], set()
    for p in order:
        parts = p.split("/")
        topic = parts[1] if parts[0] == "briefings" and len(parts) > 2 else parts[0] if len(parts) > 1 else "reference"
        topics.add(topic)
        raw = docs[p]
        title = next((s[2:] for s in raw.splitlines() if s.startswith("# ")), Path(p).stem)
        ident = key(p)
        nav.append(f'<li data-topic="{esc(topic)}" data-date="{date(p)}"><a href="#{ident}">{esc(title)}</a><small>{esc(topic)} · {esc(date(p) or p)}</small></li>')
        articles.append(f'<article id="{ident}" {"hidden" if p != latest else ""}><small>{esc(p)}</small>{render(p, raw, docs, ids, targets)}</article>')
    if targets - ids:
        raise ValueError(f"Missing internal anchors: {targets - ids}")
    records = capabilities.load(ROOT, approved if public else None)
    coverage_data = topic_coverage.load(ROOT, approved if public else None, records)
    landscapes = landscape_map.load(ROOT, approved if public else None, coverage_data[1])
    topic_menu, capability_map = capabilities.render(records, topic_coverage.render(coverage_data, records, landscapes))
    css = (HERE / "reader.css").read_text()
    js = (HERE / "reader.js").read_text()
    digest = base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
    options = "".join(f'<option>{esc(t)}</option>' for t in sorted(topics))
    months = sorted({date(p)[:7] for p in docs if date(p)}, reverse=True)
    archives = "".join(f"<option>{m}</option>" for m in months)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{digest}'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Research intelligence</title><style>{css}</style></head><body data-latest="{key(latest)}">
<header><b>Research intelligence</b><div><a href="#map">Capability map</a> · <a href="#tools-index">Tools &amp; ecosystems</a> · <a href="#changes">History</a> · <a href="#briefings">Briefing archive</a></div></header>
<div class="layout">{topic_menu}<div class="content"><div class="map" id="database">{capability_map}</div>
<main id="briefings" hidden><aside><h2>Briefing archive</h2><label>Search<input id="query" type="search" placeholder="Search all research"></label>
<div class="filters"><label>Topic<select id="topic"><option value="">All topics</option>{options}</select></label>
<label>Archive<select id="month"><option value="">All dates</option>{archives}</select></label></div>
<p id="count" role="status"></p><nav aria-label="Research documents"><ul>{''.join(nav)}</ul></nav></aside>
<section aria-label="Selected document">{''.join(articles)}</section></main></div></div><script>{js}</script></body></html>"""
    dest = ROOT / ("_pages" if public else "_site")
    if public and (dest.is_symlink() or (dest.exists() and any(p.name != "index.html" or not p.is_file() or p.is_symlink() for p in dest.iterdir()))):
        raise ValueError("Unexpected files in Pages artifact directory")
    dest.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest, delete=False) as f:
        f.write(page.encode())
    os.replace(f.name, dest / "index.html")
    print(f"Built {len(docs)} documents in {dest.name}/index.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--public", action="store_true")
    build(parser.parse_args().public)
