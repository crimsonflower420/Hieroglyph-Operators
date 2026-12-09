#!/usr/bin/env python3
"""Backlog item 13: the AKU-PAL outline-view (Umriss) order of James P. Allen's Heqanakht facsimiles,
set against what Allen 2002 prints about how the signs were drawn.

Sources
  Allen, J. P. 2002. The Heqanakht Papyri. Publications of the Metropolitan Museum of Art Egyptian
  Expedition 27. New York: The Metropolitan Museum of Art. (Copyrighted: only page references, paraphrase
  and derived data are kept here; no page images or figures.) Read 9 Dec 2026 from the Met Libraries PDF
  (386 pdf pages; printed page = pdf page - 19 in the body, checked on the page images of pp. 76, 77, 193,
  227). Pages used: xii (list of plates, MMA numbers), xvi (Preface: how the facsimiles were drawn),
  76-77 (Chapter 3: retrograde versos; brush; "drawn from top to bottom and ... from left to right";
  stroke number and order generally consistent, exceptions N35, Z7, O29, Q3, V23), 193-226 (Appendix A,
  Sign List, signs "reproduced ... in outline so that the arrangement of overlapping strokes can be seen"),
  227 (Appendix B, Brush Usage: strokes per brush dip).
  AKU-PAL records and SVGs of the 45 Allen facsimiles with an outline view in data/hieratic-strokes.json
  (cache ../akupal-cache, read 28 Nov 2026; tools/hieratic_strokes.py). The AKU project page
  (aku.uni-mainz.de, tab "Kooperierende", read 9 Dec 2026) lists James P. Allen: "Digitale Faksimiles
  (Vektorgrafiken) der Heqanacht-Papyri (Allen 2002)".

What is tested
  Allen prints no stroke numbers, arrows or per-sign order (checked on all 34 sign-list pages). What he
  does state is a general rule (p. 77). Read as an order of strokes inside a sign, it predicts that a
  later stroke lies lower and/or further right than an earlier one. The outline view paints <path>
  elements in file order. So for each facsimile the file order is compared with the rule:
    first vs last outline, every ordered pair, adjacent pairs (area centroids, SVG y grows downward;
    a difference below TIE of the sign's larger side counts as a tie), and whether the file order equals
    the order of the outlines' top edges. Chance levels: 1/2 per pair; 1/k! for the top-edge order.
  The same is computed for the other outline-view facsimiles (not by Allen) as a contrast.
  PRINT below is read by hand from the sign-list page images: for each AKU record, Allen's sign-list
  entry, its printed page, and the column references Allen prints for that document. "printed" means a
  form from the same document and column is printed (same column, not necessarily the same token).

Run with the venv that has shapely and svgpathtools (../venv-hier):
  ../venv-hier/bin/python tools/heqanakht_print.py
"""
from __future__ import annotations
import json, re, sys
from itertools import combinations
from math import comb, factorial
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT.parent / 'akupal-cache'
sys.path.insert(0, str(ROOT / 'tools'))
from hieratic_strokes import path_polygon  # noqa: E402

TIE = 0.02
DOC = {'22.3.516': 'I', '22.3.517': 'II', '22.3.518': 'III'}   # Allen 2002, p. xii (list of plates)

