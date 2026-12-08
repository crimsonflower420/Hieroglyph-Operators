#!/usr/bin/env python3
"""Why the crossing rate differs between stelae (backlog #17).

Question: the share of quadrats that hold signs of two or more TLA tokens ("ACROSS") runs from 17%
(EA 162) to 36% (EA 614), while it does not differ between rows and columns (page `crossing`).
Do quadrat size, word type or the share of short function words account for the spread?

Inputs (all already in the repository; nothing is fetched)
  data/ea581-lines.json, data/ea162-lines.json  Nederhof's HieroJax lines (GPL-3.0), as in tools/quadrat_word_align.py
  data/second-text-lines.json, data/ea574-lines.json  HieroJax lines of EA 614, 567, 562, 101, 574 (commit da318801)
  data/<key>-tla-words.json   TLA word division via AES (S. D. Schweitzer, commit 35276d25, CC BY-SA 4.0)
The quadrats, the sign-to-token assignment and the INSIDE / ACROSS / OPEN class are recomputed with the
unchanged code of tools/quadrat_word_align.py (EA 581, EA 162: one TLA label per line) and
tools/boundaries_more.py (the other five: computed line map, lines with < 60% exact matches left out);
the script checks that its class counts equal data/quadrat-word.json and data/boundaries-more.json.
Output  data/crossing-rate.json  (page `crossing-rate`).

Per quadrat (OPEN quadrats left out, as on the crossing page)
  size      number of signs in the quadrat (Nederhof's group with an operator node), binned 2 / 3 / 4 / 5+.
  type      word type of the quadrat's anchor token = the token that owns most of the quadrat's signs
            (tie: the token of the first sign in the encoding's order). Read only from the TLA field `pos`
            of that token, except that the lemma IDs `lemmaID` 111510 (ḥtp-ḏi̯-nswt) and 850238 (pr.t-ḫrw),
            the two offering-formula lemmas in these texts, are typed "formula":
              name      pos = entity_name
              title     pos = epitheton_title (TLA sub-field epitheton: title, epith_god, epith_king)
              function  pos = preposition, pronoun or particle
              content   pos = substantive, verb, adjective, adverb, numeral, interjection
              other     pos = unknown or missing
  fw        share of function-word tokens (pos preposition / pronoun / particle) among the TLA tokens with
            signs that belong to the quadrat's line (the TLA labels mapped to that HieroJax line).
            A property of the line around the quadrat, not of the quadrat's own class.
  hasFw     the quadrat holds a sign of a function-word token (descriptive only: an ACROSS quadrat must
            hold two tokens, so this is partly the definition of ACROSS and is not used as a predictor).
Models (maximum likelihood logistic regression, IRLS in numpy, no penalty):
  null; S = stela (7 levels); C = size + type + fw; C+S. Stela deviance alone D_S = dev(null) - dev(S),
  stela deviance after the covariates D_S|C = dev(C) - dev(C+S) (6 df each). p values by permutation of the
  stela labels over whole lines (a line keeps its quadrats; the covariates stay with the quadrats),
  seed 20261208, 2,000 permutations. Lines, not quadrats, are the units because quadrats of one line are
  not independent.
  Standardised rate of a stela = mean predicted probability under C+S over all pooled quadrats with the
  stela set to that stela (marginal standardisation); also a direct standardisation by size alone.
  Within stelae: each predictor's deviance given the stela (S+x against S), p by permuting x within
  stela (size and type over quadrats, fw over lines), same seed, 2,000 permutations.
  Across stelae: Spearman rho between the 7 raw rates and stela means, exact p over 5,040 orders.
Robustness: the same with the word unit (token + following suffix pronoun) and with OPEN quadrats
counted as INSIDE.
A count is not a rule; one encoder (Nederhof) throughout.
"""
from __future__ import annotations
import itertools, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import quadrat_word_align as QWA  # noqa: E402
import boundaries_more as BM  # noqa: E402
from quadrat_word_align import classify  # noqa: E402

SEED = 20261208
NPERM = 2000
ORDER = ['ea162', 'ea101', 'ea567', 'ea562', 'ea581', 'ea574', 'ea614']
FUNC = {'preposition', 'pronoun', 'particle'}
CONTENT = {'substantive', 'verb', 'adjective', 'adverb', 'numeral', 'interjection'}
FORMULA = {'111510': 'ḥtp-ḏi̯-nswt', '850238': 'pr.t-ḫrw'}
TYPES = ['content', 'function', 'name', 'title', 'formula', 'other']
SIZES = ['2', '3', '4', '5+']


