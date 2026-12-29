# One-Way Ratchets & Monolith Decomposition Playbook

## Why Traditional Linters Fail on Existing Repos

When you introduce strict architectural rules to a mature codebase, two failure modes usually happen:
1. **Big-bang paralysis:** Turning on strict rules produces 400 errors, so the PR stalls for weeks or gets abandoned.
2. **Allowlist rot:** Adding a blanket `# ignore` or file-level allowlist lets legacy files keep growing from 1,200 LOC → 3,500 LOC while nobody notices.

**One-way zero-slack ratchets** solve both:
- Legacy files are frozen at their **exact current line count** (e.g., `"app/services/billing.py": 1685`).
- Any commit that adds even 1 line past the ceiling fails immediately.
- Any commit that shrinks the file by `>= slack` (25 LOC frontend / 40 LOC backend) or drops it below the global limit (`650` / `800` LOC) **also fails with `[stale-ratchet]`** until you run `just tighten-ratchets` (`--fix-ratchets`).
- Result: ceilings move strictly downward over time, and every refactor permanently locks in its gains.

---

## Recommended Ceilings

| Artifact | Hard Ceiling (New Files) | Thin Facade Ceiling |
| --- | --- | --- |
| Backend route module | `<= 350 LOC` | — |
| Backend domain/service module | `<= 800 LOC` | `<= 260 LOC` (composition facades) |
| Frontend route file | `<= 250 LOC` | — |
| Frontend component / lib module | `<= 650 LOC` | `<= 40–50 LOC` (barrel exports) |

---

## Proven Decomposition Recipes

### 1. God Repository (`repository.py` → `db/repos/<domain>.py`)
- Extract shared base helpers into `db/repos/base.py`, row mappers into `db/mappers.py`, and typed records into `db/records.py`.
- Slice methods vertically by domain (`auth.py`, `billing.py`, `catalog.py`, `documents.py`, `ops.py`, `usage.py`, `workspace.py`).
- Keep `db/repository.py` as a tiny mixin/composition facade (`~150–250 LOC`) so existing callers don't break in one giant diff.
- Lock `db/repository.py` under `FACADE_MODULE_CEILINGS`.

### 2. Fat Routes (`routes/<name>.py` > 350 LOC)
- Keep only HTTP wiring in `routes/<name>.py`: router decorators, auth dependency injection, request parsing, service calls, and typed `response_model=`.
- Extract Pydantic request/response DTOs to `services/<name>_route_schemas.py`.
- Extract multi-step orchestration to `services/<name>_route_ops.py` (or domain-specific `<name>_upload_ops.py`, `<name>_draft_ops.py`).
- Enforce zero `sqlalchemy` / ORM imports in `routes/` and zero cross-route imports.

### 3. Fat Agent / Pipeline Modules (`> 1,500 LOC`)
Split cleanly along the data-flow stages so an agent editing prompts never reads PDF extraction or schema boilerplate:
- `<agent>_schemas.py` — Pydantic inputs/outputs
- `<agent>_prompts.py` — system prompts & steering templates
- `<agent>_deterministic.py` — fast-path regex/rule parsers & fallbacks
- `<agent>_context.py` — context assembly & citation grounding
- `<agent>.py` — thin public orchestrator (`<= 700 LOC`)

### 4. Fat Frontend Components & API Clients (`> 1,500 LOC`)
- **API clients (`client.ts`, `types.ts`):** Split by domain (`api/auth.ts`, `api/billing.ts`, `api/workspace.ts`, `api/outcomes.ts`) and keep `client.ts` / `types.ts` as `<40 LOC` re-export barrels locked by `FACADE_MODULE_CEILINGS`.
- **Complex UI canvases (e.g., document preview, studio editors):** Extract pure sub-sections into a dedicated subfolder (`editor/canvas/CanvasHeader.tsx`, `CanvasSidebar.tsx`, `CanvasBody.tsx`) and pure state/transform logic into `<feature>Model.ts` / `<feature>Helpers.ts`.
- **Parallel decomposition with sub-agents:** Assign each monolith to a separate track with **strictly disjoint write scopes**, run each track in parallel, then run `--fix-ratchets` + the full test suite in the parent thread.

---

## High-Value Static Rules Worth Enforcing Early

### Backend (Python / FastAPI / SQLAlchemy)
1. `no-route-sqlalchemy`: Routes use repository/service layer, never raw ORM/SQL.
2. `no-cross-route-import`: Shared deps live in `deps.py`, helpers in `services/`.
3. `no-engine-db-import`: Pure domain/algorithm engine never imports DB, HTTP, or workers.
4. `require-lazy-raise`: Async SQLAlchemy `relationship()` must declare `lazy="raise"` (prevents `MissingGreenlet` crashes).
5. `require-response-model`: Every route declares `response_model=` (or `204`) so OpenAPI codegen stays complete.
6. `require-route-auth`: Default-deny auth check; public endpoints must be explicitly audited in `PUBLIC_ROUTE_ALLOWLIST`.
7. `no-silent-except`: Ban bare `except:` and blind `except Exception: pass/continue`.
8. `no-untracked-suppressions`: Ban inline `# noqa` and `# type: ignore` in `app/`.
9. `no-version-prefixes`: Ban `v1`/`v2` route, table, storage key, and filename sprawl.
10. `all-routers-mounted`: Every file in `app/routes/` must be wired into `app/main.py`.
11. `require-llm-telemetry` / `require-paid-api-budget`: Every LLM agent or paid scraper call must log cost/tokens and check budget slots.

### Frontend (TypeScript / React / Tailwind)
1. `no-type-escapes`: Ban `@ts-ignore`, `@ts-expect-error`, `as any`, `: any`.
2. `no-unsafe-execution`: Ban `dangerouslySetInnerHTML` (except explicit root bootstrap), `eval`, `new Function`.
3. `no-raw-timers-in-ui`: Ban scattered `setTimeout`/`setInterval`/`requestAnimationFrame`; centralize in `lib/timing.ts` (prevents timer leaks and flaky tests).
4. `no-handrolled-outside-click` / `no-handrolled-window-keydown`: Force accessible primitives (Radix Dialog/Popover) instead of ad-hoc `window.addEventListener`.
5. `no-raw-select`: Force design-system dropdown primitives.
6. `no-storage-in-pointermove`: Ban `localStorage.setItem` or layout `setState` inside drag/resize move handlers.
7. `no-version-prefixes`: Canonical unversioned storage keys, routes, and filenames.
8. `knip`: Blocking unused-file, unused-export, and unused-dependency check.
9. `openapi-typescript`: CI diff check verifying generated TypeScript types match exported backend OpenAPI schema.
