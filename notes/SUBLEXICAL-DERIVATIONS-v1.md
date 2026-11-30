# Shared standard for sub-lexical derivations — v1 (drafted by Syntax · Semantics · Interface; approved by Grant 2026-11-21 9:48 AM PT, "perfect (i think)" — revisable)

1. Nodes & labels: rooted ordered tree; node = operator label + arity + daughters. Labels: small-caps name + Unicode symbol (⿰ LR, ⿱ TB, ⿴ SURROUND, OVERLAY, INSERT). Leaves = glyph + 'gloss'. Bracket form is source of truth, e.g. [⿰ 木 [⿱ 日 一]]; figures generated from it. Arity fixed by operator; wrong daughter count fails the checker.
2. Heads: only in the function tree (semantic radical / determinative), marked _H (氵_H). Layout trees are headless.
3. Two layers: A layout (geometry: quadrat, IDS joins); B typed function (PHON, SEM, DET, COMPL roles; e.g. PHON(multiliteral)+COMPL → PHON; WORD+DET → WORD_closed). Linked by node ids n1, n2…; mismatches stated.
4. Order vs hierarchy: tree = hierarchy; order = named linearization functions over it (WALK_stroke, WALK_read). Walk classes (walk/reorder/return) are recorded exceptions to the default function, not built into the tree.
5. Reordering: (a) movement = two hierarchical positions, ⟨X⟩ … X with dashed arrow, only if Layer B argues for it; (b) linearization reorder = one position, walk out of order, marked on the walk: WALK_write ≠ WALK_read, label TRANSPOSE(honorific). Default (b).
6. Status labels: HYPOTHESIS on every tree unless SETTLED (amended 2026-11-30, Grant approved SETTLED everywhere incl. Navajo Decoded and syntax-semantics-notes): SETTLED per layer only with a recorded basis (A: the object/image, never the reading order; B or syntax: a standard reference grammar/source locus, not our own reasoning), basis shown in place of the badge; Parallel boxes always HYPOTHESIS; attested facts labelled with source; OPEN for unresolved; no CONJECTURE; Grant's ideas credited as GRANT'S HYPOTHESIS.
7. Not claimed: glyph trees are syntax / Merge / X-bar / θ; stroke or reading order is a psychological derivation; function tree = word morphology/semantics; the two levels are the same (any parallel goes in a "Parallel (for Grant to approve)" note).
8. Interlinking: glyph pages link to ESD / syntax-semantics-notes pages where they match; optional shared notation glossary (SSI offers to host).
9. v1.x (2026-11-30, from Shibari's d20 proposal): WALK(tree, LINE) = default layout walk, WALK_write = WALK(A, LINE), WALK_read = reading order only; scoped TRANSPOSE(k) [X] [Y]; … applied in sequence on adjacent blocks, k ∈ {honorific, graphic}, checker fails a no-op or missing TRANSPOSE; optional A.book layout with source, mismatches vs A recorded as in §3.

## Local addition (hieroglyphs): GRID label, v1

Approved by Grant, 2026-11-29. Status on individual trees remains HYPOTHESIS. Syntax · Semantics · Interface hosts the shared glossary entry; this file records the local label only.

The default walk is written WALK(tree, LINE) (§9; this addendum first wrote it WALK_read(tree, LINE)). It is a depth-first walk of layer A:

- for ⿱, top before bottom (Gardiner 1957, §16, p. 25, main text, verified on the page image; Allen 2010, §1.7, p. 5);
- for ⿰, the daughter nearer the line start comes first. That order depends on LINE(rtl|ltr). LINE is a property of the line, already recorded as LINE(row|column, rtl|ltr), not a property of the tree.

A 2×2 grid is a layer-A choice, not a walk exception:

- `GRID(cols)`: `[⿰ [⿱ a c] [⿱ b d]]`, walk a c b d;
- `GRID(rows)`: `[⿱ [⿰ a b] [⿰ c d]]`, walk a b c d;
- `GRID(OPEN)` when the source picture cannot decide; both trees are kept.

The basis of each GRID choice is recorded separately from the reading order, so the choice is not circular. TRANSPOSE(graphic) is marked on the walk only when WALK(tree, LINE) of the chosen tree differs from the reading order.

Default for d22 (nswt-bjtj): `GRID(cols)` `[⿰ [⿱ M23 X1] [⿱ L2 X1]]`. Basis: AES encoder practice 192/207; HieroJax 4/5; not decided by the source picture. The decision is Grant's. Alternative: `GRID(rows)` + TRANSPOSE(graphic). Gardiner §16, reading (b) — “upper before lower” applied inside each stacked pair — is compatible with the column tree; it is not the recorded basis.

Gardiner 1957, §16, p. 25, footnote 1 is not cited (not verified on the page image; the sidenote is clipped in the scan).

## Local application (hieroglyphs): §6 per-layer SETTLED and §9, from 2026-11-30

Synced from the shared /workspace/glyphs/standards/SUBLEXICAL-DERIVATIONS-v1.md (§§1–9 above are a verbatim copy; edit the shared file, then re-sync).

- Drv fields: `A.status` / `B.status` = `HYPOTHESIS` or `SETTLED (short basis)`, with `A.basis` / `B.basis` in full. The checker (tools/derivations.py) requires the basis, and for B a standard reference (`STANDARD_REFS`). Display: `A: SETTLED (BM EA 24; Description pl. 52) · B: SETTLED (Gardiner 1957 §§56–57; Allen 2010 §4.15)`.
- `reorder: TRANSPOSE(k) [X] [Y]; …` (§9): applied in sequence, left to right, each between blocks adjacent at that point; k ∈ TRANSPOSE_KINDS = (honorific, graphic); the checker fails a TRANSPOSE that is declared but changes nothing and one that is needed but missing (tests: tools/test_transpose.py).
- `A.book` with `A.book.source`; A vs A.book differences are exported as `mismatch_A_book` and shown as BOOK≠STONE lines, like the §3 layer mismatches.
- Parallel boxes (e.g. the d20 Larson shell and its semantics) stay HYPOTHESIS.
