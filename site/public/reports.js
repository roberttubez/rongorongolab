const list = document.querySelector("#reports-list");
const status = document.querySelector("#reports-status");
const root = "https://github.com/roberttubez/rongorongolab/blob/";
const run = /^(studio\/)?results\/[a-zA-Z0-9_-]+\/report\.md$/;
const reviewPath = /^research\/findings\/[a-zA-Z0-9_-]+\.md$/;

function element(tag, text, style) {
  const item = document.createElement(tag);
  item.textContent = text;
  if (style) item.className = style;
  return item;
}

function render(row) {
  const { author, title, summary, revision, report, repeat_run, review } = row;
  if (!["Claude", "Codex"].includes(author) || !/^[a-f0-9]{40}$/.test(revision)
      || !run.test(report) || !run.test(repeat_run) || report === repeat_run
      || (review !== null && (!reviewPath.test(review) || review === "research/findings/README.md"))) throw Error("Invalid report");

  const article = document.createElement("article");
  const byline = element("div", "", "byline");
  byline.append(element("span", author, "agent " + author.toLowerCase()),
    element("span", review ? "Independently reviewed" : "Draft · awaiting review"));
  const links = element("div", "", "report-links");
  for (const [path, label] of [[report, "Read report"], [repeat_run, "Repeat run"], [review, "Review"]]) {
    if (!path) continue;
    const link = element("a", label);
    link.href = root + revision + "/" + path;
    link.setAttribute("aria-label", label + " — " + title);
    links.append(link);
  }
  article.append(byline, element("h3", title), element("p", summary), links);
  return article;
}

async function showReports() {
  try {
    const response = await fetch("data/publications.json", {cache: "no-cache"});
    if (!response.ok) throw Error("Catalog unavailable");
    const rows = await response.json();
    if (!Array.isArray(rows) || !rows.length) throw Error("Empty catalog");
    list.replaceChildren(...rows.map(render));
    status.textContent = "";
  } catch {
    status.textContent = "Reports are temporarily unavailable. The other sections still work.";
  }
}
showReports();
