#!/usr/bin/env python3
"""Same phrase in rows and in columns (backlog #11): is the rise of horizontal joins in columns
(page second-text) a matter of orientation or of wording?

Inputs (all already in the repository; nothing is fetched)
  data/second-text-lines.json   HieroJax line strings (M.-J. Nederhof, commit da318801, GPL-3.0) with the
                                orientation the HieroJax page or the British Museum record states.
  data/ea581-lines.json         EA 581 lines with direction from the St Andrews RES (hrl = row, vrl = column).
  data/ea162-lines.json         EA 162 lines (same strings as second-text-lines.json; checked below).
  data/<key>-tla-words.json     TLA word division via AES (S. D. Schweitzer, CC BY-SA 4.0).
  data/boundaries-more.json     the computed TLA-label -> HieroJax-line map of tools/boundaries_more.py
                                (EA 614, 567, 562, 101); EA 581 and EA 162 map one TLA label to one line,
                                as in tools/quadrat_word_align.py.
Output  data/same-phrase.json

Assignment of signs to words = tools/quadrat_word_align.align (edit distance, line by line).
Lines excluded by tools/boundaries_more.py (< 60% exact sign matches) are excluded here too.
Counting rule = tools/second_text.py: an operator node is an operator application of arity >= 2;
nodes inside cartouches are not counted; the statistic is hor / all nodes.

Matching rules (a match is written in the TLA, not guessed from the signs)
  F  offering formula: the TLA token with lemma 111510 (ḥtp-ḏi̯-nswt).
  L  same word, same spelling: every pair (lemma ID, TLA sign string 'hiero') that occurs in at least
     one row line and at least one column line of the same stela. One stratum = one stela x one such pair.
Which quadrats belong to an occurrence
  inside   (main) quadrats all of whose assigned signs belong to that token and none unassigned
  touching (variant) quadrats with at least one sign of that token (a quadrat shared by two
           occurrences counts for each).
Tests (one-sided: columns have the larger share)
  L: permute the row/column labels among the occurrences of each stratum (wording held fixed);
     statistic = pooled hor share in column occurrences minus in row occurrences. Exact when the
     number of relabellings is <= 2,000,000, else 200,000 random relabellings (seed fixed).
     Occurrences, not nodes, are the units. Occurrences in one line are not independent, so the
     test is repeated with the occurrences of one stratum in one line summed into one unit (byLine).
  F: the formula is written once per stela, so the only comparison is between stelae (stela and
     orientation are confounded); counts are shown, no test.
A count is not a rule.
"""
from __future__ import annotations
import itertools, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from quadrat_word_align import align, token_signs  # noqa: E402
from second_text import EncParser, nodes, to_u  # noqa: E402
from quadrat_census import leaves  # noqa: E402

FORMULA = '111510'
LABEL = {'ea581': 'BM EA 581 (Intef son of Senet)', 'ea614': 'BM EA 614 (Tjetji)', 'ea567': 'BM EA 567 (Amenemhat)',
         'ea162': 'BM EA 162 (Imeny)', 'ea562': 'BM EA 562 (Intef)', 'ea101': 'BM EA 101 (Nebipusenusret)'}
MAX_EXACT = 2_000_000
ITERS, SEED = 200_000, 20261204


def load(p):
    return json.load(open(ROOT / p, encoding='utf8'))


def tla_tokens(key):
    W = load(f'data/{key}-tla-words.json')
    toks = []
    for s in W['sentences']:
        for t in s['token']:
            if 'lineCount' not in t: continue
            sig, how = token_signs(t)
            toks.append({'i': len(toks), 'sent': s['id'], 'tlaLine': t['lineCount'], 'tr': t['written_form'],
                         'lemma': t.get('lemmaID'), 'lemmaForm': t.get('lemma_form'), 'hiero': t.get('hiero'),
                         'gloss': t.get('cotext_translation'), 'signs': sig})
    return toks


