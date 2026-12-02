"""Layer A (layout) for each word of BM EA 581, beside the layer-B bracket.

Layer B is the bracket already stored in data/running-text.json. This module only reads it.
Layer A is taken from the HieroJax quadrats (data/ea581-lines.json) through the same alignment
as tools/quadrat_word_align.py. A word is drawn only when its signs are one constituent of that
encoding: a whole group, a node inside a group, or a contiguous row of such pieces. The row is
named LINE, the operator this site already uses where quadrats have no joiner between them.
Anything else — a cut through a stack, a sign that does not match, an operator this site has
no label for — is OPEN. No layout is invented.

Layer A leaves are headless (standard v1 §2). The two trees share leaf ids n0, n1, … in sign
order (standard v1 §3). Node labels are the layout operators: ⿰ ⿱ ⿲ ⿳, INS_* , OVERLAY, LINE.
"""
import html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import derivations as DV
import quadrat_word_align as QW
from quadrat_census import Parser, leaves

_TOK = re.compile(r'\[|\]|[^\s\[\]]+')
# Operators this site already names. Arity 4 and above, and two insertions on one base,
# have no label here; those words stay OPEN rather than gain a made-up operator.
_JOIN = {'ver': {2: '⿱', 3: '⿳'}, 'hor': {2: '⿰', 3: '⿲'}}
_INS = {'ts', 'te', 'bs', 'be', 'm', 't', 'b'}
_ROLE = {'COMPL': 'compl', 'DET': 'det', 'LOGO': 'logo', 'PL': 'pl', 'INFL': 'infl', 'STROKE': 'stroke', 'OPEN': 'open'}


def role_family(role):
    """Colour key for a layer-B leaf role. PHON1/2/3 are one colour. Unknown roles get no role colour."""
    if not role:
        return 'norole'
    if role.startswith('PHON'):
        return 'phon'
    return _ROLE.get(role, 'norole')


def parse_b(s):
    """Parse a running-text layer-B string. Leaves stay CODE:ROLE as written. Nothing is added."""
    toks = _TOK.findall(s)
    if not toks:
        raise ValueError('empty layer B')
    i = 0
    signs = []

    def node():
        nonlocal i
        if i >= len(toks):
            raise ValueError(f'truncated {s!r}')
        t = toks[i]
        i += 1
        if t == '[':
            if i >= len(toks) or toks[i] in ('[', ']') or ':' in toks[i]:
                raise ValueError(f'operator missing in {s!r}')
            op = toks[i]
            i += 1
            kids = []
            while i < len(toks) and toks[i] != ']':
                kids.append(node())
            if i >= len(toks) or toks[i] != ']':
                raise ValueError(f'unclosed {s!r}')
            i += 1
            if not kids:
                raise ValueError(f'empty {op}')
            return {'op': op, 'kids': kids}
        if t == ']' or t.count(':') != 1:
            raise ValueError(f'bad leaf {t!r}')
        code, role = t.split(':')
        if not code or not role:
            raise ValueError(f'bad leaf {t!r}')
        lid = f'n{len(signs)}'
        signs.append({'id': lid, 'code': code, 'role': role})
        return {'id': lid, 'role': role, 'head': False}

    tree = node()
    if i != len(toks):
        raise ValueError(f'trailing tokens in {s!r}')
    return tree, signs


def format_b(tree, signs):
    by = {s['id']: s for s in signs}

    def rec(t):
        if 'id' in t:
            s = by[t['id']]
            return f"{s['code']}:{t['role']}"
        return '[' + t['op'] + ' ' + ' '.join(rec(k) for k in t['kids']) + ']'

    return rec(tree)


def format_a(tree, signs):
    """Headless bracket: Gardiner codes, no roles."""
    by = {s['id']: s['code'] for s in signs}

    def rec(t):
        if 'id' in t:
            return by[t['id']]
        return '[' + t['op'] + ' ' + ' '.join(rec(k) for k in t['kids']) + ']'

    return rec(tree)


