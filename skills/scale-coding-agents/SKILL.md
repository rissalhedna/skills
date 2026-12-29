---
name: scale-coding-agents
description: Scale AI coding agents to high PR volume with low revert rates using the Inverse Trust Pyramid. Use when designing deterministic codebase guardrails, isolating footgun APIs (such as React useEffect or raw timers) into internal framework layers, enforcing thread/runtime boundaries, turning agent mistakes into lint rules and weed sweeps, banning rationalization comments, escalating to runtime/property-based/formal verification (CDP, Bombadil, TLA+, Lean), shifting PR review to verification artifacts, or gating outer-loop software-factory automation.
---

# Scale Coding Agents Without Degrading Quality (Inverse Trust Pyramid)

Scale AI coding agent throughput without accumulating slop, review bottlenecks, or regressions. Instead of relying on blind trust or ever-growing prose instructions, engineer **deterministic codebase constraints**, **automated verification artifacts**, and **gated outer-loop workflows**.

> **Core Principle:** The codebase itself is the primary input to every coding agent. Agents copy whatever already exists in the repository—so workarounds, hacks, and deprecated APIs spread like weeds unless eliminated and mechanically blocked.

*(Pairs well with `agentify-codebase` when you need concrete zero-slack AST ratchet templates, monolith decomposition, or `check-docs.py` scripts.)*

---

## When to Use

Activate this skill when the user wants to:
- Stop AI agents from shipping subtle bugs, workarounds, or low-trust "slop" PRs.
- Unblock code review bottlenecks as PR volume scales from a few per day to dozens or hundreds.
- Convert repeated agent mistakes into deterministic lint rules, API guardrails, and architectural boundaries instead of longer `AGENTS.md` prose.
- Isolate nuanced or performance-hazardous APIs (e.g., `useEffect`, raw timers, cross-thread imports) out of product code.
- Add runtime debugging access, property-based UI/state fuzzing, or formal verification (TLA+, Lean) so agents prove correctness automatically.
- Decide whether a team is ready for outer-loop automation (cloud fuzz-and-fix agents, low-risk automerge) and design artifact-based human review.

---

## The Inverse Trust Pyramid

Always invest from the **bottom up**. Never patch a Layer 1 architectural failure with Layer 3 prose.

```
         /\          Layer 3 — Minimal Prose (Smallest)
        /  \         AGENTS.md, rules, skills: strictly for judgment calls.
       /----\
      /      \       Layer 2 — Runtime, Property-Based & Formal Verification
     /        \      CDP/CLIs, feature maps, UI fuzzing, TLA+, Lean, state charts.
    /----------\
   /            \    Layer 1 — Deterministic Architecture & Static Guardrails (Largest)
  /______________\   Framework isolation, banned footgun APIs, boundary lints, weed sweeps.
```

---

## Step 0: Diagnose Where Trust Is Breaking (Read-Only Audit)

Before proposing rules or automation, inspect the repository and recent PRs/reverts to answer:

1. **Where do agents repeat the same mistakes?** Check recent reverts, review comments, and repeated workarounds.
2. **What weeds live in the repo?** Search for legacy patterns, deprecated helpers, raw footgun APIs, or quick-fix timers that agents will copy on sight.
3. **Where is prose doing a linter's job?** Inspect `AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, and inline comments for rules that can be enforced statically.
4. **Where are runtime or boundary violations silently leaking?** Check process/thread boundaries (e.g., Electron main vs. renderer, server vs. client, worker vs. UI), timer churn (`setTimeout`, `requestAnimationFrame`, `requestIdleCallback`), and imperative/declarative clashes.
5. **What does the inner loop look like right now?** Measure or ask for current revert rate, manual review burden, and whether agents can observe runtime behavior without human copy-paste.

Present a concise **Trust Pyramid Diagnosis** ranking fixes from Layer 1 → Layer 2 → Layer 3 → Outer Loop.

---

## Layer 1: Deterministic Architecture, Weed-Pulling & Static Guardrails

Read `references/guardrail-patterns.md` for concrete recipes and rule templates.

### 1. Lint-First Correction Loop (Never Just "Tell the Agent")
Whenever an agent makes a structural mistake or ships a workaround:
1. **Fix the root architecture**, not the symptom (e.g., resolve an imperative vs. declarative clash instead of papering over it with a timer).
2. **Pull all existing weeds**: sweep the repo for every existing instance of the anti-pattern so agents cannot imitate it.
3. **Encode the fix as a lint rule** with an **actionable, root-cause error message** explaining *why* it is banned and *what approved abstraction* to use instead.
4. **Do NOT add a prose rule** to `AGENTS.md` once the lint rule enforces it.

### 2. Framework & Nuanced-API Guardrails (Isolate Footguns)
Agents misuse high-nuance APIs in product code. Move nuanced machinery behind a thin internal framework layer and ban direct usage in product code:
- **Ban high-nuance hooks/APIs in product code** (e.g., ban `useEffect` outside approved internal framework/primitives directories; expose purpose-built declarative hooks or state machines instead).
- **Ban unmanaged timer churn** (`setTimeout`, `setInterval`, `requestAnimationFrame`, `requestIdleCallback`) in hot UI paths where rapid creation/destruction causes GC pauses and jank; funnel scheduling through a managed framework scheduler.
- **Enforce runtime & thread boundaries via directory layout + dependency-graph lints**:
  - Separate execution environments into explicit directories (e.g., `main/` vs. `renderer/`, `server/` vs. `client/`, `worker/` vs. `ui/`).
  - Block cross-boundary imports in lint rules and dependency-graph checks so heavy/main-thread code can never be imported into UI/renderer bundles.

