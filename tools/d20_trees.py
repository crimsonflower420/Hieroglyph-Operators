#!/usr/bin/env python3
"""Render the d20 trees with the shared syntax-trees template (render_tree.py v0.4.0, Syntax · Semantics · Interface).

Source of truth stays data/derivations/rahman.drv (bracket lines A:, A.book:, B:). This tool converts those brackets
into syntax-trees JSON (tools/trees/d20-*.json), renders each to SVG with the shared renderer, and writes the
figures to data/trees/d20-*.svg plus their bracket strings (data/trees/d20-brackets.json), which the page builders
read. Rerun after editing d20 in rahman.drv. The renderer is imported from /workspace/syntax-trees (or
$SYNTAX_TREES); if it is missing, the committed SVGs are kept.

Labels: layer A internal nodes are layout operators (CARTOUCHE, LINE_k, ⿱, ⿰, ⿳); a sign's preterminal is its
Gardiner number. Layer B internal nodes are function operators; a sign's preterminal is its role (DET_H = head).
No bar levels: these are layout and sign-function trees, not syntax.
"""
import json, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import derivations as DV

ST = Path(os.environ.get('SYNTAX_TREES', '/workspace/syntax-trees'))
OUT = ROOT / 'data/trees'; JS = ROOT / 'tools/trees'
EGY = re.compile('[\U00013000-\U0001345F]')
GLYPH_PX = 30          # drawn size of a hieroglyph leaf (CSS .tree-svg .leaf[lang=egy]); layout reserves this width
SHIFT = 20             # move hieroglyph leaves and their gloss down so the taller glyph clears the branch

OPNAME = {'⿱': 'TB ⿱', '⿰': 'LR ⿰', '⿳': 'TB3 ⿳', '⿲': 'LR3 ⿲'}

def to_json(t, d, layer, hl=()):
    sg = {s['id']: s for s in d['signs_list']}
    if 'id' in t:
        s = sg[t['id']]
        lab = s['code'] if layer == 'A' else ((t['role'] or '') + ('_H' if t['head'] else ''))
        return {'label': lab, 'id': t['id'], 'leaf': s['glyph'], 'lang': 'egy', 'gloss': s['value']}
    op = t['op']; m = re.fullmatch(r'([A-Z]+)(\d+)', op)
    lab = f'{m.group(1)}_{m.group(2)}' if m and m.group(1) in {**DV.LAYOUT_FAMILY, **DV.FUNC_FAMILY} else op
    lab = OPNAME.get(lab, lab)   # standard §1: small-caps name + Unicode symbol
    n = {'label': lab, 'children': [to_json(k, d, layer, hl) for k in t['kids']]}
    if frozenset(DV.yield_ids(t)) in hl: n['class'] = 'highlight'
    return n

def doc(name, title, summary, tree, status):
    return {'id': name, 'title': title, 'status': status, 'lang': 'en', 'source': 'data/derivations/rahman.drv (d20)',
            'params': {'show-bar-levels': False, 'sibling-gap': 10, 'level-gap': 58},
            'alt': {'summary': summary}, 'tree': tree}

def render(docs):
    sys.path.insert(0, str(ST)); import render_tree as RT
    orig = RT.tw
    from fontTools.ttLib import TTFont
    f = TTFont(str(ROOT / 'site/fonts/NotoSansEgyptianHieroglyphs-Regular.woff2'))
    cm, hm, upm = f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
    def tw(s, kind='label', size=RT.LS):
        if kind == 'leaf' and s and EGY.search(s):
            return sum(GLYPH_PX * hm[cm[ord(c)]][0] / upm if ord(c) in cm else GLYPH_PX for c in s) + 4
        return orig(s, kind, size)
    RT.tw = tw
    out = {}
    for d in docs:
        errs = RT.validate(d)
        if errs: raise SystemExit(f"{d['id']}: {errs}")
        svg = RT.render_svg(d)
        def shift(m):
            y = float(m.group(2)) + SHIFT
            return f'{m.group(1)}{y:g}{m.group(3)}'
        # only hieroglyph leaves and the gloss under each of them move; other glosses keep the routed layout
        xs = set(re.findall(r'<text class="leaf" x="([^"]+)" y="[\d.]+"[^>]*lang="egy"', svg))
        if not xs:
            out[d['id']] = (svg, RT.bracket(d, d['params'].get('show-bar-levels', False))); continue
        svg = re.sub(r'(<text class="leaf" x="[^"]+" y=")([\d.]+)("[^>]*lang="egy")', shift, svg)
        svg = re.sub(r'(<text class="gloss" x="([^"]+)" y=")([\d.]+)(")',
                     lambda m: f'{m.group(1)}{float(m.group(3)) + SHIFT:g}{m.group(4)}' if m.group(2) in xs else m.group(0), svg)
        svg = re.sub(r'viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"',
                     lambda m: f'viewBox="{m.group(1)} {m.group(2)} {m.group(3)} {float(m.group(4)) + SHIFT + 6:g}"', svg, count=1)
        out[d['id']] = (svg, RT.bracket(d, d['params'].get('show-bar-levels', False)))
    return out

