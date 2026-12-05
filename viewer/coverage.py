"""Validate and render the versioned brief crosswalk and reviewed paper index."""
import hashlib
from html import escape as esc
import json
from urllib.parse import urlsplit
from capabilities import date, fields, indexed, refs, require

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
    require(set(expected)==set(lanes) and len(lanes)==149, "Missing or unexpected original path")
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
        require(p["kind"]=="preprint" and p["date_precision"]=="day" and p["date_basis"]=="arXiv v1 submission"
                and p["url"]==p["date_source"] and urlsplit(p["url"]).netloc=="arxiv.org"
                and p["url"].startswith("https://arxiv.org/abs/"),"Invalid paper provenance")
    return sections, lanes, sorted(papers.values(),key=lambda p: (-int(p["date"].replace("-","")),p["id"]))


def link(target, text):
    return f'<a href="#{esc(target)}">{esc(text)}</a>'


def paper_view(target, label, matches):
    rows = "".join(f'<tr><td><time>{p["date"]}</time></td><td><a rel="noreferrer" href="{esc(p["url"])}">{esc(p["title"])}</a></td><td>{esc(p["summary"])}</td></tr>' for p in matches)
    back = (link("group-"+target[13:], "Back to group") if target.startswith("papers-group-") else
            link("lane-"+target[7:], "Back to topic") if target.startswith("papers-") else link("map","Capability map"))
    content = ('<table class="papers"><caption>Reviewed preprints · first submission, newest first</caption><thead><tr>'
               '<th scope="col">Date</th><th scope="col">Paper</th><th scope="col">Summary</th></tr></thead>'
               '<tbody>'+rows+'</tbody></table>') if rows else '<p>No reviewed paper for this topic yet.</p>'
    return f'<section id="{target}"><small>{esc(label)}</small><h2>Research Papers</h2>{content}<p>{back}</p></section>'


def render(data, records):
    sections, lanes, papers = data
    caps,sources,events,_ = records
    pages, tree, backlog = [],[],[]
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
                tree.append('<div class="leaf">'+ll+'</div>')
                lp=paper_index("papers-"+k,l["label"],[k])
                hist=sorted((events[i] for i in l["history"]),key=lambda v:(v["date"],v["id"]),reverse=True)
                chronology=[link("event-"+v["id"],v["date"]+" · "+v["title"]) for v in hist]
                for p in papers:
                    if k in p["lanes"]:
                        chronology.append(link("papers-"+k,p["date"]+" · Preprint: "+p["title"]))
                chronology.sort(reverse=True,key=lambda x:x.split('">',1)[1][:10])
                citations=' · '.join(f'<a rel="noreferrer" href="{esc(sources[i]["url"])}">{esc(sources[i]["title"])}</a>' for i in l["sources"])
                related=[link("lane-"+i,lanes[i]["label"]) for i in l["related_lanes"]]+[link("cap-"+i,caps[i]["title"]) for i in l["related_capabilities"]]
                facets=''
                for f in l.get("facets",[]):
                    fid=target+"-"+f["id"]
                    tree.append('<div class="leaf facet">'+link(fid,f["label"])+'</div>')
                    facets+=f'<section id="{fid}"><h3>{esc(f["label"])}</h3><p>{esc(f["state"])}</p></section>'
                pages.append(f'<article id="{target}"><p>{link("map",title)} / {link(grp,label)}</p><h2>{esc(l["label"])}</h2>'
                             f'<small>{esc(l["role"])} · {esc(l["status"].replace("-"," "))} {esc(l["assessed"] or "")}</small>'
                             f'<p>{esc(l["state"] or "Not assessed.")}</p><h3>Research question</h3><p>{esc(l["question"])}</p>'
                             f'<h3>Next proof</h3><p>{esc(l["promotion"])}</p>{citations}{facets}<h3>Direct history</h3>'
                             + ('<ul><li>'+'</li><li>'.join(chronology)+'</li></ul>' if chronology else '<p>No dated milestone recorded.</p>')
                             +f'<p>{lp}</p>'+('<p>Related · '+' · '.join(related)+'</p>' if related else '')+'</article>')
            tree.append('</details>')
            pages.append(f'<section id="{grp}"><small>{esc(title)}</small><h2>{esc(label)}</h2><p>{gp}</p><ul><li>'+'</li><li>'.join(items)+'</li></ul></section>')
            if pending:
                backlog.append(f'<details><summary>{esc(label)} · {len(pending)} pending</summary><ul><li>'+'</li><li>'.join(pending)+'</li></ul></details>')
        tree.append('</details>')
    backed=sum(l["status"]=="scoped-evidence" for l in lanes.values());pending=sum(l["status"]=="not-assessed" for l in lanes.values())
    coverage=f'149 topics · {backed} with scoped evidence · {pending} awaiting assessment · {149-backed-pending} applicability criteria'
    pages.append('<section id="coverage"><h2>Coverage and research backlog</h2><p>'+coverage+'</p><p>Evidence coverage counts a direct source for the exact question. Target-hardware readiness is assessed separately.</p>'+''.join(backlog)+'</section>')
    return ''.join(tree),''.join(pages),coverage
