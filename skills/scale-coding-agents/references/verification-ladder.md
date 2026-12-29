# Verification Ladder & Artifact-Based Review (Layers 2 & 4)

As coding agents increase PR volume by 10x–100x, manual line-by-line diff review breaks down. Match each class of code to the strongest automated verification tier, and shift human review to inspecting **verification artifacts**.

---

## 1. The Verification Escalation Matrix

Choose the lowest-friction tier that **provably eliminates the failure mode**, and escalate aggressively for core/concurrent/UI-critical systems—AI agents make authoring and running upper tiers cheap.

| Risk / Failure Class | Verification Tier | Concrete Tools / Patterns | Verification Artifact for Reviewers |
|---|---|---|---|
| Pure transforms, parsers, validators, domain rules | **Deterministic Unit + Property Tests** | `pytest` + `hypothesis`, `vitest`/`bun test` + `fast-check` | Passing property suite + shrunk counterexample regression tests |
| Visual/DOM bugs, layout regressions, perf jank, timer/GC leaks | **Runtime Debugging Harness + Custom CLIs** | Chrome DevTools Protocol (CDP), Playwright perf/long-task assertions, shared `FEATURE_MAP.md`, repo-local debug CLIs | CDP trace / long-task budget report (`0` tasks `> 50ms`), screenshot/video diff, CLI repro log |
| Emergent UI state bugs (unexpected click order, modals, navigation, undo/redo) | **Autonomous Property-Based UI Fuzzing** | Bombadil (stateful web UI property testing), Playwright randomized action runners with global invariants | Fuzzing session summary (steps explored, seeds, invariants held, zero uncaught errors) |
| Multi-device sync, notifications, retries, offline queues, distributed protocols | **Formal Model Checking (TLA+)** | TLA+ / TLC model checker + rendered state charts (`pstack` / Mermaid state diagrams) | TLC exhaustive state-space pass log + rendered state-transition diagram |
| Subtle core algorithms (custom list virtualization, diffing, scheduling, layout math) | **Machine-Checked Proofs (Lean)** | Lean 4 theorem proofs over extracted/mirrored pure algorithm spec | Zero-`sorry` Lean build output confirming target invariants |

---

## 2. Empowering Agents at Runtime

Agents guess and hallucinate fixes when they cannot observe the running system. Provide three reusable primitives:

1. **Direct Runtime Access (CDP / DevTools / Structured Logs)**
   - Allow agents to inspect live DOM state, console errors, network failures, memory/GC spikes, and main-thread long tasks programmatically.
   - Pair with a deterministic local startup command (fixed ports, seeded state, fast boot).
2. **Shared Feature Map (`docs/FEATURE_MAP.md`)**
   - One compact lookup table: `Surface | Entry URL & Preconditions | Key Selectors / ARIA Landmarks | Primary API/IPC Endpoints | Linked Tests`.
   - Keeps both inner-loop and outer-loop agents from burning turns rediscovering how to reach a screen.
3. **Reusable Custom CLIs (`scripts/` or `bin/`)**
   - Whenever an agent writes a useful one-off repro, trace, seed, or state-dump command, promote it into a typed, documented repo CLI (`--help`, deterministic JSON output, bounded output size).

---

## 3. Property-Based UI Testing (Bombadil Pattern)

Scripted E2E tests only check the exact sequence a human imagined. Property-based UI testing defines **always-true invariants** and lets an autonomous explorer hammer the UI:

### Starter Invariants Worth Enforcing Everywhere
- **Zero runtime errors:** No uncaught exceptions, unhandled promise rejections, or console errors during any action sequence.
- **No frozen UI / jank:** No main-thread long tasks exceeding budget, no runaway timer/RAF loops.
- **State & navigation integrity:** No blank/crashed route, no stuck loading spinners after network settles, back/forward navigation stays consistent.
- **Modal & focus discipline:** Closing any dialog/popover restores interactable focus; no invisible blocking backdrops remain.
- **Domain invariants:** Saved items survive reload; totals/counts match underlying records; permissions cannot be bypassed via rapid clicks.

When a fuzzer finds a failing trace:
1. Minimize/shrink the action sequence.
2. Hand the minimal trace to an inner-loop or outer-loop agent to fix the root cause.
3. Save the minimal sequence as a permanent regression test.

---

## 4. When to Reach for TLA+ vs. Lean

Do not formally verify routine CRUD endpoints. Reserve formal methods for **high-leverage, hard-to-debug cores** where a single subtle bug causes chronic regressions:

- **Use TLA+ when the bug space is interleaving / concurrency / distributed state:**
  - Multi-device or multi-platform notification delivery (desktop + mobile + web read-state sync).
  - Reconnect/retry/idempotency protocols, optimistic UI reconciliation, background job state machines.
  - Workflow: have the agent draft the TLA+ spec + safety/liveness properties → run TLC to find counterexample traces → visualize the state machine (e.g., via `pstack` or state charts) for human review → map implementation transitions 1:1 to verified states.
- **Use Lean when the bug space is pure algorithmic correctness:**
  - Custom virtualization (viewport offset math, dynamic row heights, anchor stability on prepend/resize).
  - CRDT merge laws, range/interval trees, custom schedulers, or financial/quota rounding invariants.
  - Workflow: express the pure state transition and invariants in Lean → let the agent iterate until `lake build` compiles with zero `sorry` → mirror the proven pure core directly into production code + cross-check with property tests.

---

## 5. Artifact-Based PR Review Template

When scaling to dozens or hundreds of agent-authored PRs per day, require PR descriptions to lead with **Verification Artifacts** rather than prose summaries:

```markdown
## Verification Artifacts
- **Static & Boundary Gates:** Pass (0 suppressions, 0 banned APIs, 0 boundary violations)
- **Unit & Property Tests:** `<command>` — N passed (M property cases)
- **Runtime / UI Fuzzing:** `<tool / CDP trace / Bombadil run>` — 0 errors, max task `<X>ms`
- **Formal / State Chart (if applicable):** `<TLA+ TLC states checked / Lean theorem / state chart link>`
- **Risk Tier:** Low (automerge-eligible) | Medium (artifact review) | High (deep architectural review)
```

Human reviewers check:
1. Are the **invariants and artifacts** strong enough to rule out the relevant failure modes?
2. Did the PR touch **framework internals, security boundaries, or public contracts**? (If yes, inspect code deeply; if no and artifacts are strong, approve or let automerge handle it.)
3. Did this fix reveal a **missing lint rule or weed** that should be elevated to Layer 1?
