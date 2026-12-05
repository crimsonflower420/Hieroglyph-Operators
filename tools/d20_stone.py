#!/usr/bin/env python3
"""Backlog #12 "d20 against the stone": the long cartouche of Ptolemy V (ptwlmys ꜥnḫ ḏt mry Ptḥ) on BM EA 24,
checked in every published facsimile, edition and photograph that could be reached from the box (5 Dec 2026).

Two encoded editions are read programmatically from files already in the repo:
  - RSO TEI/EpiDoc v1.1 (Werning, Lincke, Georgakopoulos et al., CC BY-SA 4.0): data/rosetta/rso-v1.1.epidoc.xml
  - TLA Rosettana, hieroglyphic text FNXUNEJ2OBGDPM6HCHZJC2672Q (Birk / Treptow 2022): data/rosetta/tla-birk-mdc.json
    (only derived features are stored: which sign stands in which slot; no TLA running text is copied)
Image sources (engraving, typeset edition, photographs, plates) were looked at by eye; what each shows is recorded
in OBS below with plate/page/line and URL. No image is stored here. Writes data/d20-stone.json (page 'ptolemy').

Sign names: Gardiner numbers. Unicode names (Z013 etc.) are mapped to Gardiner-style codes only by dropping the
leading zeros; Unikemet (Unicode 17.0) descriptions are quoted where a sign is unexpected.
"""
import json, re, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
TEI = ROOT / 'data/rosetta/rso-v1.1.epidoc.xml'
TLA = ROOT / 'data/rosetta/tla-birk-mdc.json'
OUT = ROOT / 'data/d20-stone.json'

def gcode(ch):
    """Unicode Egyptian hieroglyph -> Gardiner-style code (A001 -> A1, AA015 -> Aa15, Z013 -> Z13)."""
    n = unicodedata.name(ch, '').replace('EGYPTIAN HIEROGLYPH ', '')
    m = re.fullmatch(r'([A-Z]+?)0*(\d+)([A-Z]?)', n)
    if not m: return n
    a = m.group(1); a = a[0] + a[1:].lower()
    return f'{a}{m.group(2)}{m.group(3)}'

# ---------- RSO TEI: every cartouche on lines x+6 .. x+14, as Gardiner codes with the TEI's grouping ----------
def tei_cartouches():
    t = TEI.read_text(encoding='utf8')
    out = []
    for m in re.finditer(r'<line n="([^"]+)"([^>]*)>(.*?)</line>', t, re.S):
        ln, attrs, body = m.groups()
        for c in re.finditer(r'<seg rend="cartouche">', body):
            depth = 0; toks = []
            for tok in re.finditer(r'<seg[^>]*>|</seg>|<unclear>|</unclear>|<damage[^>]*>|</damage>|<gap[^>]*/>|[\U00013000-\U0001345F]', body[c.start():]):
                x = tok.group()
                if x.startswith('<seg'):
                    depth += 1
                    r = re.search(r'(?:rendition="#(\w+)"|rend="([\w_]+)")', x)
                    toks.append('(' + (r.group(1) or r.group(2) if r else '?') + ' ')
                elif x == '</seg>':
                    depth -= 1; toks.append(')')
                    if depth == 0: break
                elif x == '<unclear>': toks.append('?')
                elif x.startswith('<damage'): toks.append('#')
                elif x.startswith('<gap'): toks.append('[gap] ')
                elif x.startswith('</'): pass
                else: toks.append(gcode(x) + ' ')
            s = re.sub(r'\s+\)', ')', ''.join(toks)).strip()
            out.append({'line': ln, 'tei': s, 'codes': re.findall(r'[A-Z][a-z]?\d+[A-Z]?', s)})
    return out

# ---------- TLA MdC: the three long cartouches (features only) ----------
def tla_cartouches():
    d = json.loads(TLA.read_text(encoding='utf8')); out = []
    for key, s in d['sentences'].items():
        for e in s.get('entries') or []:
            if e.get('mdc') and 'S34-I10' in e['mdc']:
                out.append({'sentence': s['n'], 'tla_sentence_id': s['id'], 'codes': re.findall(r'[A-Z][a-z]?\d+[A-Z]?', e['mdc'])})
    return out

