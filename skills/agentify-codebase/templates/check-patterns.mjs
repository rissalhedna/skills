#!/usr/bin/env node
/**
 * Static frontend pattern, anti-shortcut & zero-slack ratchet gate (Node 18+, zero deps, <80ms).
 *
 * Usage:
 *   node scripts/check-patterns.mjs --self-test
 *   node scripts/check-patterns.mjs
 *   node scripts/check-patterns.mjs --fix-ratchets
 */
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join, relative, resolve } from "node:path";

const rootDir = resolve(import.meta.dirname, "..");
const srcDir = join(rootDir, "app"); // Adapt to "src" if your frontend uses src/

const MAX_ROUTE_LINES = 250;
const MAX_MODULE_LINES = 650;
const STALE_MODULE_RATCHET_SLACK = 25;

// Thin barrel/facade ceilings so decomposed entrypoints never re-accumulate inline logic.
const FACADE_MODULE_CEILINGS = {
  // Example: "app/lib/api/client.ts": 40,
};

// One-way zero-slack ratchets for legacy >MAX_MODULE_LINES modules.
const RATCHET_LARGE_MODULES = {};

const FILENAME_VERSION_RE = /(?:^|\/|[._-])v\d+(?:$|\/|[._-])/i;

function collectSourceFiles(dir, out = []) {
  if (!existsSync(dir)) return out;
  for (const entry of readdirSync(dir)) {
    if (entry === "node_modules" || entry === ".output" || entry === "dist" || entry.startsWith(".")) {
      continue;
    }
    const full = join(dir, entry);
    const st = statSync(full);
    if (st.isDirectory()) {
      collectSourceFiles(full, out);
    } else if (/\.(ts|tsx|css)$/.test(entry) && !entry.endsWith(".gen.ts")) {
      out.push(full);
    }
  }
  return out;
}

