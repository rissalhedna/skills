---
name: agentify-codebase
description: Tighten and agentify any codebase so coding agents (and humans) ship faster, cheaper, and with fewer regressions. Installs sub-100ms zero-slack AST/pattern gates, one-way module-size ratchets, machine-verified AGENTS.md/docs checks, typed cross-layer contracts, dead-code gates, pre-commit/CI wiring, monolith decomposition plans, and token/cost-saving agent workflows. Use when asked to "agentify a repo", "tighten our codebase", "make this repo AI-ready", "cut agent token costs", "add architecture guardrails/ratchets", or "prepare a codebase for parallel coding agents".
---

# Agentify & Tighten a Codebase (Zero-Slack Engineering)

Transform a prose-governed repository into a **self-enforcing, agent-native codebase** where mechanical rules run locally in milliseconds, monoliths shrink monotonically via one-way ratchets, agent context never rots, and token/time cost per commit drops sharply.

> **Core Principle:** Never ask an agent to remember in prose what a `<100ms` static check can enforce with an exact fix instruction.

---

## When to Use

Activate this skill when the user wants to:
- Make an existing repository faster, cheaper, and safer for coding agents (Zed, Claude Code, Cursor, Codex, etc.).
- Add zero-slack architecture, security, design-system, or anti-shortcut gates without rewriting a legacy repo overnight.
- Decompose 1,000–6,000 LOC monoliths so agents stop re-reading massive files on every turn.
- Prevent `AGENTS.md`, `CLAUDE.md`, or `docs/` from silently drifting out of sync with live routes and commands.
- Cut coding-agent token spend and/or production LLM API burn.

---

## Step 0: Audit the Repository First (Read-Only)

Before changing a single file, run a fast parallel audit of the target repo:

1. **Detect stack & package managers:** Identify languages (Python, TypeScript/JS, Go, Rust, etc.), task runners (`Justfile`, `Makefile`, `package.json`), linters/typecheckers (`ruff`, `ty`/`pyright`, `oxlint`/`eslint`, `tsc`, `knip`), test commands, and CI workflows (`.github/workflows/`).
2. **Measure monolith hotspots:** Find the top 20 largest source files (excluding lockfiles, generated code, vendored assets, and build artifacts). Flag any route `> 250–350 LOC` and any module `> 650–800 LOC`.
3. **Spot agent-hostile friction:**
   - Unchecked cross-layer imports (e.g., routes querying ORM directly, pure domain engines importing DB/HTTP).
   - Hand-maintained API types across backend/frontend instead of generated OpenAPI/schema contracts.
   - Prose-only rules in `AGENTS.md` / `README.md` that reference dead paths or stale CLI commands.
   - Type/lint escape hatches (`# noqa`, `# type: ignore`, `@ts-ignore`, `as any`, bare `except Exception: pass`).
   - Missing pre-commit hook or fragmented verification commands (no single `just check` / `npm run check`).
   - Unmetered production LLM/external API calls (if the app calls LLMs or paid APIs).
4. **Present a 1-screen Audit Scorecard** to the user showing:
   - Top monoliths & total LOC above ceiling
   - Missing deterministic gates (ranked by ROI)
   - Proposed phased rollout (ask before making destructive refactors or deleting dead code).

---

## The 6 Pillars of Zero-Slack Agentification

Execute these pillars **in order**. Pillars 1–3 give the highest immediate ROI with zero runtime risk; Pillars 4–6 compound the gains.

### Pillar 1: Sub-100ms Mechanical Gates with One-Way Ratchets

Never block a messy legacy codebase with 500 unfixable lint errors on Day 1—and **never** leave permanent exemptions that rot. Use **one-way zero-slack ratchets**:

- **New files** must obey strict hard ceilings (e.g., routes `<= 250–350 LOC`, modules `<= 650–800 LOC`, zero escape hatches, explicit auth & response schemas).
- **Existing oversized/legacy files** get their *exact current line count* recorded in a ratchet map.
- **Zero-slack `stale-ratchet` rule:** Whenever a ratcheted file shrinks by `>= 25–40 LOC` (or crosses below the global ceiling), the gate **fails** with `[stale-ratchet]` until you run `--fix-ratchets` to lower the ceiling permanently. Ceilings can only ever move down, never up.
- **Every error message must include the exact fix instruction** (e.g., *"Use `SelectDropdown` instead of raw `<select>`"* or *"Move query into `app/db/repos/`"*), so coding agents self-correct in 1 turn without guessing.
- **Every custom gate must include `--self-test`** (planted failing + passing fixtures) and run `--self-test` before scanning the repo so a broken regex never silently passes CI.

Use the stdlib-only starter templates in this skill directory and adapt them to the repo's exact paths and conventions:
- Python backend gate: `templates/check_architecture.py`
- TypeScript / JS frontend gate: `templates/check-patterns.mjs`
- Detailed rules & decomposition patterns: read `references/ratchets-and-decomposition.md`.

### Pillar 2: Machine-Verified Agent Context (`AGENTS.md` + `FEATURE_MAP.md` + `check-docs.py`)

Coding agents waste enormous tokens hunting for files or following outdated instructions.

1. **Create a concise, tiered `AGENTS.md`:**
   - Root `AGENTS.md` (`<= 120` lines): repo layout, single verification command (`just check`), worktree/delegation rules, and non-mechanical product guardrails. **Do NOT list rules already enforced by static gates**—just write one line pointing to the gate.
   - Sub-package `AGENTS.md` (e.g. `web/AGENTS.md`, `api/AGENTS.md`): key entrypoints, live route inventory, and stack-specific boundaries.