def wtype(t):
    if str(t.get('lemmaID')) in FORMULA: return 'formula'
    p = t.get('pos')
    if p == 'entity_name': return 'name'
    if p == 'epitheton_title': return 'title'
    if p in FUNC: return 'function'
    if p in CONTENT: return 'content'
    return 'other'


def sbin(n): return '5+' if n >= 5 else str(n)


def quadrat_rows(key, groups, raw, word_of, line_tokens, line_key='line'):
    """groups: quadrats with per-sign token labels; raw: TLA token dicts by token index."""
    out = []
    for g in groups:
        labs = g['labels']
        c_tok = classify(labs)
        c_word = classify([None if x is None else word_of[x] for x in labs])
        known = [x for x in labs if x is not None]
        if not known: continue
        cnt = Counter(known)
        top = max(cnt.values())
        anchor = next(x for x in known if cnt[x] == top)
        at = raw[anchor]
        lt = line_tokens[g[line_key]]
        fw = sum(1 for i in lt if raw[i].get('pos') in FUNC) / len(lt)
        out.append({'stela': key, 'line': g[line_key], 'size': len(labs), 'sizeBin': sbin(len(labs)),
                    'class': c_tok, 'classWord': c_word,
                    'anchor': {'tr': at.get('written_form'), 'pos': at.get('pos'), 'lemmaID': at.get('lemmaID'),
                               'sub': at.get('name') or at.get('epitheton') or at.get('pronoun')},
                    'type': wtype(at), 'fw': round(fw, 4), 'lineTokens': len(lt),
                    'hasFw': any(raw[x].get('pos') in FUNC for x in set(known)),
                    'tokens': [raw[x].get('written_form') for x in sorted(set(known))]})
    return out


def collect():
    rows, check, tokstats = [], {}, {}
    for T in QWA.TEXTS:                                     # EA 581, EA 162
        k = {}; QWA.analyse(T, keep=k)
        W = json.load(open(ROOT / f'data/{T["key"]}-tla-words.json', encoding='utf8'))
        raw = [t for s in W['sentences'] for t in s['token']]
        assert len(raw) == len(k['toks']) and all(r.get('written_form') == t['tr'] for r, t in zip(raw, k['toks']))
        lt = defaultdict(list)
        for t in k['toks']:
            if t['signs']: lt[t['line']].append(t['i'])
        qs = [g for g in k['groups'] if g['quadrat']]
        rows += quadrat_rows(T['key'], qs, raw, k['word_of'], lt)
        check[T['key']] = Counter(classify(g['labels']) for g in qs)
        tokstats[T['key']] = [raw[t['i']] for t in k['toks'] if t['signs']]
    LT = {t['key']: t for t in json.load(open(ROOT / 'data/second-text-lines.json', encoding='utf8'))['texts']}
    LT['ea574'] = json.load(open(ROOT / 'data/ea574-lines.json', encoding='utf8'))
    for T in BM.TEXTS:                                      # EA 614, 567, 562, 101, 574
        W = json.load(open(ROOT / f'data/{T["key"]}-tla-words.json', encoding='utf8'))
        k = {}; BM.analyse(T, LT[T['key']], W, keep=k)
        raw = [t for s in W['sentences'] for t in s['token'] if 'lineCount' in t]
        assert len(raw) == len(k['toks']) and all(r.get('written_form') == t['tr'] for r, t in zip(raw, k['toks']))
        labels = list(dict.fromkeys(t['tlaLine'] for t in k['toks']))
        lt = defaultdict(list)
        for j, idx in k['map']:
            n = LT[T['key']]['lines'][j]['n']
            labs = {labels[i] for i in idx}
            lt[n] = [t['i'] for t in k['toks'] if t['tlaLine'] in labs and t['signs']]
        qs = [g for g in k['groups'] if g['kind'] == 'quadrat']
        rows += quadrat_rows(T['key'], qs, raw, k['word_of'], lt, line_key='n')
        check[T['key']] = Counter(classify(g['labels']) for g in qs)
        used = {l['n'] for l in json.load(open(ROOT / 'data/boundaries-more.json', encoding='utf8'))['texts'][[x['key'] for x in BM.TEXTS].index(T['key'])]['lines'] if l['used']}
        tokstats[T['key']] = [raw[t['i']] for n in used for t in k['toks'] if t['i'] in set(lt[n])]
    # check against the stored counts
    qw = {t['key']: t for t in json.load(open(ROOT / 'data/quadrat-word.json', encoding='utf8'))['texts']}
    bm = {t['key']: t for t in json.load(open(ROOT / 'data/boundaries-more.json', encoding='utf8'))['texts']}
    for key, c in check.items():
        stored = qw[key]['byToken']['quadrats'] if key in qw else bm[key]['token']['quadrat']
        for cl in ('inside', 'across', 'open'):
            assert c.get(cl, 0) == stored.get(cl, 0), (key, cl, c, stored)
    return rows, tokstats


