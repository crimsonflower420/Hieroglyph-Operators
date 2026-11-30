#!/usr/bin/env python3
"""Determinatives as closure operators (backlog #7): where CLOSE sits in the 26 Rahman derivations,
and how many Intef (BM EA 581) words end in a determinative.

Inputs (all in this repository)
  data/derivations/rahman.drv    26 two-layer derivations (layer B CLOSE = word + determinative)
  data/ea581-tla-words.json      TLA word division of EA 581 (AES, CC BY-SA 4.0): 277 tokens with Gardiner codes
  data/ea581-lines.json          Nederhof's quadrat encoding of EA 581 (HieroJax, GPL-3.0)
Output
  data/determinatives.json

Definitions
  closed word   the first daughter of a CLOSE node in layer B (the second daughter is the determinative, marked _H).
  arity of the closed word, three counts, never mixed:
    rootArity   the number of daughters of the closed word's root node in layer B. CLOSE itself is binary by the
                standard (v1 section 1), so this is the only variable arity. It depends on how the tree is written:
                SPELLk always has k daughters, INFL2 hides the signs below it.
    signs       the number of signs (leaves) under the closed word.
    heightB     the height of the closed word (arity >= 2 operator nodes on the longest path; depth_compare.py rule).
  CLOSE adds one level to a derivation's layer-B height when hB(tree) > hB(tree with every CLOSE replaced by its
  closed daughter).
Intef (layer B is OPEN for running text, backlog 9), so only sign counts exist:
  base          the signs before the determinative(s) of a token.
  determinative the final run of signs (number strokes Z1-Z5A and the numeral '2' dropped) that belong to DETSET,
                the signs whose determinative use is stated in Gardiner 1957's sign list (pages below, each read on
                the page image), with guards: the first sign of a token is never counted (it is the base, e.g. G37 in
                nds 'small', where the sign list calls it an abbreviation); also not on a pronoun token (A1, B1 are also suffix pronouns), and O1 not
                on pr / pr-nswt (there O1 is the word itself). A token needs at least one sign before the run.
                This is a LOWER bound: signs with determinative uses not checked here are not counted.
                US248Y1VARB is a JSesh user variant (user 248, variant B) of Y1 by the JSesh naming rule; it is
                counted separately, as an upper-bound band.
A count is not a rule. Every tree is HYPOTHESIS (notation v1); nothing here is a syntactic claim.
"""
import json, re, sys, html
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import derivations as DV
import depth_compare as DC
import quadrat_word_align as QW
from quadrat_census import Parser, leaves, to_unicode

# Gardiner 1957 sign list: printed page, read on the page image (pdf page = printed + 36), and what the entry says.
GARDINER = {
 'A1':  (442, "Ideo. 'man'; det. man's relationships or occupations; also 'I', 'me' (a pronoun use)"),
 'A2':  (442, "Det. eat, drink, speak, think, feel (ex. mri 'love')"),
 'A19': (444, "Ideo. or det. old; det. old, lean"),
 'A40': (446, "Det. god (exx. Ptah, Mont); ideo. or det. 'I' when a god is speaking"),
 'B1':  (448, "Det. female, goddess, woman's relationships; as suffix 1st pers. sing. 'my' (fem.) from Dyn. XIX"),
 'D19': (452, "Ideo. or det. nose; det. smell (ex. sn 'smell'), face, joy"),
 'D54': (457, "Ideo. in iw 'come'; det. movement (exx. 'go', 'approach')"),
 'G37': (471, "Det. small, narrow; bad, defective (exx. nds 'small', bin 'bad')"),
 'H8':  (474, "Det. in swht 'egg'"),
 'N17': (487, "Use as last (N16); N16: det. land, in dt 'estate', whence also in dt 'eternity'"),
 'N25': (488, "Ideo. or det. hill-country, foreign land; det. desert (ex. smt 'desert')"),
 'O1':  (492, "Ideo. pr 'house'; det. house, building (exx. 'room'); also in st 'seat'"),
 'O49': (498, "Ideo. niwt 'village'; det. village, town (ex. Wist 'Thebes')"),
 'P1':  (498, "Det. boat, ship (ex. dpt 'ship'); sail, travel by water"),
 'W3':  (527, "Det. feast (ḥb); see data/resolutions.json"),
 'Y1':  (533, "Det. writing and things written; also abstract notions (ex. rḫ 'know')"),
}
DETSET = {'A1', 'A40', 'B1', 'D19', 'D54', 'G37', 'N25', 'O49', 'O1'}
Y1VAR = 'US248Y1VARB'
STROKES = {'Z1', 'Z2', 'Z2A', 'Z3', 'Z4', 'Z5', 'Z5A', '2'}
NOT_DET_O1 = {'pr', 'pr-nswt'}

