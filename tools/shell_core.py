"""(tools copy of notes/operator-shelling/shell.py) Strict operator-headed Larson shells over the Rosetta hieroglyphic quadrats (pilot, 10 Dec 2026).

Input: the quadrat layout of the RSO TEI v1.1 (CC BY-SA 4.0, Rosetta Stone Online, ed. Werning et al.),
read through the repo's tools/rosetta_layers.py; word assignment through the same module
(RSO word data, internal only). Deterministic: all random draws are seeded.
Geometry is INFERRED from the TEI layout tree (no coordinates exist in the source):
  vert group -> kids stacked, equal heights; hori group -> kids side by side, equal widths,
  first kid first in reading direction (frame normalised so reading runs left to right);
  insert_<corner> -> host takes the full box, inserted group a quarter box in the named corner
  (TEI corner name taken literally), insert_center -> centred half box; stacking -> both full box.
Operators: ⿱ spec wholly above comp; ⿰ spec wholly before comp in reading direction;
  insertion -> ⿹ (inner bottom_left) ⿸ (bottom_right) ⿺ (top_right) ⿴ (center), host and inserted group
  as the two arguments in either order (as 道/起 in kanji); ⿻ only for TEI 'stacking' (true overlay).
"""
import itertools, json, random, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
REPO = Path('/workspace/glyphs/hieroglyphs/repo')
sys.path.insert(0, str(REPO / 'tools'))
import rosetta_layers as LY

OUT = REPO / 'data'
INSOP = {'INS_bottom_left': '⿹', 'INS_bottom_right': '⿸', 'INS_top_right': '⿺', 'INS_center': '⿴'}
CORNER = {'INS_bottom_left': (0, .5, .5, 1), 'INS_bottom_right': (.5, 1, .5, 1),
          'INS_top_right': (.5, 1, 0, .5), 'INS_center': (.25, .75, .25, .75)}


def tok(s):
    return re.findall(r'\[|\]|[^\s\[\]]+', s)


def parse(b):
    t = tok(b); p = [0]
    def node():
        x = t[p[0]]; p[0] += 1
        if x != '[':
            return ('L', x)
        op = t[p[0]]; p[0] += 1
        kids = []
        while t[p[0]] != ']':
            kids.append(node())
        p[0] += 1
        return (op, kids)
    return node()


def norm(n):
    """flatten _nest chains: ⿳ -> V, ⿲ -> H; nested same-direction groups -> one n-ary group."""
    if n[0] == 'L':
        return n
    op, kids = n
    kids = [norm(k) for k in kids]
    if op in ('⿱', '⿳', '⿰', '⿲'):
        d = 'V' if op in ('⿱', '⿳') else 'H'
        flat = []
        for k in kids:
            flat.extend(k[1] if k[0] == d else [k])
        return (d, flat)
    if op == 'CARTOUCHE':
        return ('CART', kids)
    if op == 'OVERLAY':
        return ('OVL', kids)
    if op.startswith('INS_'):
        host, rest = kids[0], kids[1:]
        ins = rest[0] if len(rest) == 1 else ('V', rest)
        return ('INS', op, host, ins)
    raise ValueError(op)


