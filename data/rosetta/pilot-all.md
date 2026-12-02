# Layer-B pilot over all surviving hieroglyphic words (lemma-anchored)

Made 2 Dec 2026 by tools/pilot_all.py. Status: **HYPOTHESIS** throughout. Layer B only (what each sign does in its word); nothing here is about syntax.

- Sign codes: RSO TEI v1.1. Sign-to-word matching: automatic (per-line alignment of RSO spelling segments with TEI signs, scored by Allen values). It reproduces all 39/39 hand-matched words of pilot.py. 577 of 636 words get exactly as many signs as RSO lists segments; the other 59 are flagged `count mismatch` in pilot-all.json and are less certain.
- Lemma anchor: TLA-Birk lemma IDs for 492 of 636 words, RSO tlaWn for the rest. Lemma forms from src/tla-lemmas.json.
- Words: 636 with signs, 30 wholly lost, 5 not matched to any sign (cartouche and numeral stretches).

## Counts (decided / partial / open)

| run | all words | count-matched words only |
|---|---|---|
| written form as lemma, strict Allen | 213 / 233 / 190 | |
| TLA lemma, strict Allen | 215 / 231 / 190 | 208 / 201 / 168 |
| written form as lemma, variant b | 266 / 207 / 163 | |
| TLA lemma, variant b | 269 / 204 / 163 | 260 / 175 / 142 |

Same three clauses as pilot-trees.md (hand sign matching), TLA-lemma anchored: strict 14 / 14 / 11, variant b 18 / 10 / 11 (before: strict 14 / 14 / 11, b 18 / 10 / 11).

Words whose tree changes when the TLA lemma replaces the written form: 4.

- jṯ.n (PTOL_0390, lemma jṯj): `[INFL2 [SPELL3 V15:OPEN Z9:OPEN D40:OPEN] N35:INFL]` → `[INFL2 [SPELL3 V15:PHON2 Z9:OPEN D40:OPEN] N35:INFL]`
- sḫꜥ.n (PTOL_0580, lemma sḫꜥj): `[INFL2 [SPELL3 S29:PHON1 N28:OPEN D36:PHON1] N35:INFL]` → `[INFL2 [SPELL2 S29:PHON1 [CMPL2 N28:PHON2 D36:COMPL]] N35:INFL]`
- sḫꜥ (PTOL_1560, lemma sḫꜥj): `[CLOSE [SPELL2 O34:PHON1 N28:OPEN] D40:DET]` → `[CLOSE [SPELL2 O34:PHON1 N28:PHON2] D40:DET]`
- (n)sw (PTOL_1840, lemma nswt): `[SPELL2 M23:PHON2 A43:OPEN]` → `[CLOSE M23:PHON2 A43:DET]`

## Per unit, and where better sign codes would help most

Sign-identity problems = sign codes not in Allen, non-Unicode `<g>` signs, or known stand-in code points (O49, Z13, O4, H6, D36). Units are sorted by how many undecided words carry such a sign: these are the places where the TLA glyph codes (MdC) would help most.

