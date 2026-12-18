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
TRANSCRIPT = "investigations/adversarial-engineering.md"
TRANSCRIPT_IMAGES = tuple(
    f"investigations/assets/adversarial-engineering/{name}.jpg"
    for name in ("model", "foundations", "lifecycle", "obligation", "knowledge", "cycle", "maturity")
)


def transcript_images(root, manifest):
    images = {}
    for name in TRANSCRIPT_IMAGES:
        path = root / name
        if path.resolve() != path or not path.is_file() or path.stat().st_size > 256 * 1024:
            raise ValueError(f"Missing or invalid transcript JPEG: {name}")
        data = path.read_bytes()
        if (hashlib.sha256(data).hexdigest() != manifest.get(name)
                or not data.startswith(bytes.fromhex("ffd8ff")) or not data.endswith(bytes.fromhex("ffd9"))):
            raise ValueError(f"Unreviewed transcript JPEG: {name}")
        images[name] = base64.b64encode(data).decode("ascii")
    return images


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


def render(path, raw, docs, ids, targets, images=None):
    if path.endswith(".json"):
        return "", "<pre>" + esc(json.dumps(json.loads(raw), indent=2, ensure_ascii=False)) + "</pre>", []
    out = []
    chapters = []
    fence = False
    lines = []
    placed = []
    for line in raw.splitlines():
        if line.startswith("```"):
            fence = not fence
            lines.append(("literal", "<pre><code>" if fence else "</code></pre>"))
        elif fence:
            lines.append(("literal", esc(line) + "\n"))
        elif path == TRANSCRIPT and "![" in line:
            image = re.fullmatch(r"!\[([^\]]+)\]\(([^)]+)\)", line)
            name = "investigations/" + image[2] if image else ""
            if not images or name not in images:
                raise ValueError("Unapproved transcript image")
            placed.append(name)
            lines.append(("literal", f'<img style="max-width:100%;height:auto" alt="{esc(image[1])}" '
                                     f'src="data:image/jpeg;base64,{images[name]}">'))
        elif line.startswith("|"):
            lines.append(("table", line))
        elif re.match(r"^\d+\. ", line):
            lines.append(("ol", line.split(". ", 1)[1]))
        elif line.startswith(("- ", "* ")):
            lines.append(("ul", line[2:]))
        else:
            lines.append(("text", line))
    if path == TRANSCRIPT and tuple(placed) != TRANSCRIPT_IMAGES:
        raise ValueError("Missing or out-of-order transcript image")
    if fence:
        raise ValueError(f"{path}: unclosed code fence")
    for kind, group in groupby(lines, lambda row: row[0]):
        rows = [v for _, v in group]
        def fmt(s):
            if path == TRANSCRIPT and re.fullmatch(r"\*[^*]+\*", s):
                return "<em>" + esc(s[1:-1]) + "</em>"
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
                    if level <= 2:
                        chapters.append((len(out), ident, h[2]))
                    rank = min(level + 1, 6)
                    out.append(f'<h{rank} id="{esc(ident)}">{fmt(h[2])}</h{rank}>')
                elif s.strip():
                    out.append("<p>" + fmt(s) + "</p>")
    if not chapters:
        return "".join(out), "", chapters
    intro = "".join(out[:chapters[0][0]])
    ends = [i for i, _, _ in chapters[1:]] + [len(out)]
    body = "".join("<section>" + "".join(out[i:end]) + "</section>"
                   for (i, _, _), end in zip(chapters, ends))
    return intro, body, chapters


def document_topics(available, lanes):
    pairs = json.loads((HERE / "document-topics.json").read_text(), object_pairs_hook=list)
    locations = dict(pairs)
    if len(locations) != len(pairs):
        raise ValueError("Duplicate research note in document-topics.json")
    for path, lane in locations.items():
        if path not in available or lane not in lanes:
            raise ValueError(f"Unknown note or topic: {path} → {lane}")
    missing = sorted(path for path in available if path.startswith("investigations/") and path not in locations)
    if missing:
        raise ValueError(f"Assign research notes a topic in viewer/document-topics.json: {missing}")
    return locations


