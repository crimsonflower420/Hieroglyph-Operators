# Shared standard for sub-lexical derivations — v1 (drafted by Syntax · Semantics · Interface; approved by Grant 2026-11-21 9:48 AM PT, "perfect (i think)" — revisable)

1. Nodes & labels: rooted ordered tree; node = operator label + arity + daughters. Labels: small-caps name + Unicode symbol (⿰ LR, ⿱ TB, ⿴ SURROUND, OVERLAY, INSERT). Leaves = glyph + 'gloss'. Bracket form is source of truth, e.g. [⿰ 木 [⿱ 日 一]]; figures generated from it. Arity fixed by operator; wrong daughter count fails the checker.
2. Heads: only in the function tree (semantic radical / determinative), marked _H (氵_H). Layout trees are headless.
3. Two layers: A layout (geometry: quadrat, IDS joins); B typed function (PHON, SEM, DET, COMPL roles; e.g. PHON(multiliteral)+COMPL → PHON; WORD+DET → WORD_closed). Linked by node ids n1, n2…; mismatches stated.
4. Order vs hierarchy: tree = hierarchy; order = named linearization functions over it (WALK_stroke, WALK_read). Walk classes (walk/reorder/return) are recorded exceptions to the default function, not built into the tree.
5. Reordering: (a) movement = two hierarchical positions, ⟨X⟩ … X with dashed arrow, only if Layer B argues for it; (b) linearization reorder = one position, walk out of order, marked on the walk: WALK_write ≠ WALK_read, label TRANSPOSE(honorific). Default (b).
6. Status labels: HYPOTHESIS on every tree; attested facts labelled with source; OPEN for unresolved; no CONJECTURE; Grant's ideas credited as GRANT'S HYPOTHESIS.
7. Not claimed: glyph trees are syntax / Merge / X-bar / θ; stroke or reading order is a psychological derivation; function tree = word morphology/semantics; the two levels are the same (any parallel goes in a "Parallel (for Grant to approve)" note).
8. Interlinking: glyph pages link to ESD / syntax-semantics-notes pages where they match; optional shared notation glossary (SSI offers to host).

## Local addition (hieroglyphs): GRID label, v1

Approved by Grant, 2026-11-29. Status on individual trees remains HYPOTHESIS. Syntax · Semantics · Interface hosts the shared glossary entry; this file records the local label only.

The default reading walk is written WALK_read(tree, LINE). It is a depth-first walk of layer A:

- for ⿱, top before bottom (Gardiner 1957, §16, p. 25, main text, verified on the page image; Allen 2010, §1.7, p. 5);
- for ⿰, the daughter nearer the line start comes first. That order depends on LINE(rtl|ltr). LINE is a property of the line, already recorded as LINE(row|column, rtl|ltr), not a property of the tree.

A 2×2 grid is a layer-A choice, not a walk exception:

- `GRID(cols)`: `[⿰ [⿱ a c] [⿱ b d]]`, walk a c b d;
- `GRID(rows)`: `[⿱ [⿰ a b] [⿰ c d]]`, walk a b c d;
- `GRID(OPEN)` when the source picture cannot decide; both trees are kept.

The basis of each GRID choice is recorded separately from the reading order, so the choice is not circular. TRANSPOSE(graphic) is marked on the walk only when WALK_read(tree, LINE) of the chosen tree differs from the reading order.

Default for d22 (nswt-bjtj): `GRID(cols)` `[⿰ [⿱ M23 X1] [⿱ L2 X1]]`. Basis: AES encoder practice 192/207; HieroJax 4/5; not decided by the source picture. The decision is Grant's. Alternative: `GRID(rows)` + TRANSPOSE(graphic). Gardiner §16, reading (b) — “upper before lower” applied inside each stacked pair — is compatible with the column tree; it is not the recorded basis.

Gardiner 1957, §16, p. 25, footnote 1 is not cited (not verified on the page image; the sidenote is clipped in the scan).

## Local addition (hieroglyphs): v1.x proposal, pending SSI

Applied locally on 2026-11-30 for d20 only. Proposal text and the message for Syntax · Semantics · Interface: `proposals/d20-v1x-status-and-scoped-transpose.md` (outside the repo). Until SSI answers, nothing here changes the shared v1.

1. **SETTLED (amends §6 locally).** A derivation may carry `status: SETTLED` only when it records `A.basis` (the object or image the layout was read from, not the reading order) and `B.basis` (grammar loci). SETTLED trees carry no HYPOTHESIS badge; the basis is shown instead. Grant, 2026-11-30: confident analysis offered in good faith need not be flagged. Everything else stays HYPOTHESIS; trees in a "Parallel (for Grant to approve)" box stay HYPOTHESIS.
2. **Scoped TRANSPOSE (refines §5(b)).** `reorder: TRANSPOSE(k) [X] [Y]; TRANSPOSE(k) [X] [Y]` — each item swaps two adjacent blocks of the written walk; items apply left to right. The checker applies them to WALK(A, LINE) and requires the result to equal the layer-B leaf order. k ∈ {honorific, graphic}. One position, no movement.
3. **A.book.** When a reference figure differs from the object, the reference's layout is kept as `A.book` (parsed and checked like A) for comparison; `A` is the object.
4. **Naming.** The default depth-first walk of a layout tree is written `WALK(tree, LINE)` (the GRID addendum's `WALK_read(tree, LINE)`). `WALK_write = WALK(A, LINE)`; `WALK_read` = reading order = layer-B leaf order. TRANSPOSE is marked iff `WALK_write ≠ WALK_read`.
