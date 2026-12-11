"""Unified Larson-shell SVG renderer for every hieroglyphic layout tree (layer A), plus a matching
themed renderer for layer-B function trees.  HYPOTHESIS · グラントの記法.

Trees: ('N', 'XP'|'X′', [kids]) / ('H', 'X⁰' | 'X⁰ᵢ' | '⟨X⁰ᵢ⟩') / ('L', code, idx) / ('F', 'cartouche')
       / ('X', 'ᵢ', subtree)  (moved constituent at its landing site) / ('T', 'ᵢ', [codes])  (its trace).
Strict shells: [XP Spec [X′ X⁰ Comp]]; ⿲/⿳ = three arguments as a double shell with head raising;
chains of four or more re-raise a binary head (as on the kanji site).  No colour is written into the
SVG: every paint is a class (ls-*) whose value comes from the --ls-* tokens in site/css/ls.css, so the
figures follow Light and Dark.  Glyphs are Noto Sans Egyptian Hieroglyphs outlines (OFL 1.1), placed as
<use href="#hg-XXXXX"> into a per-page sprite (sprite_for(html)); signs without Unicode are dashed boxes.
"""
import html as _h
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / 'site/fonts/NotoSansEgyptianHieroglyphs-Regular.woff2'
IDC = set('⿰⿱⿲⿳⿴⿵⿶⿷⿸⿹⿺⿻⿼⿽')
TERNARY = {'⿲': '⿰', '⿳': '⿱'}
INS_OP = {'INS_bs': '⿹', 'INS_be': '⿸', 'INS_te': '⿺', 'INS_ts': '⿽', 'INS_m': '⿴', 'INS_t': '⿶', 'INS_b': '⿵',
          'INS_bottom_left': '⿹', 'INS_bottom_right': '⿸', 'INS_top_right': '⿺', 'INS_top_left': '⿽', 'INS_center': '⿴',
          'OVERLAY': '⿻'}

_GARD = None


def gard():
    global _GARD
    if _GARD is None:
        _GARD = {}
        for cp in range(0x13000, 0x13430):
            n = unicodedata.name(chr(cp), '')
            m = re.match(r'EGYPTIAN HIEROGLYPH ([A-Z]+?)0*(\d+)([A-Z]*)$', n)
            if m:
                _GARD[('Aa' if m.group(1) == 'AA' else m.group(1)) + m.group(2) + m.group(3)] = cp
    return _GARD


_FONT = None


def font():
    global _FONT
    if _FONT is None:
        from fontTools.ttLib import TTFont
        f = TTFont(str(FONT))
        _FONT = (f, f.getGlyphSet(), f.getBestCmap(), f['hhea'].ascent, f['hhea'].descent)
    return _FONT


def codepoint(code):
    """code point of a Gardiner code when Unicode has the sign AND the site font draws it, else None."""
    cp = gard().get(code)
    if cp is None:
        return None
    return cp if cp in font()[2] else None


def glyph_symbol(cp):
    from fontTools.pens.svgPathPen import SVGPathPen
    f, gs, cmap, asc, desc = font()
    g = gs[cmap[cp]]
    pen = SVGPathPen(gs)
    g.draw(pen)
    w = max(g.width, 1)
    # one em-sized square per sign (signs keep their relative size), centred on the advance;
    # tighter than ascender-to-descender so the glyph fills the leaf box
    from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(gs); g.draw(bp)
    x0, y0, x1, y1 = bp.bounds or (0, 0, w, 1000)
    top, bot = max(1030, y1 + 20), max(90, -y0 + 20)          # never clip a tall or deep sign
    S = max(top + bot, x1 - x0 + 40, w + 40)
    vy = -(top + (S - top - bot) / 2)
    vx = (x0 + x1) / 2 - S / 2
    return (f'<symbol id="hg-{cp:05x}" viewBox="{vx:.0f} {vy:.0f} {S:.0f} {S:.0f}"><path transform="scale(1,-1)" d="{pen.getCommands()}"/></symbol>')


