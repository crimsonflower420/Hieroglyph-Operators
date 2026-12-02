# mtw=tw: what the TLA MdC shows, and whether TRANSPOSE is needed

Made 2 Dec 2026 by Shibari. This is a layout check only (layer A). No claim about syntax.

## TLA (Birk) MdC: the edition layout
Sentences 14, 19 and 21 each begin the clause with two separate words:

| TLA sentence | word 1 (mtw) | word 2 (=tw) | layer A (edition) |
|---|---|---|---|
| 14 (ICADMfiDZ3GQW0QzugeYAuobq9I), words 0–1 | `Aa15:Z7*X1` | `Z7:X1` | `[⿱ Aa15 [⿰ Z7 X1]]` · `[⿱ Z7 X1]` |
| 19 (ICADST2m1ZJLLUgXjWwuOXJ5Gm4), words 16–17 | `Aa15:Z7*X1` | `Z7:X1` | same |
| 21 (ICADUIGb3bcAeUtJi9XoDLPrhHA), words 0–1 | `Aa15:Z7*X1` | `Z7:X1` | same |

All three sentences carry "Glyphs artificially arranged", and the text page says "Hieroglyphs arranged in quadrats as in
original: No". This is the edition's layout. Walking it gives m-w-t | w-t, which is the reading order, so
**no TRANSPOSE is needed in the TLA layout.**

## RSO TEI v1.1 (Werning et al.): the object layout
The same signs make one block, encoded the same way all three times (src/tei-hiero-lines.json):

| stone line | TLA sentence | block |
|---|---|---|
| x+6 | 14 | `[⿳ Aa15 [⿰ Z7 Z7] [⿰ X1 X1]]` |
| x+8 | 19 | `[⿳ Aa15 [⿰ Z7 Z7] [⿰ X1 X1]]` |
| x+9 | 21 | `[⿳ Aa15 [⿰ Z7 Z7] [⿰ X1 X1]]` |

(Line numbers come from the TLA's NULL line-number words: line 6 starts inside sentence 13, line 8 inside 18 and
line 9 inside 20.) The TEI writes the three-member stack as ⿱ with three daughters, which is ⿳ in our notation.

WALK(A, LINE) over this block gives Aa15, Z7, Z7, X1, X1 (m-w-w-t-t). The reading is m-w-t, w-t. The two signs that
would have to swap (the second Z7 and the first X1) sit in different ⿰ nodes. They are not adjacent blocks, so §9's
scoped TRANSPOSE(graphic) [X] [Y] does not apply as written. One description that fits the block exactly: under the
shared Aa15, the left column (Z7 over X1) completes mtw and the right column (Z7 over X1) is =tw. That is a
column-wise walk inside the block, not a swap. This is OPEN until Grant decides whether the standard names such a walk.

## Result
- TLA edition layout: two separate words. No TRANSPOSE.
- Object layout (TEI): one block shared by two words. A reorder is still needed to get from the written order to the
  reading order, but it is an interleaving rather than an adjacent-block TRANSPOSE. The pilot's proposed
  `[TRANSPOSE(graphic) …]` coding does not fit it cleanly.
- The TLA's split is the editor's arrangement. It is not evidence about the stone.
