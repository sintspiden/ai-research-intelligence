"""Validate and render the versioned brief crosswalk and reviewed paper index."""
import hashlib
from html import escape as esc
import json
from urllib.parse import urlsplit
from capabilities import date, fields, indexed, refs, require
import landscape_map
from topic_layout import link, page, overview

FILES = ("crosswalk", "lanes", "papers", "coverage-schema")
# Fingerprint of the supplied ordered original paths, independent of lane data.
CROSSWALK_SHA = "4efe35696f4c9084e3124d90db3030c12a4ca6a1fb3d6e95564645b9f6cd286d"


def load(root, approved, records):
    data = {}
    for name in FILES:
        path = root / "database" / (name + ".json")
        require(path.resolve() == path, "Unexpected coverage symlink")
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if approved is not None:
            require(approved.get("database/" + path.name) == digest, "Unreviewed " + name)
        if name == "crosswalk":
            require(digest == CROSSWALK_SHA, "Original taxonomy mismatch")
        data[name] = json.loads(raw)
    require(data["coverage-schema"]["version"] == 1, "Unknown coverage schema")
    sections = data["crosswalk"]
    expected = {f'{g["id"]}-{n:02}': (s["id"],g["id"],label.rstrip(".")) for s in sections
                for g in s["groups"] for n,label in enumerate(g["items"],1)}
    lanes = indexed(data["lanes"])
    papers = indexed(data["papers"])
    caps,sources,events,_ = records
    require(len(expected)==149, "Original coverage count changed")
    for addition in data["coverage-schema"].get("owner_added_groups", []):
        section = next(s for s in sections if s["id"] == addition["section"])
        require(all(g["id"] != addition["id"] for s in sections for g in s["groups"]), "Duplicate expansion group")
        labels = []
        for lane_id in addition["lanes"]:
            lane = lanes[lane_id]
            require(lane_id not in expected and lane.get("origin") == "owner-added", "Invalid added lane")
            expected[lane_id] = section["id"], addition["id"], lane["label"]
            labels.append(lane["label"])
        section["groups"].append(dict(id=addition["id"], label=addition["label"], items=labels))
    for addition in data["coverage-schema"].get("owner_added_lanes", []):
        section = next(s for s in sections if s["id"] == addition["section"])
        group = next(g for g in section["groups"] if g["id"] == addition["group"])
        lane_id = addition["id"]
        lane = lanes[lane_id]
        require(lane_id not in expected and lane.get("origin") == "owner-added", "Invalid added lane")
        expected[lane_id] = section["id"], group["id"], lane["label"]
    require(set(expected)==set(lanes), "Missing or unexpected original path")
    for k,l in lanes.items():
        require((l["section"],l["group"],l["label"])==expected[k], "Incorrect crosswalk: "+k)
        fields(l, "question promotion")
        refs(l["related_lanes"], lanes, "related topics", True)
        refs(l["related_capabilities"], caps, "related outcomes", True)
        refs(l["sources"], sources, "direct sources", True)
        refs(l["history"], events, "direct history", True)
        require(l["role"] in ("research","evaluation-axis","applicability","constraint"), "Unknown role")
        if l["status"] == "scoped-evidence":
            fields(l,"state");date(l["assessed"])
            require(l["sources"] and all(events[i]["date"]<=l["assessed"] for i in l["history"]), "Missing direct evidence")
        else:
            require(l["status"] in ("criterion","not-assessed") and not l["sources"] and not l["history"] and l["assessed"] is None, "Unsupported claim")
            require((l["status"]=="criterion")== (l["role"]=="constraint"), "Invalid constraint")
            if l["status"]=="not-assessed":
                require(l["state"] is None, "Unreviewed assessment")
    for p in papers.values():
        fields(p,"title summary")
        date(p["date"])
        refs(p["lanes"],lanes,"paper topic")
        arxiv = p["kind"]=="preprint" and p["date_basis"]=="arXiv v1 submission" and p["url"].startswith("https://arxiv.org/abs/")
        journal = p["kind"]=="journal article" and p["date_basis"]=="journal publication" and p["url"].startswith(("https://www.nature.com/articles/", "https://www.frontiersin.org/journals/high-performance-computing/articles/"))
        require((arxiv or journal) and p["date_precision"]=="day" and p["url"]==p["date_source"], "Invalid paper provenance")
    return sections, lanes, sorted(papers.values(),key=lambda p: (-int(p["date"].replace("-","")),p["id"]))