def sprite_for(page_html):
    """hidden sprite with every glyph the page's figures use (one copy per page)."""
    cps = sorted({int(x, 16) for x in re.findall(r'href="#hg-([0-9a-f]{5})"', page_html)})
    if not cps:
        return ''
    return ('<svg class="ls-sprite" aria-hidden="true" width="0" height="0" style="position:absolute;width:0;height:0;overflow:hidden">'
            '<defs>' + ''.join(glyph_symbol(c) for c in cps) + '</defs></svg>')


def esc(s):
    return _h.escape(str(s), quote=True)


# ---------------------------------------------------------------- building shells
def chain(op, args, idx='ᵢ'):
    """strict shell over the argument list (in written order)."""
    n = len(args)
    if n == 1:
        return args[0]
    if n == 2:
        o = TERNARY.get(op, op)
        return ('N', f'{o}P', [args[0], ('N', f'{o}′', [('H', f'{o}⁰'), args[1]])])
    if n == 3 and op in ('⿰', '⿲', '⿱', '⿳'):
        H = {'⿰': '⿲', '⿲': '⿲', '⿱': '⿳', '⿳': '⿳'}[op]
    else:
        H = TERNARY.get(op, op)
    node = args[-1]
    for k in range(n - 2, -1, -1):
        head = f'{H}⁰{idx}' if k == 0 else f'⟨{H}⁰{idx}⟩'
        node = ('N', f'{H}P', [args[k], ('N', f'{H}′', [('H', head), node])])
    return node


def from_layout(t, code_of, idx_of=None):
    """layer-A tree of tools/derivations.py ({'op','kids'} / {'id'}) -> strict shell."""
    if 'id' in t:
        return ('L', code_of(t['id']), idx_of(t['id']) if idx_of else t['id'])
    op = t['op']
    kids = [from_layout(k, code_of, idx_of) for k in t['kids']]
    base = re.sub(r'\d+$', '', op).rstrip('_')
    if base == 'CARTOUCHE':
        inner = kids[0] if len(kids) == 1 else chain('⿰', kids)
        return cartouche(inner)
    if base in ('LINE', 'ROW', 'TB', 'LR'):
        return chain('⿱' if base == 'TB' else '⿰', kids)
    if op in INS_OP:
        return chain(INS_OP[op], kids)
    if op in IDC:
        return chain(op, kids)
    if base in INS_OP:
        return chain(INS_OP[base], kids)
    return chain('⿰', kids)


def cartouche(inner):
    return ('N', '⿴P', [('F', 'cartouche'), ('N', '⿴′', [('H', '⿴⁰'), inner])])


def bracket(n):
    k = n[0]
    if k == 'L':
        return n[1]
    if k == 'F':
        return 'CARTOUCHE'
    if k == 'H':
        return n[1]
    if k == 'T':
        return f'⟨{"·".join(n[2])}{n[1]}⟩'
    if k == 'X':
        return bracket(n[2]) + n[1]
    return '[' + ' '.join([n[1]] + [bracket(c) for c in n[2]]) + ']'


def sign_leaves(n):
    k = n[0]
    if k == 'L':
        return [n]
    if k in ('N',):
        return [x for c in n[2] for x in sign_leaves(c)]
    if k == 'X':
        return sign_leaves(n[2])
    return []