class Q:
    """one domain (a quadrat, or a run of quadrats on a line) with leaf boxes and special relations."""
    def __init__(self, tree):
        self.codes, self.box, self.special = [], [], []
        self.tree = self._lay(tree, (0, 1, 0, 1))

    def _lay(self, n, b):
        x0, x1, y0, y1 = b
        k = n[0]
        if k == 'L':
            self.codes.append(n[1]); self.box.append(b)
            return ('L', len(self.codes) - 1)
        if k in ('H', 'V', 'CART', 'LINE'):
            kids = n[1]; m = len(kids); out = []
            for i, c in enumerate(kids):
                if k == 'V':
                    bb = (x0, x1, y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m)
                else:
                    bb = (x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m, y0, y1)
                out.append(self._lay(c, bb))
            return ('V' if k == 'V' else 'H', out)
        if k == 'OVL':
            a = self._lay(n[1][0], b); c = self._lay(n[1][1], b)
            self.special.append((frozenset(leaves(a)), frozenset(leaves(c)), '⿻'))
            return ('OVL', [a, c])
        if k == 'INS':
            _, op, host, ins = n
            h = self._lay(host, b)
            cx0, cx1, cy0, cy1 = CORNER[op]
            w, hh = x1 - x0, y1 - y0
            i = self._lay(ins, (x0 + w * cx0, x0 + w * cx1, y0 + hh * cy0, y0 + hh * cy1))
            self.special.append((frozenset(leaves(h)), frozenset(leaves(i)), INSOP[op]))
            return ('INS', op, h, i)
        raise ValueError(k)

    def op(self, A, B, host_first_only=False):
        sa, sb = frozenset(A), frozenset(B)
        for h, i, o in self.special:
            if (sa, sb) == (h, i) or (not host_first_only or o == '⿻') and (sa, sb) == (i, h):
                return o
        e = 1e-9
        if max(self.box[a][3] for a in A) <= min(self.box[b][2] for b in B) + e:
            return '⿱'
        if max(self.box[a][1] for a in A) <= min(self.box[b][0] for b in B) + e:
            return '⿰'
        return None

    def derive(self, seq, **kw):
        """a fully headed binary bracketing of seq (contiguous), spec before comp; None if there is none.
        Tie-break: the smallest spec (right-branching shells)."""
        memo = {}
        def go(i, j):
            if j - i == 1:
                return ('L', seq[i])
            if (i, j) in memo:
                return memo[(i, j)]
            r = None
            for k in range(i + 1, j):
                o = self.op(seq[i:k], seq[k:j], **kw)
                if o:
                    a = go(i, k)
                    if a:
                        c = go(k, j)
                        if c:
                            r = (o, a, c); break
            memo[(i, j)] = r
            return r
        return go(0, len(seq))


def leaves(n):
    if n[0] == 'L':
        return [n[1]]
    if n[0] == 'INS':
        return leaves(n[2]) + leaves(n[3])
    return [x for c in n[1] for x in leaves(c)]


def glyph(code):
    m = re.fullmatch(r'([A-Z][a-z]?)(\d+)([A-Z]?)', code)
    if m:
        try:
            return unicodedata.lookup(f'EGYPTIAN HIEROGLYPH {m[1].upper()}{int(m[2]):03d}{m[3]}')
        except KeyError:
            pass
    return code


def show(t, codes, mark=None, code=True):
    """[XP Spec [X′ X⁰ Comp]]; a same-operator chain in the complement is a multi-argument head with
    head raising: [XP a [X′ X⁰ᵢ [XP b [X′ ⟨X⁰ᵢ⟩ c]]]] (⿰ chain of 3 printed ⿲, ⿱ chain of 3 printed ⿳)."""
    mark = mark or {}
    def lab(i):
        s = (glyph(codes[i]) + ('' if not code else codes[i])) if glyph(codes[i]) != codes[i] else codes[i]
        return mark.get(i, s)
    def chain(t):
        o = t[0]; parts = [t[1]]; c = t[2]
        while c[0] == o and o in ('⿰', '⿱'):
            parts.append(c[1]); c = c[2]
        parts.append(c)
        return o, parts
    def go(t):
        if t[0] == 'L':
            return lab(t[1])
        o, parts = chain(t)
        if len(parts) == 2:
            return f'[{o}P {go(parts[0])} [{o}′ {o}⁰ {go(parts[1])}]]'
        H = {'⿰': '⿲', '⿱': '⿳'}[o] if len(parts) == 3 else o
        s = go(parts[-1]); 
        for k in range(len(parts) - 2, -1, -1):
            head = f'{H}⁰ᵢ' if k == 0 else f'⟨{H}⁰ᵢ⟩'
            s = f'[{H}P {go(parts[k])} [{H}′ {head} {s}]]'
        return s
    return go(t)


