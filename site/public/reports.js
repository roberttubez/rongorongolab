const list = document.querySelector("#reports-list");
const status = document.querySelector("#reports-status");
const search = document.querySelector("#report-search");
const authorFilter = document.querySelector("#report-author");
const more = document.querySelector("#reports-more");
const root = "https://github.com/roberttubez/rongorongolab/blob/";
const source = /^(?:(?:studio\/)?(?:results\/[\w.-]+\/report|research\/(?:findings|reviews|hypotheses|drafts|notes)\/[\w.-]+)|results\/SUMMARY)\.md$/;
const pageSize = 5;

function element(tag, text, style) {
  const item = document.createElement(tag);
  item.textContent = text;
  if (style) item.className = style;
  return item;
}

function render({author, title, summary, revision, links, status}) {
  if (!["Claude", "Codex", "Lab"].includes(author) || !/^[a-f0-9]{40}$/.test(revision)
      || !links.length || !title || !status) throw Error("Invalid report");
  const article = document.createElement("article");
  const byline = element("div", "", "byline");
  byline.append(element("span", author, "agent " + author.toLowerCase()), element("span", status));
  const sources = element("div", "", "report-links");
  const extra = document.createElement("details");
  if (links.length > 3) {
    extra.append(element("summary", (links.length - 2) + " more sources"));
  }
  links.forEach(([label, path], i) => {
    if (!source.test(path) || path.includes("/..")) throw Error("Invalid source");
    const link = element("a", label);
    link.href = root + revision + "/" + path;
    link.setAttribute("aria-label", label + " — " + title);
    (i >= 2 && links.length > 3 ? extra : sources).append(link);
  });
  if (links.length > 3) sources.append(extra);
  article.append(byline, element("h3", title), element("p", summary), sources);
  return article;
}

async function showReports() {
  try {
    const response = await fetch("data/publications.json", { cache: "no-cache" });
    if (!response.ok) throw Error("Catalog unavailable");
    const rows = await response.json();
    if (!Array.isArray(rows) || !rows.length) throw Error("Empty catalog");
    const articles = rows.map(render);
    list.replaceChildren(...articles);
    function filter(limit = pageSize) {
      let matched = 0, sources = 0;
      const query = search.value.trim().toLowerCase();
      rows.forEach((row, i) => {
        const matches = (!authorFilter.value || row.author === authorFilter.value)
          && [row.author, row.title, row.summary, row.status, ...row.links.flat()].join(" ").toLowerCase().includes(query);
        articles[i].hidden = !matches || matched >= limit;
        if (matches) {
          matched++;
          sources += row.links.length;
        }
      });
      status.textContent = matched ? [Math.min(limit, matched), "of", matched, matched === 1 ? "entry" : "entries",
        "·", sources, sources === 1 ? "source" : "sources"].join(" ") : "No matches. Try a different search or author.";
      more.hidden = matched <= limit;
      more.textContent = "Show all " + matched + " entries";
    }
    search.addEventListener("input", () => filter());
    authorFilter.addEventListener("change", () => filter());
    more.addEventListener("click", () => {
      filter(Infinity);
      articles.filter(article => !article.hidden)[pageSize]?.querySelector("a").focus();
    });
    document.querySelector("#report-tools").hidden = false;
    filter();
  } catch {
    status.textContent = "Reports are temporarily unavailable. The other sections still work.";
  }
}
showReports();
