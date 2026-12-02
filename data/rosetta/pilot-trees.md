# Pilot: the site method on three Rosetta hieroglyphic clauses

Made 2 Dec 2026. Status of everything below: **HYPOTHESIS** unless a cell says SETTLED. Nothing here says anything about syntax; the brackets are about how words are written (layer B: what each sign does) and how the signs are laid out (layer A: quadrat shape), following /workspace/glyphs/standards/SUBLEXICAL-DERIVATIONS-v1.md.

## How it was run

- **Layer B** comes from the repo method as it stands (`hieroglyphs/repo/tools/running_text.py`: `classify_token` → `build` → `bracket`), with sign values from the Allen 2010 sign list in `data/running-text-signs.json`. The repo was not changed.
- **Sign identity** comes from the RSO TEI file (v1.1, CC BY-SA 4.0): the Unicode code point or `<g ref>` the encoders chose for each sign, turned into a Gardiner code. **Word division and sign readings** come from the RSO "Spelling analysis" row (Werning et al.). Matching TEI signs to RSO words was done by hand; `k` is the sign's index in TEI order (tools/pilot.py lists them).
- **Layer A** comes from the TEI layout markup (`#vert` → ⿱/⿳, `#hori` → ⿰/⿲, `insert_*` → INS_*, `stacking` → OVERLAY). A word gets a layout tree only if it is one layout constituent, a run of daughters of one node, or a row of whole quadrats. Otherwise it is OPEN and the shared quadrat is shown, with the neighbouring words' signs in {braces}.
- Two runs. **Strict** uses Allen exactly as in the repo. **Variant b** adds three Ptolemaic adjustments, each a HYPOTHESIS and none written back to the repo:

  - O34 + phon s (Ptolemaic: z and s merged; Allen gives z only)
  - Aa15 = phon m (Gardiner Sign List Aa15; missing in the repo Allen file because the OCR read the alias as "Aal4")
  - sḫꜥ looked up under lemma sḫꜥj so that the N28 value ḫꜥ (Allen: in ḫꜥj "appear") applies to the causative

## Results in one table

| | words | layer B decided | layer B partial | layer B open | layer A exact | layer A part of a group | layer A OPEN |
|---|---|---|---|---|---|---|---|
| strict | 39 | 14 | 14 | 11 | 19 | 13 | 7 |
| variant b | 39 | 18 | 10 | 11 | (same) | | |

"Decided" means every sign got a role from Allen's values. It does not mean the role is right. Layer A is the same in both runs because it depends only on the TEI layout.

## P1 · §43a  jr jrf ḫp(r) ḥꜣb.w wr.w pr(j) nṯr m qb.t=f šps r-sꜣ pr=f jm=sn