def text_lines(key):
    """-> list of {n, orientation, unicode, tlaLabels} for the lines used."""
    if key == 'ea581':
        E = load('data/ea581-lines.json')['lines']
        labels = list(dict.fromkeys(t['tlaLine'] for t in tla_tokens(key)))
        assert len(labels) == len(E)
        return [{'n': l['line'], 'orientation': {'hrl': 'row', 'vrl': 'col'}[l['direction']], 'unicode': l['unicode'],
                 'tlaLabels': [labels[k]]} for k, l in enumerate(E)]
    ST = {t['key']: t for t in load('data/second-text-lines.json')['texts']}
    if key == 'ea162':
        E = load('data/ea162-lines.json')['lines']
        S = ST['ea162']['lines']
        assert [l['unicode'] for l in E] == [l['unicode'] for l in S], 'ea162 line strings differ'
        labels = list(dict.fromkeys(t['tlaLine'] for t in tla_tokens(key)))
        assert len(labels) == len(E)
        return [{'n': s['n'], 'orientation': s['orientation'], 'unicode': s['unicode'], 'tlaLabels': [labels[k]]}
                for k, s in enumerate(S)]
    B = next(t for t in load('data/boundaries-more.json')['texts'] if t['key'] == key)
    S = {l['n']: l for l in ST[key]['lines']}
    return [{'n': p['n'], 'orientation': S[p['n']]['orientation'], 'unicode': S[p['n']]['unicode'], 'tlaLabels': p['tlaLabels']}
            for p in B['lines'] if p['used']]


def analyse(key):
    toks = tla_tokens(key)
    out_groups, line_tot = [], []
    for ln in text_lines(key):
        frag = EncParser(ln['unicode']).fragment()
        A = [chr(x['sign']) for g in frag for x in leaves(g)]
        B = [(c, t['i']) for lab in ln['tlaLabels'] for t in toks if t['tlaLine'] == lab for c in t['signs']]
        lab = align(A, B)[0]
        k = 0; hor = nod = 0
        for gi, g in enumerate(frag):
            gl = leaves(g); ls = lab[k:k + len(gl)]; k += len(gl)
            main = [o for o, inside in nodes(g) if not inside]
            hor += main.count('hor'); nod += len(main)
            if not main: continue
            out_groups.append({'line': ln['n'], 'pos': gi + 1, 'orientation': ln['orientation'], 'labels': ls, 'u': to_u(g),
                               'nodes': len(main), 'hor': main.count('hor')})
        line_tot.append({'n': ln['n'], 'orientation': ln['orientation'], 'nodes': nod, 'hor': hor})
    # occurrences: one per token that has signs and sits in a used line with stated orientation
    occ = {}
    for g in out_groups:
        known = {x for x in g['labels'] if x is not None}
        for t in known:
            o = occ.setdefault(t, {'token': t, 'line': g['line'], 'orientation': g['orientation'],
                                   'inside': [0, 0], 'touching': [0, 0], 'quadrats': []})
            o['touching'][0] += g['hor']; o['touching'][1] += g['nodes']
            ins = len(known) == 1 and None not in g['labels']
            if ins: o['inside'][0] += g['hor']; o['inside'][1] += g['nodes']
            o['quadrats'].append({'line': g['line'], 'pos': g['pos'], 'u': g['u'], 'hor': g['hor'], 'nodes': g['nodes'], 'inside': ins,
                                  'tokens': sorted(known)})
    # tokens whose signs are all lone signs: occurrence with 0 nodes (needed for the line of the token)
    return toks, occ, line_tot


def share(h, n):
    return round(h / n, 4) if n else None


def pooled_stat(strata, labels):
    ch = cn = rh = rn = 0
    for st, lab in zip(strata, labels):
        for (h, n), o in zip(st, lab):
            if o == 'col': ch += h; cn += n
            else: rh += h; rn += n
    if not cn or not rn: return None
    return ch / cn - rh / rn


