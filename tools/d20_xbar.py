#!/usr/bin/env python3
"""Parallel (for Grant to approve, t141u): d20 layer A drawn in X-bar notation, with the partial group built so far
drawn at every intermediate node (XP and X′), so a reader can watch the cartouche assemble merge by merge.

Notation over graphic layout, not syntax. Template: shared syntax-trees renderer v0.4.0 (Syntax · Semantics ·
Interface); Grant's notation as on the kanji site: XP / X′ / X⁰, specifier first, then complement, head last;
covert operator heads (empty: true) drawn as a dashed box round the real IDC glyph (KM IDC font).
Quadrat 7 uses the host-headed insertion reading (cobra I10 with ankh at ⟨bs⟩ and t-over-land at ⟨b⟩), shown only
here; the SETTLED layer A in rahman.drv is unchanged. n-ary groups are binarised for display (balanced, front part
as specifier); the order of binarisation is a display choice.

Partial-group images are composed SVG: Noto Sans Egyptian Hieroglyphs outlines (OFL 1.1) placed by a small quadrat
layout (⿱ stacks, ⿰ sets side by side, insertion puts a group in a corner region of the host, empty slots are
dashed boxes). No font shaping is needed (Noto has none for the format controls).
Output: data/trees/d20x-*.{ja,en}.svg, data/trees/d20x.json (brackets, step captions), tools/trees/d20x-*.json."""
import copy, html, json, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ST = Path(os.environ.get('SYNTAX_TREES', '/workspace/syntax-trees'))
OUT = ROOT / 'data/trees'; JS = ROOT / 'tools/trees'
sys.path.insert(0, str(ST)); import render_tree as RT
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen

FONT = TTFont(str(ROOT / 'site/fonts/NotoSansEgyptianHieroglyphs-Regular.woff2'))
GS, CM = FONT.getGlyphSet(), FONT.getBestCmap()
_bb, _path = {}, {}
def bbox(cp):
    if cp not in _bb:
        p = BoundsPen(GS); GS[CM[cp]].draw(p); _bb[cp] = p.bounds
    return _bb[cp]
def gpath(cp):
    if cp not in _path:
        p = SVGPathPen(GS); GS[CM[cp]].draw(p); _path[cp] = p.getCommands()
    return _path[cp]

# ---------------------------------------------------------------- signs (Gardiner number, glyph, sound, picture)
SIGN = {  # code: (code point, sound, picture EN, picture JA, short EN, short JA)
 'Q3': (0x132AA, 'p', 'stool', '腰掛け', 'stool', '腰掛け'),
 'X1': (0x133CF, 't', 'bread loaf', 'パン', 'loaf', 'パン'),
 'V4': (0x1336F, 'wꜣ', 'lasso', '投げ縄', 'lasso', '投げ縄'),
 'E23': (0x130ED, 'l', 'lying lion', '伏せたライオン', 'lion', 'ライオン'),
 'Aa15': (0x1341D, 'm', 'unidentified sign', '形の分からない記号', 'sign', '記号'),
 'M17': (0x131CB, 'i', 'flowering reed', '花咲く葦', 'reed', '葦'),
 'S29': (0x132F4, 's', 'folded cloth', 'たたんだ布', 'cloth', '布'),
 'S34': (0x132F9, 'ꜥnḫ', 'sandal strap (ankh)', 'サンダルの紐（アンク）', 'ankh', 'アンク'),
 'I10': (0x13193, 'ḏ', 'cobra', 'コブラ', 'cobra', 'コブラ'),
 'N17': (0x131FF, 'land', 'strip of land', '細長い土地', 'land', '土地'),
 'V28': (0x1339B, 'ḥ', 'twisted wick', 'よった灯心', 'wick', '灯心'),
 'U6': (0x13338, 'mr', 'hoe', '鍬', 'hoe', '鍬'),
}
def gloss(code, lang, short=False):
    cp, snd, pe, pj, se, sj = SIGN[code]
    pic = (sj if lang == 'ja' else se) if short else (pj if lang == 'ja' else pe)
    if code == 'N17': return f'{pic} → ' + ('決定詞' if lang == 'ja' else 'det.')
    return f'{pic} → {snd}'