# ---------- logistic regression ----------
def design(rows, parts, fw_mean):
    cols, names = [np.ones(len(rows))], ['(intercept)']
    if 'S' in parts:
        for s in ORDER:
            if s == 'ea581': continue
            cols.append(np.array([r['stela'] == s for r in rows], float)); names.append('stela:' + s)
    if 'size' in parts:
        for b in SIZES[1:]:
            cols.append(np.array([r['sizeBin'] == b for r in rows], float)); names.append('size:' + b)
    if 'type' in parts:
        for t in TYPES[1:]:
            v = np.array([r['type'] == t for r in rows], float)
            if v.sum(): cols.append(v); names.append('type:' + t)
    if 'fw' in parts:
        cols.append(np.array([r['fw'] - fw_mean for r in rows])); names.append('fw (centred)')
    return np.column_stack(cols), names


def fit(X, y, iters=100):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        eta = X @ b; p = 1 / (1 + np.exp(-eta))
        w = np.clip(p * (1 - p), 1e-10, None)
        z = eta + (y - p) / w
        bn = np.linalg.solve(X.T @ (X * w[:, None]) + 1e-9 * np.eye(X.shape[1]), X.T @ (w * z))
        if np.max(np.abs(bn - b)) < 1e-10: b = bn; break
        b = bn
    p = np.clip(1 / (1 + np.exp(-(X @ b))), 1e-12, 1 - 1e-12)
    dev = -2 * float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))
    return b, dev


def group_dev(y, g):
    """deviance of the saturated-in-g model (one rate per group), closed form."""
    d = 0.0
    for k in set(g):
        m = g == k; n = m.sum(); a = y[m].sum()
        for c in (a, n - a):
            if c: d += -2 * c * math.log(c / n)
    return d