| RSO id | word | gloss | TEI signs | RSO spelling | layer B (strict) | layer B (variant b) | status s/b | layer A | not in Allen |
|---|---|---|---|---|---|---|---|---|---|
| PTOL_1470 | jr | TOPZ | M17-D21 | j–r | `[SPELL2 M17:PHON1 D21:PHON1]` | same | decided/decided | `[⿱ M17 D21]` | — |
| PTOL_1475 | jrf | PTCL | M17-D21-I9 | j–r–f | `[SPELL3 M17:PHON1 D21:PHON1 I9:PHON1]` | same | decided/decided | `OPEN · quadrat M17 + [⿳ D21 I9 [⿰ {O49} {O1}]]` | — |
| PTOL_1480 | ḫp(r) | occur:SBJV | O49-O1 | ḫ–p | `[CLOSE O49:OPEN O1:DET]` | same | partial/partial | `[⿰ O49 O1]` | — |
| PTOL_1485 | ḥꜣb.(w) | feast(M)-PL | W4-Z2 | FEAST/ḥꜣb-PL | `[PL W4:LOGO Z2:PL]` | same | decided/decided | `[⿱ W4 Z2]` | — |
| PTOL_1490 | wr.(w) | great-M.PL | G36-D21-Z2D | wr–r–PL | `[SPELL2 [CMPL2 G36:PHON2 D21:COMPL] Z2D:OPEN]` | same | partial/partial | `[⿱ [INS_top_right G36 Z2D] D21]` | Z2D |
| PTOL_1495 | pr(j) | come_forth:SBJV | I9A | COME_FORTH/pr | `I9A:OPEN` | same | open/open | `I9A (in [⿱ I9A [⿰ {R8} {F45A}]])` | I9A |
| PTOL_1500 | nṯr | god(M)[SG] | R8 | GOD/nṯr | `R8:PHON3` | same | decided/decided | `R8 (in [⿱ {I9A} [⿰ R8 {F45A}]])` | — |
| PTOL_1505 | m | in= | F45A | m | `F45A:OPEN` | same | open/open | `F45A (in [⿱ {I9A} [⿰ {R8} F45A]])` | F45A |
| PTOL_1510 | qb.t | naos:F[SG] | W15-X1-O1 | qb–t–CL | `[CLOSE [INFL2 W15:OPEN X1:INFL] O1:DET]` | same | partial/partial | `[⿰ W15 [⿱ X1 O1]]` | — |
| PTOL_1515 | =f | -3SG.M | I9 | f | `I9:PHON1` | same | decided/decided | `I9 (in [⿱ [⿰ {W15} [⿱ {X1} {O1}]] I9])` | — |
| PTOL_1520 | šps | noble[M.SG] | A51B-S29 | NOBLE/šps–s | `[SPELL2 A51B:OPEN S29:PHON1]` | same | partial/partial | `[LINE A51B S29]` | A51B |
| PTOL_1525 | r-sꜣ | after | D21-Aa18 | r–sꜣ | `[JOIN2 D21:PHON1 Aa18:PHON2]` | same | decided/decided | `[⿱ D21 Aa18] (in [⿳ D21 Aa18 [⿰ {Z13} {Z1}]])` | — |
| PTOL_1530 | pr | house(M)[SG] | Z13-Z1 | HOUSE/prw–IX | `[SPELL2 Z13:OPEN Z1:OPEN]` | same | open/open | `[⿰ Z13 Z1]` | Z13 |
| PTOL_1535 | =f | -3SG.M | I9 | f | `I9:PHON1` | same | decided/decided | `I9 (in [⿱×4:OPEN I9 {P1} {O34} {N35}])` | — |
| PTOL_1540 | jm | in | P1 | m | `P1:OPEN` | same | open/open | `P1 (in [⿱×4:OPEN {I9} P1 {O34} {N35}])` | — |
| PTOL_1545 | =sn | -3PL | O34-N35-Z3 | s–n–PL | `[CLOSE [SPELL2 O34:OPEN N35:PHON1] Z3:DET]` | `[CLOSE [SPELL2 O34:PHON1 N35:PHON1] Z3:DET]` | partial/decided | `OPEN · quadrat [⿱×4:OPEN {I9} {P1} O34 N35] + Z3` | — |

## P2 · §43b  mtw=tw sḫꜥ kꜣr šps n(ï) nṯr pr nb-nfr.w ḥn(ꜥ)=sn

