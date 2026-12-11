"""Operator shells over every readable Rosetta quadrat (writes data/operator-shells.json).

Public output: TEI-derived only (sign codes, TEI line, layout bracket, shells, control counts) plus the
section label of each quadrat. RSO word data (spellings, transliterations) is used internally to find the
circle-back words and the readable sections; none of it is written to the JSON.
"""
import json, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shell_core as S
import shell_moves as SM
import hiero_shell_svg as HS


def jl(t):
    return json.loads(json.dumps(t, ensure_ascii=False))

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'data/operator-shells.json'
FOLD = json.loads((ROOT / 'data/folding.json').read_text(encoding='utf8'))


def domain(quads, qis):
    trees = [S.norm(S.parse(quads[q]['bracket'])) for q in qis]
    return S.Q(trees[0] if len(trees) == 1 else ('LINE', trees))


def struct(t, codes):
    """the tree drawn in the figure, mirroring S.show: ('P', op, label, [children]) / ('L', code)."""
    def chain(t):
        o = t[0]; parts = [t[1]]; c = t[2]
        while c[0] == o and o in ('⿰', '⿱'):
            parts.append(c[1]); c = c[2]
        parts.append(c)
        return o, parts
    def go(t):
        if t[0] == 'L':
            return ('L', codes[t[1]], t[1])
        o, parts = chain(t)
        if len(parts) == 2:
            return ('N', f'{o}P', [go(parts[0]), ('N', f'{o}′', [('H', f'{o}⁰'), go(parts[1])])])
        H = {'⿰': '⿲', '⿱': '⿳'}[o] if len(parts) == 3 else o
        node = go(parts[-1])
        for k in range(len(parts) - 2, -1, -1):
            head = f'{H}⁰ᵢ' if k == 0 else f'⟨{H}⁰ᵢ⟩'
            node = ('N', f'{H}P', [go(parts[k]), ('N', f'{H}′', [('H', head), node])])
        return node
    return go(t)