# ---------------------------------------------------------------- audit (port of the kanji audit_arity)
def audit(n, n_signs=None):
    """issues of a strict shell tree (list of strings, empty when clean)."""
    out = []

    def op_of(lab):
        return lab.strip('⟨⟩')[0]

    def walk(p, in_chain_of=None):
        if p[0] == 'X':
            return walk(p[2])
        if p[0] != 'N':
            return
        lab, kids = p[1], p[2]
        if not lab.endswith('P'):
            out.append(f'phrase {lab} is not XP'); return
        if len(kids) != 2 or kids[1][0] != 'N' or not kids[1][1].endswith('′'):
            out.append(f'{lab} is not [XP Spec X′]'); return
        bar = kids[1]
        if len(bar[2]) != 2 or bar[2][0][0] != 'H':
            out.append(f'{bar[1]} is not [X′ X⁰ Comp]'); return
        o = lab[0]
        if bar[1][0] != o or op_of(bar[2][0][1]) != o:
            out.append(f'operator mismatch {lab}/{bar[1]}/{bar[2][0][1]}')
        if o not in IDC:
            out.append(f'unknown operator {o}')
        head = bar[2][0][1]
        raised = head.endswith('ᵢ') and not head.startswith('⟨')
        trace = head.startswith('⟨')
        if trace and in_chain_of != o:
            out.append(f'trace {head} without a raised head')
        comp = bar[2][1]
        if raised or trace:
            nxt = comp
            cont = nxt[0] == 'N' and nxt[1] == lab and nxt[2][1][2][0][1].startswith('⟨')
            if raised and not cont:
                out.append(f'raised head {head} without an inner shell')
            if raised:
                k = 2; q = p
                while True:
                    c = q[2][1][2][1]
                    if c[0] == 'N' and c[1] == lab and c[2][1][2][0][1].startswith('⟨'):
                        k += 1; q = c
                    else:
                        break
                if o in TERNARY and k != 3:
                    out.append(f'{o} chain with {k} arguments')
                if o not in TERNARY and k < 3:
                    out.append(f'{o} raised over {k} arguments')
            walk(kids[0])
            walk(comp, o if (raised or trace) and cont else None)
            return
        if o in TERNARY:
            out.append(f'{o} single shell (needs three arguments)')
        walk(kids[0]); walk(comp)

    walk(n)
    if n_signs is not None:
        c = len(sign_leaves(n)) + sum(len(x[2]) * 0 for x in [])
        if c != n_signs:
            out.append(f'leaf count {c} != sign count {n_signs}')
    return out


# ---------------------------------------------------------------- IDC icons (vector, so no font is needed)
def idc_icon(op, x, y, s, cls='ls-s-head'):
    """op drawn as a small box diagram centred at (x, y), size s."""
    a, b = x - s / 2, y - s / 2
    q = s / 3
    R = f'<rect x="{a:.1f}" y="{b:.1f}" width="{s:.1f}" height="{s:.1f}" rx="1.5" class="ls-idc {cls}"/>'
    L = lambda x1, y1, x2, y2: f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="ls-idc {cls}"/>'
    IN = lambda x1, y1, w, h: f'<rect x="{x1:.1f}" y="{y1:.1f}" width="{w:.1f}" height="{h:.1f}" class="ls-idc ls-idc-in {cls}"/>'
    if op == '⿰':
        return R + L(x, b, x, b + s)
    if op == '⿱':
        return R + L(a, y, a + s, y)
    if op == '⿲':
        return R + L(a + q, b, a + q, b + s) + L(a + 2 * q, b, a + 2 * q, b + s)
    if op == '⿳':
        return R + L(a, b + q, a + s, b + q) + L(a, b + 2 * q, a + s, b + 2 * q)
    if op == '⿴':
        return R + IN(a + q * .8, b + q * .8, s - 1.6 * q, s - 1.6 * q)
    if op == '⿻':
        return (f'<rect x="{a:.1f}" y="{b:.1f}" width="{s * .7:.1f}" height="{s * .7:.1f}" class="ls-idc {cls}"/>'
                f'<rect x="{a + s * .3:.1f}" y="{b + s * .3:.1f}" width="{s * .7:.1f}" height="{s * .7:.1f}" class="ls-idc ls-idc-in {cls}"/>')
    h = s / 2
    corner = {'⿹': (a, b + h), '⿸': (a + h, b + h), '⿺': (a + h, b), '⿽': (a, b), '⿵': (a + s / 4, b + h), '⿶': (a + s / 4, b),
              '⿷': (a + h, b + s / 4)}
    if op in corner:
        cx, cy = corner[op]
        return R + IN(cx + 1, cy + 1, h - 2, h - 2)
    return R


# ---------------------------------------------------------------- layout
LEAF_W, HEAD_W, PHR_W, DY, GAP = 54, 40, 40, 54, 6
GLYPH = 44   # leaf glyph box (px); 1.47x the first cut's 30px


class _Box:
    __slots__ = ('n', 'kids', 'w', 'x', 'y', 'kind')


