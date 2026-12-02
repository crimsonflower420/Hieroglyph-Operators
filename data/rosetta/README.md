# Rosetta Stone hieroglyphic groundwork

Made 2 Dec 2026. This is research groundwork only: no site edits, no PRs, no deploys. It covers the glyph side: the data, the alignment and a pilot of the method. **Nothing here is syntax analysis.** The clause rows give only the plain surface order, as raw data.

## The text

BM EA 24 is the Memphis decree of the priests for Ptolemy V Epiphanes, 196 BCE, written three times: hieroglyphic (top), Demotic (middle) and Greek (bottom).

- **Hieroglyphic: only the last part survives.** These are the ends of 14 lines, counted x+1 to x+14 because the beginning is lost. They match the final part of the Greek, from about Greek line 28 to 54. Hieroglyphic words survive in 28 of RSO's 58 sections, the last 34 in order (§25 to §58). §27, §31 and §35 fall in gaps, and every surviving line is damaged at the edges. The Nobaireh stela (CG 22188, another copy of the decree) supplies some lost hieroglyphic text; Sethe uses it in Urk. II 166–198.
- **Demotic: 32 lines, nearly complete.** It is the fullest version.
- **Greek: 54 lines.** The ends of the last lines are lost and are restored from parallel decrees.

## Files