def analyse(rows, cls='class', perms=NPERM, seed=SEED):
    R = [r for r in rows if r[cls] in ('inside', 'across')]
    y = np.array([r[cls] == 'across' for r in R], float)
    fw_mean = float(np.mean([r['fw'] for r in R]))
    st = np.array([r['stela'] for r in R])
    line_id = np.array([f"{r['stela']}:{r['line']}" for r in R])
    lines = list(dict.fromkeys(line_id)); line_st = {l: l.split(':')[0] for l in lines}
    li = np.array([lines.index(x) for x in line_id])
    X0, _ = design(R, (), fw_mean); XC, nC = design(R, ('size', 'type', 'fw'), fw_mean)
    XS, _ = design(R, ('S',), fw_mean); XCS, nCS = design(R, ('S', 'size', 'type', 'fw'), fw_mean)
    d0 = fit(X0, y)[1]; dS = group_dev(y, st); dC = fit(XC, y)[1]; bCS, dCS = fit(XCS, y)
    DS, DSC = d0 - dS, dC - dCS
    # standardised rates under C+S
    std = {}
    for s in ORDER:
        Rs = [dict(r, stela=s) for r in R]
        Xs, _ = design(Rs, ('S', 'size', 'type', 'fw'), fw_mean)
        std[s] = float(np.mean(1 / (1 + np.exp(-(Xs @ bCS)))))
    raw = {s: [int(y[st == s].sum()), int((st == s).sum())] for s in ORDER}
    # direct standardisation by size alone (bins 2 / 3 / 4+ ; pooled weights)
    sb = np.array(['4+' if r['size'] >= 4 else str(r['size']) for r in R])
    wts = {b: float((sb == b).mean()) for b in ('2', '3', '4+')}
    bysize = {s: {b: [int(y[(st == s) & (sb == b)].sum()), int(((st == s) & (sb == b)).sum())] for b in wts} for s in ORDER}
    dstd = {s: sum(wts[b] * (bysize[s][b][0] / bysize[s][b][1]) for b in wts if bysize[s][b][1]) /
               sum(wts[b] for b in wts if bysize[s][b][1]) for s in ORDER}
    # partial models: which covariate takes the stela deviance away
    part = {}
    for name, ps in (('size', ('size',)), ('type', ('type',)), ('fw', ('fw',)), ('size+type', ('size', 'type'))):
        Xa, _ = design(R, ps, fw_mean); Xb, _ = design(R, ('S',) + ps, fw_mean)
        part[name] = fit(Xa, y)[1] - fit(Xb, y)[1]
    # permutation of stela labels over whole lines
    rnd = random.Random(seed)
    labs = [line_st[l] for l in lines]
    geS = geSC = 0
    for _ in range(perms):
        p = labs[:]; rnd.shuffle(p)
        stp = np.array([p[i] for i in li])
        if d0 - group_dev(y, stp) >= DS - 1e-9: geS += 1
        Rp = [dict(r, stela=s) for r, s in zip(R, stp)]
        Xp, _ = design(Rp, ('S', 'size', 'type', 'fw'), fw_mean)
        if dC - fit(Xp, y)[1] >= DSC - 1e-9: geSC += 1
    # within-stela effect of each covariate (given stela), permutation within stela
    within = {}
    for name in ('size', 'type', 'fw'):
        Xa, _ = design(R, ('S', name), fw_mean)
        obs = dS - fit(Xa, y)[1]
        rnd = random.Random(seed); ge = 0
        for _ in range(perms):
            Rp = [dict(r) for r in R]
            for s in ORDER:
                idx = [i for i, r in enumerate(R) if r['stela'] == s]
                if name == 'fw':           # permute line values within the stela
                    ls = sorted({R[i]['line'] for i in idx}, key=str); vals = [next(R[i]['fw'] for i in idx if R[i]['line'] == l) for l in ls]
                    rnd.shuffle(vals); m = dict(zip(ls, vals))
                    for i in idx: Rp[i]['fw'] = m[R[i]['line']]
                else:
                    key = 'sizeBin' if name == 'size' else 'type'
                    v = [R[i][key] for i in idx]; rnd.shuffle(v)
                    for i, x in zip(idx, v): Rp[i][key] = x
            Xp, _ = design(Rp, ('S', name), fw_mean)
            if dS - fit(Xp, y)[1] >= obs - 1e-9: ge += 1
        within[name] = {'deviance': obs, 'p': (ge + 1) / (perms + 1)}
    return {'n': len(R), 'lines': len(lines), 'across': int(y.sum()), 'raw': raw,
            'standardised': std, 'sizeStandardised': dstd, 'sizeWeights': wts, 'bySize': bysize,
            'deviance': {'null': d0, 'S': dS, 'C': dC, 'C+S': dCS, 'D_S': DS, 'D_S|C': DSC, 'df': 6,
                         'p_S': (geS + 1) / (perms + 1), 'p_S|C': (geSC + 1) / (perms + 1),
                         'D_S|x': part},
            'coefC_S': dict(zip(nCS, [float(x) for x in bCS])), 'within': within, 'fwMean': fw_mean,
            'perms': perms, 'seed': seed}


def spearman(a, b):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    ra, rb = rank(a), rank(b)
    def rho(x, y):
        mx, my = sum(x) / len(x), sum(y) / len(y)
        num = sum((p - mx) * (q - my) for p, q in zip(x, y))
        den = math.sqrt(sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y))
        return num / den if den else 0.0
    obs = rho(ra, rb); ge = tot = 0
    for perm in itertools.permutations(rb):
        tot += 1
        if abs(rho(ra, list(perm))) >= abs(obs) - 1e-12: ge += 1
    return obs, ge / tot


