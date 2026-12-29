# Agent Skills

Reusable skills for Zed, Claude Code, Cursor, and Codex to enforce codebase guardrails, strip AI slop from prose and code, apply typographic discipline to UI, and scale coding agent throughput.

## Install

```sh
npx skills add rissalhedna/skills
```

Or install a single skill:

```sh
npx skills add rissalhedna/skills --skill agentify-codebase
npx skills add rissalhedna/skills --skill desloppify
npx skills add rissalhedna/skills --skill typographic-discipline
npx skills add rissalhedna/skills --skill scale-coding-agents
```

## Skills

| Skill | Description | Source |
| --- | --- | --- |
| [`agentify-codebase`](#1-agentify-codebase) | Sub-100ms AST/pattern gates, one-way module-size ratchets, machine-verified docs checks, monolith decomposition plans, and agent cost/caching workflows. | [`skills/agentify-codebase/SKILL.md`](skills/agentify-codebase/SKILL.md) |
| [`desloppify`](#2-desloppify) | Audit and remove LLM tells, synthetic prose patterns, dead abstractions, and UI/copy bloat across manuscripts, docs, and source code. | [`skills/desloppify/SKILL.md`](skills/desloppify/SKILL.md) |
| [`typographic-discipline`](#3-typographic-discipline) | 14 checkable rules for typographic hierarchy, spatial grouping, focal points, button discipline, orphan-wrap protection, and micro-typography cleanup on any UI surface. | [`skills/typographic-discipline/SKILL.md`](skills/typographic-discipline/SKILL.md) |
| [`scale-coding-agents`](#4-scale-coding-agents) | Scale coding agent throughput with low revert rates via deterministic guardrails, footgun isolation, verification artifacts, and gated outer-loop automation. | [`skills/scale-coding-agents/SKILL.md`](skills/scale-coding-agents/SKILL.md) |

---

## 1. `agentify-codebase`

![agentify-codebase benchmark](assets/agentify-twitter-card.png)

Measured on a production full-stack repo across 801 Zed agent threads and 265 local commits, standardized to the median 706-LOC code commit (excluding lockfiles and generated code):

| Metric | Before (prose rules + monoliths) | After (mechanical gates + split) | Delta |
| --- | --- | --- | --- |
| Cost per 706-LOC code commit | 1.00× | 0.47× | -53% |
| Active agent time per commit | 12.7m | 7.2m | -43% |
| Tool calls per commit | 89 | 50 | -44% |
| Prompt cache hit rate | 87.2% | 92.2% | +5.0 pts |
| 13 hot monoliths | 34,553 LOC | 4,675 LOC | -86% |

Lifetime counterfactuals across the same dataset:
- **Prompt caching:** -73.2% total spend vs. uncached input billing.
- **Model tiering:** -46.9% total spend vs. running a flagship model on every turn.

**Bundled templates (`skills/agentify-codebase/templates/`):**
- `check_architecture.py` (<60ms, Python stdlib): AST import DAGs, route/module line-count ratchets with `--fix-ratchets` and stale-ratchet failure, auth/schema checks, and `--self-test`.
- `check-patterns.mjs` (<80ms, Node.js stdlib): frontend/TS pattern gates, component/style ratchets, and `--self-test`.
- `check-docs.py` (<50ms, Python stdlib): verifies backticked repo paths, relative links, and task-runner commands in `AGENTS.md` and docs against the live tree.
- `pre-commit`: staged git hook that runs only the gates relevant to staged files.

Full engineering writeup: [rissalhedna.github.io/agentify](https://rissalhedna.github.io/agentify/)

---

## 2. `desloppify`

Audits manuscripts, docs, UI copy, and codebases for LLM tells (overused transitions, synthetic triplets, padding, rationalization comments, speculative wrappers) and rewrites them into direct prose and minimal code.

See [`skills/desloppify/SKILL.md`](skills/desloppify/SKILL.md) and [`skills/desloppify/references/academic-and-code-patterns.md`](skills/desloppify/references/academic-and-code-patterns.md).

---

## 3. `typographic-discipline`

14 checkable rules targeting the default failure modes of LLM-generated UI. The core 7 layout & hierarchy rules:

| | |
| --- | --- |
| ![Rule 1: One clear focal point](assets/typographic-slides/rule-01.webp) | ![Rule 2: One primary button per decision](assets/typographic-slides/rule-02.webp) |
| ![Rule 3: Group by space](assets/typographic-slides/rule-03.webp) | ![Rule 4: Two-weight budget](assets/typographic-slides/rule-04.webp) |
| ![Rule 5: Left-align multi-line copy](assets/typographic-slides/rule-05.webp) | ![Rule 6: Symmetric vertical rhythm](assets/typographic-slides/rule-06.webp) |
| ![Rule 7: Protect phrases from orphan wraps](assets/typographic-slides/rule-07.webp) | |

All 14 rules (including measure cap, inverse leading, optical tracking, `tabular-nums`, de-boxing, cap-height icon alignment, and micro-typography): [`skills/typographic-discipline/SKILL.md`](skills/typographic-discipline/SKILL.md).

---

## 4. `scale-coding-agents`

Scales AI coding agent throughput without accumulating slop, review bottlenecks, or regressions—replacing blind trust and growing prose instructions with deterministic codebase constraints, isolated footgun APIs, automated verification artifacts, and gated outer-loop workflows.

See [`skills/scale-coding-agents/SKILL.md`](skills/scale-coding-agents/SKILL.md), [`guardrail-patterns.md`](skills/scale-coding-agents/references/guardrail-patterns.md), and [`verification-ladder.md`](skills/scale-coding-agents/references/verification-ladder.md).

---

## License

[MIT](LICENSE)
