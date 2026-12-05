# d20 against the stone (checked 30 Nov 2026)

Question: the d20 derivation rested on one 265×49 px figure in Rahman (pp. 65 and 84, same image object).
What does the Rosetta Stone (BM EA 24) itself show for the long cartouche
ptwlmys ꜥnḫ ḏt mry Ptḥ?

## Witnesses used

| id | witness | licence | what it is |
|---|---|---|---|
| DE | *Description de l'Égypte*, Antiquités, vol. V, pl. 52, “Pierre trouvée à Rosette (partie supérieure, en écriture hiéroglyphique)”, life size (“grandeur naturelle”). NYPL Digital Collections b14212718-1268220, via Wikimedia Commons (TIFF 6099×4400). | Public domain | engraved facsimile of the 14 hieroglyphic lines |
| GT | Gary Todd, “Egyptian Hieroglyphics with Royal Cartouche from Rosetta Stone” (2017), Wikimedia Commons, 5184×3456. | CC0 | photograph, one long cartouche |
| N16 | Nolde16, “Cartouche 2.jpg” (2016), Wikimedia Commons, 4000×2664. | CC BY-SA 4.0 | photograph, same cartouche as GT |
| BM | British Museum collection record Y_EA24 (14 hieroglyphic lines; Quirke & Andrews 1988 facsimile listed). | — | record only; images not reachable from the box (HTTP 403) |
| B13 | Budge 1913, *The Rosetta Stone* (BM guide), archive.org rosettastone00budguoft: “only one cartouche (five times repeated with slight modifications)”. | PD | secondary |

Quirke & Andrews 1988 (facsimile drawing) was not reachable online. Sethe's Urk. II Heft 3 (Memphis decree) was not found on archive.org (only Hefte 1–2).

## Findings

1. Long cartouche occurrences in DE: lines 6, 12 and 14 (counted from the top of the hieroglyphic register). Line 6 also has the short cartouche (ptwlmys only).
2. Direction: all three long cartouches open on the right and close (tie bar) on the left; lion E23 and cobra I10 face right. Lines run right to left; signs face the line start (Gardiner 1957 §16, p. 25). Same in GT and N16.
3. Quadrats on the stone, from the line start:
   [Q3 over X1] [V4] [E23 over Aa15] [M17] [M17] [S29] [I10 over (S34 beside (X1 over N17))] [Q3 over X1] [V28] [U7] [M17] [M17].
   The two reeds and S29 of the name are three evenly spaced full-height signs (no tighter pair); the same for the final two reeds.
4. ꜥnḫ ḏt is ONE quadrat on the stone: the cobra I10 runs along the top with its head at the start side and its tail turning down the end side; the ankh S34 stands under the head, and X1 over a flat land sign under the tail. DE shows this in all three long cartouches; GT and N16 show the same arch, ankh, t and flat sign.
5. The land sign under ḏt is a plain flat strip with no grains in DE (all three) and in the photos: N17, not N16. Gardiner treats N17 as an alternative form of N16 (sign list N16–N17, p. 487 [corrected 5 Dec 2026 from 486]) and his vocabulary writes ḏt 'eternity' with N17 (p. 603 [corrected from 602]).
6. Book vs stone: the book's figure draws ꜥnḫ as its own quadrat and I10/X1/land as a three-high stack (⿳) after it; it pairs the two name reeds as one quadrat (⿰). The stone has neither. The book's short-cartouche figure on p. 84 (a different image) runs left to right with the lion facing left — a mirrored redrawing; the stone's short cartouche in line 6 runs right to left.
7. Greek on the same stone: the epithet is rendered αἰωνόβιος, ἠγαπημένος ὑπὸ τοῦ Φθᾶ (“ever-living, beloved by Ptah”) — the reading order mry Ptḥ.

## Recheck, 5 Dec 2026 (EXPLORATION backlog #12)

Script: `tools/d20_stone.py` → `data/d20-stone.json`; page `ptolemy` §8.

- RSO TEI v1.1 (CC BY-SA 4.0) and TLA Rosettana (Birk 2022; sentences 14, 26, 33) read by script. Long cartouches x+6, x+12, x+14 = DE lines 6, 12, 14.
  - x+12 has no hoe; x+14 has no V4 (both encodings and DE). The earlier "all three alike" holds for the ꜥnḫ ḏt grouping only.
  - Hoe = upright U6 everywhere (DE ll. 6, 14; RSO; TLA). d20 n16 corrected U7 → U6. Gardiner 1957 p. 516: U7 = horizontal alternative of U6.
  - Under the cobra's tail: TLA X1 + N17; RSO U+133F8 (Z13, Unikemet "A geometrical circle") over X1, marked unclear in x+6. OPEN.
- Six cartouches on the stone (DE and RSO agree): x+6 long + 2 short, x+7 cut by the break (p/t, V4, trace of lion), x+12, x+14. Budge 1913: "five times".
- Photographs (Todd 2017, Nolde16 2016): same cartouche; line 6 by content (V4 + hoe) — HYPOTHESIS. No grains visible; not decisive.
- Budge 1904 vol. I (archive.org decreesofmemphis01budg): typeset, left to right, normalised; N16 with grains on pp. 190, 211 (l. 6), 226 (l. 14); p. 221 (l. 12) grains not visible in the scan; U7; V4 and hoe supplied where the stone lacks them. Layout of ꜥnḫ ḏt = book's A.book (HYPOTHESIS on descent; Loy 2000 untraced).
- Champollion 1822 pl. I: Google scan of the folded plate misses no. 2. Sethe Urk. II Heft 3: not found (archive.org item is Heft 2, to II 158). Quirke & Andrews 1988: not reachable.
- Gardiner 1957 page images checked: N16–N17 on p. 487 (pdf 523); ḏt (N 17) eternity on p. 603 (pdf 639).