# ---------------------------------------------------------------- quadrat layout for the pictures (em units, y down)
GAP = .07
def nat(cp):
    x0, y0, x1, y1 = bbox(cp); return (x1 - x0) / 1000, (y1 - y0) / 1000
# group: ('s', code) | ('v', [g]) | ('h', [g]) | ('slot', w, h) | ('ins', code, [(pos, g)]) | ('line', [g]) | ('cart', g, dashed)
INS_REGION = {('I10', 'bs'): (.02, .36, .34, 1.0), ('I10', 'b'): (.32, .30, .82, 1.0)}  # x0,y0,x1,y1 in em of the host box (Noto I10)
def lay(g):
    """-> (w, h, items); items: ('g', cp, x, y, k) glyph with its bbox top-left at x,y scaled k; ('slot', x, y, w, h); ('cart', x, y, w, h, dashed)."""
    t = g[0]
    if t == 's':
        w, h = nat(SIGN[g[1]][0]); return w, h, [('g', SIGN[g[1]][0], 0, 0, 1)]
    if t == 'slot':
        return g[1], g[2], [('slot', 0, 0, g[1], g[2])]
    if t == 'blank':
        return g[1], g[2], []
    if t in ('v', 'h', 'line'):
        parts = [lay(x) for x in g[1]]
        if t == 'line':   # every quadrat fits a 1-em cell height
            parts = [scale(p, min(1, 1 / p[1])) for p in parts]
        gap = .16 if t == 'line' else GAP
        if t == 'v':
            W = max(p[0] for p in parts); y = 0; items = []
            for w, h, it in parts:
                items += move(it, (W - w) / 2, y); y += h + gap
            return W, y - gap, items
        H = max(p[1] for p in parts) if t == 'h' else 1; x = 0; items = []
        for w, h, it in parts:
            items += move(it, x, (H - h) / 2); x += w + gap
        return x - gap, H, items
    if t == 'ins':
        hw, hh = nat(SIGN[g[1]][0]); items = [('g', SIGN[g[1]][0], 0, 0, 1)]
        for pos, sub in g[2]:
            x0, y0, x1, y1 = INS_REGION[(g[1], pos)]
            w, h, it = lay(sub); k = min((x1 - x0) / w, (y1 - y0) / h) * .92
            items += move([*map(lambda i: sc(i, k), it)], x0 + ((x1 - x0) - w * k) / 2, y1 - h * k)
        return hw, hh, items
    if t == 'cart':
        w, h, it = lay(g[1]); px, py, tie = .22, .14, .16
        W, H = w + 2 * px + tie, h + 2 * py
        return W, H, [('cart', 0, 0, W - tie, H, g[2])] + move(it, px, py)
    raise ValueError(t)
def sc(i, k):
    if i[0] == 'g': return ('g', i[1], i[2] * k, i[3] * k, i[4] * k)
    return (i[0], i[1] * k, i[2] * k, i[3] * k, i[4] * k) + tuple(i[5:])
def scale(p, k): return p[0] * k, p[1] * k, [sc(i, k) for i in p[2]]
def move(items, dx, dy):
    return [(i[0], i[1], i[2] + dx, i[3] + dy, i[4]) if i[0] == 'g' else (i[0], i[1] + dx, i[2] + dy) + tuple(i[3:]) for i in items]

