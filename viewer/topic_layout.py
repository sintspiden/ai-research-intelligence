"""Single detail-page shell and pre-publication check of the rendered HTML."""
from collections import defaultdict
from html import escape
from html.parser import HTMLParser
from urllib.parse import unquote


def link(target, label):
    return f'<a href="#{escape(target)}">{escape(label)}</a>'


def overview(label, content, aside=""):
    return (f'<div class="lane-overview"><div><h3>{escape(label)}</h3>{content}</div>'
            + aside + '</div>')


def page(ident, title, breadcrumbs, links, body, *, meta="", title_id=None, topic=None):
    # title, breadcrumbs, links and body are rendered HTML, never raw source text.
    id_attr = f' id="{escape(title_id)}"' if title_id else ""
    topic_attr = f' data-topic-target="{escape(topic)}"' if topic else ""
    small = f'<small>{escape(meta)}</small>' if meta else ""
    return (f'<article class="lane-page" id="{escape(ident)}"{topic_attr}>'
            f'<p class="breadcrumbs">{breadcrumbs}</p><h2{id_attr}>{title}</h2>{small}'
            f'<nav class="section-links" aria-label="Page sections">{links}</nav>{body}</article>')


# Outside the public content area, only the global chrome may be emitted.
# An extra sibling is a failure even when nothing links to it.
DOCUMENT = ("document", None, ())
HTML = ("html", None, ())
BODY = ("body", None, ())
LAYOUT = ("div", None, ("layout",))
CONTENT = ("div", None, ("content",))
CATALOGUE = ("main", "database", ("map",))
SHELL = {
    DOCUMENT: [HTML],
    HTML: [("head", None, ()), BODY],
    BODY: [("header", None, ()), LAYOUT, ("script", None, ())],
    LAYOUT: [("aside", None, ("topic-menu",)), CONTENT],
    CONTENT: [CATALOGUE],
}


class Structure(HTMLParser):
    """Check the emitted page tree rather than the source filename or template name."""
    void = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.ids = {}
        self.links = []
        self.panels = []
        self.parts = {}
        self.main = []
        self.shell = defaultdict(list)
        self.errors = []

    def handle_starttag(self, tag, values):
        attrs = dict(values)
        ident = attrs.get("id")
        classes = tuple(attrs.get("class", "").split())
        node = (tag, ident, classes)
        parent = self.stack[-1] if self.stack else DOCUMENT
        if parent in SHELL:
            self.shell[parent].append(node)
        if tag == "main":
            self.main.append(ident)
        if "lane-page" in classes and parent != CATALOGUE:
            self.errors.append(f"{ident}: topic layout is outside the shared catalogue")
        if ident:
            if ident in self.ids:
                self.errors.append(f"Duplicate page anchor: {ident}")
            else:
                self.ids[ident] = [i for _, i, _ in self.stack]
        if tag == "a" and attrs.get("href", "").startswith("#"):
            self.links.append(unquote(attrs["href"][1:]))
        if parent == CATALOGUE:
            self.panels.append((*node, attrs.get("data-topic-target")))
        if len(self.stack) >= 2 and self.stack[-2] == CATALOGUE:
            self.parts.setdefault(parent[1], []).append((tag, classes))
        if tag not in self.void:
            self.stack.append(node)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1][0] != tag:
            raise ValueError(f"Unbalanced generated HTML at </{tag}>")
        self.stack.pop()


def validate(html, document_topics, document_anchors):
    tree = Structure()
    tree.feed(html)
    tree.close()
    errors = tree.errors
    if tree.stack:
        errors.append("Unclosed elements in generated HTML")
    if tree.main != ["database"]:
        errors.append("The reader must have one shared catalogue content area")
    for parent, allowed in SHELL.items():
        actual = tree.shell[parent]
        if actual != allowed:
            place = parent[1] or " ".join(parent[2]) or parent[0]
            found = ", ".join(f"{tag}#{ident}" if ident else tag for tag, ident, _ in actual)
            errors.append(f"Unexpected layout around {place}: {found or '(empty)'}")
    if "topics" not in tree.ids or "database" in tree.ids["topics"]:
        errors.append("The shared topic menu is missing")
    panel_ids = {ident for _, ident, _, _ in tree.panels}
    required = [("p", ("breadcrumbs",)), ("h2", ()), ("nav", ("section-links",)), ("div", ("lane-overview",))]
    details = 0
    for tag, ident, classes, topic in tree.panels:
        if (tag, ident) == ("h1", "map") or (tag == "div" and classes == ("cards",)):
            continue  # The landing dashboard is not a detail page.
        details += 1
        if tag != "article" or not ident or "lane-page" not in classes:
            errors.append(f"{ident or tag}: page is outside the topic layout")
            continue
        parts = [part for part in tree.parts.get(ident, []) if part != ("small", ())]
        if parts[:4] != required:
            errors.append(f"{ident}: incomplete topic layout")
        if topic and (topic not in panel_ids or not topic.startswith("lane-")):
            errors.append(f"{ident}: unknown topic destination {topic}")
        if ident in document_topics and topic != document_topics[ident]:
            errors.append(f"{ident}: research note lost its topic")
    for ident in sorted({"briefings", *document_topics} - panel_ids):
        errors.append(f"{ident}: archive or document is outside the shared topic layout")
    for anchor, owner in document_anchors.items():
        if owner not in tree.ids.get(anchor, []):
            errors.append(f"Research anchor lost or moved: {anchor}")
    # Every in-site link must point inside the shared content area, not just exist.
    for anchor in sorted(set(tree.links)):
        if anchor not in tree.ids:
            errors.append(f"Missing page anchor: {anchor}")
        elif "database" not in tree.ids[anchor]:
            errors.append(f"Link targets a page outside the catalogue: {anchor}")
    if errors:
        raise ValueError("Catalogue layout check failed:\n- " + "\n- ".join(errors))
    return details, len(tree.ids)
