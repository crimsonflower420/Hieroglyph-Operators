# Hieroglyph Operators · ヒエログリフの演算子

Live site: https://hieroglyph-operators.pages.dev

## Mandate

This repository holds a research-notes website that reads Egyptian hieroglyphs through the operator lens of its sister site, [Kanji in Order / 順序の漢字](https://kanji-morphology.pages.dev) ([repo](https://github.com/crimsonflower420/Kanji-Morphology)).

- A **quadrat** is written as an operator tree. The operators are the Unicode Egyptian format controls (vertical joiner U+13430, horizontal joiner U+13431, insertions, overlay) and their Manuel de Codage counterparts (`:`, `*`, `&`, `#`). The arguments are signs, named by Gardiner number.
- The site says what carries over from kanji and what does not. There is no canonical stroke order. Reading direction varies. Quadrats are layout units, not words.
- Glyphs are not syntax. The site makes no Merge, X-bar, θ-role or joint-field claims. Inference and speculation are labelled. Citations and data are never invented.
- Japanese is written first in である調, and the English is fitted to it. Every page has a JA/EN toggle and a Light/Auto/Dark toggle. The header is compact (about 100px) and not sticky.
- The site stands on its own. Other writing systems will get their own sites later.

## Layout

| Path | What |
|---|---|
| `site/` | Static site deployed to Cloudflare Pages (project `hieroglyph-operators`) |
| `site/js/quadrat.js` | Unicode quadrat parser and schematic SVG layout. Noto has no quadrat shaping. |
| `tools/quadrat_census.py` | Parses the pilot text into operator trees and writes `data/pilot-census.json` and `site/js/pilot-data.js` |
| `tools/build_pages.py` | Builds the static pages from the census data and the JA/EN texts |
| `data/ea581-lines.json` | BM EA 581, Unicode encoding by M.-J. Nederhof (HieroJax, GPL-3.0), with line direction from his RES encoding |
| `tools/kanji_heights.py` | Per-character tree height of the 2,136 jōyō kanji from the pinned KanjiVG snapshot, using the Kanji-Morphology composition rule (needs that repo checked out); writes `data/kanji-height-reference.json` |
| `tools/depth_compare.py` | Layout height vs function height for the Rahman derivations, with EA 581 and kanji beside them; writes `data/depth-compare.json` (page `depth`) |
| `tools/second_text.py` | Horizontal-join share by line orientation on EA 581, 614, 567, 162 and 101 (HieroJax, pinned commit); `--fetch` rebuilds `data/second-text-lines.json`; writes `data/second-text.json` (page `second-text`) |
| `tools/quadrat_word_align.py` | Aligns TLA word division (via AES, CC BY-SA 4.0) with Nederhof's quadrats for EA 581 and EA 162; `--fetch` rebuilds `data/ea581-tla-words.json`, `data/ea162-tla-words.json`, `data/ea162-lines.json` from pinned commits; writes `data/quadrat-word.json` (page `boundaries`) |
| `tools/boundaries_more.py` | Quadrat-crosses-word counts on BM EA 614, 567, 562, 101 and 574 (computed line map between TLA labels and HieroJax lines; AES via `--fetch`) and the rows-against-columns test, with EA 581 from `data/quadrat-word.json`; writes `data/boundaries-more.json`, `data/ea574-lines.json` and `data/ea{614,567,562,101,574}-tla-words.json` (page `crossing`) |
| `tools/crossing_rate.py` | Why the crossing rate differs between stelae (backlog #17): per-quadrat table for all seven stelae (size, anchor word type from the TLA `pos` field and `lemmaID` 111510/850238, function-word share of the line), recomputed with the unchanged code of `quadrat_word_align.py` / `boundaries_more.py` and checked against their stored counts; logistic regression (IRLS in numpy), stela deviance with and without the covariates, permutation of stela labels over lines (seed 20261208, 2,000), standardised rates, within-stela and across-stela tests, word-unit and OPEN robustness; writes `data/crossing-rate.json` (page `crossing-rate`) |
| `tools/d20_stone.py` | Backlog #12, d20 against the stone: the long cartouche of Ptolemy V in the RSO TEI (CC BY-SA 4.0) and the TLA Rosettana MdC (sign identities only) read by script, plus what the Description de l'Égypte pl. 52, two Commons photographs, Budge 1904, Champollion 1822 and Sethe Urk. II show, recorded by hand with pages and URLs; writes `data/d20-stone.json` (page `ptolemy` §8) |
| `tools/same_phrase.py` | Same words in rows and in columns (backlog #11): the offering formula ḥtp-ḏi̯-nswt (TLA lemma 111510) on EA 614, 567, 162, 101, and every word with the same TLA lemma and sign string written in both rows and columns of one stela (EA 581, 614, 567, 162); horizontal-join share inside the word's quadrats, within-word permutation tests; reuses the line map of `data/boundaries-more.json`; writes `data/same-phrase.json` (page `same-phrase`) |
| `tools/determinatives.py` | CLOSE (word + determinative) in the 26 Rahman derivations and determinative-final words in EA 581, with the arity of the closed word defined three ways; Gardiner 1957 sign-list pages recorded in the script; writes `data/determinatives.json` (page `determinatives`) |
| `tools/variation.py` | Same spelling, different layout: 14 fixed sign sequences (ḥr D2 Z1, ḥtp R4 X1 Q3 …) in 65 HieroJax texts grouped by encoding line (Nederhof manual / St Andrews RES / Rosmorduc JSesh), period and kind of copy, with the printed transcription each RES text follows; Westcar RES vs JSesh alignment as an encoder control; `--fetch` gets the pages at commit da318801; writes `data/variation.json` (page `variation`) |
| `tools/running_text.py` | Layer B on the whole text of BM EA 581: each TLA word's signs get a function (PHON, COMPL, LOGO, DET, PL, STROKE, INFL, or OPEN) only where the TLA transliteration and Allen 2010's sign list (pp. 425–454) fit uniquely; trees in the repertoire of the 26 derivations; hB, hBx, hBin against Rahman's figures; `--rebuild-signs` re-reads the sign list from `../sources/res4/allen2010.pdf`; writes `data/running-text-signs.json` (values only) and `data/running-text.json` (CC BY-SA 4.0, derived from the TLA/AES extract) (page `running-text`) |
| `tools/stacked_dets.py` | Stacked determinatives (backlog #14): words with two different determinatives in the final run of the TLA sign strings of EA 581, 162, 614, 567, 562, 101, 574 (determinative signs checked on Gardiner 1957 page images, hand review of every stacked word, repetition D54 D54 D54 set apart), layout of the pair in Nederhof's lines, layer-B heights of nested and flat CLOSE; EA 581 lower band widened with N23, N5, S28, X4, Y2 (O36 and I5 checked, not counted); writes `data/stacked-determinatives.json` (page `stacked`) |
| `tools/stacked_pairs.py` | Stacked pairs on the seven stelae (backlog #20, 2026-12-11): order (A1/B1, X2/X4, F37/Y1 variant, I9/A40) and quadrat layout; EA 581 sm and jt.pl checked on Gardiner 1957 pp. 465, 476, 43 n. 1 (page images, pdf = printed + 36); writes `data/stacked-pairs.json` (section #pairs-2026-12-11 of page `stacked`) |
| `tools/y1_variant.py` | The Y1 variant US248Y1VARB (backlog #16, first half): the JSesh `signs_description.xml` entries for Y1, US248Y1VARB and Y2 (pinned commit f463cdd, sha256 checked; `--fetch` gets it into `/tmp/jsesh`), the Y1/Y2/variant counts on the seven stelae in the TLA sign strings against Nederhof's Unicode lines, the 36 EA 581 words with the sign, and the check that copying Y1 onto the variant changes no layer-B row; writes `data/y1-variant.json` (page `y1-variant`) |
| `tools/hieratic_strokes.py` | AKU-PAL (Mainz) stroke outlines for the signs of the Rahman derivations (backlog #6): outlines per facsimile, overlaps, outline-view (Umriss) file order; `--fetch` fills the cache `../akupal-cache` (ids, metadata and SVGs; no images in the repo); writes `data/hieratic-strokes.json` (page `hieratic`). Needs shapely and svgpathtools (`../venv-hier`) |
| `tools/heqanakht_print.py` | Backlog #13: the outline-view file order of James P. Allen's 45 Heqanakht facsimiles against what Allen 2002 prints (no per-sign stroke order; the general rule of p. 77, top to bottom and left to right), with the other 72 outline-view facsimiles as a contrast, binomial tests, and Allen's sign-list page and printed column for each record (read by hand from the page images; page references only, no images or figures of the copyrighted book); writes `data/heqanakht-print.json` (page `hieratic` §8) |
| `data/kanji-arity-reference.json` | Kanji arity census numbers, pinned to Kanji-Morphology 3e3ba46 and KanjiVG 70a0b7ae |
| `notes/` | Research notes with sources |

## Build and deploy

```sh
python3 tools/quadrat_census.py
# optional, needs crimsonflower420/Kanji-Morphology checked out:
# python3 tools/kanji_heights.py --kanji-repo /path/to/Kanji-Morphology
python3 tools/depth_compare.py
python3 tools/quadrat_word_align.py   # add --fetch to rebuild its inputs
python3 tools/second_text.py         # add --fetch to rebuild data/second-text-lines.json
python3 tools/boundaries_more.py     # add --fetch to rebuild the TLA extracts and data/ea574-lines.json (needs /tmp/aes cache or --cache)
python3 tools/crossing_rate.py        # ~80 s; reads only repository data (no fetch); writes data/crossing-rate.json
python3 tools/stacked_dets.py          # ~1 s; reads data/*-tla-words.json and the line files
python3 tools/stacked_pairs.py         # <1 s; reuses stacked_dets.py
python3 tools/same_phrase.py         # needs data/boundaries-more.json; ~4 min (permutation tests)
python3 tools/variation.py --fetch   # HieroJax pages at da318801 into /tmp, writes data/variation.json
python3 tools/running_text.py        # add --rebuild-signs to re-read Allen's sign list from the PDF
python3 tools/y1_variant.py       # ~1 s; add --fetch to get the JSesh file; needs data/running-text.json
../venv-hier/bin/python tools/heqanakht_print.py   # ~1 s; needs ../akupal-cache and data/hieratic-strokes.json
python3 tools/d20_stone.py           # reads data/rosetta/; writes data/d20-stone.json
python3 tools/build_pages.py
python3 tools/audit_rosetta.py   # or: make audit
WRANGLER_CACHE_DIR=/tmp/wrangler-cache npx wrangler pages deploy site --project-name hieroglyph-operators --branch main --commit-hash "$(git rev-parse HEAD)"
```

## Licences

- Code and the site's own text: CC BY-SA 4.0 for text, MIT for code, unless a file says otherwise.
- `data/ea581-lines.json` and `data/ea162-lines.json` come from HieroJax and stay under GPL-3.0.
- `data/variation.json` holds only counts and short layout signatures derived from HieroJax pages (GPL-3.0; JSesh files by S. Rosmorduc, CC BY); it keeps those licences.
- `data/stacked-determinatives.json` holds TLA/AES-derived word forms and sign strings (CC BY-SA 4.0) and only line numbers and quadrat relations from HieroJax (GPL-3.0); it keeps both licences.
- `data/stacked-pairs.json` has the same mix (TLA/AES CC BY-SA 4.0 sign strings; HieroJax GPL-3.0 line numbers and quadrat relations only).
- `data/y1-variant.json` holds three JSesh sign descriptions (CC BY), TLA/AES-derived word forms (CC BY-SA 4.0) and counts from HieroJax (GPL-3.0); it keeps those licences.
- `data/crossing-rate.json` holds TLA/AES-derived word forms, parts of speech and lemma IDs (CC BY-SA 4.0) and per-quadrat counts from HieroJax (GPL-3.0); it keeps those licences.
- `data/same-phrase.json` holds TLA/AES-derived word data (CC BY-SA 4.0) and HieroJax quadrat strings (GPL-3.0) and keeps both licences.
- `data/d20-stone.json` holds sign codes from the RSO TEI (CC BY-SA 4.0) and sign-identity features from the TLA Rosettana (CC BY-SA 4.0); it keeps those licences. No images are stored.
- `data/ea614-tla-words.json`, `ea567-`, `ea562-`, `ea101-` and `ea574-tla-words.json` are TLA/AES extracts like the two below (CC BY-SA 4.0); `data/ea574-lines.json` comes from HieroJax (GPL-3.0).
- `data/ea581-tla-words.json` and `data/ea162-tla-words.json` are extracts of Thesaurus Linguae Aegyptiae texts via AES (S. D. Schweitzer) and stay under CC BY-SA 4.0.
- `site/fonts/`: Noto Sans Egyptian Hieroglyphs v2.002, SIL OFL 1.1 (see `site/fonts/OFL.txt`).
- Kanji numbers come from Kanji in Order (KanjiVG, CC BY-SA 3.0).

## Two-layer derivations (notation v1)

Sign combinations are written as two linked trees in the shared standard
`notes/SUBLEXICAL-DERIVATIONS-v1.md` (drafted with Syntax · Semantics · Interface; approved by Grant Golland, 2026-11-21):
layer A is the layout (quadrat, headless), layer B the typed sign function (complements, determinatives as heads, endings).

- `data/derivations/rahman.drv` holds the bracket source of truth: 26 derivations from Md. Ridwanur Rahman's
  *Ancient Egyptian Hieroglyph as the Pictorial Scrutiny of Modern Linguistics*.
- `python3 tools/derivations.py` checks arity, shared leaf ids, heads, walks and reorder labels, and reports layer
  mismatches. It exits non-zero on any error and writes `rahman.json` beside the source.
- `notes/rahman-map.md` maps the book's chapters and claims, with page numbers. Speculative parts are flagged and left underived.
- Pages: `derivations` (the formalism), `notation` (the standard), `rahman` (book claims vs derivations).