# ---------------------------------------------------------------- Part A: the 26 derivations
def collapse(t):
    """Layer B with every CLOSE replaced by its closed daughter."""
    if 'id' in t: return t
    if t['op'] == 'CLOSE': return collapse(t['kids'][0])
    return {'op': t['op'], 'kids': [collapse(k) for k in t['kids']]}

def find_close(t, up, acc):
    if 'id' in t: return
    if t['op'] == 'CLOSE': acc.append((t, list(up)))
    for k in t['kids']: find_close(k, up + [DV.op_base(t['op'])], acc)

def part_a():
    ds = DV.load(ROOT / 'data/derivations/rahman.drv')
    assert not any(d['errors'] for d in ds)
    rows, noclose = [], []
    for d in ds:
        B = d['B_tree']
        if B is None: noclose.append({'id': d['id'], 'why': 'layer B OPEN'}); continue
        acc = []; find_close(B, [], acc)
        if not acc: noclose.append({'id': d['id'], 'why': 'no CLOSE'}); continue
        sg = {s['id']: s for s in d['signs_list']}
        qs, line = DC.quadrat_units(d['A_tree'])
        for node, up in acc:
            cl, det = node['kids']
            assert 'id' in det and det['role'] == 'DET'
            cl_ids = DV.yield_ids(cl)
            unit = next(q for q in qs if det['id'] in DV.yield_ids(q))
            uids = DV.yield_ids(unit)
            qof = {l: i for i, q in enumerate(qs) for l in DV.yield_ids(q)}
            B2 = collapse(B)
            rd = [x for x in d['read_list'] if x in cl_ids + [det['id']]]
            rows.append({
                'id': d['id'], 'title.en': d['title.en'], 'cat': d['cat'], 'det': sg[det['id']]['code'],
                'detGlyph': sg[det['id']]['glyph'], 'closed': DV.bracket(cl), 'closeContext': up[-1] if up else 'root',
                'rootOp': DV.op_base(cl['op']) if 'op' in cl else 'LEAF', 'rootArity': len(cl['kids']) if 'kids' in cl else 0,
                'signs': len(cl_ids), 'heightB': DC.h(cl), 'hBtotal': DC.h(B), 'hBwithoutClose': DC.h(B2),
                'closeAddsLevel': DC.h(B) > DC.h(B2),
                'detAlone': uids == [det['id']], 'detWithBase': any(u in cl_ids for u in uids if u != det['id']),
                'baseQuadrats': len({qof[l] for l in cl_ids}), 'detLastInRead': rd[-1] == det['id'],
                'reorder': d['reorder'], 'status': d['status'][:60]})
    return rows, noclose

# ---------------------------------------------------------------- Part B: Intef (EA 581)
def tokens_and_groups():
    """The same token list and sign groups as quadrat_word_align.analyse (EA 581): per Nederhof sign, the token index."""
    W = json.load(open(ROOT / 'data/ea581-tla-words.json', encoding='utf8'))
    E = json.load(open(ROOT / 'data/ea581-lines.json', encoding='utf8'))
    labels = list(dict.fromkeys(t['lineCount'] for s in W['sentences'] for t in s['token']))
    assert len(labels) == len(E['lines'])
    line_of = {lab: E['lines'][k]['line'] for k, lab in enumerate(labels)}
    toks = []
    for s in W['sentences']:
        for t in s['token']:
            sig, how = QW.token_signs(t)
            codes = [c for c in re.split(r'[-:*&\s()]+', t['hiero']) if c] if t.get('hiero') else []
            toks.append({'i': len(toks), 'line': line_of[t['lineCount']], 'tr': t['written_form'], 'pos': t.get('pos'),
                         'gloss': t.get('cotext_translation'), 'signs': sig, 'codes': codes})
    groups = []
    for ln in E['lines']:
        L = ln['line']
        frag = Parser(ln['unicode']).fragment()
        A, gidx, start = [], [], len(groups)
        for k, g in enumerate(frag, 1):
            gl = [chr(x['sign']) for x in leaves(g)]
            groups.append({'line': L, 'pos': k, 'signs': gl})
            for c in gl: A.append(c); gidx.append(len(groups) - 1)
        B = [(c, t['i']) for t in toks if t['line'] == L for c in t['signs']]
        lab, ex, ops, cost, moved = QW.align(A, B)
        for g in range(start, len(groups)):
            groups[g]['labels'] = [lab[x] for x in range(len(A)) if gidx[x] == g]
    return toks, groups

