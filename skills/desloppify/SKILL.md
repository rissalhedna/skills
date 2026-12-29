---
name: desloppify
description: Audit and eliminate AI slop across academic papers (LaTeX/Markdown), documentation, UI copy, and codebases. Use whenever the user asks to desloppify, de-slop, humanize, tighten prose, remove LLM tells, polish a manuscript for venue submission, or clean up AI-generated code/comments/UI.
---

# Desloppify: Prose, Paper & Code De-Slopping

Eliminate synthetic LLM tells, bloated abstractions, rhetorical crutches, and silent implementation hazards while preserving 100% of verified technical facts, numbers, citations, and behavior.

For concrete Before/After rewrite examples across ML manuscripts and codebases, read `references/academic-and-code-patterns.md`.

---

## 1. Mode Selection

Determine the target artifact type before editing:

1. **Academic Manuscripts & Technical Docs** (`*.tex`, `*.md`, `*.typ`, RFCs, PR descriptions) -> Apply **Section 2**.
2. **Source Code & Tests** (`*.py`, `*.ts`, `*.svelte`, `*.rs`, `*.go`, SQL) -> Apply **Section 3**.
3. **Frontend / Product UI** (`*.svelte`, `*.tsx`, `*.css`, marketing copy) -> Apply **Section 4**.

When asked for an **audit**, produce a severity-ranked list with exact `file:line` citations and concrete replacements before mutating files. When asked to **apply**, edit directly and verify zero semantic/numerical drift.

---

## 2. Prose & Academic Paper Desloppification

### A. Lexical Blacklist (Immediate Replacements)
Strip or replace synthetic filler words unless used in their strict mathematical sense (e.g., *robust estimator*, *manifold*):
- **Nouns**: *tapestry, landscape, realm, testament, beacon, cornerstone, interplay, plethora, myriad, paradigm shift, synergy, bottleneck [when vague]*
- **Verbs**: *delve, underscore, showcase, harness, leverage (use "use"), foster, bolster, garner, unpack [unless proper name], shed light on, bridge the gap, pave the way, embark, poise*
- **Adjectives/Adverbs**: *pivotal, crucial, paramount, nuanced, multifaceted, intricate, overarching, seamless, groundbreaking, notably, crucially, importantly, remarkably, intriguingly*

### B. Structural & Syntactic LLM Tells (High Priority)
Lexical swaps alone do not fix AI prose. Eliminate these structural patterns:

1. **Contrastive Negation Spam ("Not X, but Y")**:
   - *Symptom*: *"Does not merely X; rather, it Y"*, *"Rather than X, our method Y"*, *"X is not about A, it is about B"* appearing multiple times per section.
   - *Rule*: Cap contrastive thesis sentences to **at most 1–2 in an entire document**. State what happened directly (*"SFT rescales confidence toward the base rate"* instead of *"SFT does not teach verification; rather, it merely rescales confidence"*).
2. **Participial Tail Clauses (`..., V-ing ...`)**:
   - *Symptom*: Sentences ending with *"...highlighting that..."*, *"...demonstrating the effectiveness of..."*, *"...confirming that..."*, *"...underscoring..."*, *"...thereby enabling..."*.
   - *Rule*: Cut the tail if the numbers already make the point, or split into a direct causal sentence with a concrete subject.
3. **Em-Dash (`—`) & Colon Addiction**:
   - *Symptom*: Every paragraph uses 2–4 em-dashes as rhetorical pivots or dramatic reveals.
   - *Rule*: Keep at most **1 em-dash per ~250 words** (or <= 1 per paragraph). Prefer periods, semicolons, or parentheses for CIs/stats.
4. **Tricolon / Rule-of-Three Reflex**:
   - *Symptom*: Mechanical 3-item lists (*"accurate, scalable, and interpretable"*, *"rescaling, difficulty, and self-trust"* repeated verbatim in Abstract, Intro, Results, and Conclusion).
   - *Rule*: List the exact items needed (2 or 4 is fine) and avoid repeating the same slogan verbatim across four sections.