export function scanContent(relPath, content, options = {}) {
  const { enforceRatchets = true } = options;
  const violations = [];
  const lines = content.split("\n");

  // 1. Unversioned filenames
  if (FILENAME_VERSION_RE.test(relPath)) {
    violations.push({
      file: relPath,
      line: 1,
      rule: "no-version-prefixes",
      message: "Keep route and module filenames unversioned.",
    });
  }

  // 2. Raw <select> (prefer accessible design-system dropdown)
  lines.forEach((line, idx) => {
    if (/<select[\s>]/.test(line)) {
      violations.push({
        file: relPath,
        line: idx + 1,
        rule: "no-raw-select",
        message: "Use the shared Select/Dropdown primitive instead of raw <select>.",
      });
    }
  });

  // 3. Hand-rolled outside-click listeners outside ui primitives
  if (!relPath.includes("/components/ui/")) {
    lines.forEach((line, idx) => {
      if (/window\.addEventListener\(\s*["'](?:click|mousedown|pointerdown)["']/.test(line)) {
        violations.push({
          file: relPath,
          line: idx + 1,
          rule: "no-handrolled-outside-click",
          message: "Use a Popover/Dialog primitive instead of hand-rolled window click listeners.",
        });
      }
    });
  }

  // 4. Raw timers outside centralized timing module
  if (/\.(?:ts|tsx)$/.test(relPath) && !relPath.endsWith("/timing.ts") && !relPath.includes("/timing/")) {
    lines.forEach((line, idx) => {
      if (/\b(?:setTimeout|setInterval|requestAnimationFrame|requestIdleCallback)\s*\(/.test(line)) {
        violations.push({
          file: relPath,
          line: idx + 1,
          rule: "no-raw-timers-in-ui",
          message: "Centralize timers in lib/timing.ts so cleanup and test determinism are guaranteed.",
        });
      }
    });
  }

  // 5. TypeScript escape hatches (@ts-ignore, @ts-expect-error, as any, : any)
  if (/\.(?:ts|tsx)$/.test(relPath)) {
    lines.forEach((line, idx) => {
      const noStrings = line.replace(/(["'`])(?:\\.|(?!\1).)*\1/g, '""');
      if (/@ts-(?:ignore|expect-error)\b/.test(line) || /\bas\s+any\b|:\s*any\b/.test(noStrings)) {
        violations.push({
          file: relPath,
          line: idx + 1,
          rule: "no-type-escapes",
          message: "Type escapes (@ts-ignore, @ts-expect-error, as any, : any) are banned; model the real type.",
        });
      }
    });
  }

  // 6. Unsafe execution (dangerouslySetInnerHTML, eval, new Function)
  if (/\.(?:ts|tsx)$/.test(relPath)) {
    lines.forEach((line, idx) => {
      const hasDanger = !relPath.endsWith("__root.tsx") && /\bdangerouslySetInnerHTML\b/.test(line);
      const hasEval = /\beval\s*\(|\bnew\s+Function\s*\(/.test(line);
      if (hasDanger || hasEval) {
        violations.push({
          file: relPath,
          line: idx + 1,
          rule: "no-unsafe-execution",
          message: "Unsafe execution (dangerouslySetInnerHTML, eval, new Function) is banned.",
        });
      }
    });
  }

  // 7. Thin route files (<= MAX_ROUTE_LINES)
  if (relPath.includes("/routes/") && relPath.endsWith(".tsx") && lines.length > MAX_ROUTE_LINES) {
    violations.push({
      file: relPath,
      line: lines.length,
      rule: "max-route-lines",
      message: `Route file has ${lines.length} lines (max ${MAX_ROUTE_LINES}); move UI into components/.`,
    });
  }

  // 8. Max module lines, facade locks & zero-slack ratchet
  if (/\.(?:ts|tsx)$/.test(relPath)) {
    const facadeCeiling = Object.prototype.hasOwnProperty.call(FACADE_MODULE_CEILINGS, relPath)
      ? FACADE_MODULE_CEILINGS[relPath]
      : undefined;
    const ceiling = Object.prototype.hasOwnProperty.call(RATCHET_LARGE_MODULES, relPath)
      ? RATCHET_LARGE_MODULES[relPath]
      : undefined;

    if (facadeCeiling !== undefined && lines.length > facadeCeiling) {
      violations.push({
        file: relPath,
        line: lines.length,
        rule: "max-module-lines",
        message: `Thin facade has ${lines.length} lines (ceiling ${facadeCeiling}); keep logic in domain submodules.`,
      });
    } else if (enforceRatchets && ceiling !== undefined) {
      if (lines.length > ceiling) {
        violations.push({
          file: relPath,
          line: lines.length,
          rule: "max-module-lines",
          message: `Module has ${lines.length} lines (ratchet ceiling ${ceiling}); split into smaller modules.`,
        });
      } else if (lines.length <= MAX_MODULE_LINES || ceiling - lines.length >= STALE_MODULE_RATCHET_SLACK) {
        violations.push({
          file: relPath,
          line: lines.length,
          rule: "stale-ratchet",
          message: `Module shrank to ${lines.length} lines (ceiling ${ceiling}); run --fix-ratchets to tighten.`,
        });
      }
    } else if (lines.length > MAX_MODULE_LINES) {
      violations.push({
        file: relPath,
        line: lines.length,
        rule: "max-module-lines",
        message: `Module has ${lines.length} lines (max ${MAX_MODULE_LINES}); split into focused modules.`,
      });
    }
  }

  return violations;
}

function runSelfTest() {
  const sample = [
    'export const Bad = () => <select><option>A</option></select>;',
    'window.addEventListener("click", () => {});',
    'setTimeout(() => {}, 100);',
    '// @ts-ignore',
    'const x: any = eval("1");',
  ].join("\n");
  const got = new Set(scanContent("app/components/v2_sample.tsx", sample, { enforceRatchets: false }).map((v) => v.rule));
  const expected = [
    "no-version-prefixes",
    "no-raw-select",
    "no-handrolled-outside-click",
    "no-raw-timers-in-ui",
    "no-type-escapes",
    "no-unsafe-execution",
  ];
  for (const rule of expected) {
    if (!got.has(rule)) {
      console.error(`Self-test failed: expected ${rule}, got [${[...got].join(", ")}]`);
      process.exit(1);
    }
  }
  console.log("check-patterns self-test: all rules verified.");
}

function fixRatchets() {
  const scriptPath = resolve(import.meta.dirname, "check-patterns.mjs");
  let scriptSrc = readFileSync(scriptPath, "utf8");
  const nextEntries = [];
  for (const [relPath, oldCeiling] of Object.entries(RATCHET_LARGE_MODULES).sort(([a], [b]) => (a < b ? -1 : 1))) {
    const full = join(rootDir, relPath);
    if (!existsSync(full)) continue;
    const actual = readFileSync(full, "utf8").split("\n").length;
    if (actual <= MAX_MODULE_LINES) continue;
    nextEntries.push([relPath, Math.min(oldCeiling, actual)]);
  }
  const body = nextEntries.map(([p, c]) => `  "${p}": ${c},`).join("\n");
  const replacement = nextEntries.length
    ? `const RATCHET_LARGE_MODULES = {\n${body}\n};`
    : `const RATCHET_LARGE_MODULES = {};`;
  scriptSrc = scriptSrc.replace(/const RATCHET_LARGE_MODULES = \{[\s\S]*?\};/, replacement);
  writeFileSync(scriptPath, scriptSrc, "utf8");
  console.log(`Tightened ratchets: ${nextEntries.length} legacy module(s) remaining.`);
}

if (process.argv.includes("--self-test")) {
  runSelfTest();
  process.exit(0);
}
if (process.argv.includes("--fix-ratchets")) {
  fixRatchets();
  process.exit(0);
}

const files = collectSourceFiles(srcDir);
const violations = [];
for (const file of files) {
  const rel = relative(rootDir, file).replaceAll("\\", "/");
  violations.push(...scanContent(rel, readFileSync(file, "utf8")));
}

if (violations.length) {
  for (const v of violations) {
    console.error(`${v.file}:${v.line}: [${v.rule}] ${v.message}`);
  }
  console.error(`check-patterns failed with ${violations.length} violation(s).`);
  process.exit(1);
}
console.log("check-patterns: all static invariants & ratchets passed.");