def det_run(codes, pos, tr):
    """Return (base, dets, strokes) for a token's Gardiner codes, or None."""
    c = list(codes)
    strokes = []
    while len(c) > 1 and c[-1] in STROKES: strokes.insert(0, c.pop())
    ok = lambda s: ((s in DETSET) and not (s in ('A1', 'B1') and pos == 'pronoun')
                    and not (s == 'O1' and tr in NOT_DET_O1))
    n = 0
    while len(c) - n > 1 and (ok(c[-1 - n]) or c[-1 - n] == Y1VAR): n += 1
    if not n: return None
    run = c[len(c) - n:]
    return c[:len(c) - n], run, strokes

def part_b():
    toks, groups = tokens_and_groups()
    sign_pos = []                      # (group, index in group) per stream position with its label
    stream = [(gi, si, lab) for gi, g in enumerate(groups) for si, lab in enumerate(g['labels'])]
    by_tok = {}
    for gi, si, lab in stream:
        if lab is not None: by_tok.setdefault(lab, []).append((gi, si))
    written = [t for t in toks if t['codes']]
    multi = [t for t in written if len([c for c in t['codes'] if c not in STROKES]) >= 2]
    rows, final_other = [], Counter()
    for t in written:
        r = det_run(t['codes'], t['pos'], t['tr'])
        if r is None:
            c = [x for x in t['codes']]
            while len(c) > 1 and c[-1] in STROKES: c.pop()
            final_other[c[-1]] += 1
            continue
        base, run, strokes = r
        y1 = Y1VAR in run
        # layout: where is the last determinative sign?
        pl = by_tok.get(t['i'], [])
        det_char = QW.gardiner_to_char(run[-1]) if run[-1] != Y1VAR else None
        place = 'OPEN'
        if det_char:
            cand = [(gi, si) for gi, si in pl if groups[gi]['signs'][si] == det_char]
            if cand:
                gi, si = cand[-1]
                labs = groups[gi]['labels']
                if len(labs) == 1: place = 'alone'
                elif any(l == t['i'] for k, l in enumerate(labs) if k != si): place = 'with its own base'
                elif all(l is not None for l in labs): place = 'with other words only'
                else: place = 'OPEN'
        rows.append({'i': t['i'], 'line': t['line'], 'tr': t['tr'], 'pos': t['pos'], 'gloss': t['gloss'],
                     'codes': '-'.join(t['codes']), 'base': len(base), 'baseCodes': '-'.join(base), 'dets': '-'.join(run),
                     'nDets': len(run), 'strokesAfter': '-'.join(strokes), 'y1variant': y1, 'detPlace': place,
                     'groupsTouched': len({gi for gi, si in pl})})
    return toks, written, multi, rows, final_other

def dist(vals): return {str(k): v for k, v in sorted(Counter(vals).items())}
def mean(v): return round(sum(v) / len(v), 2) if v else None