2. **Create `docs/FEATURE_MAP.md`:** A compact Markdown table mapping every user-visible surface → Entry URL/Preconditions → Key ARIA landmarks/selectors → Primary API/SSE endpoints → Linked E2E/unit test names. This turns multi-turn codebase exploration into a single 1-file lookup.
3. **Install `templates/check-docs.py` (`<50ms`, stdlib-only):**
   - Verifies every backticked repo path, relative markdown link, and task-runner command (`just <recipe>`) in `AGENTS.md` and key docs actually exists.
   - Verifies every live route file is documented in the frontend `AGENTS.md` and every root doc is indexed in `docs/README.md`.

### Pillar 3: Single-Command Gate, Staged Pre-Commit Hook & Dead-Code / Contract Locks

1. **Unify verification behind one command** (e.g., `just check` or `bun run check:all`) running fast checks first (fail-fast order):
   1. Doc & agent-context integrity (`<50ms`)
   2. Static architecture / pattern gates with `--self-test` (`<100ms`)
   3. Fast formatter + linter + typechecker (`ruff` + `ty` / `oxlint` + `tsc`)
   4. Dead-code detector (`knip` for JS/TS, `vulture`/ruff `F401`/`F841` for Python)
   5. Schema/contract drift check (OpenAPI → `openapi-typescript` `schema.gen.ts`, single DB migration head, generated router tree)
   6. Deterministic unit tests (zero network, zero live LLM calls)
   7. Production build
2. **Add a `tighten-ratchets` recipe** (`--fix-ratchets`) so shrinking files is a 1-second chore.
3. **Install a staged-index pre-commit hook** (adapt `templates/pre-commit`):
   - Check only the staged git index (using `git checkout-index` into a temp dir for frontend checks so unstaged working-tree edits don't corrupt lint results).
   - Run only the relevant gates for touched subtrees (`api/`, `web/`, `docs/`).
4. **Mirror the exact same gates in CI** (`.github/workflows/ci.yml`) so local and CI never diverge.

### Pillar 4: Monolith Decomposition (Cutting Per-Turn Context Bloat)

Large files (`2,000–6,000+ LOC`) destroy agent accuracy and inflate token bills because agents re-read huge files on every edit.

Read `references/ratchets-and-decomposition.md` and decompose the worst offenders using:
1. **Domain-sliced repositories/services** (e.g., split a 6,000-LOC `repository.py` into 10–12 focused `repos/<domain>.py` modules behind a thin composition facade `<= 260 LOC`).
2. **Thin routes** (`<= 250–350 LOC`): keep routes to auth, input validation, service invocation, and typed `response_model`. Extract orchestration and schemas into `services/<domain>_ops.py` and `<domain>_schemas.py`.
3. **Thin barrel/facade ceilings**: Lock decomposed entrypoints (`client.ts <= 40 LOC`, `types.ts <= 40 LOC`, `pdf_render.py <= 260 LOC`) in `FACADE_MODULE_CEILINGS` so future PRs can never re-accumulate inline logic.
4. **Run `--fix-ratchets` immediately after every decomposition commit** so the gain is permanently locked in.

### Pillar 5: Parallel Agent Ergonomics & Token-Economy Workflows

Read `references/agent-economics.md` to configure the repository and team workflow for maximum speed and minimum token spend:

- **Model tiering policy** in `AGENTS.md` (fast/cheap models for exploration, log forensics, and bulk mechanical sweeps; mid-tier default for implementation; flagship reserved strictly for core architecture and stuck bugs).
- **Sub-agent context isolation** (isolate noisy reads/audits/test runs in short-lived sub-agents returning concise digests with line ranges and contracts; assign disjoint write scopes for parallel edits).
- **Isolated git worktrees** (e.g. Worktrunk `wt product <task>` / `wt agent <task>` with isolated `.env` ports/Compose project names) so multiple agents work concurrently without stepping on uncommitted state.
- **Prompt-cache & thread hygiene** (one scoped task per thread, parallel tool batching, explicit `start_line`/`end_line` reads, output line/byte caps, excluding build/sourcemap dirs from search).

### Pillar 6: Production AI & External API Cost Guardrails (For AI-Powered Apps)

If the repository itself invokes LLMs, embeddings, scrapers, or paid APIs, enforce cost safety mechanically in the AST gate:
- **Mandatory telemetry rule:** Every module instantiating an LLM client/agent must call a centralized `record_provider_usage()` helper logging input/output/cached tokens and micro-EUR/USD cost.
- **Mandatory budget guard on paid scrapers/tools:** Block direct calls unless gated by a daily slot/budget helper.
- **Fast-paths & caps:** Route routine/critic/extraction calls to Flash/mini models, cache embeddings & immutable lookups, cap binary PDF/file ingestion sizes & page counts, and wire a live daily spend circuit breaker.

---

## Verification Checklist Before Finishing

Before reporting completion to the user, verify every item:
- [ ] Every newly added gate script passes `--self-test` AND passes cleanly on the current codebase (`exit 0`).
- [ ] Every legacy violation is captured at its exact current ceiling (zero slack) with a working `--fix-ratchets` command.
- [ ] `check-docs.py` verifies `AGENTS.md`, sub-package `AGENTS.md`, and `docs/FEATURE_MAP.md` with 0 broken paths or recipes.
- [ ] Pre-commit hook is executable (`chmod +x`) and CI workflow runs the exact same checks.
- [ ] Existing test suite and production build still pass with 0 regressions.
- [ ] Summarize the **before vs. after scorecard** (gates installed, self-tests passing, monolith ceilings locked, and exact next targets to decompose).