def picture(g, px_h, pre, used, max_w=None):
    """Composed SVG <g> for group g, height px_h px, top-left at (0,0). Returns (svg, w_px, h_px)."""
    w, h, items = lay(g); k = px_h            # px_h = pixels per em (same scale at every node)
    if h * k > px_h * 1.15: k = px_h * 1.15 / h
    if max_w and w * k > max_w: k = max_w / w
    o = []
    for i in items:
        if i[0] == 'g':
            cp, x, y, s = i[1:]; x0, y0, x1, y1 = bbox(cp); used.add(cp)
            o.append(f'<use href="#{pre}-g{cp:X}" transform="translate({(x - s * x0 / 1000) * k:.2f} {(y + s * y1 / 1000) * k:.2f}) scale({s * k / 1000:.5f} {-s * k / 1000:.5f})"/>')
        elif i[0] == 'slot':
            o.append(f'<rect class="qslot" x="{i[1] * k:.2f}" y="{i[2] * k:.2f}" width="{i[3] * k:.2f}" height="{i[4] * k:.2f}" rx="2"/>')
        else:
            x, y, W, H, dashed = i[1:]; r = H * k / 2
            cls = 'qcart' + (' qslot' if dashed else '')
            o.append(f'<rect class="{cls}" x="{x * k:.2f}" y="{y * k:.2f}" width="{W * k:.2f}" height="{H * k:.2f}" rx="{r:.2f}"/>'
                     f'<line class="{cls}" x1="{(x + W) * k + 4:.2f}" y1="{(y + .12 * H) * k:.2f}" x2="{(x + W) * k + 4:.2f}" y2="{(y + .88 * H) * k:.2f}"/>')
    return ''.join(o), w * k, h * k

# ---------------------------------------------------------------- tree builders (Grant's notation)
class B:
    def __init__(s, lang, short): s.lang, s.short, s.n, s.img, s.leafimg, s.steps = lang, short, 0, {}, {}, []
    def nid(s, p='x'): s.n += 1; return f'{p}{s.n}'
    def leaf(s, code, nid):
        return {'label': code, 'id': nid, 'leaf': chr(SIGN[code][0]), 'lang': 'egy', 'gloss': gloss(code, s.lang, s.short)}, ('s', code)
    def head(s, sym):
        return {'label': sym + '⁰', 'id': s.nid('h'), 'head': True, 'empty': True}
    def xp(s, sym, spec, comp, glue, cap_bar, cap_p):
        """spec/comp: (json, group). glue(spec_group or slot, comp_group) -> group. Records two steps."""
        (sj, sg), (cj, cg) = spec, comp
        bar = {'label': sym + "'", 'id': s.nid('b'), 'children': [cj, s.head(sym)]}
        w, h, _ = lay(sg); slot = ('slot', w, h)
        s.img[bar['id']] = glue(slot, cg); s.steps.append((bar['id'], cap_bar))
        top = {'label': sym + 'P', 'id': s.nid('p'), 'children': [sj, bar]}
        s.img[top['id']] = glue(sg, cg); s.steps.append((top['id'], cap_p))
        return top, glue(sg, cg)

def V(a, b): return ('v', [a, b])
def H(a, b): return ('h', [a, b])

def pt(b, i1, i2):
    cj = b.lang == 'ja'
    return b.xp('⿱', b.leaf('Q3', i1), b.leaf('X1', i2), V,
                ('パン t が ⿱ の下の枠に入る。上はまだ空いている。' if cj else 'The bread-loaf t takes the lower slot of ⿱; the upper slot is still empty.'),
                ('腰掛け p が上に入り、パン t がその下に収まる。一つの方形 p/t ができる。' if cj else 'The stool p fills the upper slot: the loaf t tucks under the stool, one quadrat p/t.'))
def lm(b):
    cj = b.lang == 'ja'
    return b.xp('⿱', b.leaf('E23', 'n4'), b.leaf('Aa15', 'n5'), V,
                ('平たい記号 m が ⿱ の下の枠に入る。上はまだ空いている。' if cj else 'The flat sign m takes the lower slot of ⿱; the upper slot is still empty.'),
                ('伏せたライオン l が上に乗る。横に長い二つの記号を積んで、一つの方形 l/m になる。' if cj else 'The lying lion l lies on top: two long, low signs stacked into one quadrat l/m.'))