def features(codes):
    """Slot features of a long cartouche from its sign codes in written order."""
    i = max(codes.index('I10'), codes.index('S34'))   # RSO writes I10 S34 ..., TLA S34 I10 ...
    under_tail = codes[i + 1:i + 3]          # the two small signs under the cobra's tail (top, bottom)
    hoe = [c for c in codes if c.startswith('U')]
    return {'V4_present': 'V4' in codes, 'hoe': hoe[0] if hoe else None, 'land_slot': under_tail,
            'N16_present': 'N16' in codes, 'n_signs': len(codes)}

# ---------- what the image sources show (looked at by eye, 5 Dec 2026) ----------
OBS = [
 {'id': 'DE', 'kind': 'engraved facsimile, life size', 'label': 'source (observation, this site)',
  'cite': "Description de l'Égypte, Antiquités V, pl. 52 (NYPL b14212718-1268220), crops already on the page (site/img/d20/descr-*.jpg)",
  'url': "https://commons.wikimedia.org/wiki/File:Papyrus,_hi%C3%A9roglyphes,_inscriptions_et_m%C3%A9dailles._Pierre_trouv%C3%A9e_%C3%A0_Rosette,_(partie_sup%C3%A9rieure,_en_%C3%A9criture_hi%C3%A9roglyphique)_(NYPL_b14212718-1268220).tiff",
  'direction': 'right to left in all three: tie bar at the left end, lion E23 and cobra I10 face right',
  'land': 'all three: a dome-shaped sign (X1) over a long plain strip; no grains drawn under the strip -> N17',
  'cartouches': 'six in all, as in RSO: x+6 the long one and two short ones (name only); x+7 one cut by the broken left edge after p/t, V4 and a trace of the lion; x+12 long; x+14 long. Budge 1913 speaks of one cartouche "five times repeated with slight modifications".',
  'per_line': {'x+6': 'V4 present; hoe upright (U6); full spelling', 'x+12': 'right end at the broken edge; no hoe between V28 and the two final reeds',
               'x+14': 'no V4 between p/t and l/m; hoe upright (U6)'}},
 {'id': 'TODD', 'kind': 'photograph 5184×3456 (CC0)', 'label': 'source (observation, this site)',
  'cite': 'G. Todd 2017, Wikimedia Commons', 'url': 'https://commons.wikimedia.org/wiki/File:Egyptian_Hieroglyphics_with_Royal_Cartouche_from_Rosetta_Stone_(35483685014).jpg',
  'which_line': 'x+6 (HYPOTHESIS from content: the photographed cartouche has V4 and the hoe; of the three long cartouches only x+6 has both in DE, RSO and TLA)',
  'direction': 'lion and cobra face right',
  'land': 'a flat strip under a small rounded sign; no grains visible, but the strip is about 120 px wide and the stone surface is grainy at this scale: grains cannot be excluded from the photograph alone'},
 {'id': 'NOLDE', 'kind': 'photograph 4000×2664 (CC BY-SA 4.0)', 'label': 'source (observation, this site)',
  'cite': 'Nolde16 2016, Wikimedia Commons', 'url': 'https://commons.wikimedia.org/wiki/File:Cartouche_2.jpg',
  'which_line': 'x+6, the same cartouche as TODD (same damage pattern and neighbours)',
  'direction': 'lion and cobra face right',
  'land': 'as TODD: flat strip, small rounded sign above it, no grains visible; not decisive on its own'},
 {'id': 'BUDGE1904', 'kind': 'typeset edition (hieroglyphic type), not a facsimile', 'label': 'source (observation, this site)',
  'cite': 'Budge 1904, The Decrees of Memphis and Canopus I (The Rosetta Stone), archive.org decreesofmemphis01budg',
  'url': 'https://archive.org/details/decreesofmemphis01budg',
  'direction': 'typeset left to right (cartouche opens on the left; lion faces left)',
  'land': 'the land sign is typeset with three grains (N16) on p. 190 (§8, restored part), p. 211 (§38, stone line 6) and p. 226 (stone line 14); on p. 221 (§49, stone line 12) the grains are not visible in the scan',
  'per_page': {'p. 190 (pdf 212)': 'restored part (not on the stone): ꜥnḫ before the cobra; I10 / X1 / land three high; hoe U7 (horizontal); no final reeds',
               'p. 211 (pdf 233), §38, stone line 6 (n. "Line 6 ... begins here" on p. 210)': 'ꜥnḫ before the cobra; I10 / X1 / N16 three high; V4 present; hoe U7; two final reeds',
               'p. 213 (pdf 235), §41': 'ends with the hoe U7; no final reeds',
               'p. 221 (pdf 243), §49, stone line 12 (n. 1 "Line 12 of the Rosetta Stone begins here")': 'full spelling with V4 and hoe U7 (the stone has no hoe here)',
               'p. 226 (pdf 248), stone line 14': 'full spelling with V4 (the stone has no V4 here); hoe U7; N16'},
  'note': 'Budge normalises: the same full spelling, layout and N16 recur whether or not the stone has the sign, so this edition cannot decide N16 vs N17 on the stone.'},
 {'id': 'CHAMPOLLION', 'kind': 'lithographed plate', 'label': 'not usable',
  'cite': 'Champollion 1822, Lettre à M. Dacier, pl. I no. 2 (the Rosetta cartouche, per p. 6 n. 1 of the letter)', 'url': 'https://archive.org/details/bub_gb_h7H_eE4Gl58C',
  'note': 'the Google scan photographs the folded plate only in part; no. 2 is not in the captured area. The text says it gives the (name) cartouche; not checked.'},
 {'id': 'SETHE', 'kind': 'autographed edition', 'label': 'not reachable',
  'cite': 'Sethe, Urk. II, Heft 3 (1916), pp. 166–198', 'url': 'https://archive.org/details/hieroglyphische-urkunden-der-griechisch-romischen-zeit.-ii',
  'note': 'the archive.org item titled Urk. II holds Heft 2 only (its last page is II 158); Heft 3 was not found open.'},
 {'id': 'QA1988', 'kind': 'facsimile drawing', 'label': 'not reachable', 'cite': 'Quirke & Andrews 1988 (BM)', 'url': '',
  'note': 'in copyright and not online; the BM collection page refuses the box (HTTP 403).'},
]