def paper_view(target, label, matches, embedded=False):
    rows = "".join(f'<tr><td><time>{p["date"]}</time></td><td><a rel="noreferrer" href="{esc(p["url"])}">{esc(p["title"])}</a></td><td>{esc(p["summary"])}</td></tr>' for p in matches)
    parent = ("group-" + target[13:] if target.startswith("papers-group-") else
              "lane-" + target[7:] if target.startswith("papers-") else "map")
    content = ('<table class="papers"><caption>Reviewed papers · first submission or journal publication, newest first</caption><thead><tr>'
               '<th scope="col">Date</th><th scope="col">Paper</th><th scope="col">Summary</th></tr></thead>'
               '<tbody>'+rows+'</tbody></table>') if rows else '<p>No reviewed paper for this topic yet.</p>'
    if embedded:
        return f'<section id="{target}"><h4>Research Papers</h4>{content}</section>'
    crumbs = link("map", "Capability map")
    if parent != "map":
        crumbs += " / " + link(parent, label)
    return page(target, "Research Papers", crumbs, link(target + "-list", "Paper list"),
                overview("Paper catalogue", f'<p>{esc(label)} · newest first.</p>')
                + f'<section id="{target}-list"><h3>Paper list</h3><div class="table">{content}</div></section>',
                topic=parent if parent.startswith("lane-") else None)