def q7(b):
    cj = b.lang == 'ja'
    tl, tlg = b.xp('⿱', b.leaf('X1', 'n11'), b.leaf('N17', 'n12'), V,
                   ('細長い土地（決定詞）が ⿱ の下の枠に入る。' if cj else 'The strip of land (a determinative, not read aloud) takes the lower slot of ⿱.'),
                   ('パン t がその上に乗り、小さな組 t/土地 ができる。' if cj else 'The loaf t sits on top: a small group t over land.'))
    host = {'label': 'I10⁰', 'id': 'n10', 'head': True, 'leaf': chr(SIGN['I10'][0]), 'lang': 'egy', 'gloss': gloss('I10', b.lang, b.short)}
    bar = {'label': "I10'", 'id': b.nid('b'), 'children': [tl, host]}
    g_bar = ('ins', 'I10', [('bs', ('slot', *lay(('s', 'S34'))[:2])), ('b', tlg)])
    b.img[bar['id']] = g_bar
    b.steps.append((bar['id'], 'コブラ I10 が主要部である。胴の下の隅 ⟨b⟩ に t/土地 を入れる。頭の下 ⟨bs⟩ はまだ空いている。' if cj else
                    'The cobra I10 is the head here. It takes t-over-land into the corner under its body ⟨b⟩; the corner under its head ⟨bs⟩ is still empty.'))
    spec, _ = b.leaf('S34', 'n9')
    top = {'label': 'I10P', 'id': b.nid('p'), 'children': [spec, bar]}
    g = ('ins', 'I10', [('bs', ('s', 'S34')), ('b', tlg)])
    b.img[top['id']] = g
    b.steps.append((top['id'], 'アンク ꜥnḫ がコブラの頭の下 ⟨bs⟩ に入り、方形 ꜥnḫ ḏt「永遠に生きる」ができる。' if cj else
                    'The ankh ꜥnḫ goes under the cobra\'s head ⟨bs⟩: the quadrat ꜥnḫ ḏt, "living forever", is complete.'))
    return top, g

def quad_names(lang):
    if lang == 'ja': return ['p/t', 'wꜣ', 'l/m', 'i', 'i', 's', 'ꜥnḫ ḏt', 'p/t', 'ḥ', 'mr', 'i', 'i']
    return ['p/t', 'wꜣ', 'l/m', 'i', 'i', 's', 'ꜥnḫ ḏt', 'p/t', 'ḥ', 'mr', 'i', 'i']
LINE_CODES = [('Q3', 'X1'), 'V4', ('E23', 'Aa15'), 'M17', 'M17', 'S29', 'Q7', ('Q3', 'X1'), 'V28', 'U6', 'M17', 'M17']
LEAF_IDS = ['n1', 'n3', 'n4', 'n6', 'n7', 'n8', 'n9', 'n13', 'n15', 'n16', 'n17', 'n18']
def quad_group(k):
    c = LINE_CODES[k]
    if c == 'Q7': return ('ins', 'I10', [('bs', ('s', 'S34')), ('b', V(('s', 'X1'), ('s', 'N17')))])
    if isinstance(c, tuple): return V(('s', c[0]), ('s', c[1]))
    return ('s', c)

