"""Validate reviewed research records and render a script-independent capability map."""
import datetime
import hashlib
from html import escape as e
import json
import re
from urllib.parse import urlsplit
from topic_layout import link, page as topic_page, overview as topic_overview

TABLES = ("capabilities", "sources", "events", "assessments")
KINDS = {"release", "integration", "measurement", "demonstration", "correction", "method", "assessment"}
TIERS = {"vendor-reported", "author-reported", "independent-measurement", "replicated", "published-method"}
STATUS = {"not-established", "candidate", "demonstrated-elsewhere", "reference-tested"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ident(value):
    require(isinstance(value, str) and re.fullmatch("[a-z][a-z0-9-]*", value), f"Invalid ID: {value}")
    return value


def date(value):
    require(isinstance(value, str) and datetime.date.fromisoformat(value).isoformat() == value, f"Invalid date: {value}")
    return value


def fields(row, names):
    for name in names.split():
        require(isinstance(row.get(name), str) and row[name].strip(), f"Missing {name}: {row.get('id')}")


def indexed(rows):
    require(isinstance(rows, list), "Expected a record list")
    result = {ident(r["id"]): r for r in rows}
    require(len(result) == len(rows), "Duplicate record ID")
    return result


def refs(values, valid, label, allow_empty=False):
    require(isinstance(values, list) and (allow_empty or values) and len(values) == len(set(values))
            and all(v in valid for v in values), f"Invalid {label}: {values}")


def load(root, approved):
    data = {}
    for name in (*TABLES, "schema"):
        p = root / "database" / (name + ".json")
        require(p.resolve() == p, "Unexpected database symlink")
        raw = p.read_bytes()
        if approved is not None:
            require(approved.get("database/" + p.name) == hashlib.sha256(raw).hexdigest(), f"Review public data: {p.name}")
        data[name] = json.loads(raw)
    require(data["schema"] == {"version": 1, "tables": list(TABLES), "assessment_key": ["capability", "dimension"]}, "Unsupported schema")
    caps, sources, events = (indexed(data[k]) for k in TABLES[:3])
    dimensions = {}
    for cid, c in caps.items():
        fields(c, "title outcome")
        require(c["topic"] in ("local", "agentic", "generative"), "Unknown topic")
        dimensions[cid] = indexed(c["dimensions"])
        require(dimensions[cid], "Missing dimensions")
        for d in c["dimensions"]:
            fields(d, "title")
    for s in sources.values():
        fields(s, "title url")
        if "kind" in s:
            require(s["kind"] in ("paper", "research project") and s["topic"] in ("local","agentic","generative"), "Unknown research type/topic")
        u = urlsplit(s["url"])
        require(u.scheme == "https" and u.hostname and not u.username and not u.password
                and not re.search(r"[\s\\\x00-\x1f]", s["url"]), "Unsafe source URL")
    for event in events.values():
        fields(event, "title changed outcome")
        when = date(event["date"])
        require(event["kind"] in KINDS and event["tier"] in TIERS, "Unknown evidence label")
        fields(event["scope"], "setting limitation")
        refs(event["dimensions"], dimensions[event["capability"]], "event dimensions")
        refs(event["sources"], sources, "event sources")
        if "corrects" in event:
            old = events[event["corrects"]]
            require(event["id"] != old["id"] and old["capability"] == event["capability"]
                    and old["date"] < when and event["kind"] == "correction", "Invalid correction")
    assessments = {}
    for a in data["assessments"]:
        cid, dim = a["capability"], a["dimension"]
        require(dim in dimensions[cid] and (cid, dim) not in assessments, "Invalid assessment key")
        assessments[cid, dim] = a
        when = date(a["date"])
        fields(a, "frontier local gap next")
        require(a["status"] in STATUS, "Unknown practical status")
        refs(a["sources"], sources, "assessment sources", True)
        refs(a["events"], events, "assessment events", bool(a["sources"]) or a["status"] == "not-established")
        for eid in a["events"]:
            ev = events[eid]
            require(ev["capability"] == cid and dim in ev["dimensions"] and ev["date"] <= when, "Unrelated or later event")
    require(set(assessments) == {(cid, d) for cid in caps for d in dimensions[cid]}, "Missing dimension assessment")
    return caps, sources, events, assessments


def render(records, coverage):
    topic_tree, lane_pages, coverage_counts = coverage
    caps, sources, events, assessments = records
    chronological = sorted(events.values(), key=lambda ev: (ev["date"], ev["id"]), reverse=True)
    cards, sections = [], []
    for cid, c in caps.items():
        detail = []
        overview = []
        for d in c["dimensions"]:
            dim = d["id"]
            a = assessments[cid, dim]
            anchor = f'dim-{cid}-{dim}'
            overview.append('<li>' + link(anchor, d["title"]) + ' · ' + e(a["status"].replace("-", " ")) + '</li>')
            history = [link('event-'+ev["id"], ev["date"]+' · '+ev["title"]) for ev in chronological
                       if ev["capability"] == cid and dim in ev["dimensions"]]
            proof = " · ".join(link("event-"+i, events[i]["title"]) for i in a["events"])
            direct = [f'<a rel="noreferrer" href="{e(sources[i]["url"])}">{e(sources[i]["title"])}</a>' for i in a["sources"]]
            proof = " · ".join(p for p in [proof, *direct] if p)
            detail.append(f'<section id="{anchor}"><h3>{e(d["title"])}</h3><small>{e(a["status"].replace("-", " "))} · Assessed {a["date"]}</small><dl>'
                          + "".join(f'<dt>{label}</dt><dd>{e(a[key])}</dd>' for key,label in
                                    (("frontier","Best evidence"),("local","Practical status"),("gap","Remaining gap")))
                          + '</dl>' + (f'<p>Assessment evidence · {proof}</p>' if proof else '') +
                          '<h4>Dimension history</h4>' + ('<ul><li>'+'</li><li>'.join(history)+'</li></ul>' if history else '<p>Not established.</p>') + '</section>')
        lead = assessments[cid, c["dimensions"][0]["id"]]
        cards.append(f'<div class="card"><h2>{link("cap-"+cid,c["title"])}</h2><p>{e(c["outcome"])}</p><p>{e(lead["frontier"])}</p><p><b>Practical path.</b> {e(lead["local"])}</p><small>Assessed {max(assessments[cid,d["id"]]["date"] for d in c["dimensions"])}</small><ul>{"".join(overview)}</ul></div>')
        history = [ev for ev in chronological if ev["capability"] == cid]
        rows = []
        for ev in history:
            cites = ' · '.join(f'<a rel="noreferrer" href="{e(sources[i]["url"])}">{e(sources[i]["title"])}</a>' for i in ev["sources"])
            correction = (' · corrects ' + link('event-'+ev['corrects'], events[ev['corrects']]['title'])) if 'corrects' in ev else ''
            rows.append(f'<section id="event-{ev["id"]}"><small>{ev["date"]} · {ev["kind"]} · {ev["tier"]}{correction}</small>'
                        f'<h4>{e(ev["title"])}</h4><p>{e(ev["changed"])}</p><p>{e(ev["scope"]["setting"])} {e(ev["outcome"])}</p>'
                        f'<p><b>Limit.</b> {e(ev["scope"]["limitation"])}</p><p>{cites}</p></section>')
        history_target = "cap-" + cid + "-history"
        sections.append(topic_page(
            "cap-" + cid, e(c["title"]), link("map", "Capability map"),
            "".join(link(f'dim-{cid}-{d["id"]}', d["title"]) for d in c["dimensions"]) +
            link(history_target, "Evidence history"), topic_overview("Outcome", f'<p>{e(c["outcome"])}</p>')
            + ''.join(detail) + f'<section id="{history_target}"><h3>Evidence history</h3>'
            + (''.join(rows) or '<p>Not established.</p>') + '</section>'))
    log = ''.join('<li>'+link('event-'+v['id'], v['date']+' · '+v['title'])+'</li>' for v in chronological)
    groups = (("local","Local inference performance"), ("agentic","Agentic engineering"), ("generative","Generative AI"))
    menu, indexes = [], []
    for topic, title in groups:
        members = [c for c in caps.values() if c["topic"] == topic]
        sections_by_name = {"Capabilities": [link("cap-"+c["id"],c["title"]) for c in members]}
        performance = [("inference","speed"),("inference","slots")] if topic == "local" else (
            [("delivery","cost"),("inference","parity")] if topic == "agentic" else
            [(c["id"],d["id"]) for c in members for d in c["dimensions"] if d["id"] in ("fit","runtime")])
        sections_by_name["Inference"] = [link(f"dim-{cid}-{dim}", caps[cid]["title"]+" · "+next(d["title"] for d in caps[cid]["dimensions"] if d["id"]==dim)) for cid,dim in performance]
        menu.append(f'<h3>{e(title)}</h3>')
        for label, items in sections_by_name.items():
            target = topic+"-"+label.lower().replace(" ","-")
            menu.append(link(target,label))
            indexes.append(topic_page(target, label, link("map", "Capability map"), link(target + "-list", "Catalogue"),
                                      topic_overview("Research area", f'<p>{e(title)}</p>') +
                                      f'<section id="{target}-list"><h3>Catalogue</h3><ul><li>' +
                                      '</li><li>'.join(items) + '</li></ul></section>'))
        if topic=="generative":
            menu.extend(link("cap-"+c["id"],c["title"]) for c in members)
    dataset = "https://github.com/sintspiden/ai-research-intelligence/tree/main/database"
    featured = ('<section aria-label="Featured research"><h3>Featured research</h3>'
                + link("doc-aW52ZXN0aWdhdGlvbnMvYWR2ZXJzYXJpYWwtZW5naW5lZXJpbmcubWQ", "Adversarial Engineering")
                + link("doc-aW52ZXN0aWdhdGlvbnMvYW5uZWFsLWNhc2Utc3R1ZHkubWQ", "Anneal case study")
                + '</section>')
    sidenav = '<aside class="topic-menu"><button aria-expanded="false" aria-controls="topics">Browse topics</button><nav id="topics" aria-label="Research topics">'+featured+link("map","Capability map")+link("coverage","Coverage and backlog")+'<label for="topic-search">Find a topic</label><input type="search" id="topic-search" placeholder="Search research topics"><output id="topic-matches" aria-live="polite"></output><div class="topic-tree">'+topic_tree+'</div>'+link("changes","Development history")+link("briefings","Briefing archive")+f'<a href="{dataset}" rel="noreferrer">Dataset and format</a></nav></aside>'
    history_page = topic_page("changes", "Development history", link("map", "Capability map"),
                              link("change-history", "Dated developments"),
                              topic_overview("Evidence history", "<p>Dated releases, measurements and other reviewed outcomes.</p>")
                              + '<section id="change-history"><h3>Dated developments</h3><ul>' + log + '</ul></section>')
    page = '<h1 id="map">Capability map</h1><div class="cards">' + "".join(cards) + '</div>' + "".join(indexes) + history_page + "".join(sections)
    page = page.replace('<div class="cards">', '<div class="cards"><div class="coverage-intro"><p>'+coverage_counts+'</p>'+link("coverage","Explore coverage and backlog")+'<h2>Outcome summaries</h2></div>',1)
    return sidenav, page + lane_pages
