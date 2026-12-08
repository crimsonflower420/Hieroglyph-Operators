#!/usr/bin/env python3
"""Quadrat boundaries against word boundaries on more stelae (backlog #10): BM EA 614, 567, 562, 101, 574 (574 has no stated orientation: whole-text rate only).

Inputs
  data/second-text-lines.json   HieroJax line strings with the orientation (row / col) the HieroJax page
                                or the British Museum record states (tools/second_text.py).
  data/<key>-tla-words.json     TLA word division from AES (S. D. Schweitzer, CC BY-SA 4.0), made by `--fetch`
                                from the AES file at the commit pinned in tools/quadrat_word_align.py.
Output
  data/boundaries-more.json     counts, line map, per-quadrat table (page `boundaries-more`).

Differences from tools/quadrat_word_align.py (which needs one TLA line label per HieroJax line)
  * The TLA line labels of these texts do not map one to one to HieroJax lines (a TLA label can be
    split in two, EA 101 uses register labels such as [A.1]). The map is computed, not assumed:
    a monotone dynamic programme over (TLA labels, HieroJax lines) that lets one HieroJax line take
    1-3 consecutive TLA labels, and lets either side be skipped. Cost = sign edit distance
    (quadrat_word_align.align). A skip costs the number of signs skipped. The result is reported
    line by line with exact-match counts; lines whose alignment is poor are excluded, not repaired.
  * Cartouches (enclosures) are groups of their own: the enclosure is not a quadrat, and the
    quadrats inside it are classified on their own. A cartouche holding signs of 2+ tokens is
    counted separately (a name is written as one unit).
Counting follows quadrat_word_align: INSIDE / ACROSS / OPEN; the unit is the TLA token, or the word
(token + following suffix pronoun). A quadrat = a group with an operator node outside enclosures,
or an operator node inside a cartouche.
Orientation test (rows vs columns): exact permutation of the row/column labels over the lines of
each text with a stated orientation (lines are the units), statistic = ACROSS share in columns
minus in rows; pooled test = sum over texts, 200,000 permutations within texts. EA 581 and EA 162
are re-read from data/quadrat-word.json for the comparison. A count is not a rule.
"""
from __future__ import annotations
import argparse, hashlib, itertools, json, random, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from quadrat_word_align import align, classify, token_signs, fetch, AES_COMMIT, WILD  # noqa: E402
from second_text import EncParser, nodes, count_enc  # noqa: E402
from quadrat_census import leaves  # noqa: E402

TEXTS = [
    {'key': 'ea614', 'tla': 'GLCG5C5XVNA3PMRCGRE5WK2Y5Y', 'label': 'BM EA 614 (Tjetji)'},
    {'key': 'ea567', 'tla': 'FSMWDOZPEZHRZKFQAD7IKXPGPU', 'label': 'BM EA 567 (Amenemhat)'},
    {'key': 'ea562', 'tla': 'TWJLZ7UEV5BX3FGMNX7VBQFNH4', 'label': 'BM EA 562 (Intef)'},
    {'key': 'ea101', 'tla': 'VH26IO57S5AYZEZKTIW4F2FE4Q', 'label': 'BM EA 101 (Nebipusenusret)'},
    {'key': 'ea574', 'tla': '2GXUSFOY5VCF7ELOBFKJUN3US4', 'label': 'BM EA 574 (Mentuhotep?)'},
]
MAXK = 3
MIN_EXACT = 0.6   # a mapped line is used only if >= 60% of its Nederhof signs match a TLA sign exactly