def compact(lang):
    """Whole cartouche, quadrats collapsed to their finished picture (insides in the close-ups)."""
    b = B(lang, True); cj = lang == 'ja'; names = quad_names(lang)
    items = []
    for k in range(12):
        c = LINE_CODES[k]
        if isinstance(c, str) and c != 'Q7':
            j, g = b.leaf(c, LEAF_IDS[k])
        else:
            nid = f'q{k + 1}'; g = quad_group(k)
            lab = {'Q7': 'I10P'}.get(c, '⿱P')
            j = {'label': lab, 'id': nid, 'leaf': '\u2003\u2003', 'lang': 'egy',
                 'gloss': names[k]}
            b.leafimg[nid] = g
        items.append((j, g, k))
    def build(seq):
        if len(seq) == 1: return seq[0][0], seq[0][1], (seq[0][2], seq[0][2])
        m = (len(seq) + 1) // 2
        sj, sg, (a0, a1) = build(seq[:m]); cjj, cg, (b0, b1) = build(seq[m:])
        line = lambda x, y: ('line', (x[1] if x[0] == 'line' else [x]) + (y[1] if y[0] == 'line' else [y]))
        rng = lambda a, z: (f'{a + 1}' if a == z else f'{a + 1}–{z + 1}')
        bar = {'label': "L'", 'id': b.nid('b'), 'children': [cjj, b.head('L')]}
        w, h, _ = lay(('line', sg[1]) if sg[0] == 'line' else sg)
        b.img[bar['id']] = line(('slot', w, min(1, h)), cg)
        b.steps.append((bar['id'], f'方形 {rng(b0, b1)} が行の後ろの部分になる。前に空きの枠が残る。' if cj else (f'Quadrat {b0 + 1} becomes' if b0 == b1 else f'Quadrats {rng(b0, b1)} become') + ' the back part of the line; a slot waits in front.'))
        top = {'label': 'LP', 'id': b.nid('p'), 'children': [sj, bar]}
        g = line(sg, cg); b.img[top['id']] = g
        b.steps.append((top['id'], f'方形 {rng(a0, a1)} が前に入り、方形 {a0 + 1}–{b1 + 1} の行ができる。' if cj else (f'Quadrat {a0 + 1} fills' if a0 == a1 else f'Quadrats {rng(a0, a1)} fill') + f' the front slot: the line now runs from quadrat {a0 + 1} to {b1 + 1}.'))
        return top, g, (a0, b1)
    lp, lg, _ = build(items)
    lg = lg if lg[0] == 'line' else ('line', [lg])
    bar = {'label': "⿴'", 'id': b.nid('b'), 'children': [lp, b.head('⿴')]}
    b.img[bar['id']] = ('cart', lg, True)
    b.steps.append((bar['id'], '十二の方形の行全体が、枠を待つ。' if cj else 'The whole line of twelve quadrats waits for its frame.'))
    frame = {'label': 'Frame', 'id': 'frame', 'leaf': '\u2003\u2003', 'lang': 'egy', 'gloss': '王名の輪' if cj else 'name ring'}
    b.leafimg['frame'] = ('cart', ('blank', 1.1, .7), False)
    top = {'label': '⿴P', 'id': b.nid('p'), 'children': [frame, bar]}
    b.img[top['id']] = ('cart', lg, False)
    b.steps.append((top['id'], 'カルトゥーシュの輪が行を囲む。中は王の名と称号である。' if cj else 'The cartouche ring closes round the line: inside is a king\'s name and titles.'))
    return b, top

def closeup(lang, which):
    b = B(lang, False)
    t, _ = {'pt': lambda: pt(b, 'n1', 'n2'), 'lm': lambda: lm(b), 'q7': lambda: q7(b)}[which]()
    return b, t

# ---------------------------------------------------------------- rendering
EGY = re.compile('[\U00013000-\U0001345F\u2003]')
CJK = re.compile('[\u3000-\u9fff\uff00-\uffef]')
GLYPH_PX, SHIFT = 30, 20
def patch(b, ih, lih):
    orig_tw, orig_own = RT.tw, RT.Layout.own_w
    cm, hm = FONT.getBestCmap(), FONT['hmtx']
    def tw(s, kind='label', size=RT.LS):
        if kind == 'leaf' and s and EGY.search(s):
            return sum(GLYPH_PX * hm[cm[ord(c)]][0] / 1000 if ord(c) in cm else GLYPH_PX for c in s) + 4
        if s and CJK.search(s):
            return sum(size * 1.02 if CJK.match(c) else orig_tw(c, kind, size) for c in s)
        return orig_tw(s, kind, size)
    pics = {}
    def own_w(self, n):
        w = orig_own(self, n); i = n.get('id')
        if i in b.img:
            _, pw, _ = picture(b.img[i], ih, 'tmp', set()); w = max(w, pw + 44)
        if i in b.leafimg:
            _, pw, _ = picture(b.leafimg[i], lih, 'tmp', set()); w = max(w, pw + 14)
        return w
    RT.tw = tw; RT.Layout.own_w = own_w
    return lambda: (setattr(RT, 'tw', orig_tw), setattr(RT.Layout, 'own_w', orig_own))

