const byId = id => document.getElementById(id);
const articles = Array.from(document.querySelectorAll("#briefings article"));
const rows = Array.from(document.querySelectorAll("#briefings nav li")).map(row => {
  const article = byId(row.querySelector("a").hash.slice(1));
  return {row, article, text: article.textContent.toLowerCase()};
});
function filter() {
  const words = byId("query").value.toLowerCase().trim().split(/\s+/);
  let count = 0;
  for (const {row, text} of rows) {
    const matches = words.every(w => text.includes(w))
      && (!byId("topic").value || row.dataset.topic === byId("topic").value)
      && row.dataset.date.startsWith(byId("month").value);
    row.hidden = !matches;
    if (matches) count++;
  }
  byId("count").textContent = count + (count === 1 ? " document" : " documents");
}
function selectDocument(scroll) {
  let fragment;
  try { fragment = decodeURIComponent(location.hash.slice(1)); } catch { fragment = ""; }
  const target = byId(fragment) || byId("map");
  const archive = Boolean(target.closest("#briefings"));
  byId("database").hidden = archive;
  byId("briefings").hidden = !archive;
  const enclosingLane = target.closest("article[id^='lane-']");
  for (const a of document.querySelectorAll("#topics a[href^='#']")) {
    const active = a.hash === "#" + target.id || (enclosingLane && a.hash === "#" + enclosingLane.id) || (archive && a.hash === "#briefings")
      || (target.id.startsWith("papers-") && a.hash === "#lane-" + target.id.slice(7));
    a.setAttribute("aria-current", active ? "location" : "false");
  }
  if (!archive) {
    const database = byId("database");
    const overview = target.id === "map";
    for (const panel of database.children) {
      panel.hidden = overview ? !(panel.id === "map" || panel.classList.contains("cards"))
                              : !panel.contains(target);
    }
    if (scroll) target.scrollIntoView();
    return;
  }
  const selected = target.closest("article") || byId(document.body.dataset.latest);
  for (const article of articles) article.hidden = article !== selected;
  for (const {row, article} of rows) {
    row.querySelector("a").setAttribute("aria-current", article === selected ? "page" : "false");
  }
  if (scroll) target.scrollIntoView();
}
for (const id of ["query", "topic", "month"]) byId(id).addEventListener("input", filter);
window.addEventListener("hashchange", () => selectDocument(true));
filter();
selectDocument(Boolean(location.hash));

const menu = document.querySelector(".topic-menu");
const toggle = menu.querySelector("button");
function showMenu(open) {
  menu.classList.toggle("open", open);
  toggle.setAttribute("aria-expanded", String(open));
}
toggle.addEventListener("click", () => showMenu(!menu.classList.contains("open")));
menu.querySelector("nav").addEventListener("click", event => {
  if (event.target.closest("a")) showMenu(false);
});

const topicSearch = byId("topic-search");
const branches = Array.from(document.querySelectorAll(".topic-tree details"));
const leaves = Array.from(document.querySelectorAll(".topic-tree .leaf"));
let savedExpansion = null;
function revealSelected() {
  const selected = document.querySelector('.topic-tree a[aria-current="location"]');
  if (!selected) return;
  let branch = selected.closest("details");
  while (branch) {
    branch.open = true;
    branch = branch.parentElement.closest("details");
  }
}
function searchTopics() {
  const q = topicSearch.value.trim().toLowerCase();
  if (q && !savedExpansion) savedExpansion = branches.map(b => b.open);
  let hits = 0;
  for (const leaf of leaves) {
    const group = leaf.closest("[data-group]");
    const section = leaf.closest("[data-section]");
    const text = [leaf.textContent, leaf.dataset.landscapeTerms || "", group.firstElementChild.textContent, section.firstElementChild.textContent].join(" ").toLowerCase();
    leaf.hidden = !q.split(/\s+/).every(word => text.includes(word));
    if (!leaf.hidden) hits++;
  }
  for (const [i,b] of branches.entries()) {
    b.hidden = Boolean(q) && !b.querySelector(".leaf:not([hidden])");
    if (q) b.open = !b.hidden;
    else if (savedExpansion) b.open = savedExpansion[i];
  }
  if (!q) { savedExpansion = null; revealSelected(); }
  byId("topic-matches").textContent = q ? hits+" matching entries" : "";
}
topicSearch.addEventListener("input",searchTopics);
window.addEventListener("hashchange", () => {
  topicSearch.value="";
  searchTopics();
  revealSelected();
});
revealSelected();