def _measure(n, depth, boxes):
    b = _Box(); b.n = n; b.kind = n[0]; b.y = depth
    if n[0] == 'N':
        b.kids = [_measure(c, depth + 1, boxes) for c in n[2]]
        b.w = max(PHR_W, sum(k.w for k in b.kids) + GAP * (len(b.kids) - 1))
    elif n[0] == 'X':
        inner = _measure(n[2], depth, boxes)
        b.kids = [inner]; b.w = inner.w
    else:
        b.kids = []
        b.w = HEAD_W if n[0] == 'H' else (LEAF_W + 4 * max(0, len(n[2]) - 1) if n[0] == 'T' else LEAF_W)
    boxes.append(b)
    return b


def _place(b, x0):
    if b.kind == 'X':
        _place(b.kids[0], x0); b.x = b.kids[0].x; return
    if b.kids:
        tot = sum(k.w for k in b.kids) + GAP * (len(b.kids) - 1)
        cx = x0 + (b.w - tot) / 2
        for k in b.kids:
            _place(k, cx); cx += k.w + GAP
        b.x = (b.kids[0].x + b.kids[-1].x) / 2
    else:
        b.x = x0 + b.w / 2


def _label(lab):
    """'⿱P' -> ('⿱', 'P'); '⟨⿳⁰ᵢ⟩' -> ('⿳', '⁰ᵢ', trace)"""
    trace = lab.startswith('⟨')
    s = lab.strip('⟨⟩')
    return s[0], s[1:], trace


def leaf_svg(code, x, y, extra='', role_cls=''):
    """glyph (sprite <use>) with its Gardiner code under it, or, for a sign without Unicode,
    a dashed rounded box carrying the code once (no second caption)."""
    cp = codepoint(code) if code else None
    o = []
    if role_cls:
        o.append(role_cls)
    g = GLYPH
    if cp:
        o.append(f'<use href="#hg-{cp:05x}" x="{x - g / 2:.1f}" y="{y - g / 2:.1f}" width="{g}" height="{g}" class="ls-f-glyph"/>')
        o.append(f'<text x="{x:.1f}" y="{y + g / 2 + 11:.1f}" class="ls-t ls-code" text-anchor="middle">{esc(code)}{extra}</text>')
    else:
        o.append(f'<rect x="{x - 22:.1f}" y="{y - 16:.1f}" width="44" height="32" rx="7" class="ls-miss"/>'
                 f'<text x="{x:.1f}" y="{y + 4:.1f}" class="ls-t ls-misscode" text-anchor="middle">{esc(code)}{extra}</text>')
    return ''.join(o)