def fetch_574(path):
    import re, urllib.request
    from second_text import RAW, COMMIT
    url = RAW.format(c=COMMIT, p='BritishMuseumEA574')
    page = urllib.request.urlopen(url).read().decode('utf8')
    body = page[page.find('<body>'):page.find('<h2>Links')]
    sec = note = lab = None; lines = []
    for m in re.finditer(r'<h3>(.*?)</h3>|(?:^|\n)\((?!\d)([^)\n]*)\)\s*\n|<span class="lineno">\(([^)<]*)\)</span>\s*(?=<span class="hierojax")|<span class="hierojax"[^>]*>(.*?)</span>', body, re.S):
        if m.group(1) is not None: sec, note = m.group(1), None; continue
        if m.group(2) is not None: note = m.group(2); continue
        if m.group(3) is not None: lab = m.group(3); continue
        lines.append({'n': len(lines) + 1, 'section': sec, 'note': note, 'label': lab, 'orientation': None, 'unicode': m.group(4).strip()}); lab = None
    out = {'key': 'ea574', 'label': 'BM EA 574', 'raw': url, 'lines': lines,
           'source': 'Nederhof, M.-J. HieroJax BritishMuseumEA574 at commit ' + COMMIT + ' (GPL-3.0). No orientation stated (excluded from the row/column test).'}
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')


def line_map(A_lines, B_labels):
    """A_lines: list of sign lists (HieroJax). B_labels: list of (label, [(sign, tok)]).
    Monotone DP. Returns list of (hj_index, [label indices]) for matched lines."""
    n, m = len(A_lines), len(B_labels)
    INF = float('inf')
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    P = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    cache = {}
    def cost(j, i, k):
        key = (j, i, k)
        if key not in cache:
            B = [x for t in range(i, i + k) for x in B_labels[t][1]]
            cache[key] = align(A_lines[j], B)[3]
        return cache[key]
    for j in range(n + 1):
        for i in range(m + 1):
            if D[j][i] == INF: continue
            if j < n and D[j][i] + len(A_lines[j]) < D[j + 1][i]:
                D[j + 1][i] = D[j][i] + len(A_lines[j]); P[j + 1][i] = ('hjskip', j, i)
            if i < m and D[j][i] + len(B_labels[i][1]) < D[j][i + 1]:
                D[j][i + 1] = D[j][i] + len(B_labels[i][1]); P[j][i + 1] = ('tlaskip', j, i)
            if j < n:
                for k in range(1, MAXK + 1):
                    if i + k > m: break
                    c = D[j][i] + cost(j, i, k)
                    if c < D[j + 1][i + k]:
                        D[j + 1][i + k] = c; P[j + 1][i + k] = ('match', j, i, k)
    j, i, out = n, m, []
    while (j, i) != (0, 0):
        p = P[j][i]
        if p[0] == 'match': out.append((p[1], list(range(p[2], p[2] + p[3])))); j, i = p[1], p[2]
        elif p[0] == 'hjskip': j, i = p[1], p[2]
        else: j, i = p[1], p[2]
    out.reverse()
    return out, D[n][m]


