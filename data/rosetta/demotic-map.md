# Demotic sentences of the Memphis decree, and the lemma-ID comparison

Read 2 Dec 2026 from the Hugging Face dataset `thesaurus-linguae-aegyptiae/tla-demotic-v18-premium`, config `default`, split `train` (13,383 rows). CC BY-SA 4.0. Thesaurus Linguae Aegyptiae, Demotic v18, curated by Daniel A. Werning / Berlin-Brandenburg Academy of Sciences and Humanities. https://huggingface.co/datasets/thesaurus-linguae-aegyptiae/tla-demotic-v18-premium

The split shuffles intact sentences and has no text id. Counts below are lemma-ID counts. They are not a claim about word order.

## Counts

- Sentences found: **20**
- Sections covered by a lemma ID shared with the hieroglyphic TLA sentences: **0**
- Shared lemmas per section: **0** in each of the 28 sections (R01 section-25 through R28 section-58, including the ranged sections 28–30, 40–41 and 54–55)

The 20 sentences, with transliteration, lemma IDs and the German translation, are in `demotic-map.json`. The public page does not copy them.

## How the 20 were found

The string “Rosetta” does not occur. “Memphis” or `mn-nfr` occurs in 49 sentences. One of those 49 is dated −200/−176. The other 48 are other texts (Setne and the like).

The date window −200/−176 holds 139 sentences, Vittmann, and mixes the decree with private documents. A sentence in that window is counted when the longest common subsequence of its lemma IDs and the Demotic lemma IDs of one RSO section is at least 3. The 40 most frequent lemma IDs in the split are left out, and a repeated ID is kept once. RSO writes the Demotic lemma number without the `d` prefix this dataset uses. That comparison places the 20 sentences beside 18 sections. It uses the Demotic lemma numbers, not the hieroglyphic ones.

## Why no section is covered

Ptolemaic hieroglyphic sentences in `tla-birk-sentences.json` use the Egyptian lemma numbers (302 distinct). This Demotic split uses a different list, written `d` plus a number. Removing the `d` and intersecting with the hieroglyphic IDs, per section via `tla-map.json`, gives an empty set for every section.

The number 73 is the only string that occurs on both sides. In the hieroglyphic sentences it is the lemma ꜣbi̯. In the Demotic split, `d73` is the lemma ꜣbyn. They are not the same lemma, so it is not counted.