def main():
    rows, tokstats = collect()
    R = [r for r in rows if r['class'] in ('inside', 'across')]
    res = analyse(rows)
    res_word = analyse(rows, 'classWord')
    rows_open = [dict(r, class_='x') for r in rows]
    for r in rows_open: r['classOpenIn'] = 'inside' if r['class'] == 'open' else r['class']
    res_open = analyse(rows_open, 'classOpenIn')
    # per stela descriptive tables
    per = {}
    for s in ORDER:
        Rs = [r for r in R if r['stela'] == s]
        bt = {t: [sum(1 for r in Rs if r['type'] == t and r['class'] == 'across'), sum(1 for r in Rs if r['type'] == t)] for t in TYPES}
        toks = tokstats[s]
        fn = [t for t in toks if t.get('pos') in FUNC]
        per[s] = {'quadrats': len(Rs), 'across': sum(r['class'] == 'across' for r in Rs),
                  'meanSize': sum(r['size'] for r in Rs) / len(Rs),
                  'share3plus': sum(r['size'] >= 3 for r in Rs) / len(Rs),
                  'byType': bt, 'typeShare': {t: bt[t][1] / len(Rs) for t in TYPES},
                  'tokens': len(toks), 'functionTokens': len(fn), 'fwShare': len(fn) / len(toks),
                  'hasFw': [sum(1 for r in Rs if r['hasFw'] and r['class'] == 'across'), sum(1 for r in Rs if r['hasFw'])],
                  'noFw': [sum(1 for r in Rs if not r['hasFw'] and r['class'] == 'across'), sum(1 for r in Rs if not r['hasFw'])]}
    rate = [per[s]['across'] / per[s]['quadrats'] for s in ORDER]
    across_stelae = {}
    for name, v in (('meanSize', [per[s]['meanSize'] for s in ORDER]), ('share3plus', [per[s]['share3plus'] for s in ORDER]),
                    ('fwShare', [per[s]['fwShare'] for s in ORDER]),
                    ('nameTitleShare', [per[s]['typeShare']['name'] + per[s]['typeShare']['title'] for s in ORDER]),
                    ('functionAnchorShare', [per[s]['typeShare']['function'] for s in ORDER])):
        rho, p = spearman(rate, v); across_stelae[name] = {'values': v, 'rho': rho, 'p': p}
    pooled = {'bySize': {b: [sum(1 for r in R if r['sizeBin'] == b and r['class'] == 'across'), sum(1 for r in R if r['sizeBin'] == b)] for b in SIZES},
              'byType': {t: [sum(1 for r in R if r['type'] == t and r['class'] == 'across'), sum(1 for r in R if r['type'] == t)] for t in TYPES},
              'hasFw': [sum(1 for r in R if r['hasFw'] and r['class'] == 'across'), sum(1 for r in R if r['hasFw'])],
              'noFw': [sum(1 for r in R if not r['hasFw'] and r['class'] == 'across'), sum(1 for r in R if not r['hasFw'])]}
    fsig = Counter(); osig = Counter()
    for s in ORDER:
        for t in tokstats[s]:
            n = len(QWA.token_signs(t)[0]); (fsig if t.get('pos') in FUNC else osig)[n] += 1
    def med(c):
        v = sorted(k for k, n in c.items() for _ in range(n)); return v[len(v) // 2]
    out = {'method': __doc__, 'sources': {
               'hierojax': 'M.-J. Nederhof, HieroJax, commit da318801e00b10b4b5c5ec8d9cc6f8fddcc9eb5a (GPL-3.0)',
               'tla': 'TLA texts via AES (S. D. Schweitzer), commit 35276d2527cca1a055e31ed5f6683e777717170f (CC BY-SA 4.0); fields used: pos, lemmaID'},
           'fields': {'type': 'TLA token field `pos` (and `lemmaID` 111510, 850238 for the offering formula)', 'functionPos': sorted(FUNC)},
           'formulaLemmas': FORMULA, 'order': ORDER, 'perStela': per, 'pooled': pooled, 'acrossStelae': across_stelae,
           'tokenSigns': {'function': {'median': med(fsig), 'n': sum(fsig.values()), 'dist': dict(sorted(fsig.items()))},
                          'other': {'median': med(osig), 'n': sum(osig.values()), 'dist': dict(sorted(osig.items()))}},
           'model': res, 'modelWord': res_word, 'modelOpenAsInside': res_open,
           'quadrats': rows}
    (ROOT / 'data/crossing-rate.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    d = res['deviance']
    print('raw', {s: f"{a}/{n}={a/n:.3f}" for s, (a, n) in res['raw'].items()})
    print('std C+S', {s: round(v, 3) for s, v in res['standardised'].items()})
    print('std size', {s: round(v, 3) for s, v in res['sizeStandardised'].items()})
    print('dev', {k: (round(v, 2) if isinstance(v, float) else v) for k, v in d.items()})
    print('within', res['within'])
    print('word', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res_word['deviance'].items() if k != 'D_S|x'}, res_word['deviance']['D_S|x'])
    print('openIn', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res_open['deviance'].items() if k != 'D_S|x'})
    print('acrossStelae', {k: (round(v['rho'], 3), round(v['p'], 4)) for k, v in across_stelae.items()})
    print('pooled', pooled)


if __name__ == '__main__':
    main()