# Sign-list entries (Allen 2002, Appendix A), read on the page images 9 Dec 2026.
# ht: (Allen's entry label, printed page, column refs Allen prints for that document)
PRINT = {
 4179: ('A1', 193, ['2', 'vo. 1']),
 4382: ('A2', 193, ['vo. 7', 'vo. 17']),
 4055: ('D2', 194, ['8', 'vo. 1', 'vo. 1']),
 4183: ('D21', 195, ['vo. 13', 'vo. 1', 'vo. 16']),
 3828: ('D58', 197, ['8', '2']),
 4760: ('F31', 198, ['vo. 15']),
 2752: ('F35', 198, ['5']),
 3156: ('G1', 198, ['12', '2', 'vo. 17']),
 4447: ('G1', 198, ['32', '34', '32', '3']),
 4762: ('G14', 199, ['vo. 15']),
 3792: ('G17', 199, ['7', '2']),
 2630: ('G43', 201, ['2', '3', 'vo. 10', '2', 'vo. 10']),
 4242: ('G43', 201, ['2', '3', 'vo. 10', '2', 'vo. 10']),
 4156: ('H6', 201, ['vo. 1']),
 2678: ('H8', 201, ['3', '15']),
 3700: ('H8', 201, ['7', '4']),
 4245: ('M17', 202, ['4', '3', '9', 'vo. 7']),
 2579: ('M23', 203, ['7']),
 4405: ('M23', 203, ['7']),
 4034: ('N5', 204, ['vo. 3']),
 4206: ('N16', 205, ['vo. 13']),
 2582: ('N29', 205, ['2', 'vo. 18', '1']),
 3637: ('N29', 205, ['1']),
 4915: ('N29', 205, ['2', 'vo. 18', '1']),
 3801: ('O6', 206, ['6']),
 2683: ('O1', 206, ['15']),
 4889: ('O1', 206, ['15']),
 2638: ('O34', 207, ['10']),
 4684: ('O34', 207, ['10']),
 2734: ('O29', 207, ['4', 'vo. 11']),
 4211: ('P1c', 207, ['vo. 2']),
 2642: ('Q3', 208, ['9', '2']),
 4622: ('Q3', 208, ['9', '2']),
 3640: ('R8', 208, ['1']),
 3641: ('S34', 209, ['4', '3', '2']),
 4649: ('S34', 208, ['vo. 12']),
 4170: ('S29', 208, ['5', '6', '10', 'vo. 6', 'vo. 9']),
 3904: ('T22', 209, ['8']),
 2593: ('U7', 210, ['1']),
 3643: ('V28', 212, ['4', '7', '8', 'vo. 1', '2']),
 4653: ('V28', 212, ['16', '1', 'vo. 4', 'vo. 8', 'vo. 13']),
 2888: ('M33 (Z2 → M33, p. 215)', 203, ['12', '15', 'vo. 16', 'vo. 19']),
 4202: ('M33 (Z2 → M33, p. 215)', 203, ['12', '15', 'vo. 16', 'vo. 19']),
 4585: ('M33 (Z2 → M33, p. 215)', 203, ['12', '15', 'vo. 16', 'vo. 19']),
 4181: ('Aa13-16', 217, ['vo. 2']),
}

ALLEN = [  # paraphrases with page references (Allen 2002); kept short, no quotation beyond a phrase
 {'page': 'xvi', 'what': 'Plates: facsimiles drawn by computer in CorelDraw over high-resolution scans; individual strokes drawn wherever they could be seen; strokes are clearer in the white-filled examples of the Sign List.'},
 {'page': '76', 'what': 'Versos of Letters I and III are in retrograde columns (left to right); verso of Letter II in normal order.'},
 {'page': '77', 'what': 'Most signs have one to four strokes, some up to nine elements (E16). From the weight of ink and the overlap of elements under the microscope, signs appear normally drawn from top to bottom and, except right-to-left diagonals, from left to right. Number and order of strokes generally consistent for each sign; exceptions within one hand: N35, Z7, O29, Q3, V23.'},
 {'page': '77', 'what': 'Brush dips: on average 21-22 strokes per dip (counted in Appendix B).'},
 {'page': '193', 'what': 'Sign List: forms taken directly from the facsimiles of pls. 27-57, reproduced in outline so that the arrangement of overlapping strokes can be seen; most typical form first; column/line given in parentheses; 1:1 except a few at 75%.'},
 {'page': '227', 'what': 'Brush Usage: strokes per brush dip by column, with the text written by each dip; stroke counts, no order inside signs.'},
]


def centroids(svg: str):
    out = []
    for d in re.findall(r'<path\b[^>]*?\sd="([^"]+)"', svg, flags=re.S):
        g, _ = path_polygon(d)
        if g is None or g.is_empty:
            continue
        c = g.centroid; minx, miny, maxx, maxy = g.bounds
        out.append({'cx': c.x, 'cy': c.y, 'top': miny})
    return out