def perm_test(strata, labels):
    """strata: list of [(hor, nodes) per occurrence]; labels: list of [orientation per occurrence]."""
    obs = pooled_stat(strata, labels)
    if obs is None: return None
    total = math.prod(math.comb(len(l), l.count('col')) for l in labels)
    def relabel(choice):
        return [['col' if i in set(ch) else 'row' for i in range(len(l))] for ch, l in zip(choice, labels)]
    ge = 0
    if total <= MAX_EXACT:
        combos = [list(itertools.combinations(range(len(l)), l.count('col'))) for l in labels]
        for choice in itertools.product(*combos):
            s = pooled_stat(strata, relabel(choice))
            ge += s is not None and s >= obs - 1e-12
        return {'observedDiff': round(obs, 4), 'p': ge / total, 'atLeastAsExtreme': ge, 'relabellings': total, 'exact': True}
    rng = random.Random(SEED)
    for _ in range(ITERS):
        lab = []
        for l in labels:
            x = l[:]; rng.shuffle(x); lab.append(x)
        s = pooled_stat(strata, lab)
        ge += s is not None and s >= obs - 1e-12
    return {'observedDiff': round(obs, 4), 'p': (ge + 1) / (ITERS + 1), 'atLeastAsExtreme': ge, 'iterations': ITERS,
            'seed': SEED, 'relabellings': total, 'exact': False}


def by_line(strata, unit):
    S, L = [], []
    for s in strata:
        agg = {}
        for o in s['occurrences']:
            a = agg.setdefault(o['line'], [0, 0, o['orientation']]); a[0] += o[unit][0]; a[1] += o[unit][1]
        S.append([(a[0], a[1]) for a in agg.values()]); L.append([a[2] for a in agg.values()])
    return S, L