### 3. Ban ~99% of Comments (Anti-Rationalization Discipline)
Agents routinely write comments to justify shortcuts, rationalize lint bypasses, or encode ad-hoc rules that immediately go stale without enforcement.
- **Enforce a strict comment ban** in product code via linter, permitting only narrow, explicit exceptions (e.g., public API doc comments, license headers, or structured invariant tags that require a ticket/ADR link).
- **Ban lint/type suppression comments** (`eslint-disable`, `@ts-ignore`, `# noqa`, `# type: ignore`) in product code unless scoped to audited framework internals.
- When an agent feels tempted to explain a hack in a comment, force it to simplify the code or fix the underlying API instead.

---

## Layer 2: Runtime, Property-Based & Formal Verification

Read `references/verification-ladder.md` for tool selection, escalation triggers, and PR artifact formats.

AI agents dramatically lower the cost of writing and running deep verification that used to be too expensive to maintain. Give agents direct verification leverage:

1. **Runtime Debugging & Shared Navigation**
   - Give agents live runtime access (e.g., Chrome DevTools Protocol / headless browser inspection, structured console/network/perf traces) rather than guessing blindly from static code.
   - Maintain a **shared Feature Map** (surface → entry URL → selectors/landmarks → endpoints → tests) and **reusable custom CLIs** for common debug, seed, reproduce, and trace tasks so every agent session reuses deterministic tooling instead of reinventing ad-hoc commands.

2. **Property-Based & UI Fuzz Testing**
   - Replace brittle happy-path-only UI scripts with **property-based testing** (e.g., Bombadil for autonomous web UI property testing, `fast-check` / Hypothesis for state/data invariants).
   - Define invariants that must *always* hold (no uncaught exceptions, no frozen main thread / long tasks, state transitions preserve consistency, no orphaned overlays/focus traps) and let the fuzzer explore unexpected user sequences.

3. **Formal Verification for High-Risk Logic**
   - **TLA+**: Model concurrency, multi-device/multi-platform flows, notification delivery, sync protocols, and distributed state machines where timing bugs evade unit tests.
   - **Lean** (or comparable proof assistants): Prove core invariants for subtle, pure, high-leverage algorithms (e.g., custom virtualization, diffing, scheduling, layout math) where off-by-one bugs cause severe regressions.
   - **State-Chart Visualization**: Render state machines and concurrent traces visually (e.g., `pstack` / generated state charts) so humans can audit behavior at a glance without reading thousands of lines of glue code.

---

## Layer 3: Minimal Prose Discipline

Keep `AGENTS.md`, skills, and rules **short, non-redundant, and reserved for genuine judgment calls**:
- **Keep in prose:** product taste, UX tradeoffs, architectural principles, ownership boundaries, and when to escalate to a human.
- **Evict from prose:** anything enforceable by a linter, typechecker, dependency-graph check, or test.
- **Prevent over-rotation:** Never let an agent append a rigid blanket rule to `AGENTS.md` after a single minor review nit. Ask: *"Is this a recurring structural failure? If yes, write a lint rule and sweep weeds. If no, fix the single instance and move on."*

---

## Layer 4: Inner-Loop Readiness → Outer-Loop Automation ("Software Factories")

### Hard Gate: Do Not Automate a Broken Inner Loop
Automating an inner coding loop that still produces slop, architectural drift, or high revert rates **only multiplies token burn and review pain**.

Before enabling outer-loop automation, verify the **Inner-Loop Readiness Gate**:
- [ ] Core architectural boundaries and footgun APIs are mechanically enforced in lint/CI.
- [ ] Existing anti-pattern weeds are swept or strictly ratcheted down.
- [ ] Agents can run fast static checks + runtime/property verification autonomously.
- [ ] Inner-loop revert rate is consistently low (target: `< 1–2%` before scaling automation).

### Outer-Loop Automation & Artifact-Based Review
Once the inner loop holds:
1. **Continuous Release Fuzzing & Fix PRs**: Run cloud/background agents against new releases or preview builds to fuzz UI/state invariants, capture minimal reproductions, and automatically open scoped fix PRs.
2. **Tiered Merge Policy**:
   - **Automerge** strictly low-risk, mechanically verified changes (e.g., verified bug fixes with passing property/regression tests, deterministic refactors, dependency/lint sweeps) once all gates pass.
   - **Human-in-the-loop review** for architectural shifts, framework internals, security boundaries, and user-facing product tradeoffs.
3. **Review Verification Artifacts, Not Just Raw Diffs**:
   - Shift human reviewers from line-by-line diff reading to inspecting **verification artifacts** attached to the PR:
     - Passing static/boundary gate summary (zero suppressions, zero banned APIs)
     - Property-test / fuzzer trace & invariants checked
     - Runtime recording / CDP perf trace (confirming zero long tasks / GC spikes)
     - TLA+ model check or Lean proof status + rendered state chart (when applicable)

---

## Output & Execution Checklist

When applying this skill to a repository or team workflow, verify:
- [ ] Diagnosis clearly maps problems to the right Inverse Trust Pyramid layer (not reflexively adding prose).
- [ ] Every recurring agent error discussed has a concrete **lint rule + actionable error message + weed-sweep plan** (not just an `AGENTS.md` edit).
- [ ] Footgun APIs and thread/process boundaries have explicit directory isolation and static enforcement.
- [ ] Comment policy blocks rationalization comments and lint-suppression excuses in product code.
- [ ] High-risk flows have a matched verification tier (runtime CLI/CDP, property/UI fuzzing, or TLA+/Lean) from `references/verification-ladder.md`.
- [ ] Outer-loop automation and automerge are explicitly gated on inner-loop health and verification artifacts.