def render(tree, title='', n_signs=None, status='c', cls='', note=''):
    """strict-shell SVG. Returns (svg, W, H)."""
    boxes = []
    root = _measure(tree, 0, boxes)
    _place(root, 12)
    depth = max(b.y for b in boxes)
    has_move = any(b.kind == 'T' for b in boxes)
    TOP = 22
    W = root.w + 24
    H = TOP + depth * DY + 56 + (44 if has_move else 0)
    Y = lambda b: TOP + b.y * DY
    o = []
    edges, raise_links, heads = [], [], {}
    # edges
    for b in boxes:
        if b.kind == 'N':
            for k in b.kids:
                kk = k.kids[0] if k.kind == 'X' else k
                edges.append(f'<line x1="{b.x:.1f}" y1="{Y(b) + 9:.1f}" x2="{kk.x:.1f}" y2="{Y(kk) - (16 if kk.kind in "LTF" else 9):.1f}" class="ls-s-branch ls-edge"/>')
    # head-raising chains: raised head -> each trace of the same chain, as one dashed path
    def chains(b, out):
        if b.kind == 'X':
            return chains(b.kids[0], out)
        if b.kind != 'N':
            return
        if b.n[1].endswith('P'):
            bar = b.kids[1]; h = bar.kids[0]
            lab = h.n[1]
            if lab.endswith('ᵢ') and not lab.startswith('⟨'):
                seq = [h]; q = b
                while True:
                    c = q.kids[1].kids[1]
                    if c.kind == 'N' and c.n[1] == b.n[1] and c.kids[1].kids[0].n[1].startswith('⟨'):
                        seq.append(c.kids[1].kids[0]); q = c
                    else:
                        break
                out.append(seq)
        for k in b.kids:
            chains(k, out)
    seqs = []
    chains(root, seqs)
    for seq in seqs:
        d = f'M{seq[0].x - 14:.1f} {Y(seq[0]) + 4:.1f}'
        for prev, h in zip(seq, seq[1:]):
            d += f' C{prev.x - 26:.1f} {Y(prev) + 30:.1f} {h.x - 40:.1f} {Y(h) - 10:.1f} {h.x - 14:.1f} {Y(h) + 4:.1f}'
        raise_links.append(f'<path d="{d}" class="ls-raise-link ls-s-raise"/>')
    o += edges + raise_links
    # nodes
    for b in boxes:
        y = Y(b)
        if b.kind == 'N':
            op, rest, _ = _label(b.n[1])
            o.append(f'<rect x="{b.x - 17:.1f}" y="{y - 9:.1f}" width="34" height="18" rx="4" class="ls-f-panel2 ls-node"/>')
            o.append(idc_icon(op, b.x - 6, y, 12))
            o.append(f'<text x="{b.x + 4:.1f}" y="{y + 4.5:.1f}" class="ls-t ls-lab">{esc(rest)}</text>')
        elif b.kind == 'H':
            op, rest, tr = _label(b.n[1])
            c = 'ls-head ls-trace' if tr else 'ls-head'
            o.append(f'<g class="{c}"><rect x="{b.x - 18:.1f}" y="{y - 10:.1f}" width="36" height="20" rx="5" class="ls-headbox"/>')
            o.append(idc_icon(op, b.x - 7, y, 13, 'ls-s-headop'))
            o.append(f'<text x="{b.x + 3:.1f}" y="{y + 4.5:.1f}" class="ls-t ls-headlab">{esc(rest)}</text></g>')
            if tr:
                o.append(f'<text x="{b.x - 21:.1f}" y="{y + 4.5:.1f}" class="ls-t ls-tracebr" text-anchor="end">⟨</text>'
                         f'<text x="{b.x + 21:.1f}" y="{y + 4.5:.1f}" class="ls-t ls-tracebr">⟩</text>')
        elif b.kind == 'L':
            o.append(leaf_svg(b.n[1], b.x, y))
        elif b.kind == 'F':
            o.append(f'<rect x="{b.x - 17:.1f}" y="{y - 14:.1f}" width="34" height="28" rx="12" class="ls-frame"/>'
                     f'<line x1="{b.x + 17:.1f}" y1="{y - 12:.1f}" x2="{b.x + 17:.1f}" y2="{y + 12:.1f}" class="ls-frame"/>'
                     f'<text x="{b.x:.1f}" y="{y + 27:.1f}" class="ls-t ls-code" text-anchor="middle">⊂cart⊃</text>')
        elif b.kind == 'T':
            codes = b.n[2]
            o.append(f'<rect x="{b.x - b.w / 2 + 2:.1f}" y="{y - 15:.1f}" width="{b.w - 4:.1f}" height="30" rx="6" class="ls-tracebox"/>')
            o.append(f'<text x="{b.x:.1f}" y="{y + 4:.1f}" class="ls-t ls-tracecode" text-anchor="middle">⟨t{esc(b.n[1])}⟩</text>')
            o.append(f'<text x="{b.x:.1f}" y="{y + 27:.1f}" class="ls-t ls-code" text-anchor="middle">{esc(" ".join(codes))}</text>')
        elif b.kind == 'X':
            inner = b.kids[0]
            o.append(f'<text x="{inner.x + 20:.1f}" y="{Y(inner) - 10:.1f}" class="ls-t ls-moveidx">{esc(b.n[1])}</text>')
    # movement arrows (trace -> landing), swept under the tree
    lands = {b.n[1]: b for b in boxes if b.kind == 'X'}
    base = TOP + depth * DY + 40
    for b in boxes:
        if b.kind == 'T' and b.n[1] in lands:
            L = lands[b.n[1]].kids[0]
            ly = Y(L) + (36 if L.kind == 'L' else 10)
            d = f'M{b.x:.1f} {Y(b) + 36:.1f} C{b.x:.1f} {base + 34:.1f} {L.x:.1f} {base + 34:.1f} {L.x:.1f} {ly + 6:.1f}'
            o.append(f'<path d="{d}" class="ls-move ls-s-hook"/>')
            o.append(f'<path d="M{L.x - 5:.1f} {ly + 14:.1f} L{L.x:.1f} {ly + 4:.1f} L{L.x + 5:.1f} {ly + 14:.1f} Z" class="ls-f-hook"/>')
    br = bracket(tree)
    t = f'<title>{esc(title)}</title>' if title else ''
    svg = (f'<svg class="lsv lsv-shell{(" " + cls) if cls else ""}" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" '
           f'role="img" aria-label="{esc(br)}" data-shell="{esc(br)}" data-n="{n_signs if n_signs is not None else len(sign_leaves(tree))}" '
           f'data-status="{status}">{t}{"".join(o)}</svg>')
    return svg, W, H