def analyse(T, LT, W, keep=None):
    """keep: optional dict; if given, receives the per-quadrat groups, tokens and word map (tools/crossing_rate.py)."""
    toks = []
    for s in W['sentences']:
        for t in s['token']:
            if 'lineCount' not in t: continue            # [...] placeholder, no line
            sig, how = token_signs(t)
            toks.append({'i': len(toks), 'sent': s['id'], 'tlaLine': t['lineCount'], 'tr': t['written_form'],
                         'pos': t.get('pos'), 'signs': sig, 'how': how})
    word_of, wid = [], -1
    for t in toks:
        if not (t['tr'].startswith('=') and wid >= 0 and toks[t['i'] - 1]['sent'] == t['sent']): wid += 1
        word_of.append(wid)
    labels = list(dict.fromkeys(t['tlaLine'] for t in toks))
    B_labels = [(lab, [(c, t['i']) for t in toks if t['tlaLine'] == lab for c in t['signs']]) for lab in labels]

    frags, A_lines = [], []
    for ln in LT['lines']:
        frag = EncParser(ln['unicode']).fragment()
        frags.append(frag)
        A_lines.append([chr(x['sign']) for g in frag for x in leaves(g)])
    mp, total = line_map(A_lines, B_labels)

    groups, per_line, used = [], [], set()
    for j, idx in mp:
        ln, frag, A = LT['lines'][j], frags[j], A_lines[j]
        B = [x for i in idx for x in B_labels[i][1]]
        if not A or not B: continue
        lab, ex, ops, cost, moved = align(A, B)
        exact = sum(ex)
        ok = exact / len(A) >= MIN_EXACT
        per_line.append({'n': ln['n'], 'label': ln['label'], 'section': ln['section'], 'orientation': ln['orientation'],
                         'tlaLabels': [B_labels[i][0] for i in idx], 'nederhofSigns': len(A), 'tlaSigns': len(B),
                         'exact': exact, 'cost': cost, 'used': ok})
        if not ok: continue
        k = 0
        for g in frag:
            gl = leaves(g); gn = nodes(g)
            main_ops = [o for o, inside in gn if not inside]
            inner_ops = [o for o, inside in gn if inside]
            ls = lab[k:k + len(gl)]; ee = ex[k:k + len(gl)]; k += len(gl)
            kind = 'quadrat' if main_ops else ('enclosure' if count_enc(g) else 'lone')
            if kind == 'enclosure' and inner_ops: kind = 'enclosure'
            groups.append({'n': ln['n'], 'orientation': ln['orientation'], 'kind': kind, 'labels': ls, 'exact': ee,
                           'innerNodes': len(inner_ops)})
    def census(key):
        res = {'quadrat': Counter(), 'enclosure': Counter(), 'lone': Counter()}
        by_or, by_line = {}, {}
        for g in groups:
            c = classify([None if x is None else key(x) for x in g['labels']])
            res[g['kind']][c] += 1
            if g['kind'] == 'quadrat':
                by_or.setdefault(g['orientation'], Counter())[c] += 1
                by_line.setdefault(g['n'], Counter())[c] += 1
        return {'quadrat': dict(res['quadrat']), 'enclosure': dict(res['enclosure']), 'lone': dict(res['lone']),
                'byOrientation': {str(k): dict(v) for k, v in by_or.items()},
                'byLine': {n: dict(c) for n, c in by_line.items()}}
    tok_c, word_c = census(lambda i: i), census(lambda i: word_of[i])
    if keep is not None: keep.update(groups=groups, toks=toks, word_of=word_of, map=mp)
    return {'key': T['key'], 'label': T['label'], 'tla': T['tla'], 'tlaTokens': len(toks), 'tlaTokensWithSigns': sum(1 for t in toks if t['signs']),
            'tlaLabels': len(labels), 'hierojaxLines': len(LT['lines']), 'lineMapCost': total,
            'lines': per_line, 'linesUsed': sum(p['used'] for p in per_line),
            'quadratsInUsedLines': sum(1 for g in groups if g['kind'] == 'quadrat'),
            'token': tok_c, 'word': word_c}


def stat(rows):
    """rows: list of (orientation, across, inside) per line -> col share - row share (across/(across+inside))."""
    def sh(o):
        a = sum(r[1] for r in rows if r[0] == o); n = sum(r[1] + r[2] for r in rows if r[0] == o)
        return a / n if n else None
    r, c = sh('row'), sh('col')
    return None if r is None or c is None else c - r


def perm_pooled(texts, iters=200000, seed=1):
    """texts: list of line lists [(orientation, across, inside)]. Within-text permutation of orientation labels."""
    rnd = random.Random(seed)
    def pooled(ts):
        return sum(stat(t) or 0 for t in ts)
    obs = pooled(texts)
    ge = 0
    for _ in range(iters):
        ts = []
        for t in texts:
            o = [r[0] for r in t]; rnd.shuffle(o)
            ts.append([(oo, r[1], r[2]) for oo, r in zip(o, t)])
        if pooled(ts) >= obs - 1e-12: ge += 1
    return obs, (ge + 1) / (iters + 1)


def perm_exact(t):
    o = [r[0] for r in t]
    idx = list(range(len(t)))
    ncol = o.count('col')
    obs = stat(t); ge = tot = 0
    if ncol in (0, len(t)): return obs, None, 0
    for cols in itertools.combinations(idx, ncol):
        s = set(cols)
        s_ = stat([('col' if i in s else 'row', t[i][1], t[i][2]) for i in idx])
        tot += 1
        if s_ is not None and s_ >= obs - 1e-12: ge += 1
    return obs, ge / tot, tot