| unit | RSO section | TLA sentences | words | decided | partial | open | lost/unassigned | open signs | undecided words with a sign-identity problem |
|---|---|---|---|---|---|---|---|---|---|
| R28 | section-58 | 33 | 44 | 14 | 18 | 12 | 2/0 | 74 | 14: ⌈s⌉ḫꜣ.wï (A69/Z5A); ꜥḥ{ꜥ}y(.w) (D36); š{ꜥ}y(.t) (D36); Ḥꜣ.wï-nb.wï (A69/Z15C/Z5A); rd(.t) (D36); gs.(w)-pr.(w) (H6); r‘.(w)-pr (O4/O49); m (F45A) … |
| R20 | section-49 | 22, 23 | 55 | 20 | 15 | 20 | 4/1 | 70 | 12: m (F45A); ḫꜥ (D36); jdb.(w)-Ḥr (G7D); ꜣḫ.t (M8A); 17 (Z13/Z15B/Z15C); ḫꜥ(.w) (D36); m (F45A); 17 (Z15B/Z15C) … |
| R14 | section-43 | 19 | 28 | 13 | 5 | 10 | 0/0 | 24 | 10: ḫp(r) (O49); wr.(w) (Z2D); pr(j) (I9A); m (F45A); šps (A51B); pr (Z13); mtw (Aa15); kꜣr (O153C) … |
| R23 | section-52 | 26, 27 | 33 | 15 | 8 | 10 | 4/0 | 37 | 10: [Pt]wlmys (Aa15); ꜥnḫ (Z13); pr(j) (O4); šꜣꜥ (D36/M8A); dp.ï (T8A); ꜣḫ.t (M8A); 5 (Z13/Z15I); ḫꜣwï.(wt) (R2B/Z5A) … |
| R03 | sections-28-30 | 3, 4, 5, 6, 7 | 38 | 18 | 13 | 7 | 2/0 | 36 | 9: ꜥw.ï (Z5A); nṯr (O18A/Z5A); hꜣw (O4); dp(.ï).(w)-ꜥ (D36); sḫr.(w) (H6); rd.t.n (D36); ḫ.t (O49); ꜥb (R2A) … |
| R09 | section-38 | 14, 15, 16 | 26 | 8 | 14 | 4 | 2/0 | 42 | 9: mtw (Aa15); s:ꜥḥꜥ (D36); ẖn.tï (A310); Ptwlmys (Aa15); ḏ.t (Z13); pr(j) (O4); Ptwlmys (Aa15); Bꜣq-t (O49) … |
| R15 | section-44 | 20 | 30 | 14 | 8 | 8 | 3/0 | 29 | 9: rd(.t) (D36); sjꜣ (A69); kꜣr (O153C); [ḥn.tï] (Z13); kꜣr (O153C); wr.tï (I42); kꜣr.(w) (O153C); m (F45A) … |
| R26 | section-56 | 31, 32 | 37 | 17 | 12 | 8 | 1/0 | 45 | 9: ꜥ.wï (D36); wnn.y(w) (A69); ꜣb(j) (A69); s:ꜥḥꜥ (D36); kꜣr (O153C); pr(j) (O4); rd(.t) (D36); m{w}w (F45A) … |
| R11 | section-40 | 16, 17 | 31 | 15 | 8 | 8 | 1/0 | 26 | 8: rd (D36); dbḥ.(w) (Q28A); m-bꜣḥ (Aa15); kꜣ (B1A/D29); dp-tr.(w) (M64/Z13); h(rw) (O4/Z13); ḫꜥ (D36); ḥ(l)ꜥ (V28A) |
| R12 | section-41 | 18 | 22 | 9 | 8 | 5 | 1/0 | 21 | 8: mtw (F45A); sḫm (B1A); Ptwl[mys] (Aa15); šps (A50A); m (F45A); ḏꜥm (Aa15); m (F45A); r‘.(w)-pr (O49) |
| R02 | section-26 | 1, 2 | 23 | 10 | 9 | 4 | 1/1 | 33 | 6: m (F45A); rd (D36); pr-(n)sw (O4); wnḫ (Z13); gs.(w)-pr.(w) (Aa15/O4); ḥ(n)ꜥ (V28A/Z13) |
| R24 | section-53 | 28 | 21 | 3 | 10 | 8 | 0/0 | 33 | 6: gs.(w)-pr.(w) (H6); m (F45A); r‘.(w)-pr (O4/O49); kꜣ.tw (A69); nṯr (O4); m-hꜣ.w (F45A/O4) |
| R05 | section-33 | 7, 8, 9 | 20 | 11 | 4 | 5 | 0/0 | 11 | 5: ḥ(n)ꜥ (V28A); nfr.wy (Z5A); m-šs (Aa15); mꜣꜥ (H6); Ḥp (Aa5A) |
| R07 | section-36 | 11, 12 | 29 | 15 | 5 | 9 | 1/0 | 26 | 5: rd (D36); nṯr.w (R45); wḏꜣ (U29A); ḥ(n)ꜥ (V28A); ḥnꜥ (V28A) |
| R17 | section-46 | 21 | 16 | 3 | 7 | 6 | 1/0 | 22 | 5: mtw (Aa15); rd(.t) (D36); ḥr.ï (Aa15); xxxp.t (Aa5a); m-ꜥqꜣ (D36/F45A) |
| R08 | section-37 | 12, 13 | 23 | 9 | 9 | 5 | 2/0 | 23 | 4: wꜥb.(w) (A6H); jtr.tï (R29); šmꜥ.w (R29); mḥ.w (M138) |
| R18 | section-47 | 21 | 12 | 6 | 1 | 5 | 0/0 | 12 | 4: {t}ꜥḥ(.w) (D36/H31); s:ḥḏ (N8A); šmꜥ.w (S2A); mḥ.w (S6A) |
| R21 | section-50 | 24 | 21 | 9 | 7 | 5 | 0/0 | 22 | 4: mtw (F45A); ꜥḫ (D36/Q7A); sqr (H31); ḥ(n)ꜥ (V28A) |
| R27 | section-57 | 32 | 9 | 2 | 5 | 2 | 0/0 | 14 | 4: rd(.t) (D36); sjꜣ.w (A69); jm(ï).w (Aa15); Tꜣ{.t}-mr(j){.t} (O49) |
| R04 | section-32 | 7 | 15 | 8 | 5 | 2 | 0/0 | 12 | 3: wꜣḥ.j (U49); wr.(w) (Z2D); Ḥp (Aa5A) |
| R06 | section-34 | 10 | 6 | 2 | 3 | 1 | 2/0 | 10 | 3: ꜥ{s}q.n (D36); ḫmwt (Aa15/O49); ḫꜣw.(wt) (R2B) |
| R10 | section-39 | 16 | 13 | 6 | 3 | 4 | 0/1 | 14 | 3: ⌈r‘.(w)⌉-pr (Z13); ẖn.{1}(ï) (A310); ẖr(.t)-h(rw) (Z13) |
| R16 | section-45 | 20 | 20 | 11 | 8 | 1 | 0/1 | 11 | 3: Ḥw.t-kꜣ-Ptḥ (O7); m-ḫt (F45A); ḥw.t-nṯr (O49) |
| R25 | sections-54-55 | 29, 30 | 14 | 5 | 4 | 5 | 0/1 | 12 | 3: pr(j) (O4); ḫtm (Aa15); jr.ï (A40A) |
| R13 | section-42 | 18 | 8 | 2 | 4 | 2 | 1/0 | 10 | 1: kꜣr.(w) (O153C) |
| R19 | section-48 | 22 | 11 | 6 | 4 | 1 | 1/0 | 9 | 1: h(rw)- (O4/Z13) |
| R01 | section-25 | 1 | 15 | 8 | 4 | 3 | 1/0 | 14 | 0:  |
| R22 | section-51 | 25 | 16 | 10 | 3 | 3 | 0/0 | 9 | 0:  |
