# Sources for the Rosetta Stone (BM EA 24): what exists, what is open

Checked 2 Dec 2026. **"Open"** means a stated open licence or public domain. **"Unstated"** means there is no licence, so treat it as all rights reserved: cite it and use it as research data, but ask before republishing. Copyrighted translations are paraphrased, never quoted at length.

## The best primary data, and what was used here

| source | what it gives | coverage | openness | URL | used here |
|---|---|---|---|---|---|
| **Rosetta Stone Online (RSO)**, ed. D. A. Werning, E.-S. Lincke, T. Georgakopoulos et al., HU Berlin / Topoi, v1.0 (6 Jan 2019) | All three versions word by word in 58 parallel sections. Per word: spelling analysis (sign function: phonogram, LOGO, CL, PL, IX), transliteration, glossing transliteration with **TLA lemma numbers**, Leipzig gloss, word-by-word and word-for-word. Demotic transliteration from the TLA (G. Vittmann). Greek with glosses. | complete, H + D + G | **website annotations: unstated licence** (the disclaimer gives none; only the TEI is licensed) | http://rosettastone.hieroglyphic-texts.net/ (http only), handle http://hdl.handle.net/21.11101/0000-0001-B537-5 | **yes: the backbone of alignment.json** (src/rso-sections/, parsed to src/rso-sections.json) |
| **RSO TEI / EpiDoc v1.1** (OSF) | Diplomatic facsimile: hieroglyphic Unicode signs with layout markup (vertical and horizontal groups, inserts, stacking, cartouches, damage, `<g ref>` for non-Unicode signs), plus the Greek in uppercase. **No transliteration or word division.** | hieroglyphic x+1 to x+14, Greek | **CC BY-SA 4.0** | https://osf.io/download/uepv6/ | **yes: layer A and the sign codes** (src/tei-hiero-lines.json, 1463 signs) |
| Werning 2017, *Non-Unicode Characters on the Rosetta Stone* | shapes of A50A, A51A, A51B, M8A, O153C, R45 and others | sign list | part of the RSO package (CC BY-SA with the TEI) | via the OSF project | yes (OPEN-sign list) |
| **TLA, Rosettana hieroglyphic text** (S. Birk, 2022) | hieroglyphic text with lemmatisation, probably with sign encoding (JSesh / MdC) | hieroglyphic part | TLA data are **CC BY-SA 4.0** | https://thesaurus-linguae-aegyptiae.de/text/FNXUNEJ2OBGDPM6HCHZJC2672Q | **no: the site shows a bot check.** Its "data" crawler link serves deliberately fake data, so I left it alone. Needs a browser or a BBAW data request |
| TLA Demotic corpus, HF release v18 "premium" | Demotic sentences with lemma IDs, transliteration, translation and dating | the whole TLA Demotic corpus | **CC BY-SA 4.0** | https://huggingface.co/datasets/thesaurus-linguae-aegyptiae/tla-demotic-v18-premium | train split read 2 Dec 2026 (13,383 rows). Sentences are shuffled and carry no text IDs. 20 decree sentences cover 18 RSO sections through the RSO Demotic lemma numbers. The hieroglyphic and Demotic lemma lists are separate numberings. 44 form-matched pairs are in demotic-map.json. See demotic-map.md |
| Legacy TLA (aaew) Rosettana | Demotic and hieroglyphic lemmatisation | full | guest login, terms of use | http://aaew.bbaw.de/tla/servlet/s0?f=0&l=0&svl=%25rosetta%25 | not used (http, login) |
| TLA, related Ptolemaic decrees: Canopus (VR6M3DN2CFCOJPCE6P6GSBK6YA), Raphia (HYMCV7V25BD3XCQVCYKFK2DOYU) | parallel decree phrasing; they fill the Rosetta's lost hieroglyphic lines by analogy | full | CC BY-SA, bot-walled | thesaurus-linguae-aegyptiae.de/text/… | not used |

## Editions and translations