def render(doc, b, pre, ih, lih):
    undo = patch(b, ih, lih)
    try:
        errs = RT.validate(doc)
        if errs: raise SystemExit(f"{doc['id']}: {errs}")
        svg = RT.render_svg(doc, prefix=pre)
        br = RT.bracket(doc, True)
        for n in walk(doc['tree']):
            if n.get('id') in b.leafimg:
                br = br.replace('\u2003\u2003', ''.join(chr(c) for c in signs_of(b.leafimg[n['id']])), 1)
    finally:
        undo()
    pos = {m.group(1): (float(m.group(2)), float(m.group(3)))
           for m in re.finditer(rf'<text class="lbl[^"]*" id="{pre}-n-([^"]+)" x="([-\d.]+)" y="([-\d.]+)"', svg)}
    used, add = set(), []
    stepno = {nid: k + 1 for k, (nid, _) in enumerate(b.steps)}
    # move hieroglyph leaves (and their glosses) down, as in d20_trees.py
    xs = set(re.findall(r'<text class="leaf" x="([^"]+)" y="[\d.]+"[^>]*lang="egy"', svg))
    svg = re.sub(r'(<text class="leaf" x="[^"]+" y=")([\d.]+)("[^>]*lang="egy")', lambda m: f'{m.group(1)}{float(m.group(2)) + SHIFT:g}{m.group(3)}', svg)
    svg = re.sub(r'(<text class="gloss" x="([^"]+)" y=")([\d.]+)(")', lambda m: f'{m.group(1)}{float(m.group(3)) + SHIFT:g}{m.group(4)}' if m.group(2) in xs else m.group(0), svg)
    # node pictures below the label; branches to children start below the picture
    shift_from = {}
    for nid, g in b.img.items():
        x, y = pos[nid]; ly = y - 6        # node y (label baseline is y+6)
        s, pw, ph = picture(g, ih, pre, used)
        top = ly + 14
        add.append(f'<g class="qpic" transform="translate({x - pw / 2:.2f} {top:.2f})">{s}</g>')
        if nid in stepno:
            add.append(f'<g class="stepno"><circle cx="{x - pw / 2 - 13:.1f}" cy="{top + ph / 2:.1f}" r="9"/><text x="{x - pw / 2 - 13:.1f}" y="{top + ph / 2 + 4:.1f}" text-anchor="middle">{stepno[nid]}</text></g>')
        shift_from[(f'{x:.1f}'.rstrip('0').rstrip('.'), f'{ly + 9:.1f}'.rstrip('0').rstrip('.'))] = top + ph + 5
    def br_fix(m):
        k = (m.group(1), m.group(2))
        return f'<line class="branch" x1="{m.group(1)}" y1="{shift_from[k]:.1f}"' if k in shift_from else m.group(0)
    svg = re.sub(r'<line class="branch" x1="([-\d.]+)" y1="([-\d.]+)"', br_fix, svg)
    for nid, g in b.leafimg.items():
        x, y = pos[nid]; ly = y - 6
        s, pw, ph = picture(g, lih, pre, used)
        add.append(f'<g class="qpic" transform="translate({x - pw / 2:.2f} {ly + 30 + (28 - ph) / 2:.2f})">{s}</g>')
    # covert heads: dashed box round the IDC glyph (as on the kanji site)
    heads = {n['id'] for n in walk(doc['tree']) if n.get('empty') and n.get('head')}
    def hb(m):
        nid, x, y = m.group(1), float(m.group(2)), float(m.group(3))
        if nid not in heads: return m.group(0)
        lab = next(n['label'] for n in walk(doc['tree']) if n.get('id') == nid)
        w = RT.label_width(lab, True, True) + 10
        return f'<rect class="empty-head" x="{x - w / 2:.1f}" y="{y - 16:.1f}" width="{w:.1f}" height="22" rx="2" aria-hidden="true"/>' + m.group(0)
    svg = re.sub(rf'<text class="lbl[^"]*" id="{pre}-n-([^"]+)" x="([-\d.]+)" y="([-\d.]+)"', hb, svg)
    defs = ''.join(f'<path id="{pre}-g{cp:X}" d="{gpath(cp)}"/>' for cp in sorted(used))
    svg = svg.replace('<defs>', f'<defs>{defs}', 1)
    svg = svg.replace('</svg>', ''.join(add) + '</svg>')
    vb = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"', svg)
    svg = svg.replace(vb.group(0), f'viewBox="{vb.group(1)} {vb.group(2)} {vb.group(3)} {float(vb.group(4)) + SHIFT + 8:g}"', 1)
    return svg, br