| RSO id | word | gloss | TEI signs | RSO spelling | layer B (strict) | layer B (variant b) | status s/b | layer A | not in Allen |
|---|---|---|---|---|---|---|---|---|---|
| PTOL_1550 | mtw | COORD | Aa15-Z7-X1 | m–w–t | `[SPELL3 Aa15:OPEN Z7:PHON1 X1:OPEN]` | `[SPELL3 Aa15:OPEN Z7:OPEN X1:OPEN]` | partial/open | `OPEN · quadrat [⿳ Aa15 [⿰ Z7 {Z7}] [⿰ X1 {X1}]]` | Aa15 |
| PTOL_1555 | =tw | -IMPRS | Z7-X1 | w–t | `[SPELL2 Z7:OPEN X1:OPEN]` | same | open/open | `OPEN · quadrat [⿳ {Aa15} [⿰ {Z7} Z7] [⿰ {X1} X1]]` | — |
| PTOL_1560 | sḫꜥ | make_appear:INF | O34-N28-D40 | s–ḫꜥ–CL | `[CLOSE [SPELL2 O34:OPEN N28:OPEN] D40:DET]` | `[CLOSE [SPELL2 O34:PHON1 N28:PHON2] D40:DET]` | partial/decided | `[⿳ O34 N28 D40]` | — |
| PTOL_1565 | kꜣr | shrine(M)[SG] | O153C | SHRINE/kꜣr | `O153C:OPEN` | same | open/open | `O153C` | O153C |
| PTOL_1570 | šps | noble[M.SG] | A51A-S29 | NOBLE/šps–s | `[SPELL2 A51A:OPEN S29:PHON1]` | same | partial/partial | `[LINE A51A S29]` | A51A |
| PTOL_1575 | n(ï) | of= | S3 | n | `S3:PHON1` | same | decided/decided | `S3` | — |
| PTOL_1580 | nṯr | god(M)[SG] | R8 | GOD/nṯr | `R8:PHON3` | same | decided/decided | `R8` | — |
| PTOL_1585 | pr | come_forth:PTCP.ACT[M.SG] | O4-D21-D54 | COME_FORTH/pr–r–CL | `[CLOSE [SPELL2 O4:OPEN D21:PHON1] D54:DET]` | same | partial/partial | `[⿳ O4 D21 D54]` | — |
| PTOL_1590 | nb- | lord(M)[SG].STC= | V30 | nb | `V30:PHON2` | same | decided/decided | `V30 (in [⿱ V30 [⿲ {F35} {F35} {F35}]])` | — |
| PTOL_1595 | nfr.(w) | goodness:M.COLL | F35-F35-F35 | nfr–nfr–nfr | `[SPELL3 F35:OPEN F35:OPEN F35:OPEN]` | same | open/open | `[⿲ F35 F35 F35]` | — |
| PTOL_1600 | ḥn(ꜥ) | together_with | F18-D21 | ḥ–r | `[SPELL2 F18:OPEN D21:OPEN]` | same | open/open | `[⿱ F18 D21] (in [⿱×4:OPEN F18 D21 {O34} {N35}])` | — |
| PTOL_1605 | =sn | -3PL | O34-N35-Z3 | s–n–PL | `[CLOSE [SPELL2 O34:OPEN N35:PHON1] Z3:DET]` | `[CLOSE [SPELL2 O34:PHON1 N35:PHON1] Z3:DET]` | partial/decided | `OPEN · quadrat [⿱×4:OPEN {F18} {D21} O34 N35] + Z3` | — |

## P3 · §58  rd(.t) ꜥḥꜥ=f m gs.w-pr.w m rꜣ-pr nb ḥr rn=f

| RSO id | word | gloss | TEI signs | RSO spelling | layer B (strict) | layer B (variant b) | status s/b | layer A | not in Allen |
|---|---|---|---|---|---|---|---|---|---|
| PTOL_3265 | rd(.t) | give:INF | D21-X1-D36 | r–t–GIVE/rdj | `[SPELL3 D21:PHON1 X1:OPEN D36:OPEN]` | same | partial/partial | `[⿳ D21 X1 D36]` | — |
| PTOL_3270 | ꜥḥꜥ | stand_up:SBJV | P6-D36-D54 | ꜥḥꜥ–ꜥ–CL | `[CLOSE [CMPL2 P6:PHON3 D36:COMPL] D54:DET]` | same | decided/decided | `OPEN · quadrat P6 + [⿳ D36 D54 {I9}]` | — |
| PTOL_3275 | =f | -3SG.M | I9 | f | `I9:PHON1` | same | decided/decided | `I9 (in [⿳ {D36} {D54} I9])` | — |
| PTOL_3280 | m | in= | G17 | m | `G17:PHON1` | same | decided/decided | `G17` | — |
| PTOL_3285 | gs.(w)-pr.(w) | sanctuaries:M.PL | H6-O1-H6-O1-H6-O1 | gs– HOUSE/pr–gs–gs–HOUSE/pr–HOUSE/pr | `[JOIN2 [SPELL3 H6:OPEN O1:OPEN H6:OPEN] [CLOSE [SPELL2 O1:OPEN H6:OPEN] O1:DET]]` | same | partial/partial | `[LINE [⿱ H6 O1] [⿱ H6 O1] [⿱ H6 O1]]` | — |
| PTOL_3290 | m | in= | Aa15 | m | `Aa15:OPEN` | `Aa15:PHON1` | open/decided | `Aa15 (in [⿳ Aa15 {D21} {Z2}])` | Aa15 |
| PTOL_3295 | r‘.(w)-pr | temples:M.PL | D21-Z2-O4-O49 | r–PL–HOUSE/pr–CL | `[CLOSE [CLOSE [PL D21:PHON1 Z2:PL] O4:OPEN] O49:DET]` | same | partial/partial | `OPEN · quadrat [⿳ {Aa15} D21 Z2] + [⿱ O4 O49]` | — |
| PTOL_3300 | nb | =each | V30 | nb | `V30:PHON2` | same | decided/decided | `V30 (in [⿳ V30 [⿰ {D2} {Z1}] {V10}])` | — |
| PTOL_3305 | ḥr | at | D2-Z1 | SUPR/ḥr–IX | `[SPELL2 D2:PHON2 Z1:OPEN]` | same | partial/partial | `[⿰ D2 Z1]` | — |
| PTOL_3310 | rn | name(M)[SG] | V10 | rn | `V10:OPEN` | same | open/open | `V10 (in [⿳ {V30} [⿰ {D2} {Z1}] V10])` | — |
| PTOL_3315 | =f | -3SG.M | A9 | f | `A9:OPEN` | same | open/open | `A9` | — |

