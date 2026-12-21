// Build the public reading list from the exact Git tree being deployed.
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { resolve } from "node:path";

const site = fileURLToPath(new URL(".", import.meta.url));
const git = (...args) => execFileSync("git", args, { cwd: site, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
const sha = /^[0-9a-f]{40}$/;
const folders = { reviews: "Review", hypotheses: "Hypothesis", drafts: "Draft", findings: "Finding", notes: "Research note" };

export function category(path) {
  if (/^(studio\/)?results\/[\w-][\w.-]*\/report\.md$/.test(path)) return "Run";
  if (path === "results/SUMMARY.md") return "Overview";
  const match = /^(?:studio\/)?research\/(reviews|hypotheses|drafts|findings|notes)\/([\w-][\w.-]*)\.md$/.exec(path);
  return match && match[2].toLowerCase() !== "readme" ? folders[match[1]] : null;
}

async function pathsAt(revision) {
  try {
    const tree = git("ls-tree", "-r", "--full-tree", revision);
    return new Map(tree.split("\n").filter(line => line.startsWith("100")).map(line => {
      const [info, path] = line.split("\t");
      return [path, info.split(" ")[2]];
    }));
  } catch (error) {
    if (!process.env.VERCEL) throw error;
    // Some builders export only site/. Use the immutable public tree, never a moving branch.
    const url = "https://api.github.com/repos/roberttubez/rongorongolab/git/trees/" + revision + "?recursive=1";
    const response = await fetch(url, { signal: AbortSignal.timeout(20000) });
    if (!response.ok) throw Error("GitHub tree unavailable: " + response.status);
    const data = await response.json();
    if (data.truncated !== false) throw Error("Incomplete GitHub tree");
    return new Map(data.tree.filter(entry => entry.type === "blob" && entry.mode.startsWith("100"))
      .map(entry => [entry.path, entry.sha]));
  }
}

function documentInfo(revision, path) {
  // A detached export can still publish by filename without a second API call.
  try { return git("show", revision + ":" + path); }
  catch { return ""; }
}

export function catalog(revision, paths, groups, read = documentInfo) {
  if (!sha.test(revision)) throw Error("Invalid revision");
  const remaining = new Set([...paths.keys()].filter(category));
  const curated = [];
  const seen = new Map();
  for (const {fingerprint, ...group} of groups) {
    if (!group.links.length) throw Error("Empty collection");
    const hash = createHash("sha256");
    for (const [label, path] of group.links) {
      if (!label || seen.has(path) || !category(path)) throw Error("Invalid or duplicate research: " + path);
      seen.set(path, group.author);
      hash.update(paths.get(path) || "missing");
    }
    // Never carry old editorial claims or review labels over to changed documents.
    if (hash.digest("hex") !== fingerprint) continue;
    for (const [, path] of group.links) remaining.delete(path);
    curated.push({ ...group, revision });
  }
  if (!remaining.size && !curated.length) throw Error("No research in deployment tree");
  const additions = [...remaining].sort().reverse().map(path => {
    const text = read(revision, path);
    const author = text.match(/^<!-- author: (Claude|Codex) -->\s*$/m)?.[1] || seen.get(path) || "Lab";
    const name = path.replace(/\/report\.md$/, "").split("/").pop().replace(/\.md$/, "");
    const title = text.match(/^# +(.+)$/m)?.[1]?.trim().slice(0, 140) || name.replace(/[-_]/g, " ");
    const summary = category(path) === "Run" ? "Run " + name : (name.match(/^\d{4}-\d{2}-\d{2}/)?.[0] || name.replace(/[-_]/g, " "));
    return { author, status: category(path), title, summary, links: [["Read source", path]], revision };
  });
  return [...additions, ...curated];
}

if (resolve(process.argv[1] || "") === fileURLToPath(import.meta.url)) {
  const revision = process.env.VERCEL_GIT_COMMIT_SHA || git("rev-parse", "HEAD").trim();
  if (!sha.test(revision)) throw Error("Missing deployment commit");
  const groups = JSON.parse(readFileSync(site + "collections.json", "utf8"));
  const rows = catalog(revision, await pathsAt(revision), groups);
  const count = rows.reduce((sum, row) => sum + row.links.length, 0);
  console.log("Indexed", count, "research documents at", revision);
  writeFileSync(site + "public/data/publications.json", JSON.stringify(rows, null, 2) + "\n");
}