def cmp(a, b, size):
    """later b vs earlier a: (+1 lower / -1 higher / 0 tie, +1 right / -1 left / 0 tie)"""
    dy, dx = b['cy'] - a['cy'], b['cx'] - a['cx']
    v = 0 if abs(dy) < TIE * size else (1 if dy > 0 else -1)
    h = 0 if abs(dx) < TIE * size else (1 if dx > 0 else -1)
    return v, h


def binom_two_sided(k, n):
    if n == 0:
        return None
    m = min(k, n - k)
    return min(1.0, 2 * sum(comb(n, i) for i in range(m + 1)) / 2 ** n)


def tally(rows, key):
    t = {'lower': 0, 'higher': 0, 'vtie': 0, 'right': 0, 'left': 0, 'htie': 0}
    for r in rows:
        for v, h in r[key]:
            t['lower' if v > 0 else 'higher' if v < 0 else 'vtie'] += 1
            t['right' if h > 0 else 'left' if h < 0 else 'htie'] += 1
    t['n'] = sum(len(r[key]) for r in rows)
    t['pLower'] = binom_two_sided(t['lower'], t['lower'] + t['higher'])
    t['pRight'] = binom_two_sided(t['right'], t['right'] + t['left'])
    return t


def analyse(rec):
    svg = (CACHE / 'svg' / f"{rec['ht']}.svg").read_text(encoding='utf8')
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    size = max(vb[2], vb[3])
    S = centroids(svg)
    fl = [cmp(S[0], S[-1], size)]
    pairs = [cmp(S[i], S[j], size) for i, j in combinations(range(len(S)), 2)]
    adj = [cmp(S[i], S[i + 1], size) for i in range(len(S) - 1)]
    tops = [s['top'] for s in S]
    v, h = fl[0]
    if (v > 0 or h > 0) and not (v < 0 or h < 0):
        rule = 'agrees'          # no axis against the rule, at least one with it
    elif (v < 0 or h < 0) and not (v > 0 or h > 0):
        rule = 'contradicts'     # no axis with the rule, at least one against it
    elif v == 0 and h == 0:
        rule = 'tie'
    else:
        rule = 'mixed'           # one axis with the rule, the other against it
    return {'ht': rec['ht'], 'mdc': rec['mdc'], 'outlines': len(S), 'firstLast': fl, 'pairs': pairs, 'adjacent': adj,
            'firstLastRule': rule, 'fileEqualsTopOrder': tops == sorted(tops), 'chanceTopOrder': 1 / factorial(len(S)),
            'orderFixedByOverlap': rec.get('orderFixedByOverlap'), 'overlapPairs': len(rec['overlapPairs'])}


def summarise(rows):
    fl = tally(rows, 'firstLast')
    rules = {k: sum(1 for r in rows if r['firstLastRule'] == k) for k in ('agrees', 'mixed', 'contradicts', 'tie')}
    return {'n': len(rows), 'firstLast': fl, 'firstLastRule': rules,
            'pairs': tally(rows, 'pairs'), 'adjacent': tally(rows, 'adjacent'),
            'fileEqualsTopOrder': sum(r['fileEqualsTopOrder'] for r in rows),
            'fileEqualsTopOrderChance': round(sum(r['chanceTopOrder'] for r in rows), 2),
            'outlinesHistogram': {str(k): sum(1 for r in rows if r['outlines'] == k) for k in sorted({r['outlines'] for r in rows})}}