| source | coverage | openness | URL / where | note |
|---|---|---|---|---|
| Sethe, *Urkunden des ägyptischen Altertums* II (Hieroglyphische Urkunden der griechisch-römischen Zeit), Heft 3, 1916, pp. 166–198 | hieroglyphic, with restorations from the Nobaireh stela | public domain (Sethe died 1934) | Hefte 1–2 (pp. 1–158) are on archive.org (`urkundendesaegyp01stei`). **Heft 3 was not found open**: the EEF link to the Yale CONTENTdm copy returns 404, and the 1977 reprint on archive.org is lending only | still the standard hieroglyphic edition. Worth getting a scan |
| Daumas, *Les moyens d'expression du grec et de l'égyptien comparés dans les décrets de Canope et de Memphis* (CASAE 16), 1952 | **comparative grammar of exactly these three versions**, the closest predecessor of Grant's project | **copyrighted** (Daumas died 1984) | archive.org, item cASAE16 (text in src/daumas1952-djvu.txt, internal reference only) | paraphrase and cite pages only |
| Quirke & Andrews, *The Rosetta Stone: Facsimile Drawing*, BM 1988 | facsimile and English translations of all three. RSO's sections follow its sentences | **copyrighted** (BM) | print | RSO and Ugarit show its translations. **Not reproduced here; paraphrases are mine** |
| R. S. Simpson, Demotic translation, BM website (c. 2000s) | Demotic in English | copyrighted (BM) | archived: https://web.archive.org/web/20151107014627/http://www.britishmuseum.org:80/explore/highlights/articles/r/the_rosetta_stone_translation.aspx | paraphrase only |
| Simpson, *Demotic Grammar in the Ptolemaic Sacerdotal Decrees*, Oxford 1996 (text and translation at pp. 258 ff.) | Demotic grammar of the decrees | copyrighted | print | the reference grammar for the Demotic side |
| Spiegelberg, *Der demotische Text der Priesterdekrete von Kanopus und Memphis (Rosettana)*, 1922 | Demotic text, translation, commentary | **public domain** | https://digi.ub.uni-heidelberg.de/diglit/spiegelberg1922 | not downloaded. Open fallback for the Demotic |
| Dittenberger, *OGIS* I no. 90, 1903 | Greek text | **public domain** | https://archive.org/details/orientisgraeciin01ditt | the standard Greek text. Read 2 Dec 2026 via PHI text 219002 and stored in ogis90.txt / greek-map.json. 27 of the 28 hieroglyphic sections have a clause; §33 has none of its own |
| PHI Greek Inscriptions, OGIS 90 | Greek, searchable | free to read; PHI terms. The text it reproduces is Dittenberger 1903, public domain | https://inscriptions.packhum.org/text/219002 | used as the transcription of OGIS 90, read 2 Dec 2026 |
| el.wikisource, "Στήλη της Ροζέττας" | Greek, uppercase and unaccented | CC BY-SA | https://el.wikisource.org/wiki/Στήλη_της_Ροζέττας | src/greek-wikisource.txt |
| Perseids / Arethusa Greek treebanks of the Rosetta Greek (doc ids 26671, 87609) | **dependency trees of the Greek** | CC BY-SA (Perseids) | https://perseids.org (Arethusa) | not used. Useful later for the Syntax · Semantics · Interface work, with Grant's approval |
| Digital Rosetta Stone Project (Leipzig): Ugarit iAligner alignment, documents 25685–25733 | word-level H–D–G alignment with Quirke & Andrews English | **unstated** | https://ugarit.ialigner.com (export in src/ugarit/, 47 files) | a cross-check for the alignment |
| DRSP research material: H. J. Thissen transcriptions (H, D incl. TLA, G) and the "Rosettana Synopse" | full transcriptions; readings differ from RSO in places | **unstated** | https://github.com/digitalRosettaStoneProject/Research-Material | src/drsp/. The Synopse PDF has garbled fonts |
| British Museum collection page, EA 24 | images and object data | BM terms (images CC BY-NC-SA) | https://www.britishmuseum.org/collection/object/Y_EA24 | refused curl (403). Not needed |
| Gladić, dissertation on the Rosetta decree's Demotic and hieroglyphic texts (2007; published 2015) and Panov in ENiM | studies of the hieroglyphic and Demotic texts | copyrighted | ENiM papers are free to read online | not used |
| Nobaireh stela (CG 22188) | a copy of the same decree. It preserves parts of the hieroglyphic text lost on the Rosetta | Sethe uses it in Urk. II | | supplement for the lost hieroglyphic lines |

## Rejected

- A SIGBOVIK 2026 hobby repo ("Rosetta Stone Unicode converter"). Its Gardiner file is garbled, so it was not used. A copy is in src/rn-* only for the record.

## Licence consequences for this folder

- alignment.json carries RSO word data. It is fine as internal research data with the citation in its `meta`. **Before any of it goes on a public page, ask the RSO editors (Werning) for permission or a licence**, or rebuild the layer from the CC BY-SA TEI plus TLA data once those are reachable.
- The layer-A trees come from the TEI, so they are CC BY-SA 4.0. Derived files must keep the BY-SA attribution.
- No translation by Quirke & Andrews, Simpson or Daumas is quoted. The paraphrases are mine.