def _layout_op(n):
    op, k = n['op'], len(n['args'])
    if op in _JOIN:
        return _JOIN[op].get(k)
    if op == 'ovl' and k == 2:
        return 'OVERLAY'
    if op == 'ins' and k == 2 and n.get('pos') and len(n['pos']) == 1 and n['pos'][0] in _INS:
        return 'INS_' + n['pos'][0]
    if op == 'line' and k >= 2:
        return f'LINE{k}'
    return None


def _annotate(n, start=0):
    if 'sign' in n:
        return {'sign': n['sign'], '_i': start}, start + 1
    args, i = [], start
    for a in n['args']:
        a2, i = _annotate(a, i)
        args.append(a2)
    out = {'op': n['op'], 'args': args, '_leaves': set(range(start, i))}
    if 'pos' in n:
        out['pos'] = list(n['pos'])
    return out, i


def _find(n, owned):
    """The unique node whose leaves are exactly `owned`, or None."""
    if 'sign' in n:
        return n if owned == {n['_i']} else None
    if n['_leaves'] == owned:
        return n
    if not owned < n['_leaves']:
        return None
    for a in n['args']:
        cover = {a['_i']} if 'sign' in a else a['_leaves']
        if owned <= cover:
            return _find(a, owned)
    return None


def _to_dv(n, codes, i=0):
    if 'sign' in n:
        if i >= len(codes):
            return None, i
        return {'id': f'n{i}', 'role': None, 'head': False}, i + 1
    op = _layout_op(n)
    if not op:
        return None, i
    kids = []
    for a in n['args']:
        k, i = _to_dv(a, codes, i)
        if k is None:
            return None, i
        kids.append(k)
    return {'op': op, 'kids': kids}, i


def _tokens_and_owned():
    """Same token order and alignment as quadrat_word_align / running_text. Per token, the
    Nederhof signs assigned to it, in line order: (group index, leaf index in the group, char, line index)."""
    import json
    W = json.load(open(ROOT / 'data/ea581-tla-words.json', encoding='utf8'))
    E = json.load(open(ROOT / 'data/ea581-lines.json', encoding='utf8'))
    labels = list(dict.fromkeys(t['lineCount'] for s in W['sentences'] for t in s['token']))
    if len(labels) != len(E['lines']):
        raise RuntimeError('TLA lines and HieroJax lines differ')
    line_of = {lab: E['lines'][k]['line'] for k, lab in enumerate(labels)}
    toks = []
    for s in W['sentences']:
        for t in s['token']:
            sig, _how = QW.token_signs(t)
            codes = [c for c in re.split(r'[-:*&\s()]+', t['hiero']) if c] if t.get('hiero') else []
            toks.append({'i': len(toks), 'line': line_of[t['lineCount']], 'signs': sig, 'codes': codes})
    groups, owned = [], {t['i']: [] for t in toks}
    for ln in E['lines']:
        frag = Parser(ln['unicode']).fragment()
        A, gidx = [], []
        for g in frag:
            gl = [chr(x['sign']) for x in leaves(g)]
            groups.append(g)
            gi = len(groups) - 1
            for c in gl:
                A.append(c)
                gidx.append(gi)
        B = [(c, t['i']) for t in toks if t['line'] == ln['line'] for c in t['signs']]
        lab, _ex, _ops, _cost, _moved = QW.align(A, B)
        seen = {}
        for ai, tk in enumerate(lab):
            gi = gidx[ai]
            si = seen.get(gi, 0)
            seen[gi] = si + 1
            if tk is not None:
                owned[tk].append((gi, si, A[ai], ai))
    return toks, groups, owned


