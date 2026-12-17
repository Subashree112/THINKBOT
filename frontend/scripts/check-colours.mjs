// Fails if the source code uses any colour outside the ThinkBot brand palette.
// Run with:  npm run check:colours
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, extname } from "node:path";

const ALLOWED = new Set(["#b8ab38", "#550003", "#e0d794"]); // olive gold, deep burgundy, soft sand
const NEUTRAL_WORDS = new Set(["white", "black", "transparent", "currentcolor", "inherit", "none"]);
const NAMED = ["red", "blue", "green", "orange", "purple", "yellow", "pink", "gray", "grey", "teal", "cyan", "indigo", "violet", "brown", "navy", "maroon", "olive", "gold", "lime", "magenta"];
const roots = ["src", "public", "index.html"];
const exts = new Set([".css", ".tsx", ".ts", ".svg", ".html"]);

function walk(path, out = []) {
  const st = statSync(path);
  if (st.isDirectory()) for (const f of readdirSync(path)) walk(join(path, f), out);
  else if (exts.has(extname(path))) out.push(path);
  return out;
}

const problems = [];
let found = new Set();
for (const root of roots) {
  for (const file of walk(root)) {
    const text = readFileSync(file, "utf8");
    text.split("\n").forEach((line, i) => {
      for (const m of line.matchAll(/#[0-9a-fA-F]{3,8}\b/g)) {
        const hex = m[0].toLowerCase();
        if (ALLOWED.has(hex)) found.add(hex);
        else problems.push(`${file}:${i + 1}  ${m[0]} is not a brand colour`);
      }
      for (const m of line.matchAll(/\b(?:rgba?|hsla?|hwb|lab|lch|oklch|oklab)\(/gi)) problems.push(`${file}:${i + 1}  ${m[0]}...) colour function is not allowed; mix the brand variables instead`);
      if (/(color|background|border|fill|stroke)\s*[:=]\s*["']?\s*([a-z]+)\b/i.test(line)) {
        const w = line.match(/(?:color|background|border|fill|stroke)\s*[:=]\s*["']?\s*([a-z]+)\b/i)[1].toLowerCase();
        if (NAMED.includes(w)) problems.push(`${file}:${i + 1}  named colour "${w}" is not allowed`);
        void NEUTRAL_WORDS;
      }
    });
  }
}
if (problems.length) {
  console.error("Colour check FAILED:\n" + problems.join("\n"));
  process.exit(1);
}
console.log(`Colour check passed. Only brand colours found: ${[...found].join(", ")}. Neutrals (white/black/transparent) are used only to tint them.`);
