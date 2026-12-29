# Deterministic Guardrail Patterns (Layer 1)

Use these patterns to convert recurring agent mistakes into deterministic, zero-prose constraints.

---

## 1. The Lint-First Correction Workflow

Follow this exact sequence whenever an agent produces a subtle bug, workaround, or anti-pattern:

1. **Identify the structural root cause.** Ask *why* the agent reached for the hack.
   - Example: Agent added `setTimeout(..., 0)` or `requestAnimationFrame` in a React component → root cause is an imperative/declarative state mismatch, not a missing timeout.
2. **Design the approved path first.** Make the right way easier than the wrong way (e.g., an internal framework primitive, declarative hook, or shared scheduler).
3. **Sweep existing weeds across the repository.**
   - Search for every existing instance of the anti-pattern.
   - Fix them now (or lock them behind a strict zero-slack ratchet if the blast radius is huge) so agents never see the bad pattern as a valid example to copy.
4. **Add a static lint rule with a root-cause fix message.**
   - Bad message: `no-restricted-syntax: useEffect is disallowed.`
   - Good message: `Direct useEffect is banned in product code because agents mismanage dependencies and lifecycle cleanup. Derive state inline, handle side effects in event handlers, or use an approved primitive from @internal/framework (see packages/framework/hooks/).`
5. **Delete any duplicate prose rule** from `AGENTS.md` / `.cursor/rules`.

---

## 2. Framework Isolation ("Dune Pattern")

High-nuance APIs fail catastrophically when exposed directly in product code at high agent volume. Confine them to a small, heavily reviewed internal framework package/directory.

| Footgun API / Pattern | Why Agents Misuse It | Guardrail Pattern |
|---|---|---|
| React `useEffect` | Stale closures, infinite loops, derived-state bugs, missed cleanups | Ban in `src/features/**` & `src/app/**`; allow only in `src/framework/**` behind typed, single-purpose hooks |
| Raw timers (`setTimeout`, `setInterval`, `requestAnimationFrame`, `requestIdleCallback`) | Rapid creation/destruction triggers GC churn, long tasks, and UI jank; masks race conditions | Ban in product code; expose a pooled/managed scheduler or declarative state transition in framework internals |
| Cross-thread / cross-runtime imports (e.g., Electron `main` → `renderer`, Node `fs`/`child_process` → UI, DB ORM → routes) | Long tasks on UI thread, bundle bloat, security/hydration breaks | Enforce strict directory split (`main/` vs `renderer/`, `server/` vs `client/`) with import-boundary lint rules (`no-restricted-imports`, `dependency-cruiser`, or custom AST DAG check) |
| Imperative DOM / global mutable singletons inside declarative UI | Agents patch timing conflicts with hacks and extra timers | Confine imperative bridges to `framework/adapters/**` with explicit ownership boundaries |

### Boundary Enforcement Checklist
- Directory names mirror execution boundaries (`electron/main`, `electron/renderer`, `shared/types`).
- Dependency-graph check runs in CI and pre-commit (`< 100ms` preferred).
- Shared contracts contain **types/pure schemas only**—never runtime side effects or Node/Electron-main imports.
- Exceptions require living in the framework directory, **never** an inline `// eslint-disable-next-line` in product code.

---

## 3. The ~99% Comment Ban (Anti-Rationalization Policy)

### Why Ban Most Comments?
At high agent volume, inline comments become a **rationalization vector**:
- Agents write `// HACK: wait a tick for DOM to settle` instead of fixing the state bug.
- Agents write `// Note: do not remove, required for X` that stays forever after `X` is deleted.
- Agents narrate obvious code (`// increment counter`) adding noise without enforcement.

### Practical Rule Configuration
Configure your linter (e.g., custom ESLint/Oxlint/Ruff AST rule) to reject comments in product code **except** an explicit allowlist:
1. **Public module/API docstrings** (when part of a public SDK or framework surface).
2. **File-level headers** required by tooling or licensing (e.g., `// @generated`, SPDX headers).
3. **Structured invariant annotations** (rare, e.g., `// INVARIANT(PROJ-123): ...` or `// SAFETY: ...`), optionally restricted to `framework/` or audited core modules.

**Strictly banned in product code:**
- Narrative / "what" comments restating code.
- Excuse / workaround comments (`HACK`, `TODO`, `FIXME`, `workaround`, `temporary`).
- Inline lint/type suppression comments (`eslint-disable`, `@ts-expect-error`, `# noqa`, `# type: ignore`) outside audited framework internals.

---

## 4. Inner-Loop Readiness Scorecard (Before Outer-Loop Automation)

Do **not** wire autonomous cloud fix agents or automerge until every box below is true:

- [ ] **Deterministic static gates pass locally in seconds** (formatter, linter, typechecker, boundary/dependency graph, footgun-API bans).
- [ ] **Zero-tolerance weed policy** is active (new anti-patterns fail CI; legacy ones are swept or strictly ratcheted down).
- [ ] **Agent runtime visibility works** (agents can run tests, inspect logs/DOM/CDP traces, or invoke custom CLIs without human copy-paste).
- [ ] **Actionable error messages**: every custom lint failure tells the agent *which approved API/module to use instead*.
- [ ] **Revert rate is low and tracked** (baseline measured; target `< 1–2%` before enabling automerge on low-risk tiers).
- [ ] **Scoped automerge rules exist**: low-risk paths (e.g., verified regression fixes, pure leaf UI/test changes) are separated from high-risk paths (auth, billing, migrations, framework internals, security boundaries) via `CODEOWNERS` / path policies.