def recover():
    """token index -> headless layer-A tree, or missing when the layout cannot be recovered."""
    toks, groups, owned = _tokens_and_owned()
    out = {}
    for t in toks:
        own = owned[t['i']]
        codes = t['codes']
        if not codes or len(own) != len(codes):
            continue
        if any(ch != sc and sc != '?' for (_gi, _si, ch, _ai), sc in zip(own, t['signs'])):
            continue
        ais = [ai for _gi, _si, _ch, ai in own]
        if ais != list(range(ais[0], ais[-1] + 1)):
            continue
        order = []
        for gi, _si, _ch, _ai in own:
            if gi not in order:
                order.append(gi)
        if order != list(range(order[0], order[-1] + 1)):
            continue
        parts = []
        for gi in order:
            want = {si for g2, si, _ch, _ai in own if g2 == gi}
            node = _find(_annotate(groups[gi])[0], want)
            if node is None:
                parts = None
                break
            parts.append(node)
        if not parts:
            continue
        src = parts[0] if len(parts) == 1 else {'op': 'line', 'args': parts}
        tree, n = _to_dv(src, codes, 0)
        if tree is None or n != len(codes):
            continue
        out[t['i']] = tree
    return out


def _glyphs(signs):
    for s in signs:
        s['glyph'] = QW.gardiner_to_char(s['code']) or ''
    return signs


def views(rows):
    """Per token index: layer A (or None), layer B (or None), shared signs, §3 mismatches."""
    layouts = recover()
    out = {}
    for r in rows:
        codes = r['codes'].split('-') if r.get('codes') else []
        b_tree, b_signs, roles = None, None, None
        if r.get('B'):
            b_tree, b_signs = parse_b(r['B'])
            if [s['code'] for s in b_signs] == codes:
                roles = [s['role'] for s in b_signs]
        signs = _glyphs([
            {'id': f'n{k}', 'code': code, 'role': roles[k] if roles else None, 'head': False}
            for k, code in enumerate(codes)])
        a_tree = layouts.get(r['i'])
        mms = []
        linked = a_tree is not None and b_tree is not None and roles is not None
        if linked:
            for m in DV.mismatches(a_tree, b_tree):
                mms.append({'op': m['op'], 'codes': [signs[int(i[1:])]['code'] for i in m['leaves']]})
        if b_tree is not None and roles is None:
            b_signs = _glyphs(b_signs)
        else:
            b_signs = signs
        out[r['i']] = {
            'a': a_tree,
            'a_bracket': format_a(a_tree, signs) if a_tree is not None else None,
            'b': b_tree,
            'b_bracket': r.get('B'),
            'signs': signs,
            'b_signs': b_signs,
            'mismatches': mms,
        }
    return out


def role_of(signs):
    fam = {s['id']: role_family(s.get('role')) for s in signs}

    def of(i, fam=fam):
        return fam.get(i, 'norole')

    return of


def draw(tree, signs, layer, label):
    """svg.dtree for one running-text tree. IDC operators use the site font via the existing .op rule."""
    svg = DV.svg_tree(tree, {'signs_list': signs}, layer, role_of(signs))
    svg = svg.replace('class="dtree"', 'class="dtree rtree"', 1)
    esc = html.escape(label, quote=True)
    return re.sub(r'aria-label="[^"]*"', f'aria-label="{esc}"', svg, count=1)


_LEGEND = [
    ('phon', 'PHON', '音（表音）', 'phonogram'),
    ('compl', 'COMPL', '補音', 'complement'),
    ('det', 'DET', '限定符', 'determinative'),
    ('logo', 'LOGO', '表語', 'ideogram'),
    ('pl', 'PL', '複数の印', 'plural mark'),
    ('infl', 'INFL', '語尾', 'ending'),
    ('stroke', 'STROKE', '表語の線', 'ideogram stroke'),
    ('open', 'OPEN', '決められなかった記号', 'a sign not decided'),
]


def legend_html(bi):
    return '<ul class="role-legend">' + ''.join(
        f'<li><span class="sw r-{k}" aria-hidden="true"></span><b>{code}</b> {bi(ja, en)}</li>'
        for k, code, ja, en in _LEGEND) + '</ul>'


def _roles_of(tree):
    out = {}

    def walk(n):
        if not n:
            return
        if 'id' in n:
            out[n['id']] = n.get('role')
        else:
            for k in n.get('kids') or []:
                walk(k)

    walk(tree)
    return out


