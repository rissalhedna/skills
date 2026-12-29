# Agent Skills

Reusable skills for Zed, Claude Code, Cursor, and Codex to enforce zero-slack codebase guardrails, strip AI slop from prose and code, and apply typographic discipline to UI.

![agentify-codebase empirical benchmark](assets/agentify-twitter-card.png)

## Install

```sh
npx skills add rissalhedna/skills
npx skills add rissalhedna/skills --skill agentify-codebase
npx skills add rissalhedna/skills --skill desloppify
npx skills add rissalhedna/skills --skill typographic-discipline
npx skills add rissalhedna/skills --skill scale-coding-agents
```

## Skills

| Skill | Description | Source |
| --- | --- | --- |
| `agentify-codebase` | Sub-100ms AST/pattern gates, one-way module-size ratchets, machine-verified docs checks, monolith decomposition plans, and agent cost/caching workflows. | [`skills/agentify-codebase/SKILL.md`](skills/agentify-codebase/SKILL.md) |
| `desloppify` | Audit and remove LLM tells, synthetic prose patterns, dead abstractions, and UI/copy bloat across manuscripts, docs, and source code. | [`skills/desloppify/SKILL.md`](skills/desloppify/SKILL.md) |
| `typographic-discipline` | 14 checkable rules for typographic hierarchy, spatial grouping, focal points, button discipline, orphan-wrap protection, and micro-typography cleanup on any UI surface. | [`skills/typographic-discipline/SKILL.md`](skills/typographic-discipline/SKILL.md) |
| `scale-coding-agents` | Inverse Trust Pyramid playbook: framework/boundary guardrails, lint-first weed sweeps, anti-rationalization comment bans, runtime/TLA+/Lean verification, and gated outer-loop automation. | [`skills/scale-coding-agents/SKILL.md`](skills/scale-coding-agents/SKILL.md) |

## Before & After (`typographic-discipline`)

The core 7 layout & hierarchy rules:

| | |
| --- | --- |
| ![Rule 1: One clear focal point](assets/typographic-slides/rule-01.webp) | ![Rule 2: One primary button per decision](assets/typographic-slides/rule-02.webp) |
| ![Rule 3: Group by space](assets/typographic-slides/rule-03.webp) | ![Rule 4: Two-weight budget](assets/typographic-slides/rule-04.webp) |
| ![Rule 5: Left-align multi-line copy](assets/typographic-slides/rule-05.webp) | ![Rule 6: Symmetric vertical rhythm](assets/typographic-slides/rule-06.webp) |
| ![Rule 7: Protect phrases from orphan wraps](assets/typographic-slides/rule-07.webp) | |

## Empirical Results (`agentify-codebase`)

Measured on a production full-stack repo across 801 Zed agent threads and 265 local commits, standardized to the median 706-LOC code commit (excluding lockfiles and generated code):

| Metric | Before (prose rules + monoliths) | After (zero-slack gates + split) | Delta |
| --- | --- | --- | --- |
| Cost per 706-LOC code commit | 1.00× | 0.47× | -53% |
| Active agent time per commit | 12.7m | 7.2m | -43% |
| Tool calls per commit | 89 | 50 | -44% |
| Prompt cache hit rate | 87.2% | 92.2% | +5.0 pts |
| 13 hot monoliths | 34,553 LOC | 4,675 LOC | -86% |

Lifetime counterfactuals across the same dataset:
- **Prompt caching:** -73.2% total spend vs. uncached input billing.
- **Model tiering:** -46.9% total spend vs. running a flagship model on every turn.

Full engineering writeup: [rissalhedna.github.io/agentify](https://rissalhedna.github.io/agentify/)

## Bundled Templates (`agentify-codebase`)

`skills/agentify-codebase/templates/` ships zero-dependency starter scripts ready to adapt and wire into CI or git hooks:

- `check_architecture.py` (<60ms, Python stdlib): AST import DAGs, route/module line-count ratchets with `--fix-ratchets` and stale-ratchet failure, auth/schema checks, and `--self-test`.
- `check-patterns.mjs` (<80ms, Node.js stdlib): frontend/TS pattern gates, component/style ratchets, and `--self-test`.
- `check-docs.py` (<50ms, Python stdlib): verifies backticked repo paths, relative links, and task-runner commands in `AGENTS.md` and docs against the live tree.
- `pre-commit`: staged git hook that runs only the gates relevant to staged files.

## License

[MIT](LICENSE)
