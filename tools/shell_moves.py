"""Candidate reading trees for the 15 transpositions (written tree -> one movement), computed, not hand-written.

move(written, codes, reading, moved_codes) -> candidate tree in the hiero_shell_svg format:
  the minimal domain S of the written tree holding every displaced sign (climbing to the top of a
  head-raising chain) is rebuilt as [opP Mᵢ [op′ op⁰ BASE]], where BASE is a strict shell over the
  units of S in reading order with the moved constituent M replaced by its trace ⟨tᵢ⟩.
check(candidate, reading) -> True when the yield, with M read at its trace, is the reading order."""
import hiero_shell_svg as HS


def leaves(n):
    if n[0] == 'L':
        return [n[2]]
    if n[0] == 'N':
        return [x for c in n[2] for x in leaves(c)]
    if n[0] == 'X':
        return leaves(n[2])
    return []


def args(n):
    """arguments of the shell (chain) rooted at XP n."""
    lab = n[1]; bar = n[2][1]; head = bar[2][0][1]; comp = bar[2][1]
    out = [n[2][0]]
    if head.endswith('ᵢ') and not head.startswith('⟨'):
        while comp[0] == 'N' and comp[1] == lab and comp[2][1][2][0][1].startswith('⟨'):
            out.append(comp[2][0]); comp = comp[2][1][2][1]
    out.append(comp)
    return out


def op(n):
    return n[1][0]


def path_to(n, target):
    if n is target:
        return [n]
    if n[0] in ('N',):
        for c in n[2]:
            p = path_to(c, target)
            if p:
                return [n] + p
    return None


def minimal(n, need):
    """smallest chain-top XP whose leaves include need."""
    best = n
    def walk(p, chain_top):
        nonlocal best
        if p[0] != 'N':
            return
        if p[1].endswith('P'):
            if set(need) <= set(leaves(p)) and len(leaves(p)) < len(leaves(best)) and chain_top:
                best = p
            a = args(p)
            for x in a[:-1]:
                walk(x, True)
            last = a[-1]
            walk(last, True)
            return
    walk(n, True)
    return best


def units(S, order_pos):
    """split S into contiguous-in-reading units (each a subtree)."""
    out = []
    def split(p):
        ls = leaves(p)
        pos = sorted(order_pos[i] for i in ls)
        if p[0] != 'N' or pos == list(range(pos[0], pos[0] + len(pos))):
            out.append(p); return
        for a in args(p):
            split(a)
    for a in args(S):
        split(a)
    return out


def replace(n, old, new):
    if n is old:
        return new
    if n[0] == 'N':
        return ('N', n[1], [replace(c, old, new) for c in n[2]])
    return n


def move(written, codes, reading_idx, moved_codes):
    """reading_idx: written indices in reading order."""
    pos = {w: r for r, w in enumerate(reading_idx)}
    disp = [i for i in range(len(codes)) if pos[i] != i]
    mc = moved_codes.split()
    M = [i for i in disp if codes[i] in mc]
    S = minimal(written, disp)
    U = units(S, pos)
    U.sort(key=lambda u: min(pos[i] for i in leaves(u)))
    Mu = [u for u in U if set(leaves(u)) <= set(M)]
    base_units = []
    placed = False
    for u in U:
        if u in Mu:
            if not placed:
                base_units.append(('T', 'ᵢ', [codes[i] for i in sorted(M, key=lambda i: pos[i])]))
                placed = True
            continue
        base_units.append(u)
    mcon = Mu[0] if len(Mu) == 1 else HS.chain('⿰', Mu)
    o = op(S)
    d = o if o in '⿰⿲⿱⿳' else (op(S[2][1][2][1]) if S[2][1][2][1][0] == 'N' else '⿰')
    d = {'⿲': '⿰', '⿳': '⿱'}.get(d, d)
    if d not in '⿰⿱':
        d = '⿰'
    base = HS.chain(d, base_units)
    oo = {'⿲': '⿰', '⿳': '⿱'}.get(o, o)
    cand_S = ('N', f'{oo}P', [('X', 'ᵢ', mcon), ('N', f'{oo}′', [('H', f'{oo}⁰'), base])])
    return replace(written, S, cand_S), sorted(M)


def read_yield(n, out=None, moved=None):
    """yield with the moved constituent read at its trace."""
    if out is None:
        out = []; moved = {}
        def collect(p):
            if p[0] == 'X':
                moved[p[1]] = leaves(p[2])
            elif p[0] == 'N':
                for c in p[2]:
                    collect(c)
        collect(n)
    if n[0] == 'L':
        out.append(n[2])
    elif n[0] == 'T':
        out.extend(moved.get(n[1], []))
    elif n[0] == 'N':
        for c in n[2]:
            read_yield(c, out, moved)
    return out


def check(cand, reading_idx):
    return read_yield(cand) == list(reading_idx)