def build(public=False):
    import sys
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(HERE))
    import capabilities
    import coverage as topic_coverage
    import landscape_map
    import topic_layout
    paths = list(ROOT.glob("*.md"))
    for section in SECTIONS:
        paths.extend((ROOT / section).rglob("*.md"))
    paths.extend((ROOT / "evidence").rglob("*.json"))
    available = {p.relative_to(ROOT).as_posix(): p for p in paths}
    manifest = json.loads((HERE / "public-sources.json").read_text())
    approved = {}
    if public:
        approved = manifest
        paths = [available[name] for name in approved if not name.startswith("database/") and name not in TRANSCRIPT_IMAGES]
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
    latest = next((key(p) for p in order if p.startswith("briefings/daily/") and date(p)), None)
    records = capabilities.load(ROOT, approved if public else None)
    coverage_data = topic_coverage.load(ROOT, approved if public else None, records)
    _, lanes, _ = coverage_data
    landscapes = landscape_map.load(ROOT, approved if public else None, lanes)
    locations = document_topics(available, lanes)
    ids = {key(p) for p in docs}
    targets = set()
    lane_notes, note_topics, note_anchors = {}, {}, {}
    rows, articles, topics = [], [], set()
    link = topic_layout.link
    for p in order:
        parts = p.split("/")
        kind = parts[1] if parts[0] == "briefings" and len(parts) > 2 else parts[0] if len(parts) > 1 else "reference"
        topics.add(kind)
        raw = docs[p]
        note_id = key(p)
        lane = locations.get(p)
        topic = "lane-" + lane if lane else None
        note_topics[note_id] = topic
        lines = raw.splitlines()
        title_at = next((i for i, line in enumerate(lines) if line.strip()), None)
        title_id = None
        previous_ids = set(ids)
        if title_at is not None and lines[title_at].startswith("# "):
            title = lines[title_at][2:]
            title_id = anchor(p, slug(title))
            ids.add(title_id)
            title_html = inline(title, p, docs, targets)
            del lines[title_at]
            raw = "\n".join(lines)
        else:
            title = "Adversarial Engineering" if p == TRANSCRIPT else Path(p).stem
            title_html = esc(title)
        jump = link("briefings", "Archive")
        crumbs = link("map", "Capability map") + " / " + jump
        related = ""
        if lane:
            label = lanes[lane]["label"]
            parent = link(topic, label)
            crumbs = link("map", "Capability map") + " / " + parent
            related = ('<aside class="source-list"><h4>Related topic</h4>' + parent
                       + link("papers-" + lane, "Research Papers") + '</aside>')
            lane_notes.setdefault(lane, []).append((note_id, title))
        images = None
        if p == TRANSCRIPT:
            images = transcript_images(ROOT, manifest)
            related += ('<aside class="source-list"><h4>Source</h4>'
                        '<a href="https://chatgpt.com/share/6b248228-3904-83e8-a381-042567cd70be" '
                        'rel="noreferrer noopener">Shared conversation · conceptual research note</a>'
                        + link("lane-formal-07", "Related formal verification topic") + '</aside>')
        intro, content, chapters = render(p, raw, docs, ids, targets, images)
        note_anchors.update({i: note_id for i in ids - previous_ids})
        if content and not chapters:
            detail_id = note_id + "-content"
            content = f'<section id="{detail_id}"><h3>Evidence</h3>{content}</section>'
            jump += link(detail_id, "Evidence")
        jump += "".join(link(i, heading) for _, i, heading in chapters)
        description = intro or '<p>Read the full record in the sections below.</p>'
        articles.append(topic_layout.page(
            note_id, title_html, crumbs, jump,
            topic_layout.overview("Overview", description, related) + content,
            meta=("Research note" if kind == "investigations" else kind.capitalize())
            + (" · " + date(p) if date(p) else ""), title_id=title_id, topic=topic))
        rows.append(f'<tr data-topic="{esc(kind)}" data-date="{date(p)}"><td>{date(p) or "—"}</td>'
                    f'<th scope="row">{link(note_id, title)}</th><td>{esc(kind)}</td></tr>')
    if targets - ids:
        raise ValueError(f"Missing internal anchors: {targets - ids}")
    topic_menu, capability_map = capabilities.render(records, topic_coverage.render(coverage_data, records, landscapes, lane_notes))
    css = (HERE / "reader.css").read_text()
    js = (HERE / "reader.js").read_text()
    digest = base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
    options = "".join(f'<option>{esc(t)}</option>' for t in sorted(topics))
    months = sorted({date(p)[:7] for p in docs if date(p)}, reverse=True)
    archives = "".join(f"<option>{m}</option>" for m in months)
    filters = f"""<label>Search<input id="query" type="search" placeholder="Search all research"></label>
<div class="filters"><label>Topic<select id="topic"><option value="">All topics</option>{options}</select></label>
<label>Archive<select id="month"><option value="">All dates</option>{archives}</select></label></div>
<p id="count" role="status"></p>"""
    archive_table = ('<section id="archive-records"><h3>Records</h3><div class="table"><table class="papers">'
                     '<thead><tr><th scope="col">Date</th><th scope="col">Record</th><th scope="col">Type</th></tr></thead>'
                     '<tbody id="archive-results">' + "".join(rows) + '</tbody></table></div></section>')
    archive = topic_layout.page("briefings", "Briefing archive", link("map", "Capability map"),
                                link("archive-records", "Records") + (link(latest, "Latest briefing") if latest else ""),
                                topic_layout.overview("Find a research record", filters) + archive_table)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; script-src 'sha256-{digest}'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Research intelligence</title><style>{css}</style></head><body>
<header><b>Research intelligence</b><div><a href="#map">Capability map</a> <a href="#tools-index">Tools &amp; ecosystems</a> <a href="#changes">History</a> <a href="#briefings">Briefing archive</a></div></header>
<div class="layout">{topic_menu}<div class="content"><main class="map" id="database">{capability_map}{archive}{''.join(articles)}</main>
</div></div><script>{js}</script></body></html>"""
    panels, anchors = topic_layout.validate(page, note_topics, note_anchors)
    dest = ROOT / ("_pages" if public else "_site")
    if public and (dest.is_symlink() or (dest.exists() and any(p.name != "index.html" or not p.is_file() or p.is_symlink() for p in dest.iterdir()))):
        raise ValueError("Unexpected files in Pages artifact directory")
    dest.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest, delete=False) as f:
        f.write(page.encode())
    os.replace(f.name, dest / "index.html")
    print(f"Built {len(docs)} documents in {dest.name}/index.html; verified {panels} detail pages and {anchors} anchors")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--public", action="store_true")
    build(parser.parse_args().public)