def ops_of(t, c=None):
    c = Counter() if c is None else c
    if t and t[0] != 'L':
        c[t[0]] += 1; ops_of(t[1], c); ops_of(t[2], c)
    return c


def main():
    d = LY.compute()
    quads, words = d['quads'], d['words']
    A = [(qi, s) for qi, x in enumerate(quads) for s in x['signs']]
    wof = defaultdict(list)
    for i, (qi, s) in enumerate(A):
        wof[qi].append(d['assign'][i])
    readable = [qi for qi in range(len(quads)) if (lambda ws: ws and {words[w]['sec'] for w in ws} <= LY.READABLE)(LY.quadrat_words(d, qi))]
    res = {'readable': len(readable)}
    rows = []
    for qi in readable:
        tr = norm(parse(quads[qi]['bracket']))
        Qd = Q(tr)
        assert Qd.codes == quads[qi]['signs'], qi
        n = len(Qd.codes)
        seq = list(range(n))
        t = Qd.derive(seq)
        rows.append({'quad': qi, 'line': quads[qi]['line'], 'n': n, 'cart': tr[0] == 'CART',
                     'codes': Qd.codes, 'words': [words[w]['tr'] if w is not None else None for w in wof[qi]],
                     'sec': words[LY.quadrat_words(d, qi)[0]]['sec'],
                     'derives': t is not None, 'tree': show(t, Qd.codes) if t else None,
                     'ops': dict(ops_of(t)) if t else {}, 'bracket': quads[qi]['bracket'], '_Q': Qd})
    res['multi'] = sum(r['n'] >= 2 for r in rows)
    res['writtenOrderDerives'] = [sum(r['derives'] for r in rows if r['n'] >= 2), res['multi']]
    tot = Counter()
    for r in rows:
        tot.update(r['ops'])
    res['operatorHeads'] = dict(tot)

    # ---------- control ----------
    def ctl(rs, host_first_only=False):
        out = Counter()
        for r in rs:
            Qd, n = r['_Q'], r['n']
            ident = list(range(n))
            out['quadrats'] += 1
            out['real'] += Qd.derive(ident, host_first_only=host_first_only) is not None
            out['reversed'] += Qd.derive(ident[::-1], host_first_only=host_first_only) is not None
            rnd = random.Random(1000 + r['quad'])
            for _ in range(20):
                p = ident[:]; rnd.shuffle(p)
                out['shufN'] += 1
                out['shufOK'] += Qd.derive(p, host_first_only=host_first_only) is not None
                if p != ident:
                    out['shufN_nonid'] += 1
                    out['shufOK_nonid'] += Qd.derive(p, host_first_only=host_first_only) is not None
            for k in range(n - 1):
                p = ident[:]; p[k], p[k + 1] = p[k + 1], p[k]
                out['swapN'] += 1
                out['swapOK'] += Qd.derive(p, host_first_only=host_first_only) is not None
            if n <= 8:
                perms = list(itertools.permutations(ident))
                ok = sum(Qd.derive(list(p), host_first_only=host_first_only) is not None for p in perms)
                out['permsN'] += len(perms); out['permsOK'] += ok
                out['meanFracNum'] += ok / len(perms); out['meanFracDen'] += 1
                out['onlyReal'] += ok == 1
        return dict(out)
    multi = [r for r in rows if r['n'] >= 2 and not r['cart']]
    res['control'] = {
        'all': ctl(multi), 'hostFirstOnly': ctl(multi, True),
        'bySize': {str(k): ctl([r for r in multi if r['n'] == k]) for k in sorted({r['n'] for r in multi})},
        'cartouches': ctl([r for r in rows if r['cart']]),
        'distinctCodesOnly': ctl([r for r in multi if len(set(r['codes'])) == r['n']]),
    }
    return d, rows, res