## Signs and values that Allen (and the repo's Allen file) do not cover: all OPEN

There are three kinds. Codes are as the TEI encodes them. "RSO value" is the reading in the RSO spelling analysis.

**A. Sign forms missing from Allen 2010 and from the core Gardiner list** (Werning 2017, *Non-Unicode Characters on the Rosetta Stone*, gives shapes for the `<g ref>` ones):

| sign | where | RSO value | status |
|---|---|---|---|
| A51A | šps (§43b) | logogram NOBLE / šps | OPEN. A Ptolemaic variant of the seated noble; Allen's A51 is a determinative of špsj only |
| A51B | šps (§43a) | logogram NOBLE / šps | OPEN. Same |
| O153C | kꜣr (§43b) | logogram SHRINE / kꜣr | OPEN. Non-Unicode shrine form; Allen has no shrine logogram for kꜣr |
| I9A | pr(j) (§43a) | logogram COME_FORTH / pr | OPEN. Ptolemaic variant |
| F45A | m (§43a) | m | OPEN. A Ptolemaic phonetic m. Allen's F45 is a determinative of jdt only |
| Z2D | wr.w (§43a) | plural strokes | OPEN, but it is a plural sign: Allen lists Z2 variants (Z2C, Z3A, Z3) as aliases, but not Z2D |
| Z13 | pr (§43a) | logogram HOUSE / prw | OPEN. The TEI's Unicode stand-in for a house sign. Allen has no Z13 |
| Aa15 | mtw (§43b), m (§58) | m | Gardiner Aa15 = m. It is missing in the repo file because of an OCR fault (the alias was read as "Aal4"). Variant b adds it: HYPOTHESIS |

**B. Signs Allen has, but not with the Ptolemaic value used here.** These are the main source of "partial" and "open":

| sign | where | Allen value(s) | RSO value | likely mechanism (HYPOTHESIS) |
|---|---|---|---|---|
| O34 | =sn, sḫꜥ | z | s | the z/s merger. Variant b adds s |
| O49 | ḫp(r) | logogram njwt, determinative TOWN | ḫ | TEI stand-in for a Ptolemaic ḫ (round placenta-like sign) that looks like O49 |
| O1 | ḫp(r) | pr, determinative BUILDING | p | the method takes it as DET, which is a false positive. RSO reads p (acrophonic from pr) |
| O4 | pr (§43b), rꜣ.w-pr (§58) | h | pr / HOUSE | the encoders' stand-in for a house sign |
| P1 | jm (§43a) | determinative BOAT | m | Ptolemaic phonetic use (boat for m / jm) |
| A9 | =f (§58) | logogram ꜣṯp, determinative CARRY | f | acrophonic from fꜣj "carry" |
| F18 | ḥn(ꜥ) | bḥ, ḥw | ḥ | acrophonic ḥ |
| H6 | gs.w-pr.w | šw, mꜣꜥt | gs | TEI stand-in. RSO reads gs |
| D36 | rd(.t) | ꜥ | GIVE / rdj | stand-in for the giving arm (D37 / D38) |
| W15 | qb.t | determinative of qbb / qbḥ | qb | the method has no phonetic qb. Thissen reads qbḥ.t, RSO reads qb.t |
| V10 | rn | determinative of šnw, rn | rn (cartouche used as the word) | Allen gives no logographic value |
| Z1 | pr, ḥr | determinative (wꜥ) | ideogram stroke (IX) | the method has no IX role for Z1 after a logogram |
| N28 | sḫꜥ | ḫꜥ only in the lemma ḫꜥj | ḫꜥ | Allen restricts the value to the lemma ḫꜥj. Variant b looks it up under sḫꜥj |

**C. Spelling devices the grammar does not model** (all OPEN):

