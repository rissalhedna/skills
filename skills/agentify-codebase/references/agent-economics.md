# Agent Economics: Cutting Token Spend & Wall-Clock Time

Codebase tightening and workflow discipline compound together. In empirical measurements across a production full-stack repo (801 Zed agent threads, 265 local commits, 860k code LOC):
- **Prompt caching** cut token spend by **~73%**.
- **Model tiering** cut spend by **~47%** vs. flagship-only (and **~72%** vs. Opus-only).
- **Zero-slack gates + monolith decomposition** cut cost per standardized commit by **~53%** and active agent time by **~43%** on the mature codebase (with prompt cache hit rate climbing from **87% → 92%+** and tool calls per standardized commit dropping **-44%**).

---

## 1. Model Tiering Policy (Put in `AGENTS.md`)

Never burn frontier-model tokens on mechanical work:

| Tier | Workload | Examples |
| --- | --- | --- |
| **Tier 1 (Flash / Mini)** | Read-only forensics, bulk greps, log parsing, web fetches, visual QA of screenshots, simple CSS/copy renames | `gemini-3.8-flash`, `claude-haiku`, `gpt-mini` |
| **Tier 2 (Mid-Tier — Default)** | Everyday feature implementation, bug fixes, refactors, test writing, multi-file edits | `gemini-4-hydrogen`, `claude-sonnet` |
| **Tier 3 (Flagship — Surgical)** | Core architecture, subtle cross-layer invariants, math/solvers, genuinely stuck bugs | `gemini-4-neon`, `claude-opus`, `gpt-frontier` |

Switch back to Tier 1/2 as soon as the architectural decision or root cause is resolved.

---

## 2. Sub-Agent Context Isolation

Long parent threads (80–200+ turns) re-bill the entire conversation prefix on every tool call.
- **Offload noisy work** (repo exploration, multi-file audits, verbose test/CI logs, visual QA with PNGs) to short-lived Tier 1/2 sub-agents.
- **Demand concise digests:** Instruct sub-agents to return exact file paths, line ranges, type contracts, invariants, and root causes—never raw file dumps.
- **Never duplicate reads:** Do not re-read in the parent thread files that a sub-agent already inspected.
- **Parallelize disjoint edits:** Split large refactors (e.g., decomposing 8 monoliths) into strictly disjoint write scopes and run them concurrently, then verify invariants + run `--fix-ratchets` in the parent thread.
- **Cap sub-agent turns** (`<= 8–12` turns) with explicit parallel tool batching (`3–6` read calls per turn).

---

## 3. Token, Context & Prompt-Cache Hygiene

1. **One scoped task per thread:** Start a fresh thread after completing a PR/subtask, on any topic pivot, around ~80 turns / ~150k context, or after an idle gap that expires implicit prompt caches (~5 min).
2. **Batch independent tool calls:** Issue parallel `read_file`/`grep`/`find_path` calls in one turn instead of serializing 1-tool turns (every extra turn re-bills the entire context).
3. **Targeted reads (`start_line`/`end_line`):** Read 250–400 line chunks on large files instead of triggering outline round-trips or 50-line salami-slicing. Never re-read a file immediately after `edit_file`/`write_file`.
4. **Cap command output width & lines:** Always bound terminal output (`head_lines`/`tail_lines`) and project JSON/log fields (`jq`, `cut`) so a single multi-MB line cannot blow up context.
5. **Exclude generated & build artifacts:** Always exclude `node_modules`, `.next`, `dist`, `.output`, `*.map`, `*.min.js`, and lockfiles from searches.
6. **Circuit-breaker on failing tests:** Run only the single targeted test during iteration. After 2 failed fix loops, pause and diagnose root cause instead of burning 15 blind retries.
7. **Prune idle MCP servers:** Disable heavy unused MCP tool suites globally; idle schemas add 20k–35k tokens to *every single turn*.

---

## 4. Parallel Agent Worktrees (Worktrunk Pattern)

When running multiple coding agents simultaneously:
- Give each agent its own git worktree (`wt agent <slug> <base-ref>`) rooted on a **committed ref** (never uncommitted working-tree edits).
- Never copy production secrets into agent worktrees by default; allowlist only safe local dev URLs (`.worktreeinclude`).
- Assign unique `COMPOSE_PROJECT_NAME` and port offsets per worktree for isolated dev stacks.
- Review each agent's diff in its worktree and integrate via normal PR checks (`just check`)—never auto-merge blindly.

---

## 5. Production AI Cost Guardrails (If Your App Calls LLMs)

Apply the exact same discipline to your app's runtime AI spend:
1. **Static AST enforcement:** Fail CI if any new LLM call omits token/cost telemetry or bypasses budget slots.
2. **Per-feature model routing:** Default extraction, inline editing, critics, and harvesting to Flash-class models; reserve Pro-class models for high-value synthesis with live admin override switches.
3. **Deterministic fast-paths first:** Run text/regex/hash extractors before invoking multimodal vision or LLM calls; cap uploaded PDF binary pages (e.g. `<= 12` pages) and decompressed archive sizes.
4. **Caching & anti-farming:** Cache embeddings and immutable crawl/extraction results; persist usage counters by hashed email/account fingerprint across account deletions; enforce rolling billing windows + burst caps + daily global spend circuit breakers.