def render(data, records, landscapes, documents):
    sections, lanes, papers = data
    caps,sources,events,_ = records
    pages, tree, backlog, mapped = [],[],[],[]
    def paper_index(target,label,ids):
        matches = [p for p in papers if set(ids).intersection(p["lanes"])]
        pages.append(paper_view(target,label,matches))
        return link(target,f"Research Papers ({len(matches)})")
    for s in sections:
        sid=s["id"]
        title=s["label"].split(". ",1)[1]
        members=[k for k,l in lanes.items() if l["section"]==sid]
        sp=paper_index(sid+"-research-papers",title,members)
        tree.append(f'<details data-section="{sid}"><summary>{esc(title)}</summary><div class="branch-tools">'+link(sid+"-capabilities","Capabilities")+link(sid+"-inference","Inference")+sp+'</div>')
        for g in s["groups"]:
            gid=g["id"];label=g["label"]
            members=[k for k,l in lanes.items() if l["group"]==gid]
            gp=paper_index("papers-group-"+gid,label,members)
            grp="group-"+gid
            tree.append(f'<details data-group="{gid}"><summary>{esc(label)} <small>{len(members)}</small></summary><div class="branch-tools">'+link(grp,"Group overview")+gp+'</div>')
            items=[];pending=[]
            for k in members:
                l=lanes[k];target="lane-"+k
                ll=link(target,l["label"]);items.append(ll)
                if l["status"]=="not-assessed":pending.append(ll)
                have_tools = landscapes.get(k)
                tool_names = " ".join(t["name"] for t in have_tools[1].values()) if have_tools else ""
                tree.append(f'<div class="leaf" data-landscape-terms="{esc(tool_names)}">'+ll+'</div>')
                if have_tools:
                    mapped.append((title, label, l["label"], k, len(have_tools[1])))
                lp=paper_index("papers-"+k,l["label"],[k])
                hist=sorted((events[i] for i in l["history"]),key=lambda v:(v["date"],v["id"]),reverse=True)
                chronology=[(v["date"],v["id"],link("event-"+v["id"],v["date"]+" · "+v["title"])) for v in hist]
                # A dated event or annotated milestone already represents this publication.
                dated_sources = {(v["date"], sources[i]["url"]) for v in hist for i in v["sources"]}
                if have_tools:
                    dated_sources.update((m["date"], m["source"]) for m in have_tools[2].values())
                for p in papers:
                    if k in p["lanes"] and (p["date"], p["url"]) not in dated_sources:
                        chronology.append((p["date"],p["id"],link("papers-"+k,p["date"]+" · "+p["kind"].capitalize()+": "+p["title"])))
                citations=''.join(f'<a rel="noreferrer" href="{esc(sources[i]["url"])}">{esc(sources[i]["title"])}</a>' for i in l["sources"])
                related=[link("lane-"+i,lanes[i]["label"]) for i in l["related_lanes"]]+[link("cap-"+i,caps[i]["title"]) for i in l["related_capabilities"]]
                facets=''
                for f in l.get("facets",[]):
                    fid=target+"-"+f["id"]
                    tree.append('<div class="leaf facet">'+link(fid,f["label"])+'</div>')
                    body = f'<p>{esc(f["state"])}</p>'
                    for paragraph in f.get("details", []):
                        body += f'<p>{esc(paragraph)}</p>'
                    if "paper_ids" in f:
                        selected = set(f["paper_ids"])
                        matches = [p for p in papers if p["id"] in selected and k in p["lanes"]]
                        require(len(matches) == len(f["paper_ids"]), "Invalid facet paper reference")
                        body += paper_view("papers-"+k+"-"+f["id"], f["label"], matches, embedded=True)
                    for source_id in f.get("source_ids", []):
                        source = sources[source_id]
                        body += f'<p><a rel="noreferrer" href="{esc(source["url"])}">{esc(source["title"])}</a></p>'
                    if f.get("related_lanes"):
                        body += '<p>' + ' · '.join([link(grp, label)] + [link("lane-"+i, lanes[i]["label"]) for i in f["related_lanes"]]) + '</p>'
                    facets += f'<section id="{fid}"><h3>{esc(f["label"])}</h3>{body}</section>'
                if have_tools:
                    entry, tools, developments = have_tools
                    landscape = entry["summary"]
                    tool_view = landscape_map.tools_html(k, entry, tools)
                    local_nav = link("tools-"+k, "Tools & ecosystems") + link("history-"+k, "Progress history") + lp
                else:
                    landscape = l["state"] or "This topic has not been mapped yet."
                    tool_view = '<p>No reviewed tool landscape for this topic yet.</p>'
                    developments = {}
                    local_nav = link("history-"+k, "Progress history") + lp
                notes = documents.get(k, [])
                notes_view = ""
                if notes:
                    local_nav += link("notes-"+k, "Research notes")
                    notes_view = (f'<section id="notes-{k}"><h3>Research notes</h3><ul><li>'
                                  + '</li><li>'.join(link(i, t) for i, t in notes) + '</li></ul></section>')
                pages.append(page(
                    target, esc(l["label"]), link("map",title) + " / " + link(grp,label), local_nav,
                    overview("Current landscape", f'<p>{esc(landscape)}</p>',
                             f'<aside class="source-list"><h4>Sources</h4>{citations}</aside>' if citations else '')
                    + facets + tool_view
                    + f'<section id="history-{k}"><h3>Progress history</h3>'
                    + landscape_map.milestones_html(developments, chronology) + '</section>' + notes_view
                    + ('<p>Related · '+' · '.join(related)+'</p>' if related else ''),
                    meta=f'{("Owner-added scope · research" if l.get("origin")=="owner-added" else l["role"])} · '
                         f'{l["status"].replace("-", " ")} {l["assessed"] or ""}'))
            tree.append('</details>')
            pages.append(page(grp, esc(label), link("map", title), gp + link(grp + "-topics", "Topics"),
                              overview("Topic group", f'<p>{len(items)} research topics in {esc(title)}.</p>') +
                              f'<section id="{grp}-topics"><h3>Topics</h3><ul><li>' +
                              '</li><li>'.join(items) + '</li></ul></section>'))
            if pending:
                backlog.append(f'<details><summary>{esc(label)} · {len(pending)} pending</summary><ul><li>'+'</li><li>'.join(pending)+'</li></ul></details>')
        tree.append('</details>')
    backed=sum(l["status"]=="scoped-evidence" for l in lanes.values());pending=sum(l["status"]=="not-assessed" for l in lanes.values())
    coverage=f'149 original topics + {len(lanes)-149} owner-added · {backed} with scoped evidence · {pending} awaiting assessment · {len(lanes)-backed-pending} applicability criteria'
    pages.append(page("coverage", "Coverage", link("map", "Capability map"), link("coverage-backlog", "Backlog"),
                      overview("Evidence coverage", f'<p>{esc(coverage)}.</p><p>Evidence coverage counts direct sources '
                               'for the topic. Target-hardware readiness is assessed separately.</p>')
                      + '<section id="coverage-backlog"><h3>Backlog</h3>' + ''.join(backlog) + '</section>'))
    maps = ''.join(f'<li>{esc(section)} / {esc(group)} · {link("tools-"+k,label)} · {count} tool records</li>'
                   for section,group,label,k,count in mapped)
    pages.append(page("tools-index", "Tools &amp; ecosystems", link("map", "Capability map"),
                      link("tools-list", "Tool landscapes"),
                      overview("Reviewed tool landscapes", "<p>Browse by topic for evidence and milestone history.</p>")
                      + '<section id="tools-list"><h3>Tool landscapes</h3><ul>' + maps + '</ul></section>'))
    return ''.join(tree),''.join(pages),coverage