def signs_of(g):
    if g[0] == 's': return [SIGN[g[1]][0]]
    if g[0] == 'ins': return [SIGN[g[1]][0]] + [c for _, x in g[2] for c in signs_of(x)]
    if g[0] in ('v', 'h', 'line'): return [c for x in g[1] for c in signs_of(x)]
    if g[0] == 'cart': return [0x13379] + signs_of(g[1]) + [0x1337A]
    return []

def walk(n):
    yield n
    for c in n.get('children') or []: yield from walk(c)

def main():
    figs = {}
    for lang in ('ja', 'en'):
        for key, title, summary, mk, ih, lih, params in [
            ('d20x-cart', 'd20 layer A in X-bar notation: the whole cartouche, assembling merge by merge (Parallel, HYPOTHESIS)',
             'Cartouche frame as specifier of a covert ⿴ head over the line; the line of 12 quadrats binarised for display; each intermediate node shows the partial group built so far.',
             lambda: compact(lang), 30, 26, {'show-bar-levels': True, 'sibling-gap': 3, 'level-gap': 92}),
            ('d20x-q7', 'd20 quadrat 7 (ꜥnḫ ḏt) in X-bar notation, host-headed insertion (Parallel, HYPOTHESIS)',
             'I10P: the cobra I10 is the head; t over land fills the corner under its body, then the ankh fills the corner under its head.',
             lambda: closeup(lang, 'q7'), 42, 0, {'show-bar-levels': True, 'sibling-gap': 22, 'level-gap': 104}),
            ('d20x-pt', 'd20 quadrat p/t in X-bar notation (Parallel, HYPOTHESIS)', '⿱P: stool p over bread loaf t, with a covert ⿱ head.',
             lambda: closeup(lang, 'pt'), 42, 0, {'show-bar-levels': True, 'sibling-gap': 22, 'level-gap': 104}),
            ('d20x-lm', 'd20 quadrat l/m in X-bar notation (Parallel, HYPOTHESIS)', '⿱P: lying lion l over the flat sign m, with a covert ⿱ head.',
             lambda: closeup(lang, 'lm'), 42, 0, {'show-bar-levels': True, 'sibling-gap': 22, 'level-gap': 104})]:
            b, tree = mk()
            doc = {'id': key, 'title': title, 'status': 'hypothesis', 'lang': lang,
                   'source': 'data/derivations/rahman.drv (d20, layer A); quadrat 7 as host-headed insertion (Parallel only)',
                   'params': params, 'alt': {'summary': summary}, 'tree': tree}
            svg, br = render(doc, b, f'{key}-{lang}', ih, lih)
            (OUT / f'{key}.{lang}.svg').write_text(svg + '\n', encoding='utf8')
            j = copy.deepcopy(doc); j['images'] = {k: v for k, v in {**b.img, **b.leafimg}.items()}
            (JS / f'{key}.{lang}.json').write_text(json.dumps(j, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
            figs.setdefault(key, {})[lang] = {'bracket': br, 'steps': [c for _, c in b.steps],
                                              'w': float(re.search(r'--w:([\d.]+)', svg).group(1))}
    (OUT / 'd20x.json').write_text(json.dumps(figs, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    print({k: {l: (round(v['w']), len(v['steps'])) for l, v in d.items()} for k, d in figs.items()})

if __name__ == '__main__':
    main()