def main():
    ds = {d['id']: d for d in DV.load(ROOT / 'data/derivations/rahman.drv')}
    d = ds['d20']
    q7 = frozenset(['n9', 'n10', 'n11', 'n12'])
    docs = [
        doc('d20-a', "d20 layer A: the stone's layout", "Cartouche around one line of 12 quadrats. The seventh quadrat is the cobra I10 over (ankh S34 beside (t X1 over land N17)).",
            to_json(d['A_tree'], d, 'A', {q7}), 'settled'),
        doc('d20-a-book', "d20 layer A as the book's figure draws it", "Cartouche around one line of 11 quadrats: the two reeds paired, ankh alone, then I10, t and land stacked three high.",
            to_json(d['A_book_tree'], d, 'A', {frozenset(['n10', 'n11', 'n12'])}), 'settled'),
    ]
    B = d['B_tree']; words = ['ptwlmys', 'ꜥnḫ ḏt', 'mry Ptḥ']
    over = {'label': 'PHRASE_3', 'children': []}
    for k, w in zip(B['kids'], words):
        j = to_json(k, d, 'B')
        over['children'].append({'label': j['label'], 'triangle': w, 'lang': 'egy-Latn'})
    docs.append(doc('d20-b', 'd20 layer B: sign function (overview)', 'Phrase of three: the name, ankh modified by djet, and mry Ptah.', over, 'settled'))
    for k, nm, summ in zip(B['kids'], ['d20-b-name', 'd20-b-ankh-djet', 'd20-b-mry-ptah'],
                           ['The name: eight sound signs joined by SPELL_8.', 'ankh (logogram) modified by djet, which is spelled with two sound signs and closed by the land determinative as head.',
                            'mry Ptah: the participle mry (mr plus two reed endings) and the god name, a direct genitive.']):
        docs.append(doc(nm, f'd20 layer B: {nm[8:]}', summ, to_json(k, d, 'B'), 'settled'))
    line = d['A_tree']['kids'][0]
    part = {'label': 'LINE_12 (q8–q12)', 'children': [to_json(k, d, 'A') for k in line['kids'][7:]]}
    docs.append(doc('d20-a-mry-ptah', 'd20 layer A: the last five quadrats (Ptah, then mry)', 'The last five quadrats of the line in written order: p over t, h, mr, i, i.', part, 'settled'))
    # Parallel (for Grant to approve): the spoken phrase mry Ptḥ as a Larson shell (VP shell) in X-bar notation.
    # Language side only; the layout tree above is not syntax. Gardiner 1957 §379, 2 (p. 295): the semantic subject of a
    # passive participle can follow as a direct genitive; Allen 2010 §24.10 (p. 365): mry X 'beloved of X'.
    shell = {'label': 'PartP', 'children': [
        {'label': "Part'", 'children': [
            {'label': 'Part', 'head': True, 'id': 'part', 'leaf': '-y', 'lang': 'egy-Latn', 'gloss': 'PTCP.PASS.PFV'},
            {'label': 'vP', 'children': [
                {'label': 'DP', 'id': 'agent', 'leaf': 'Ptḥ', 'lang': 'egy-Latn', 'gloss': 'Ptah', 'class': 'highlight'},
                {'label': "v'", 'children': [
                    {'label': 'v', 'head': True, 'id': 'vhead', 'empty': True},
                    {'label': 'VP', 'children': [
                        {'label': 'DP', 'id': 'op', 'leaf': 'Op', 'lang': 'en', 'gloss': '(= the one loved)'},
                        {'label': "V'", 'children': [{'label': 'V', 'head': True, 'id': 'vroot', 'leaf': 'mr', 'lang': 'egy-Latn', 'gloss': 'love'}]}]}]}]}]}]}
    sd = doc('d20-shell', 'Parallel (for Grant to approve): mry Ptḥ as a Larson shell', 'Participle phrase: Part head -y over vP; Ptah in the specifier of vP; v over VP, whose specifier is the null operator for the one loved and whose head is mr. V moves to v and v to Part, giving the spoken order mry Ptḥ.', shell, 'hypothesis')
    sd['params'] = {'show-bar-levels': True, 'sibling-gap': 18, 'level-gap': 58}
    sd['ops'] = [{'type': 'head-move', 'from': 'vroot', 'to': 'vhead'}, {'type': 'head-move', 'from': 'vhead', 'to': 'part'}]
    sd['word-boxes'] = [{'at': 'part', 'contains': ['vroot', 'vhead', 'part'], 'label': 'mry'}]
    docs.append(sd)
    JS.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
    for x in docs: (JS / f"{x['id']}.json").write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    if not (ST / 'render_tree.py').exists():
        print('syntax-trees renderer not found; kept committed SVGs'); return
    r = render(docs); br = {}
    for k, (svg, b) in r.items():
        (OUT / f'{k}.svg').write_text(svg + '\n', encoding='utf8'); br[k] = b
    (OUT / 'd20-brackets.json').write_text(json.dumps(br, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    print('wrote', sorted(r))

if __name__ == '__main__':
    main()