# ---------------------------------------------------------------- layer B (function trees), themed, analysis unchanged
ROLE_FAM = {'PHON1': 'phon', 'PHON2': 'phon', 'PHON3': 'phon', 'PHON': 'phon', 'COMPL': 'compl', 'DET': 'det', 'LOGO': 'logo',
            'INFL': 'infl', 'FEM': 'infl', 'PL': 'pl', 'STROKE': 'stroke', 'SUFF': 'infl', 'OPEN': 'open'}


def render_b(t, code_of, role_of=None, label_of=None, title=''):
    """layer-B tree ({'op','kids'} / {'id','role','head'}) as themed SVG; leaves keep their role and _H head mark.
    Role colour plus a non-colour cue (shape/dash) per role family."""
    leaves = []

    def lv(n):
        if 'id' in n:
            leaves.append(n)
        else:
            for k in n['kids']:
                lv(k)
    lv(t)

    def h(n):
        return 0 if 'id' in n else 1 + max(h(k) for k in n['kids'])
    Hh = h(t)
    DX, TOP = 66, 22
    pos = {}

    def place(n, d):
        if 'id' in n:
            x = DX / 2 + DX * leaves.index(n); pos[id(n)] = (x, TOP + 56 * Hh); return x
        xs = [place(k, d + 1) for k in n['kids']]
        x = sum(xs) / len(xs); pos[id(n)] = (x, TOP + 56 * d); return x
    place(t, 0)
    W = max(DX * len(leaves), 60)
    Ht = TOP + 56 * Hh + 80
    o = []

    def draw(n):
        x, y = pos[id(n)]
        if 'id' in n:
            return
        for k in n['kids']:
            kx, ky = pos[id(k)]
            o.append(f'<line x1="{x:.1f}" y1="{y + 8:.1f}" x2="{kx:.1f}" y2="{ky - 30:.1f}" class="ls-s-branch ls-edge"/>')
            draw(k)
        o.append(f'<text x="{x:.1f}" y="{y + 4:.1f}" class="ls-t ls-bop" text-anchor="middle">{esc(n["op"])}</text>')
    draw(t)
    for n in leaves:
        x, y = pos[id(n)]
        role = role_of(n['id']) if role_of else (n.get('role') or '')
        fam = ROLE_FAM.get((role or '').upper(), ROLE_FAM.get(re.sub(r'\d', '', role or '').upper(), 'none'))
        shape = (f'<rect x="{x - 28:.1f}" y="{y - 27:.1f}" width="56" height="54" rx="3" class="ls-role ls-r-{fam}"/>' if fam == 'logo'
                 else f'<circle cx="{x:.1f}" cy="{y:.1f}" r="28" class="ls-role ls-r-{fam}"/>')
        if fam == 'det':
            shape += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="24" class="ls-role-in ls-r-{fam}"/>'
        lab = (label_of(n) if label_of else ((n.get('role') or '') + ('_H' if n.get('head') else '')))
        o.append(leaf_svg(code_of(n['id']), x, y, '', shape))
        o.append(f'<text x="{x:.1f}" y="{y + 50:.1f}" class="ls-t ls-role-lab{" ls-headrole" if n.get("head") else ""}" text-anchor="middle">{esc(lab)}</text>')
    svg = (f'<svg class="lsv lsv-b" viewBox="0 0 {W:.0f} {Ht:.0f}" width="{W:.0f}" height="{Ht:.0f}" role="img" '
           f'aria-label="{esc(title)}">{"".join(o)}</svg>')
    return svg, W, Ht