GARDINER = [
 {'locus': 'sign list N16, p. 487', 'finding': 'N16 = flat alluvial land with grains of sand beneath it; det. land in ḏt "estate", whence also in ḏt "eternity". Checked on the page image (pdf p. 523).'},
 {'locus': 'sign list N17, p. 487', 'finding': 'N17 = alternative form of N16 (no grains); "Use as last"; note 1: common at all periods.'},
 {'locus': 'vocabulary, p. 603', 'finding': 'ḏt (N 17) eternity — written with N17 (pdf p. 639, left column).'},
 {'locus': 'sign list U6–U7, p. 516', 'finding': 'U6 hoe (upright), phon. mr; U7 alternative form of U6 (horizontal), "Use as last".'},
]

def main():
    tei = tei_cartouches(); tla = tla_cartouches()
    long_tei = [c for c in tei if 'I10' in c['codes'] and 'S34' in c['codes']]
    short_tei = [c for c in tei if c not in long_tei]
    assert [c['line'] for c in long_tei] == ['x+6', 'x+12', 'x+14'], long_tei
    assert len(tla) == 3
    # TLA sentences are in text order; pair them with the stone lines by order and check by content below.
    rows = []
    for c, t in zip(long_tei, tla):
        fr, ft = features(c['codes']), features(t['codes'])
        rows.append({'line': c['line'], 'rso_tei': c['tei'], 'rso': fr, 'tla_sentence': t['sentence'], 'tla_sentence_id': t['tla_sentence_id'], 'tla': ft,
                     'agree': {'V4_present': fr['V4_present'] == ft['V4_present'], 'hoe': fr['hoe'] == ft['hoe']}})
    # content checks that pin the pairing: x+12 has no hoe in both; x+14 has no V4 in both
    by = {r['line']: r for r in rows}
    assert by['x+12']['rso']['hoe'] is None and by['x+12']['tla']['hoe'] is None
    assert not by['x+14']['rso']['V4_present'] and not by['x+14']['tla']['V4_present']
    assert by['x+6']['rso']['V4_present'] and by['x+6']['rso']['hoe'] == 'U6'
    z = chr(0x133F8)
    summary = {
     'direction': 'right to left (DE pl. 52, three cartouches; both photographs; RSO TEI declares the hieroglyphic lines horizontal-rtl). Budge 1904 typesets left to right.',
     'N16_vs_N17': 'No witness of the stone shows or encodes N16: DE pl. 52 draws a plain strip in all three cartouches; TLA encodes N17 in all three; RSO encodes no land sign at all (see below); the photographs show no grains but cannot exclude them. Only Budge 1904, a typeset normalisation, prints N16. Decision for layer A: N17 stays (DE pl. 52; TLA).',
     'rso_reading': f'RSO encodes the two small signs under the tail as {gcode(z)} (U+133F8; Unikemet 17.0 kEH_Desc "A geometrical circle") over X1, in all three; in x+6 the upper sign is marked <unclear>. Slot by slot this is TLA X1 -> RSO {gcode(z)} and TLA N17 -> RSO X1. The two encodings agree that there are two small signs stacked under the tail; they disagree on what the signs are. OPEN.',
     'spelling_differences': 'The three long cartouches are not identical: x+12 has no hoe (mr) and x+14 has no V4 (wꜣ); x+6 has the full spelling. DE, RSO and TLA agree on both omissions. Layer A of d20 follows x+6.',
     'hoe': 'The hoe is upright, U6, in DE (x+6, x+14), RSO and TLA; d20 had U7 (the horizontal form, which Budge 1904 prints). Gardiner p. 516: U7 is an alternative form of U6, same use. Layer A leaf n16 changed U7 -> U6; layer B unchanged.',
     'book_vs_budge': "HYPOTHESIS: the book's figure (Rahman 2023 pp. 65, 84, after Loy 2000) shares its layout with Budge's 1904 type (ꜥnḫ before the cobra; I10, X1 and land three high), not with the stone. Loy 2000 not traced (OPEN).",
    }
    out = {'item': 'backlog #12 d20 against the stone', 'date': '2026-12-05',
           'sources_programmatic': {'RSO': 'RSO TEI/EpiDoc v1.1, ed. D. A. Werning, E.-S. Lincke, T. Georgakopoulos et al., HU Berlin 2017; CC BY-SA 4.0; https://osf.io/download/uepv6/',
                                    'TLA': 'TLA text FNXUNEJ2OBGDPM6HCHZJC2672Q (R. Birk, text 2022; J. Treptow, hieroglyphs); corpus edition 21; TLA notes that the hieroglyphs are not arranged as on the original. Features only.'},
           'long_cartouches': rows,
           'other_cartouches_rso': [{'line': c['line'], 'rso_tei': c['tei'], 'kind': 'damaged after Aa15; length unknown' if '[gap]' in c['tei'] else 'short (name only)'} for c in short_tei],
           'image_sources': OBS, 'gardiner_1957': GARDINER, 'summary': summary,
           'derivation_change': {'d20 n16': 'U7 -> U6 (layer A leaf; A.book shares the leaf list and the book figure is too small to tell U6 from U7)',
                                 'citations fixed': 'Gardiner 1957 sign list N16–N17 p. 486 -> p. 487; vocabulary ḏt p. 602 -> p. 603'}}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    for r in rows: print(r['line'], 'TLA s.', r['tla_sentence'], 'RSO', r['rso'], '| TLA', r['tla'])
    print('short (RSO):', [(c['line'], c['tei']) for c in short_tei])
    print('wrote', OUT.relative_to(ROOT))

if __name__ == '__main__':
    main()
