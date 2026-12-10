// Validates the page after an edit: `node scripts/check.mjs`. Exits non-zero on any problem.
import { readFileSync } from "node:fs";

const HEARTS = ["Spirit", "Vitality", "Clarity", "Happiness", "Optimism", "Agape", "Eros"];
const js = readFileSync(new URL("./script.js", import.meta.url), "utf8");
const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
const errors = [];

const stats = [...js.matchAll(/^\s*\["(\w+)",\s*([^\]]*)\],?$/gm)].map(([, name, v]) => [name, v.trim()]);
if (stats.map(([n]) => n).join() !== HEARTS.join()) errors.push(`hearts must be, in order: ${HEARTS.join(", ")}`);
for (const [name, v] of stats) {
  if (!/^\d+$/.test(v) || +v > 100) errors.push(`${name} must be a whole number 0-100, got ${v}`);
}

const status = html.match(/<p class="status">([^<]*)<span class="cursor" aria-hidden="true">_<\/span><\/p>/);
if (!status?.[1].trim()) errors.push('status must be <p class="status">TEXT<span class="cursor" aria-hidden="true">_</span></p>');
const note = html.match(/<p class="note">([\s\S]*?)<\/p>/);
if (!note?.[1].trim()) errors.push('note paragraph <p class="note"> is missing or empty');
if (/[<>]/.test(status?.[1] ?? "") || /<(?!br\b)/.test(note?.[1] ?? "")) errors.push("status/note text must be HTML-escaped");

if (errors.length) {
  console.error(errors.map((e) => `✗ ${e}`).join("\n"));
  process.exit(1);
}
console.log(`✓ ${stats.map(([n, v]) => `${n} ${v}`).join(" · ")}\n✓ status: ${status[1].trim()}`);