LEGEND_ITEMS = [
    ('head', '<rect x="2" y="2" width="24" height="12" rx="3" class="ls-headbox"/>', '演算子の主要部（X⁰）', 'operator head (X⁰)'),
    ('raise', '<path d="M2 8 H26" class="ls-raise-link ls-s-raise"/>', '主要部の繰り上げ（X⁰ᵢ … ⟨X⁰ᵢ⟩）', 'head raising (X⁰ᵢ … ⟨X⁰ᵢ⟩)'),
    ('move', '<path d="M3 13 C8 1 20 1 25 12" class="ls-move ls-s-hook"/>', '移動の候補（痕跡 → 着地点）', 'movement candidate (trace → landing site)'),
    ('miss', '<rect x="4" y="1" width="20" height="14" rx="4" class="ls-miss"/>', 'Unicode にない記号（ガーディナー番号）', 'sign without Unicode (Gardiner code)'),
    ('cart', '<rect x="3" y="2" width="22" height="12" rx="6" class="ls-frame"/>', 'カルトゥーシュ（⿴ の Spec として表示）', 'cartouche (shown as the Spec of ⿴)'),
]


def legend(bi, items=('head', 'raise', 'move', 'miss', 'cart')):
    li = ''.join(f'<li><svg viewBox="0 0 28 16" aria-hidden="true">{svg}</svg>{bi(ja, en)}</li>'
                 for k, svg, ja, en in LEGEND_ITEMS if k in items)
    return f'<ul class="ls-legend">{li}</ul>'


def legend_b(bi):
    fams = [('phon', '音（PHON）', 'phonogram (PHON)', 'circle'), ('compl', '補音（COMPL）', 'complement (COMPL)', 'dashed'),
            ('det', '限定符（DET）', 'determinative (DET)', 'double ring'), ('logo', '表語（LOGO）', 'logogram (LOGO)', 'square'),
            ('infl', '語尾（INFL など）', 'ending (INFL etc.)', 'dotted'), ('open', '未決（OPEN）', 'open (OPEN)', 'grey dashed')]
    li = ''.join(f'<li><svg viewBox="0 0 28 16" aria-hidden="true">'
                 + (f'<rect x="6" y="1" width="16" height="14" rx="2" class="ls-role ls-r-{f}"/>' if f == 'logo' else f'<circle cx="14" cy="8" r="6.5" class="ls-role ls-r-{f}"/>')
                 + (f'<circle cx="14" cy="8" r="4" class="ls-role-in ls-r-{f}"/>' if f == 'det' else '')
                 + f'</svg>{bi(ja, en)} <small>· {cue}</small></li>' for f, ja, en, cue in fams)
    return f'<ul class="ls-legend">{li}</ul>'


def frame(svg, W, bi=None, tools=True, uid='', status='c'):
    """kanji-style stage frame: scrollable, Fit / 100% / Fullscreen when the figure is wide."""
    tool = ''
    if tools and bi:
        tool = (f'<div class="ls-tools"><button type="button" data-ls="fit" aria-pressed="false">{bi("全体", "Fit")}</button>'
                f'<button type="button" data-ls="full" aria-pressed="false">{bi("原寸", "100%")}</button>'
                f'<button type="button" data-ls="open">{bi("全画面", "Fullscreen")}</button></div>'
                f'<dialog class="ls-dlg"><div class="ls-dlg-bar"><span>{bi("殻の図", "Shell figure")}</span>'
                f'<button type="button" data-ls="close">{bi("閉じる", "Close")} ✕</button></div><div class="ls-dlg-body"></div></dialog>')
    return (f'<div class="ls-stage is-{status}"{(" id=" + chr(34) + uid + chr(34)) if uid else ""}>{tool}<div class="ls-frame">'
            f'<div class="ls-scroll" tabindex="0" style="--natw:{W:.0f}px">{svg}</div></div></div>')