def main():
    D = json.load(open(ROOT / 'data/hieratic-strokes.json', encoding='utf8'))
    view = [r for r in D['records'] if r.get('kept') and r.get('outlineView')]
    allen = [r for r in view if r['creator'] == 'James P. Allen']
    other = [r for r in view if r['creator'] != 'James P. Allen']
    assert len(allen) == len(PRINT) == 45, (len(allen), len(PRINT))
    rows_a = [analyse(r) for r in allen]
    rows_o = [analyse(r) for r in other]
    recs = []
    for r, a in zip(allen, rows_a):
        sign = json.load(open(CACHE / 'signs' / f"{r['ht']}.json", encoding='utf8'))[0]
        det = {i['key']: i['values'] for g in sign['details'] for i in g['items']}
        acc = r['text'].split(', ')[-1]
        doc = DOC[acc]; col = det['col'][0]; side = det['roVo'][0]
        ref = f'vo. {col}' if side == 'verso' else col
        entry, page, refs = PRINT[r['ht']]
        recs.append({'ht': r['ht'], 'mdc': r['mdc'], 'mma': acc, 'doc': doc, 'side': side, 'col': col, 'ref': ref,
                     'writingDirection': r['writingDirection'], 'facsimileOrigin': det.get('facsimileHerkunft', [''])[0],
                     'allenEntry': entry, 'allenPage': page, 'allenRefs': refs, 'printed': ref in refs,
                     'outlines': a['outlines'], 'overlapPairs': a['overlapPairs'], 'orderFixedByOverlap': a['orderFixedByOverlap'],
                     'firstLastRule': a['firstLastRule'], 'fileEqualsTopOrder': a['fileEqualsTopOrder']})
    # repeated signs: does the number of outlines agree (Allen p. 77: number and order generally consistent)?
    by = {}
    for x in recs:
        by.setdefault(x['mdc'], []).append(x['outlines'])
    repeats = {k: v for k, v in by.items() if len(v) > 1}
    verso_dirs = sorted({x['writingDirection'] for x in recs if x['side'] == 'verso'})
    out = {
        'generated_by': 'tools/heqanakht_print.py',
        'read': '2026-12-09',
        'allen2002': {'citation': 'Allen, J. P. 2002. The Heqanakht Papyri. Publications of the Metropolitan Museum of Art Egyptian Expedition 27. New York: The Metropolitan Museum of Art.',
                      'copy': 'Met Libraries digital collection p15324coll10/id/177421 (copyrighted), PDF 386 pages, downloaded 9 Dec 2026',
                      'pdfOffset': 'printed page = pdf page - 19 (checked on pp. 76, 77, 193, 227)',
                      'signListPages': '193-226 (pdf 212-245): individual signs 193-217, ligatures 217-222, numerals 222-226',
                      'scanResolution': 'sign-list page images are about 96 ppi in the PDF (795 x 1275 px on p. 193)',
                      'printsStrokeOrder': False,
                      'printsStrokeOrderNote': 'no stroke numbers, arrows or written per-sign order on any of the 34 sign-list pages; the only statements on order are general (p. 77)',
                      'statements': ALLEN},
        'akuProvenance': 'AKU project page (aku.uni-mainz.de, tab Kooperierende, read 9 Dec 2026): James P. Allen, Brown University: Digitale Faksimiles (Vektorgrafiken) der Heqanacht-Papyri (Allen 2002). AKU records: facsimile creator James P. Allen, origin Kooperationspartner.',
        'method': {'tie': TIE, 'centroid': 'shapely area centroid of each <path>', 'y': 'SVG y grows downward (lower = larger y)',
                   'rule': 'Allen p. 77 read as stroke order: a later stroke lower (top to bottom) and further right (left to right)',
                   'printed': 'a form from the same document and column is printed in the sign list (same column, not necessarily the same token)'},
        'allen': summarise(rows_a),
        'other': summarise(rows_o),
        'printedCount': sum(x['printed'] for x in recs),
        'printedPages': sorted({x['allenPage'] for x in recs}),
        'repeats': repeats,
        'versoDirections': verso_dirs,
        'records': recs,
    }
    recs_out = out.pop('records')
    txt = json.dumps(out, ensure_ascii=False, indent=1)[:-2]
    txt += ',\n "records": [\n' + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in recs_out) + '\n ]\n}\n'
    (ROOT / 'data/heqanakht-print.json').write_text(txt, encoding='utf8')
    a = out['allen']
    print('allen', json.dumps({k: a[k] for k in ('n', 'firstLast', 'firstLastRule', 'fileEqualsTopOrder', 'fileEqualsTopOrderChance')}))
    print('allen pairs', a['pairs']); print('allen adjacent', a['adjacent'])
    o = out['other']
    print('other', o['n'], o['firstLast'], o['firstLastRule'], o['pairs'], o['fileEqualsTopOrder'], o['fileEqualsTopOrderChance'])
    print('printed', out['printedCount'], 'repeats', repeats, 'verso', verso_dirs)


if __name__ == '__main__':
    main()