5. **Throat-Clearing & Meta-Commentary**:
   - *Symptom*: *"In recent years, LLMs have..."*, *"It is worth noting that..."*, *"This raises a natural question:"*, *"To address this challenge, we..."*, *"Crucially, we observe that..."*.
   - *Rule*: Delete the warm-up clause; start with the subject and verb of the actual claim.
6. **Leaked Script Identifiers & Notebook Shorthand**:
   - *Symptom*: Raw codebase identifiers (`ptrue_platt_xfit`, `native_clean`, `open+R`, `s0`, `exp_v3`, `df_clean`) appearing in prose or captions.
   - *Rule*: Replace with plain English descriptions in prose (*"5-fold cross-fitted Platt scaling"*); reserve `\texttt{...}` strictly for actual dataset/model IDs or formal tokens (`<confidence>`).
7. **Unscoped Tallies & Vague Hedging**:
   - *Symptom*: *"wins nearly everywhere"*, *"almost all cases"*, or mixing denominators in one sentence (*"0.720 vs 0.667 [4 cells] and 0.877 vs 0.745 [16 cells]"*).
   - *Rule*: Always bind every mean or win/loss tally to its exact denominator (`10 of 16 RLCR cells`, `31 of 32 transfer cells`).
8. **Cadence Flattening**:
   - *Symptom*: Six consecutive 24–28 word sentences with identical `[Prepositional phrase], [Subject] [Verb] [Object], [participial tail]` structure.
   - *Rule*: Alternate crisp 8–14 word topic/verdict sentences with denser evidence sentences.

### C. Zero-Drift Verification Contract (Mandatory for Papers)
Before finishing any manuscript edit:
- Verify **every number, sign, CI, p-value, `\cite*` key, `\ref`/`\label`, and math symbol** is preserved identically.
- Check LaTeX build / line-break budget so tightening or expanding prose never triggers page-limit overflow, orphan headings, or overfull `\hbox`es.

---

## 3. Codebase & Test Desloppification

1. **Delete Restatement Comments & Phase Banners**:
   - Remove `# Step 1: Load data`, `// Initialize array`, and LLM-generated docstrings that merely repeat parameter names and types. Keep only comments explaining **invariants, tricky edge cases, math definitions, or external bug workarounds**.
2. **Eliminate Silent Fallbacks & Masking Imputations**:
   - Flag bare `except: pass`, `catch {}`, or silent default imputations (`conf = val if val is not None else 0.5`, `|| ""`) that hide parser failures or corrupt metrics. Fail loudly or track explicit missingness counts.
3. **Collapse Single-Use Wrappers & Speculative Configs**:
   - Inline helper functions, factory classes, or strategy objects that have a single call site and add indirection without isolating complexity.
4. **Fix Tautological & Bloated Tests**:
   - Replace mock-heavy tests that only assert a mock was called with behavioral tests over real inputs/outputs. Strip duplicated setup boilerplate into minimal fixtures.
5. **Strict Typing Without Escape Hatches**:
   - Remove lazy `any`, `as unknown as T`, or `# type: ignore` casts by narrowing types at the boundary.

---

## 4. UI & Product Copy Desloppification

1. **Kill Emoji Spam & AI SaaS Clichés**:
   - Strip decorative emojis (`🚀`, `✨`, `⚡`, `🎯`) from headings, logs, CLI output, and docs unless explicitly requested.
   - Replace generic SaaS copy (*"Supercharge your workflow"*, *"Unlock actionable insights"*, *"Seamlessly integrate"*) with concrete verbs describing what the button or feature actually does.
2. **Visual Cliché Check**:
   - Avoid unprompted purple-to-indigo gradients, uniform 3-column Lucide-icon feature cards with 2-line platitudes, and nested card-inside-card borders. Prioritize information density, typographic hierarchy, and alignment with the project's existing design tokens.