| file | what |
|---|---|
| `sources.md` | every source checked, with its URL, coverage and licence or openness |
| `alignment.json` | **28 aligned units** (all hieroglyphic-bearing RSO sections) with **61 clause rows** and 670 hieroglyphic word slots (some are lacunae). Per unit: line positions, my paraphrase, the hieroglyphic words (spelling analysis, transliteration, TLA lemma no., gloss), the Demotic words (TLA/Vittmann transliteration, gloss), the Greek words (text, gloss), and clause rows with the surface order in H / D / G |
| `alignment.md` | the same, readable |
| `pilot-trees.md` | the pilot: layer B (repo `running_text.py`, Allen values) and layer A (TEI layout) for 3 clauses, 39 words. Also the OPEN-sign list and where the reading broke down |
| `pilot.json`, `pilot-b.json` | pilot data: the strict run, and variant b with the Ptolemaic adjustments |
| `src/` | downloaded sources. RSO section pages (`rso-sections/`, parsed to `rso-sections.json`), the TEI (`rso-v1.1.epidoc.xml`, parsed to `tei-hiero-lines.json`), Werning's non-Unicode sign PDF, the TLA Demotic HF dump, the Greek Wikisource text, the Ugarit alignment XML, DRSP/Thissen files, and Daumas 1952 and Urk. II Hefte 1–2 OCR (internal reference only) |
| `pilot-all.json`, `pilot-all.md` | **layer-B pilot over every surviving word** (636 words with signs), TLA-lemma anchored, with per-unit counts and the ranking of where better glyph codes would help most (see below) |
| `src/tla-lemmas.json` | TLA lemma ID → lemma transliteration (and lemma hieroglyphs where given) for all 261 lemma IDs in the alignment; 255 resolved. From the TLA HF datasets (`src/tla-ee-v18-train.jsonl`, `src/tla-le-v19-train.jsonl`, CC BY-SA 4.0) and the TLA Text+ LexFCS endpoint (rights reserved for now: internal use only) |
| `tla-birk-sentences.json` | the 33 TLA sentences of Birk's Rosettana (internal; see "TLA step"); raw report in `src/tla-birk-translit-report.txt`, lemma counts in `src/tla-birk-translit-counts.json` |
| `tla-map.json`, `tla-map.md` | each TLA sentence mapped onto the units, with every TLA/RSO disagreement (internal) |
| `tools/` | `parse_rso.py`, `parse_tei.py`, `show_line.py` (prints a line's layout for a k range), `notes.py` (my paraphrases and clause-order notes), `build_alignment.py`, `pilot.py [b]`, `pilot_md.py` (+ `pilot_prose.md`), `parse_tla_report.py`, `tla_lemmas.py`, `tla_map.py`, `pilot_all.py`, `pilot_all_md.py` |

Rebuild: `python3 tools/parse_rso.py && python3 tools/parse_tei.py && python3 tools/build_alignment.py && python3 tools/pilot.py && python3 tools/pilot.py b && python3 tools/pilot_md.py && python3 tools/parse_tla_report.py && python3 tools/tla_lemmas.py && python3 tools/tla_map.py && python3 tools/pilot_all.py && python3 tools/pilot_all_md.py`. Note: `build_alignment.py` rewrites alignment.json and drops the TLA fields; `tla_map.py` puts them back.

## TLA step (2 Dec 2026, afternoon)

**Done.** The browser report is saved verbatim as `src/tla-birk-translit-report.txt`. `tools/parse_tla_report.py` turns it into `tla-birk-sentences.json` (33 sentences: ID, transliteration as shown, transliteration without markers, German, lemma IDs in word order; meta holds the citation and the licence note) and `src/tla-birk-translit-counts.json` (lemma count per sentence, for the MdC builder; 752 lemmas in all).

- Citation: TLA text FNXUNEJ2OBGDPM6HCHZJC2672Q, Ralph Birk (Texteingabe Aug. 2022), Jonas Treptow (Hieroglypheingabe), corpus edition 21. Licence: academic quoting of individual data sets up to 10 pages; **internal reference only**, paraphrase on any public page; bulk use through Werning.
- TLA file protocol: "Hieroglyphs arranged in quadrats as in original: No". The TLA MdC is therefore never the object's layout; layer A stays with the RSO TEI.
- Unlinked markers removed before counting: "Anfang/Rest der Zeile zerstört" and line numbers 1–14 (the page shows no marker for line 5). A bare number right after ꜣbd / sw / sp / hrw is a numeral and carries a lemma (sentences 16, 22, 23, 26).
- **Count check: 32 of 33 sentences have exactly one lemma per word.** The one mismatch, left unforced: sentence 10 (ICADKaHv1Wic9EQOrsVpptJmans) has 10 words but 9 lemmas, because `{ꜥst}` (a sign group the editor marks as superfluous) is not linked. Its tokens are not paired with lemmas, and tla_map aligns it on lemma IDs alone.

`tools/tla_map.py` maps every sentence onto the units (semi-global alignment over the RSO word stream: lemma IDs, then transliteration, then a fuzzy skeleton match; 1:n and n:1 joins where TLA and RSO divide words differently; words TLA restores in brackets are cheap to skip). Result: **33 of 33 sentences mapped, all 28 units touched, in text order** (tla-map.json, tla-map.md; alignment.json now carries `unit.tla` and `word.tlaTranslit / tlaLemmaIds / tlaSentence`; 492 of 636 sign-bearing words carry a TLA lemma ID). Sentences whose words are mostly TLA restorations (from the Nobaireh copy and parallels) have few RSO partners: 3, 13, 21, 26, 29.

Disagreements (tla-map.md lists each one):

| kind | n |
|---|---|
| TLA restores a word in brackets that RSO leaves as lacuna | 135 |
| same word, different lemma ID (TLA ed. 21 vs the ID RSO cites) | 114 |
| transliteration differs, same lemma | 90 |
| word division differs (e.g. TLA nṯr-pr, nb-nfr.PL, Ptwlmys-ꜥnḫ(.w)-ḏ.t-mr(.y)-Ptḥ, wꜥb-n-nṯr-pr-nb-nfr.PL as one word) | 78 |
| ID granularity (RSO cites a compound plus its parts) | 50 |
| different reading | 36 |
| TLA word with no RSO partner, not bracketed | 35 |
| same written word, different lemmatisation (mostly n prep vs n(ï) genitival adjective, dp vs dp.j) | 18 |
| RSO word with no TLA partner | 7 |

The "different reading" bucket also holds a few alignment slips next to lacunae (e.g. in sentence 18 around PTOL_1445–1450); read it with the table.

The readings flagged earlier:
- **kꜣr vs gꜣj.t: confirmed.** TLA reads gꜣj.t "shrine" (lemma 166180) everywhere RSO reads kꜣr (163620): 8 times (sentences 18, 19, 20 ×3, 31, and in restorations).
- **r-sꜣ vs r-rw.t: not confirmed.** TLA reads r-sꜣ, like RSO (sentence 19); only the lemma ID differs (TLA 92330, RSO 851453). r-rw.t is Thissen's (DRSP) reading.
- **qb.t vs qbḥ.t: not confirmed.** TLA reads qb.t (lemma 160100), the same as RSO. qbḥ.t is Thissen's.
- **mtw=tw:** TLA and RSO both write two words, mtw =tw (600030 + 170100).
- Other real reading differences: §25 TLA [r] ẖꜣb[.t] ⸢m⸣ "wrong (was) in" where RSO has jꜣṯ =sn "they injured"; šps.j(.t) vs šps (4×); sḫni̯(.t) vs sḫn; bsi̯(.t) vs bs; ḫnt.j vs ḫnt; m-pr-r vs hꜣw; sšm(.w) vs sḫm (§41); qnb vs RSO's unread xxxp.t (§46).

## Lemma-anchored pilot over all words (pilot-all.md)

- Sign-to-word matching is automatic and reproduces all 39 hand-matched words of pilot.py. 577 of 636 words get exactly as many signs as RSO lists segments; 59 are flagged `count mismatch`.
- Lemma IDs: TLA-Birk for 492 of 636 words (via tla-map.json), RSO's TLA lemma number for the rest. Where TLA writes as one word what RSO splits, each RSO piece keeps RSO's own lemma.
- Counts (decided / partial / open), all 636 words: strict 215 / 231 / 190; variant b **269 / 204 / 163**. Count-matched words only: strict 208 / 201 / 168, b 260 / 175 / 142. 30 words wholly lost, 5 not matched to signs. The totals are the same as with RSO's lemma numbers. One tree improved: jṯ.n (lemma jṯj) now reads V15 as PHON2, though the word is still partial.
- Same three clauses: unchanged at 14/14/11 strict and 18/10/11 b. Lemma anchoring changes 4 trees in the whole text (sḫꜥ ×2 via sḫꜥj, (n)sw via nswt, jṯ.n via jṯj). The limit is sign identity, not lemmas.
- Where TLA glyph codes would help most (undecided words carrying a non-Allen, non-Unicode or stand-in code), with the TLA sentences to fetch: §58 → sentence 33 (14 words); §49 → 22, 23 (12); §43 → 19 (10); §52 → 26, 27 (10); §28-30 → 3–7, §38 → 14–16, §44 → 20, §56 → 31, 32 (9 each); §40 → 16, 17 and §41 → 18 (8 each). Commonest codes: D36 (24 words), Aa15 (18), F45A (16), Z13 (16), O4 (15), O49 (10). The MdC sits in the sentence page's title attributes. Because of the protocol note above, it can fix sign identity only, not layout.

## Ground rules followed

- Status labels follow the standard (HYPOTHESIS / SETTLED / OPEN). Everything new here is HYPOTHESIS or OPEN.
- Parallels are recorded only in "Parallel (for Grant to approve)" boxes.
- The levels are word-level, phrase-level and clause-level.
- Copyrighted translations (Quirke & Andrews, Simpson, Daumas) are paraphrased, not quoted. TLA data (Birk) are internal reference; paraphrase on any public page.
- The clause-order notes are raw material for the Syntax · Semantics · Interface bot. They go to it only with Grant's approval.
