---
name: typographic-discipline
description: Lightweight checklist for typographic hierarchy, spatial grouping, focal points, button discipline, orphan-wrap protection, and micro-typography cleanup on any UI surface (cards, forms, modals, tables, headers, mobile 375px). Use when polishing layouts, reviewing visual hierarchy, or cleaning up AI-generated UI.
---

# Typographic & Spatial Discipline

Apply these 14 checkable rules whenever building, reviewing, or cleaning up any card, popover, modal, table, header, or studio surface. They target the default failure modes of AI-generated UI: flat hierarchy, uniform spacing, competing buttons, boxed-in clutter, and sloppy wraps.

---

## Part 1 — Layout & Hierarchy (The Core 7)

1. **One clear focal point:** Never render 4–6 lines or metric tiles of identical size, weight, and density. Elevate the primary decision anchor (title, price, or deadline) and quiet supporting attributes.
2. **One primary button per decision:** Never pair two saturated buttons side-by-side or let a heavy bordered `Cancel` / secondary action compete with the primary CTA. Secondary/dismissal actions use a ghost style (or a subtle outline only when clearly subordinate).
3. **Group by space (Law of Proximity):** Inner label-to-detail gaps (`gap-0.5`–`gap-1.5`) must be visibly tighter than outer group-to-group gaps (`gap-2.5`–`gap-4` / `mt-3`–`mt-4`) so details never float halfway between two items.
4. **Two-weight budget (`<= 2` weights per block):** Use `font-medium` (`500`) for titles, eyebrows, and key values, and `font-normal` (`400`) for body/units—relying on color contrast (`text-foreground` vs `text-muted-foreground`) rather than 3–4 competing weights. Never use `font-bold uppercase` eyebrows that shout louder than the heading they introduce.
5. **Left-align multi-line copy:** Never apply `text-center` to paragraphs or empty-state descriptions that wrap past 1–2 short lines; keep a shared left edge for fast scanning. Reserve centering for short single-line titles.
6. **Symmetric vertical rhythm:** Match top and bottom padding/margins (`py-*` / `my-*`) around framed headers, cards, and composers unless asymmetry is an intentional grouping boundary.
7. **Protect phrases and units from orphan wraps:** Apply `text-balance` to headings, `text-pretty` to multi-line body copy, and `whitespace-nowrap` (or `\u00A0`) around currency amounts (`€49`, `$120/mo`), dates, and counters (`3 / 10 left`) so they never split across lines on `375px` mobile viewports.

---

## Part 2 — Typography & Surface Cleanup (The Next 7)

8. **Measure cap (`45ch–65ch`):** Cap reading width for paragraphs, descriptions, and form helper copy (`max-w-prose` or `max-w-[55ch]`). Never let multi-line prose span full-width desktop cards or modals; let `px-4` margins bound `375px` mobile viewports.
9. **Inverse leading scaling:** Line-height shrinks as font-size grows:
   - Display / Headings (`24px+`): `leading-tight` to `leading-none` (`1.1`–`1.25`).
   - Body (`14–16px`): `leading-normal` to `leading-relaxed` (`1.4`–`1.55`).
   - Captions / Badges (`11–12px`): `leading-none` or `leading-tight` (`1.2`–`1.3`).
10. **Optical tracking (`letter-spacing`):** Headings need tighter tracking (`tracking-tight`, `-0.015em` to `-0.025em`) to close optical gaps. Small uppercase labels/badges must have expanded tracking (`uppercase tracking-wider`, `+0.05em` to `+0.1em`)—never set all-caps at default tracking.
11. **Tabular numerals (`tabular-nums`):** Apply `tabular-nums` (`font-variant-numeric: tabular-nums`) to all prices, counters, dates, timers, and table columns so changing values don't jitter and columns align vertically. Right-align numeric table columns (`text-right`).
12. **Contrast-first hierarchy (de-box the surface):** Create grouping through type scale, weight, and muted tones (`text-foreground` vs `text-muted-foreground`) instead of wrapping every group in borders, dividers, or background tint boxes. If a card has more than one internal border line, replace the extra dividers with whitespace (`gap-y-4`).
13. **Cap-height icon alignment:** Align inline icons to the text's cap-height rather than letting them sink below the baseline. Size inline icons to `size-[1em]`–`size-[1.15em]` inside `inline-flex items-center`, and nudge optically (`-translate-y-px` or `align-[-0.125em]`) when needed.
14. **Micro-typography & unit glue:**
    - Use en-dashes (`–`) for ranges (`2024–2026`, `€50–€80`), never raw hyphens (`-`).
    - Use a single ellipsis character (`…`), never three periods (`...`).
    - Glue numbers to units with non-breaking spaces (`\u00A0`) or `whitespace-nowrap` (`12\u00A0MB`, `3\u00A0days`).