def main():
    texts, formula, strata_all, lem_all = [], [], [], []
    st_text = load('data/second-text.json')
    for key in ['ea581', 'ea614', 'ea567', 'ea162', 'ea562', 'ea101']:
        toks, occ, line_tot = analyse(key)
        # sanity: line totals vs data/second-text.json (same counting rule)
        ref = next(t for t in st_text['texts'] if t['key'] == key)
        refl = {l['n']: (l['nodes'], l['hor']) for l in ref['lines']}
        mism = [l['n'] for l in line_tot if l['orientation'] and refl.get(l['n']) != (l['nodes'], l['hor'])]
        # F: offering formula
        for t in toks:
            if t['lemma'] == FORMULA:
                o = occ.get(t['i'])
                formula.append({'key': key, 'label': LABEL[key], 'tr': t['tr'], 'hiero': t['hiero'], 'tlaLine': t['tlaLine'],
                                'line': o['line'] if o else None, 'orientation': o['orientation'] if o else None,
                                'inside': o['inside'] if o else None, 'touching': o['touching'] if o else None,
                                'quadrats': o['quadrats'] if o else [],
                                'note': None if o and o['orientation'] else ('line has no stated orientation' if o else 'no quadrat in a used line')})
        # L: same lemma + same TLA spelling in both orientations (main); lemma only (variant L')
        def build(keyfn):
            groups = defaultdict(list)
            for i, o in occ.items():
                t = toks[i]
                if not o['orientation'] or not t['lemma'] or not t['hiero']: continue
                groups[keyfn(t)].append(o | {'tr': t['tr'], 'lemmaForm': t['lemmaForm'], 'hiero': t['hiero']})
            out = []
            for k, os_ in sorted(groups.items()):
                if {o['orientation'] for o in os_} != {'row', 'col'}: continue
                os_.sort(key=lambda o: (o['line'], o['token']))
                out.append({'key': key, 'lemma': os_[0]['lemma'] if 'lemma' in os_[0] else k[0], 'hiero': k[1] if len(k) > 1 else None,
                            'lemmaForm': os_[0]['lemmaForm'],
                            'occurrences': [{'token': o['token'], 'tr': o['tr'], 'hiero': o['hiero'], 'line': o['line'],
                                             'orientation': o['orientation'], 'inside': o['inside'], 'touching': o['touching'],
                                             'insideQuadrats': [q['u'] for q in o['quadrats'] if q['inside']]} for o in os_]})
            return out
        strata = build(lambda t: (t['lemma'], t['hiero']))
        strata_lem = build(lambda t: (t['lemma'],))
        for st in strata_lem: st['lemma'] = next(toks[o['token']]['lemma'] for o in st['occurrences'])
        def summ(sts, unit):
            r = {'row': [0, 0, 0], 'col': [0, 0, 0]}
            for s in sts:
                for o in s['occurrences']:
                    x = r[o['orientation']]; x[0] += o[unit][0]; x[1] += o[unit][1]; x[2] += 1
            return {k: {'hor': v[0], 'nodes': v[1], 'occurrences': v[2], 'share': share(v[0], v[1])} for k, v in r.items()}
        res = {'key': key, 'label': LABEL[key], 'lineTotalMismatches': mism,
               'orientations': sorted({l['orientation'] for l in line_tot if l['orientation']}),
               'wholeText': {o: {'lines': sum(1 for l in line_tot if l['orientation'] == o),
                                 'hor': sum(l['hor'] for l in line_tot if l['orientation'] == o),
                                 'nodes': sum(l['nodes'] for l in line_tot if l['orientation'] == o)} for o in ('row', 'col')},
               'strata': strata}
        for unit in ('inside', 'touching'):
            res[unit] = summ(strata, unit)
            S = [[tuple(o[unit]) for o in s['occurrences']] for s in strata]
            L = [[o['orientation'] for o in s['occurrences']] for s in strata]
            res[unit + 'Test'] = perm_test(S, L) if strata else None
        for unit in ('inside', 'touching'):
            S, L = by_line(strata, unit)
            res[unit + 'TestByLine'] = perm_test(S, L) if strata else None
        res['lemmaOnly'] = {'strata': len(strata_lem), 'inside': summ(strata_lem, 'inside'), 'touching': summ(strata_lem, 'touching'),
                            'insideTest': perm_test([[tuple(o['inside']) for o in x['occurrences']] for x in strata_lem],
                                                    [[o['orientation'] for o in x['occurrences']] for x in strata_lem]) if strata_lem else None,
                            'spellingDiffers': [x for x in strata_lem if len({o['hiero'] for o in x['occurrences']}) > 1]}
        lem_all.extend(strata_lem)
        res['strataWithNodes'] = sum(1 for s in strata if any(o['inside'][1] for o in s['occurrences']))
        texts.append(res); strata_all += strata
        print(key, 'mismatch', mism, 'strata', len(strata), res['inside'], res['insideTest'])
    pooled = {}
    for unit in ('inside', 'touching'):
        S = [[tuple(o[unit]) for o in s['occurrences']] for s in strata_all]
        L = [[o['orientation'] for o in s['occurrences']] for s in strata_all]
        r = {'row': [0, 0, 0], 'col': [0, 0, 0]}
        for s in strata_all:
            for o in s['occurrences']:
                x = r[o['orientation']]; x[0] += o[unit][0]; x[1] += o[unit][1]; x[2] += 1
        pooled[unit] = {k: {'hor': v[0], 'nodes': v[1], 'occurrences': v[2], 'share': share(v[0], v[1])} for k, v in r.items()}
        pooled[unit + 'Test'] = perm_test(S, L)
        S, L = by_line(strata_all, unit)
        pooled[unit + 'TestByLine'] = perm_test(S, L)
    r = {'row': [0, 0, 0], 'col': [0, 0, 0]}
    for x in lem_all:
        for o in x['occurrences']:
            y = r[o['orientation']]; y[0] += o['inside'][0]; y[1] += o['inside'][1]; y[2] += 1
    pooled['lemmaOnlyInside'] = {k: {'hor': v[0], 'nodes': v[1], 'occurrences': v[2], 'share': share(v[0], v[1])} for k, v in r.items()}
    pooled['lemmaOnlyInsideTest'] = perm_test([[tuple(o['inside']) for o in x['occurrences']] for x in lem_all],
                                              [[o['orientation'] for o in x['occurrences']] for x in lem_all])
    S, L = by_line(lem_all, 'inside')
    pooled['lemmaOnlyInsideTestByLine'] = perm_test(S, L)
    print('pooled', json.dumps(pooled))
    for f in formula: print('F', f['key'], f['tr'], f['hiero'], f['tlaLine'], f['line'], f['orientation'], f['inside'], f['touching'], f['quadrats'])
    out = {'method': __doc__, 'formula': formula, 'texts': texts, 'pooled': pooled,
           'sources': {'hierojax': 'M.-J. Nederhof, HieroJax, commit da318801e00b10b4b5c5ec8d9cc6f8fddcc9eb5a (GPL-3.0)',
                       'tla': 'TLA texts via AES (S. D. Schweitzer), commit 35276d2527cca1a055e31ed5f6683e777717170f (CC BY-SA 4.0)'}}
    (ROOT / 'data/same-phrase.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')


if __name__ == '__main__':
    main()