def compute():
    d, rows, res = S.main()
    quads, words = d['quads'], d['words']
    secof = {}
    for qi in range(len(quads)):
        ws = S.LY.quadrat_words(d, qi)
        if ws:
            secof[qi] = sorted({words[w]['sec'] for w in ws})
    trans_quads = set()
    for c in FOLD['cases']:
        trans_quads.add(c['quad'])
    out_rows = []
    for r in rows:
        Qd = r['_Q']
        t = Qd.derive(list(range(r['n']))) if r['n'] >= 2 else None
        out_rows.append({'quad': r['quad'], 'line': r['line'], 'sec': r['sec'], 'secs': secof.get(r['quad'], []),
                         'codes': r['codes'], 'n': r['n'], 'cart': r['cart'], 'bracket': r['bracket'],
                         'derives': r['derives'], 'shell': r['tree'],
                         'struct': struct(t, Qd.codes) if t else None,
                         'boxes': [[round(v, 4) for v in bx] for bx in Qd.box],
                         'transposition': r['quad'] in trans_quads})
    # transpositions: written tree + candidate (hand-written candidates, see FINDINGS in the notes)
    T = []
    spec = [
        ('jdb.w-Ḥr', 'section-25', [13, 14, 15, 16], [1, 2, 3, 0], 'move', 'G5'),
        ('jdb.w-Ḥr', 'section-49', [389, 390, 391, 392], None, 'move', 'G7D'),
        ('pr-nsw', 'section-26', [28, 29], [2, 0, 1], 'nonconst', 'M23 X1'),
        ('ḥw.t-nṯr', 'sections-28-30', [70, 71, 72], [1, 0, 2], 'move', 'R8'),
        ('ḥm-nṯr', 'section-53', [527], [1, 0], 'none', ''),
        ('md(w)-nṯr', 'section-58', [621, 622], [0, 2, 1, 3], 'move', 'R8'),
    ]
    for q, sec in ((186, 'section-38'), (482, 'section-52'), (660, 'section-58')):
        spec.append(('ꜥnḫ ḏ.t', sec, [q], 'ankh', 'move', 'I10'))
        spec.append(('mr.y Ptḥ', sec, [q], 'mry', 'move', 'Q3 X1 V28'))
    for q, sec in ((177, 'section-38'), (288, 'section-43'), (348, 'section-46')):
        spec.append(('mtw=tw', sec, [q], [0, 1, 3, 2, 4], 'none', ''))
    for label, sec, qis, order, kind, moved in spec:
        Qd = domain(quads, qis)
        n = len(Qd.codes)
        if order is None:
            order = list(range(1, n)) + [0]
        elif order == 'ankh':
            o = list(range(n)); i, j = Qd.codes.index('I10'), Qd.codes.index('S34'); o[i], o[j] = o[j], o[i]; order = o
        elif order == 'mry':
            k = Qd.codes.index('V28'); order = list(range(k - 2)) + list(range(k + 1, n)) + [k - 2, k - 1, k]
        tw = Qd.derive(list(range(n))); tr = Qd.derive(order)
        ws = jl(struct(tw, Qd.codes))
        extra = {'readingOrder': list(order)}
        if kind == 'none':
            extra['candidate'] = jl(struct(tr, Qd.codes))
        elif kind == 'move':
            cand, M = SM.move(ws, Qd.codes, order, moved)
            assert SM.check(cand, order), label
            extra['candidate'] = jl(cand); extra['movedIdx'] = M
        else:  # pr-nsw: step 1 raise nsw (sw over t) to the outer spec, step 2 fold its t into the pr quadrat (= written)
            iM, iX, iO = Qd.codes.index('M23'), Qd.codes.index('X1'), Qd.codes.index('O4')
            nsw = HS.chain('⿱', [('L', 'M23', iM), ('L', 'X1', iX)])
            base = HS.chain('⿰', [('L', 'O4', iO), ('T', 'ᵢ', ['M23', 'X1'])])
            step1 = ('N', '⿰P', [('X', 'ᵢ', nsw), ('N', '⿰′', [('H', '⿰⁰'), base])])
            assert SM.check(step1, order)
            extra['candidate'] = jl(step1); extra['movedIdx'] = [iM, iX]
        T.append({**extra, 'label': label, 'sec': sec, 'quads': qis, 'line': quads[qis[0]]['line'], 'codes': Qd.codes,
                  'readingCodes': [Qd.codes[x] for x in order], 'written': S.show(tw, Qd.codes),
                  'writtenStruct': struct(tw, Qd.codes), 'boxes': [[round(v, 4) for v in bx] for bx in Qd.box], 'readingDerives': tr is not None,
                  'reading': S.show(tr, Qd.codes) if tr else None, 'kind': kind, 'moved': moved})
    assert len(T) == 15 and sum(t['readingDerives'] for t in T) == 4
    # circle-back words: written sign values out of transliteration order (computed on RSO spellings, internal);
    # only the TEI quadrats, line and section are kept
    import importlib.util
    flagged = []
    align = json.loads((ROOT / 'data/rosetta/alignment.json').read_text(encoding='utf8'))
    idx = {w['id']: i for i, w in enumerate(words)}

    def nrm(s):
        s = s.lower()
        return re.sub(r'[^a-zꜣꜥḥḫẖšḳḏṯṱïy]', '', s.replace('ı͗', 'j').replace('i͗', 'j'))
    n_tot = 0
    for u in align['units']:
        if u['rsoSection'] not in S.LY.READABLE:
            continue
        for w in u['hieroglyphic']['words']:
            toks = [t.strip() for t in re.split(r'[–]', w.get('spelling') or '') if t.strip()]
            tl = nrm(w['translit'])
            ph = []
            for t in toks:
                v = t.split('/')[-1]
                if re.fullmatch(r'[A-Z‘’\-]+', v.replace('PL', '').replace('CL', '')) or v in ('CL', 'PL', 'CL‘') or not nrm(v):
                    continue
                ph.append(nrm(v.split(':')[0]))
            if len(ph) < 2 or not tl:
                continue
            n_tot += 1
            cur = 0; ok = True
            for v in ph:
                hit = None
                for L in range(len(v), 0, -1):
                    k = tl.find(v[:L], cur) if cur else tl.find(v[:L])
                    if k >= 0:
                        hit = k; break
                if hit is None:
                    if any(tl.find(v[:L]) >= 0 for L in range(len(v), 0, -1)):
                        ok = False
                    continue
                if hit < cur:
                    ok = False
                cur = max(cur, hit)
            if not ok:
                qs = sorted(d['wordQuads'].get(idx[w['id']], []))
                flagged.append({'sec': u['rsoSection'], 'quads': qs, 'line': quads[qs[0]]['line'] if qs else None,
                                'codes': [c for q in qs for c in quads[q]['signs']]})
    assert len(flagged) == 31 and n_tot == 211, (len(flagged), n_tot)
    damaged = Counter()
    for qi, ss in secof.items():
        if not set(ss) <= S.LY.READABLE:
            for s in ss:
                if s not in S.LY.READABLE:
                    damaged[s] += 1
    out = {'meta': {'made': '10 Dec 2026', 'source': 'RSO TEI v1.1 (CC BY-SA 4.0), hieroglyphic_version zone',
                    'readableQuadrats': res['readable'], 'multi': res['multi'],
                    'writtenOrderDerives': res['writtenOrderDerives'], 'operatorHeads': res['operatorHeads'],
                    'checkedWords': n_tot},
           'control': res['control'], 'rows': out_rows, 'transpositions': T, 'flagged': flagged,
           'damagedSections': dict(sorted(damaged.items()))}
    return out


if __name__ == '__main__':
    o = compute()
    OUT.write_text(json.dumps(o, ensure_ascii=False, indent=0), encoding='utf8')
    m = o['meta']
    print(m, len(o['rows']), sum(r['derives'] and r['n'] >= 2 for r in o['rows']), len(o['flagged']), o['damagedSections'])