def main():
    arows, noclose = part_a()
    toks, written, multi, brows, final_other = part_b()
    strict = [r for r in brows if not r['y1variant']]
    ysens = [r for r in brows if r['y1variant']]
    closed_pos = {'preposition', 'pronoun', 'particle', 'adverb'}
    OPEN_POS = {'verb', 'substantive', 'adjective', 'entity_name', 'epitheton_title', 'unknown'}
    A = {
        'n': len(arows), 'derivations': len({r['id'] for r in arows}), 'withLayerB': 25,
        'noClose': noclose,
        'det': dist(r['det'] for r in arows),
        'rootArity': dist(r['rootArity'] for r in arows), 'signs': dist(r['signs'] for r in arows),
        'heightB': dist(r['heightB'] for r in arows), 'meanSigns': mean([r['signs'] for r in arows]),
        'meanRootArity': mean([r['rootArity'] for r in arows]),
        'rootOp': dist(r['rootOp'] for r in arows), 'context': dist(r['closeContext'] for r in arows),
        'closeAddsLevel': sum(r['closeAddsLevel'] for r in arows),
        'meanHBwithClose': mean([r['hBtotal'] for r in arows]), 'meanHBwithoutClose': mean([r['hBwithoutClose'] for r in arows]),
        'meanHBnoClose': mean([x['hB'] for x in json.load(open(ROOT / 'data/depth-compare.json'))['rahman']['rows']
                               if x['hB'] is not None and x['id'] not in {r['id'] for r in arows}]),
        'nNoCloseWithB': len([x for x in json.load(open(ROOT / 'data/depth-compare.json'))['rahman']['rows']
                              if x['hB'] is not None and x['id'] not in {r['id'] for r in arows}]),
        'detAlone': sum(r['detAlone'] for r in arows), 'detWithBase': sum(r['detWithBase'] for r in arows),
        'detLastInRead': sum(r['detLastInRead'] for r in arows),
        'baseInOneQuadrat': sum(r['baseQuadrats'] == 1 for r in arows),
        'rows': arows}
    comp = {'ids': [r['id'] for r in arows if r['closeContext'] == 'root']}
    B = {
        'tokens': len(toks), 'written': len(written), 'multiSign': len(multi),
        'strict': {'tokens': len(strict), 'ofWritten': round(100 * len(strict) / len(written), 1),
                   'ofMulti': round(100 * len(strict) / len(multi), 1)},
        'withY1var': {'tokens': len(brows), 'ofWritten': round(100 * len(brows) / len(written), 1),
                      'ofMulti': round(100 * len(brows) / len(multi), 1), 'y1only': len(ysens)},
        'detSigns': dist(d for r in strict for d in r['dets'].split('-')),
        'y1varTokens': len(ysens), 'y1varPos': dist(r['pos'] for r in ysens),
        'base': dist(r['base'] for r in strict), 'meanBase': mean([r['base'] for r in strict]),
        'baseY1': dist(r['base'] for r in ysens), 'meanBaseY1': mean([r['base'] for r in ysens]),
        'nDets': dist(r['nDets'] for r in brows),
        'pos': dist(r['pos'] for r in strict), 'posAll': dist(r['pos'] for r in brows),
        'posWritten': dist(t['pos'] for t in written),
        'closedClassWithDet': sum(r['pos'] in closed_pos for r in brows),
        'closedClassWithDetWords': [r['tr'] for r in brows if r['pos'] in closed_pos],
        'openClassWritten': sum(t['pos'] in OPEN_POS for t in written),
        'openClassStrict': sum(r['pos'] in OPEN_POS for r in strict), 'openClassAll': sum(r['pos'] in OPEN_POS for r in brows),
        'closedClassWritten': sum(t['pos'] in closed_pos for t in written),
        'strokesAfter': dist(r['strokesAfter'] or '-' for r in brows),
        'detPlace': dist(r['detPlace'] for r in strict), 'detPlaceAll': dist(r['detPlace'] for r in brows),
        'finalOther': dict(final_other.most_common(14)),
        'rows': brows}
    out = {'generated_by': 'tools/determinatives.py', 'standard': 'SUBLEXICAL-DERIVATIONS-v1 (notation v1); every tree HYPOTHESIS',
           'definitions': __doc__.split('Definitions')[1].split('A count is not a rule')[0].strip(),
           'gardiner': {k: {'page': v[0], 'entry': v[1]} for k, v in GARDINER.items()},
           'detSet': sorted(DETSET), 'y1variant': Y1VAR, 'rahman': A, 'intef': B}
    (ROOT / 'data/determinatives.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    print('A', {k: v for k, v in A.items() if k not in ('rows', 'noClose')})
    print('B', {k: v for k, v in B.items() if k != 'rows'})
    for r in arows: print(r['id'], r['det'], r['closed'], r['closeContext'], r['rootArity'], r['signs'], r['heightB'], r['hBtotal'], r['hBwithoutClose'], r['detAlone'], r['detWithBase'], r['baseQuadrats'], r['detLastInRead'])
    for r in brows: print(r['tr'], r['pos'], r['codes'], r['base'], r['dets'], r['strokesAfter'], r['detPlace'])

if __name__ == '__main__':
    main()
