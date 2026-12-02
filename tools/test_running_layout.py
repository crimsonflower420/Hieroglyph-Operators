#!/usr/bin/env python3
"""Layer A beside layer B on /running-text. The bracket stays the source; layout is not invented.
Run: python3 tools/test_running_layout.py
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import derivations as DV
import running_layout as RL
import page_running_text as P

ROOT = Path(__file__).resolve().parent.parent
ROWS = json.load(open(ROOT / 'data/running-text.json', encoding='utf8'))['rows']

# svg_tree() with no role_of must stay byte-for-byte, so Rahman and Ptolemy figures do not change.
_GOLD_B = '<svg class="dtree" viewBox="0 0 116 150" width="116" height="150" role="img" aria-label="[CLOSE n1:PHON2 n2:DET_H]"><line x1="58.0" y1="30.0" x2="29.0" y2="60.0" class="edge"/><line x1="58.0" y1="30.0" x2="87.0" y2="60.0" class="edge"/><text x="58.0" y="26.0" class="op" text-anchor="middle">CLOSE</text><circle cx="29.0" cy="82.0" r="22" class="leafbg" style="--h:20"/><text x="29.0" y="92.0" class="hg" text-anchor="middle">𓌢</text><text x="29.0" y="116.0" class="code" text-anchor="middle">T22</text><text x="29.0" y="130.0" class="role" text-anchor="middle">PHON2</text><circle cx="87.0" cy="82.0" r="22" class="leafbg" style="--h:200"/><text x="87.0" y="92.0" class="hg" text-anchor="middle">𓂉</text><text x="87.0" y="116.0" class="code" text-anchor="middle">D19</text><text x="87.0" y="130.0" class="role head" text-anchor="middle">DET_H</text></svg>'

def bi(ja, en, tag='span', cls=''):
    c = f' {cls}' if cls else ''
    return f'<{tag} class="ja{c}" lang="ja">{ja}</{tag}><{tag} class="en{c}" lang="en">{en}</{tag}>'

def ops(t):
    return [] if 'id' in t else [t['op']] + [o for k in t['kids'] for o in ops(k)]

def leaves(t):
    return [t] if 'id' in t else [x for k in t['kids'] for x in leaves(k)]

def main():
    bad = 0
    def check(name, ok, detail=''):
        nonlocal bad
        if not ok:
            print('FAIL', name, detail)
            bad += 1

    t = {'op': 'CLOSE', 'kids': [{'id': 'n1', 'role': 'PHON2', 'head': False}, {'id': 'n2', 'role': 'DET', 'head': True}]}
    d = {'signs_list': [{'id': 'n1', 'code': 'T22', 'glyph': '𓌢'}, {'id': 'n2', 'code': 'D19', 'glyph': '𓂉'}]}
    check('svg_tree default unchanged', DV.svg_tree(t, d, 'B') == _GOLD_B)

    has = [r for r in ROWS if r.get('B')]
    bracket = [r for r in has if r['B'].startswith('[')]
    leaf = [r for r in has if not r['B'].startswith('[')]
    none = [r for r in ROWS if not r.get('B')]
    check('counts', (len(ROWS), len(bracket), len(leaf), len(none)) == (277, 184, 84, 9))

    allowed = {'⿰', '⿱', '⿲', '⿳', 'OVERLAY'} | {f'INS_{p}' for p in ('ts', 'te', 'bs', 'be', 'm', 't', 'b')}
    for r in has:
        tree, signs = RL.parse_b(r['B'])
        check('roundtrip ' + r['tr'], RL.format_b(tree, signs) == r['B'], RL.format_b(tree, signs))
        roles = [s['role'] for s in signs]
        codes = [s['code'] for s in signs]
        if r.get('codes'):
            check('B codes ' + r['tr'], codes == r['codes'].split('-'), ' '.join(codes))
        for role in roles:
            fam = RL.role_family(role)
            check('known role ' + role, fam != 'norole' and fam in {'phon', 'compl', 'det', 'logo', 'pl', 'infl', 'stroke', 'open'})
        for n in leaves(tree):
            check('B headless mark not invented', n['head'] is False and '_H' not in RL.format_b(tree, signs))

    layouts = RL.recover()
    check('recovered count', len(layouts) == 209, str(len(layouts)))
    for i, tree in layouts.items():
        for n in leaves(tree):
            check('A headless', n.get('head') is False and not n.get('role'))
        for op in ops(tree):
            ok = op in allowed or (op.startswith('LINE') and op[4:].isdigit() and int(op[4:]) >= 2)
            check('A operator ' + op, ok)
        codes = ROWS[i]['codes'].split('-')
        got = [ROWS[i]['codes'].split('-')[int(n['id'][1:])] for n in leaves(tree)]
        check('A leaf order ' + ROWS[i]['tr'], got == codes)

    sn, deep = ROWS[0], next(r for r in ROWS if r['tr'] == 'wꜣḥ-jb')
    check('sn has no layout', 0 not in layouts)
    check('sn bracket', sn['B'] == '[CLOSE [CMPL2 T22:PHON2 N35:COMPL] D19:DET]')
    check('deep layout', RL.format_a(layouts[deep['i']], [{'id': f'n{k}', 'code': c} for k, c in enumerate(deep['codes'].split('-'))])
          == '[LINE2 [⿰ V4 G1] [⿲ V28 V29 F34]]')

    body = P.pages(bi)
    check('parallel box', '並行関係（グラントの承認待ち）' in body and 'Parallel (for Grant to approve).' in body
          and '98.5%' in body and '1,045' in body and 'nearly coincide' not in body)
    check('disclaimer', body.count('X-bar') == 1 and body.count('Merge') == 2 and '統語・Merge・X バー・θ役割' in body
          and 'Nothing is claimed as syntax, Merge, X-bar or θ-roles.' in body)
    check('no new syntax claim', body.count('θ') == 2)
    M = json.load(open(ROOT / 'data/running-text.json', encoding='utf8'))['decided']['multiSign']
    check('means kept', f"{M['meanHB']:.2f}" in body and f"{M['meanHBx']:.2f}" in body and f"{M['meanHBin']:.2f}" in body)
    check('legend', all(x in body for x in ('r-phon', 'r-compl', 'r-det', 'r-logo', 'r-pl', 'r-infl', 'r-stroke', 'r-open')))
    check('open causes', 'なぜ残りの150は未決か' in body and 'Why the remaining 150 stay OPEN' in body
          and '役割は加えていない' in body and 'The role is not added' in body and 'r-fill' not in body)
    check('legend paired', '音（表音）' in body and 'phonogram' in body and '語尾' in body and '>ending<' in body)
    n_b = sum(1 for r in ROWS if r.get('B'))
    n_a = len(layouts)
    check('svg count', body.count('<svg class="dtree rtree"') == n_a + n_b, str(body.count('<svg class="dtree rtree"')))
    check('plain dtree not used here', 'class="dtree"' not in body.replace('class="dtree rtree"', ''))
    # words with signs but no recovered layout
    open_a = sum(1 for r in ROWS if r.get('nSigns') and r['i'] not in layouts)
    check('OPEN layouts', body.count('<p class="meta"><b>OPEN</b></p>') == open_a, str(open_a))

    def row_html(i):
        key = f'id="w{i}"'
        j = body.find(key)
        if j < 0: return ''
        k = body.find('<tr id="w', j + len(key))
        if k < 0: k = body.find('</table>', j)
        return body[j:k]

    sn_row = row_html(0)
    check('sn row', bool(sn_row))
    check('sn B drawn', 'CMPL2' in sn_row and 'CLOSE' in sn_row and 'PHON2' in sn_row and 'r-phon' in sn_row and 'r-det' in sn_row)
    check('sn A open', sn_row.count('<b>OPEN</b>') == 1 and '⿰' not in sn_row.split('層 B')[0])
    check('sn status kept', '確定' in sn_row and 'decided' in sn_row)
    wrow = row_html(deep['i'])
    check('deep both layers', 'LINE2' in wrow and '⿰' in wrow and '⿲' in wrow and 'CMPL2' in wrow and 'JOIN2' in wrow)
    check('deep colours', 'r-compl' in wrow and 'r-phon' in wrow and 'r-logo' in wrow)
    check('deep headless A', 'DET_H' not in wrow and '_H' not in wrow)
    check('deep linked', 'text-anchor="middle">n0</text>' in wrow and 'V4' in wrow)
    check('deep mismatch stated', 'MISMATCH' in wrow and '配置のどの構成素とも一致しない' in wrow)
    # a one-sign leaf still draws
    bare = next(r for r in ROWS if r.get('B') == 'N17:PHON2')
    brow = row_html(bare['i'])
    check('bare leaf drawn', 'N17' in brow and 'PHON2' in brow and 'r-phon' in brow)
    if bare['i'] in layouts:
        check('bare A has no operator', 'class="op"' not in brow.split('層 B')[0])

    print('ok' if not bad else f'{bad} failed')
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