def paint_signs(signs, role_tree):
    """Copy signs and attach the layer-B role of each id, so both layers take the same colour."""
    roles = _roles_of(role_tree)
    out = []
    for s in signs:
        code = s.get('code') or ''
        glyph = s.get('glyph') or (QW.gardiner_to_char(code) if code else '') or ''
        out.append({'id': s['id'], 'code': code or s['id'], 'glyph': glyph, 'role': roles.get(s['id'])})
    return out


def layers_html(bi, signs, a_tree, a_bracket, b_tree, b_bracket, mismatches=None):
    """Layer A beside layer B. A missing tree is OPEN. No operator or role is added here."""
    painted = paint_signs(signs, b_tree)

    def box(lab, inner):
        return f'<div class="layer"><div class="lab">{lab}</div>{inner}</div>'

    if a_tree is None:
        a_inner = '<p class="meta"><b>OPEN</b></p>'
    else:
        a_inner = (f'<pre class="bracket">{html.escape(a_bracket)}</pre>'
                   f'<div class="svgscroll">{draw(a_tree, painted, "A", a_bracket)}</div>')
    if b_tree is None:
        b_inner = '<p class="meta"><b>OPEN</b></p>'
    else:
        b_inner = (f'<pre class="bracket">{html.escape(b_bracket)}</pre>'
                   f'<div class="svgscroll">{draw(b_tree, painted, "B", b_bracket)}</div>')
    mm = ''
    if mismatches and a_tree is not None and b_tree is not None:
        by = {s['id']: s.get('code') or s['id'] for s in signs}
        for m in mismatches:
            leaves = ', '.join(html.escape(by.get(i, i)) for i in m['leaves'])
            mm += (f'<p class="mm">MISMATCH · {html.escape(m["op"])} {{{leaves}}} — '
                   f'{bi("配置のどの構成素とも一致しない", "coincides with no layout constituent")}</p>')
    return (f'<div class="layers">{box(bi("層 A・配置（主要部なし）", "Layer A · layout (headless)"), a_inner)}'
            f'{box(bi("層 B・記号のはたらき", "Layer B · sign function"), b_inner)}</div>{mm}')


_LAY = re.compile(r'\[|\]|\||[^\s\[\]|]+')


def parse_layout_expr(s):
    """A layout bracket from the variation page, such as '[⿱ D2 Z1]' or '[⿱ R4 X1] | Q3'.
    '|' separates groups and is drawn as LINE, the site's name for a row with no joiner.
    Leaves stay the Gardiner codes as written. No role is added. 'enc' is the site's CARTOUCHE."""
    toks = _LAY.findall(s)
    parts, buf, depth = [], [], 0
    for t in toks:
        if t == '|' and depth == 0:
            parts.append(buf)
            buf = []
            continue
        buf.append(t)
        if t == '[':
            depth += 1
        elif t == ']':
            depth -= 1
    parts.append(buf)
    signs = []

    def parse_part(pt):
        i = 0

        def node():
            nonlocal i
            t = pt[i]
            i += 1
            if t == '[':
                op = pt[i]
                i += 1
                if op == 'enc':
                    op = 'CARTOUCHE'
                kids = []
                while pt[i] != ']':
                    kids.append(node())
                i += 1
                if not kids:
                    raise ValueError(f'empty {op} in {s!r}')
                return {'op': op, 'kids': kids}
            lid = f'n{len(signs)}'
            signs.append({'id': lid, 'code': t, 'glyph': QW.gardiner_to_char(t) or ''})
            return {'id': lid, 'role': None, 'head': False}

        tree = node()
        if i != len(pt):
            raise ValueError(f'trailing tokens in {s!r}')
        return tree

    trees = [parse_part(p) for p in parts if p]
    if len(trees) == 1:
        return trees[0], signs
    return {'op': f'LINE{len(trees)}', 'kids': trees}, signs