def ea581_lines():
    qw = json.load(open(ROOT / 'data/quadrat-word.json', encoding='utf8'))
    t = next(x for x in qw['texts'] if x['key'] == 'ea581')
    dirs = {l['line']: {'hrl': 'row', 'vrl': 'col'}[l['direction']] for l in json.load(open(ROOT / 'data/ea581-lines.json', encoding='utf8'))['lines']}
    per = {}
    for r in t['quadratRows']:
        c = per.setdefault(r['line'], [dirs[r['line']], 0, 0])
        if r['class'] == 'across': c[1] += 1
        elif r['class'] == 'inside': c[2] += 1
    return [tuple(v) for v in per.values()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fetch', action='store_true')
    ap.add_argument('--cache', default='/tmp/aes/_aes_sawlit.json')
    ap.add_argument('--perms', type=int, default=200000)
    a = ap.parse_args()
    LT = {t['key']: t for t in json.load(open(ROOT / 'data/second-text-lines.json', encoding='utf8'))['texts']}
    f574 = ROOT / 'data/ea574-lines.json'          # EA 574 is not in second-text-lines.json (no orientation stated)
    if a.fetch or not f574.exists(): fetch_574(f574)
    LT['ea574'] = json.load(open(f574, encoding='utf8'))
    res = []
    for T in TEXTS:
        f = ROOT / f'data/{T["key"]}-tla-words.json'
        if a.fetch or not f.exists(): fetch(Path(a.cache), T)
        W = json.load(open(f, encoding='utf8'))
        r = analyse(T, LT[T['key']], W); res.append(r)
        print(T['key'], 'lines mapped', len(r['lines']), 'used', r['linesUsed'], 'quadrats', r['quadratsInUsedLines'],
              'token', r['token']['quadrat'], r['token']['byOrientation'])
        print('        word', r['word']['quadrat'], r['word']['byOrientation'])
    # orientation tests, token and word units
    tests = {}
    for unit in ('token', 'word'):
        per = {}
        for r in res:
            rows = []
            for n, c in r[unit]['byLine'].items():
                o = next(p['orientation'] for p in r['lines'] if p['n'] == int(n))
                if o: rows.append((o, c.get('across', 0), c.get('inside', 0)))
            per[r['key']] = rows
        t = {}
        for k, rows in per.items():
            obs, p, tot = perm_exact(rows)
            t[k] = {'lines': len(rows), 'colLines': sum(1 for x in rows if x[0] == 'col'), 'diff': obs, 'pExact': p, 'splits': tot,
                    'row': [sum(x[1] for x in rows if x[0] == 'row'), sum(x[1] + x[2] for x in rows if x[0] == 'row')],
                    'col': [sum(x[1] for x in rows if x[0] == 'col'), sum(x[1] + x[2] for x in rows if x[0] == 'col')]}
        if unit == 'token':   # EA 581 baseline from data/quadrat-word.json (token unit only is stored per quadrat)
            per['ea581'] = ea581_lines()
            obs, p, tot = perm_exact(per['ea581'])
            rows = per['ea581']
            t['ea581'] = {'lines': len(rows), 'colLines': sum(1 for x in rows if x[0] == 'col'), 'diff': obs, 'pExact': p, 'splits': tot,
                          'row': [sum(x[1] for x in rows if x[0] == 'row'), sum(x[1] + x[2] for x in rows if x[0] == 'row')],
                          'col': [sum(x[1] for x in rows if x[0] == 'col'), sum(x[1] + x[2] for x in rows if x[0] == 'col')]}
        both = {k: rows for k, rows in per.items() if {x[0] for x in rows} == {'row', 'col'}}
        obs, p = perm_pooled(list(both.values()), a.perms)
        t['pooled'] = {'texts': list(both), 'sumDiff': obs, 'p': p, 'perms': a.perms}
        tests[unit] = t
        print(unit, json.dumps(t))
    out = {'method': __doc__, 'aes': {'commit': AES_COMMIT}, 'texts': res, 'tests': tests}
    (ROOT / 'data/boundaries-more.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')

if __name__ == '__main__':
    main()
