const byId = id => document.getElementById(id);
const articles = Array.from(document.querySelectorAll("article"));
const rows = Array.from(document.querySelectorAll("nav li")).map(row => {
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
  const target = byId(decodeURIComponent(location.hash.slice(1))) || byId(document.body.dataset.latest);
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