- **Writing a plural by triplication.** nfr.w is written F35-F35-F35, and gs.w-pr.w is written (H6 over O1)×3. The method reads the repeats as more spelling and does not mark PL. It needs a REPEAT or PL3 combinator, which would be a proposal to the standard, not a change made here.
- **Late writing r for n.** ḥn(ꜥ) is written ḥ-r (cf. Late Egyptian / Demotic ḥnꜥ > ḥlꜥ). The values add up to ḥr, not ḥnꜥ.
- **Graphic transposition.** See below.

## Where the reading broke down

1. **mtw=tw (§43b) is written m-w-w-t-t as one stacked quadrat:** `[⿳ Aa15 [⿰ Z7 Z7] [⿰ X1 X1]]`. Both w's sit side by side and so do both t's. The conjunctive marker mtw and the pronoun =tw are interleaved in one block. Layer A cannot give either word a tree of its own, so both are OPEN. In variant b, once Aa15 has its value m, the strict partial result for mtw (`Z7:PHON1`) also drops to OPEN, because the values read m-w-t but the word is mtw. This is exactly the §5/§9 **TRANSPOSE(graphic)** case: written order differs from reading order. It is the clearest evidence in the pilot that Ptolemaic quadrat-filling overrides word boundaries. Proposed coding: `[TRANSPOSE(graphic) …]` over the whole block, owned jointly by two words. OPEN until Grant decides how the standard handles one quadrat shared by two words.
2. **The reading order differs from the TEI encoding order** inside some groups. In wr.w, the plural strokes are inserted top-right of G36 (`[⿱ [INS_top_right G36 Z2D] D21]`), so the reading order G36-D21-Z2D is not the encoding order. Layer A is exact, but it had to be read off the tree rather than the linear sequence. Grouping gs.w-pr.w as three gs-over-pr quadrats also hides which signs are the gs and which the pr in the reading.
3. **Shared quadrats.** 7 of 39 words share a quadrat with a neighbour: jrf, mtw, =tw, both =sn, ꜥḥꜥ and rꜣ.w-pr. Most of these are suffix pronouns or short grammatical words packed into a neighbour's block. This is ordinary Ptolemaic layout, so layer A per word will often be OPEN on this text. A block-level layer A (quadrat by quadrat, independent of words) is the natural fallback; it is already in `src/tei-hiero-lines.json`.
4. **Sign identity.** The TEI's Unicode code points are in places the encoders' nearest visual stand-ins for Ptolemaic forms (O49, Z13, O4, H6, D36 and others), so the code does not name the real sign. Any tree built on them is only as good as that choice. This, not the grammar, is the biggest limit of the pilot.
5. **Readings disagree among editors.** RSO and Thissen (DRSP) differ at several points, e.g. r-sꜣ vs r-rw.t, qb.t vs qbḥ.t, kꜣr vs gꜣy.t. The pilot follows RSO throughout. The alternatives are listed in alignment.json via the RSO notes and in src/drsp/.

## What worked

- Ordinary phonetic spellings and determinative closes come out as expected: jr, jrf, =f (I9), n(ï) S3, nṯr R8, nb V30, m G17, the complement in ꜥḥꜥ (`[CLOSE [CMPL2 P6:PHON3 D36:COMPL] D54:DET]`), ḥꜣb.w (`[PL W4:LOGO Z2:PL]`) and the compound r-sꜣ (`[JOIN2 D21 Aa18]`).
- With the three variant-b adjustments, =sn ×2, sḫꜥ and m (Aa15) also become decided, giving 18 of 39.
- 19 of 39 words have an exact layer-A tree and 13 more sit cleanly inside a group.

> **Parallel (for Grant to approve)**
> In §43b the hieroglyphic text and the Demotic have the same surface order: coordinator, then the impersonal subject, then the verb, then the object. Hieroglyphic is mtw=tw sḫꜥ kꜣr …; Demotic is mtw=w ṭy.t ḫꜥ tꜣ gꜣ.t … ("and one shall make the shrine appear"). The Egyptian versions differ only in that Demotic writes the causative with two words (ṭy.t + ḫꜥ, "cause" + "appear") where the hieroglyphic text uses one (sḫꜥ). The Greek also opens with καί, but has no impersonal subject and puts the object before the infinitive: καὶ [τὸν … ναὸν] συνεξοδεύειν. This is raw surface data only, offered as a candidate for the Syntax · Semantics · Interface bot. It is not a claim.
