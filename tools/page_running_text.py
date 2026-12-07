"""Page 'running-text' (backlog item 9: layer B on the whole text of BM EA 581).
Imported by build_pages.py; numbers from data/running-text.json (tools/running_text.py)."""
import json, html
from collections import Counter
from pathlib import Path
import quadrat_word_align as QW
import running_layout as RL
ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'data/running-text.json', encoding='utf8'))
DC = json.load(open(ROOT / 'data/depth-compare.json', encoding='utf8'))
ROWS = D['rows']; T = D['tokens']; SR = D['signRoles']; DEC = D['decided']; R = D['rahman']; Y = D['y1Sensitivity']

SOURCES = [
 ('Thesaurus Linguae Aegyptiae (BBAW / SAW), text 5D5ST6HPRRG4FEQKZZEWHNX36E, BM EA 581 (Intef son of Senet), word division and Gardiner codes per word, via AES (Ancient Egyptian Sentences, S. D. Schweitzer, commit 35276d25, TLA excerpt of January 2018). Licence: CC BY-SA 4.0 (AES README, “licence”: “All files: CC-BY-SA 4.0”, read 2 Dec 2026; the file’s SHA-256 matches data/ea581-tla-words.json). The TLA text page returned a bot-verification page again on 2 Dec 2026 and was not used.', 'https://tla.digital/text/5D5ST6HPRRG4FEQKZZEWHNX36E'),
 ('TLA datasets on Hugging Face (Earlier Egyptian v18, Late Egyptian v19): dataset cards state CC BY-SA 4.0; the v19 card says round brackets in the transliteration mark phonemes added by the editor (read 2 Dec 2026).', 'https://huggingface.co/thesaurus-linguae-aegyptiae'),
 ('BTS (Basic Tools of the TLA) help, “1. Transliteration”: “Ending within word-stems: ‘,’ (comma). E.g. ḥm,t. Grammatical endings: ‘.’ (dot). E.g. nṯr.w”; plural and dual written graphically are transcribed “.pl” / “.du”; “=” marks a suffix (read 2 Dec 2026). The meaning of “-” (join of the parts of a name or compound) and “≡” (attached suffix) is read from the data and is not defined on that help page.', 'http://aaew64.bbaw.de/bts/help/howto_transliteration.html'),
 ('Allen, J. P. <i>Middle Egyptian</i>, 2nd ed., Cambridge University Press, 2010, Sign List pp. 425–454 (machine-read from the PDF text layer, with the font’s letters mapped back; spot-checked against the page images: F20, F26, F34, F35, F39, F40 on p. 432 and V13, V28–V31 on p. 447 match; values only, no text kept).', ''),
 ('Gardiner, A. H. <i>Egyptian Grammar</i>, 3rd ed., 1957, sign list, determinative uses of the 16 signs already read on the page images for the Determinatives page (pages in data/running-text.json, <code>allenGardinerCheck</code>).', ''),
 ('Nederhof, M.-J. HieroJax, BM EA 581 (quadrat encoding; GPL-3.0), as on Quadrat and word boundaries. Rahman’s book (pp. cited on the derivations): paraphrased, no figures copied.', ''),
 ('Unicode Unikemet.txt, fields kEH_Func and kEH_FVal (read 2 Dec 2026). Used only where Allen’s list has no value that fits. Extract: data/unikemet-ea581.json. Unicode data is freely usable.', 'https://www.unicode.org/Public/UCD/latest/ucd/Unikemet.txt'),
]

POSJA = {'verb': '動詞', 'substantive': '名詞', 'entity_name': '固有名', 'epitheton_title': '称号', 'adjective': '形容詞',
         'preposition': '前置詞', 'pronoun': '代名詞', 'particle': '小辞', 'adverb': '副詞', 'unknown': '不明'}
STATJA = {'decided': ('確定', 'decided'), 'partial': ('一部 OPEN', 'partly OPEN'), 'emend': ('OPEN（編集記号）', 'OPEN (editorial marks)'),
          'noparse': ('OPEN（合う値なし）', 'OPEN (no fit)'), 'no signs in the TLA data': ('記号なし', 'no signs')}


def pc(a, b): return f'{100 * a / b:.0f}%' if b else '—'
def f2(x): return '—' if x is None else f'{x:.2f}'


def pages(bi):
    ws = [r for r in ROWS if r.get('nSigns')]
    multi = [r for r in ws if r['nSigns'] >= 2]
    st = Counter(r['status'] for r in ws); stm = Counter(r['status'] for r in multi)
    M = DEC['multiSign']; C = DEC['content']; F = DEC['function']; PM = D['partial']['multiSign']
    nsign = T['signs']; nopen = SR['OPEN']
    ra, rw = R['all'], R['words']
    oc = D['openCodes']; orr = D['openReasons']
    k_mean = DC['kanji']['mean']; i_mean = DC['intef']['mean']
    y1 = Y['decidedMulti']; y1p = Y['partialMulti']
    dcp = D['detCompare']
    prev_y1 = sum(1 for w in dcp['previousOnlyWords'] if 'US248Y1VARB' in w)
    exact_n = M['quadratExactN']
    one = [r for r in ws if r['nSigns'] == 1 and r['status'] == 'decided']
    one_pos = sum(1 for r in one if r['pos'] in ('preposition', 'pronoun'))
    in_one = sum(1 for r in multi if r['status'] == 'decided' and r.get('quadrats') == 1)

    def row(lab, n, hb, hx, hi, extra=''):
        return (f'<tr><td>{lab}</td><td class="num">{n}</td><td class="num">{f2(hb)}</td><td class="num">{f2(hx)}</td><td class="num">{f2(hi)}</td><td>{extra}</td></tr>')
    cmp_tbl = ('<div class="table-scroll"><table><tr><th>' + bi('語の集まり', 'set of words') + '</th><th class="num">n</th><th class="num">hB</th><th class="num">hBx</th><th class="num">hBin</th><th>' + bi('注', 'note') + '</th></tr>'
        + row(bi('ラフマンの導出（層 B のあるもの）', 'Rahman derivations (those with a layer B)'), ra['n'], ra['meanHB'], ra['meanHBx'], ra['meanHBin'], bi('PR #5 の後の値（/depth）', 'values after PR #5 (/depth)'))
        + row(bi('ラフマンの導出（語だけ）', 'Rahman derivations (words only)'), rw['n'], rw['meanHB'], rw['meanHBx'], rw['meanHBin'], bi('名・句を除く', 'names and phrases left out'))
        + row(bi('EA 581・確定した複数記号の語', 'EA 581 · decided words of 2+ signs'), M['n'], M['meanHB'], M['meanHBx'], M['meanHBin'], bi(f'hBx・hBin は方形が一対一で合う{exact_n}語で測る（hB はその{exact_n}語で{f2(M["meanHB_exact"])}）', f'hBx and hBin are measured on the {exact_n} words whose quadrats match one to one (hB on those {exact_n}: {f2(M["meanHB_exact"])})'))
        + row(bi('　うち内容語', '　of which content words'), C['n'], C['meanHB'], C['meanHBx'], C['meanHBin'], bi('名詞・動詞・形容詞・固有名・称号（TLA の品詞）', 'noun, verb, adjective, name, title (TLA part of speech)'))
        + row(bi('　うち機能語', '　of which function words'), F['n'], F['meanHB'], F['meanHBx'], F['meanHBin'], bi('前置詞・代名詞・小辞・副詞', 'preposition, pronoun, particle, adverb'))
        + row(bi('EA 581・確定した語すべて（1記号の語を含む）', 'EA 581 · all decided words (incl. 1-sign words)'), DEC['all']['n'], DEC['all']['meanHB'], DEC['all']['meanHBx'], DEC['all']['meanHBin'], bi(f'1記号の語{DEC["single"]}語は高さ0', f'the {DEC["single"]} one-sign words have height 0'))
        + row(bi('EA 581・一部 OPEN の複数記号の語（下限）', 'EA 581 · partly OPEN words of 2+ signs (lower figure)'), PM['n'], PM['meanHB'], PM['meanHBx'], PM['meanHBin'], bi('OPEN の記号は語幹の葉として扱う。測定ではなく下限', 'OPEN signs are leaves of the stem; a lower figure, not a measurement'))
        + row(bi('EA 581・Y1 の項を異体に写す場合（出典：JSesh）', 'EA 581 · copying the Y1 entry onto the variant (source: JSesh)'), y1['n'], y1['meanHB'], y1['meanHBx'], y1['meanHBin'], bi('確定語が増える感度分析', 'sensitivity run: more words become decided'))
        + '</table></div>')

    dist_tbl = ('<div class="table-scroll"><table><tr><th></th>' + ''.join(f'<th class="num">{h}</th>' for h in range(5)) + '</tr>'
        + '<tr><td>' + bi('ラフマン hB', 'Rahman hB') + '</td>' + ''.join(f'<td class="num">{ra["hB"].get(str(h), 0)}</td>' for h in range(5)) + '</tr>'
        + '<tr><td>' + bi('EA 581 hB（確定・複数記号）', 'EA 581 hB (decided, 2+ signs)') + '</td>' + ''.join(f'<td class="num">{M["hB"].get(str(h), 0)}</td>' for h in range(5)) + '</tr>'
        + '<tr><td>' + bi('ラフマン hBx', 'Rahman hBx') + '</td>' + ''.join(f'<td class="num">{ra["hBx"].get(str(h), 0)}</td>' for h in range(5)) + '</tr>'
        + '<tr><td>' + bi('EA 581 hBx', 'EA 581 hBx') + '</td>' + ''.join(f'<td class="num">{M["hBx"].get(str(h), 0)}</td>' for h in range(5)) + '</tr>'
        + '<tr><td>' + bi('ラフマン hBin', 'Rahman hBin') + '</td>' + ''.join(f'<td class="num">{ra["hBin"].get(str(h), 0)}</td>' for h in range(5)) + '</tr>'
        + '<tr><td>' + bi('EA 581 hBin', 'EA 581 hBin') + '</td>' + ''.join(f'<td class="num">{M["hBin"].get(str(h), 0)}</td>' for h in range(5)) + '</tr></table></div>')

    roles = [('PHON', '音（表音）', 'phonogram'), ('INFL', '語尾', 'ending'), ('COMPL', '補音', 'complement'), ('LOGO', '表語', 'ideogram'), ('STROKE', '表語の線（Z1）', 'ideogram stroke (Z1)'),
             ('DET', '限定符', 'determinative'), ('PL', '複数の印', 'plural mark'), ('OPEN', 'OPEN', 'OPEN')]
    role_tbl = ('<div class="table-scroll"><table><tr><th>' + bi('はたらき', 'function') + '</th><th class="num">' + bi('記号数', 'signs') + '</th><th class="num">%</th></tr>'
        + ''.join(f'<tr><td>{bi(j, e)}</td><td class="num">{SR.get(k, 0)}</td><td class="num">{pc(SR.get(k, 0), nsign)}</td></tr>' for k, j, e in roles) + '</table></div>')
    why = [('sign not in Allen list (or code unknown)', 'Allen の記号表にない（符号が不明）', 'not in Allen’s sign list'),
           ('no listed role fits this sign in this word', 'その語でこの記号に合う記載の役割がない', 'no listed role fits this sign in this word'),
           ('two or more roles fit equally', '二つ以上の役割が同じ程度に合う', 'two or more roles fit equally'),
           ('word has editorial braces in the transliteration', '転写に編集記号 {} 〈〉 がある', 'editorial braces {} 〈〉 in the transliteration'),
           ('no listed value or role fits the word', '語全体に合う値がない', 'no listed value fits the whole word')]
    why_tbl = ('<div class="table-scroll"><table><tr><th>' + bi('OPEN の理由', 'why OPEN') + '</th><th class="num">' + bi('記号数', 'signs') + '</th></tr>'
        + ''.join(f'<tr><td>{bi(j, e)}</td><td class="num">{orr.get(k, 0)}</td></tr>' for k, j, e in why) + '</table></div>')
    topopen = ', '.join(f'{c} ({n})' for c, n in list(oc.items())[:10])

    # sign table (top signs)
    import json as _j
    S = _j.load(open(ROOT / 'data/running-text-signs.json', encoding='utf8'))['signs']
    by = {}
    for r in ws:
        for c, ro in zip(r['codes'].split('-'), r['roles']):
            by.setdefault(c, Counter())[ro] += 1
    top = sorted(by.items(), key=lambda x: -sum(x[1].values()))[:30]
    def sgl(c):
        ch = QW.gardiner_to_char(c)
        return f'<span class="h">{ch}</span> ' if ch else ''
    def cell(cn, k): return str(cn.get(k, 0)) if cn.get(k, 0) else '–'
    sign_tbl = ('<div class="table-scroll"><table><tr><th>' + bi('記号', 'sign') + '</th><th class="num">Allen p.</th><th class="num">' + bi('総数', 'n') + '</th>'
        + ''.join(f'<th class="num">{k}</th>' for k in ('PHON', 'INFL', 'COMPL', 'LOGO', 'DET', 'PL', 'OPEN')) + '</tr>'
        + ''.join(f'<tr><td>{sgl(c)}{c}</td><td class="num">{S[c]["page"] if c in S else "—"}</td><td class="num">{sum(cn.values())}</td>'
                  + ''.join(f'<td class="num">{cell(cn, k)}</td>' for k in ('PHON', 'INFL', 'COMPL', 'LOGO', 'DET', 'PL', 'OPEN')) + '</tr>' for c, cn in top) + '</table></div>')

    gc = D['allenGardinerCheck']; g_agree = sum(1 for g in gc if g['gardinerDet'] and g['allenDet'] and g['allenFound'])
    gc_txt = ', '.join(f'{g["code"]} (G p. {g["gardinerPage"]}, A p. {g["allenPage"]})' for g in gc)

    # word-by-word listing, one <details> per TLA line.
    # Layer A is the HieroJax quadrat where the word is one constituent; otherwise OPEN.
    # Layer B is the bracket in the data. Leaf colour is the layer-B role (see the legend).
    V = RL.views(ROWS)
    lines = {}
    for r in ROWS: lines.setdefault(r['line'], []).append(r)
    def trees(r):
        v = V[r['i']]
        def box(lab, inner):
            return f'<div class="layer"><div class="lab">{lab}</div>{inner}</div>'
        if v['a'] is None:
            a_inner = '<p class="meta"><b>OPEN</b></p>'
        else:
            a_inner = (f'<pre class="bracket">{html.escape(v["a_bracket"])}</pre>'
                       f'<div class="svgscroll">{RL.draw(v["a"], v["signs"], "A", v["a_bracket"])}</div>')
        if v['b'] is None:
            b_inner = '<p class="meta">—</p>'
        else:
            b_inner = (f'<pre class="bracket">{html.escape(v["b_bracket"])}</pre>'
                       f'<div class="svgscroll">{RL.draw(v["b"], v["b_signs"], "B", v["b_bracket"])}</div>')
        if r.get('secondSource'):
            bits = []
            for u in r['secondSource']:
                if u.get('source') != 'Unikemet': continue
                bits.append(f"{u['code']} {u['fval']} ({u['func']}, {u['cp']}) → {u['role']}")
            if bits:
                b_inner += '<p class="meta">' + bi('層 B の根拠', 'Layer B basis') + ': Unicode Unikemet kEH_Func/kEH_FVal (2 Dec 2026) — ' + html.escape('; '.join(bits)) + '</p>'
        if r.get('carry'):
            bits = []
            for u in r['carry']:
                links = ', '.join(
                    f'<a href="#w{j}">{html.escape(ROWS[j]["tr"])}</a>' for j in u['sources'])
                bits.append(html.escape(f"{u['code']} → {u['role']}") + ' ← ' + links)
            b_inner += '<p class="meta">' + bi('層 B の根拠', 'Layer B basis') + ': same-lemma spelling elsewhere — ' + '; '.join(bits) + '</p>'
        mm = ''
        for m in v['mismatches']:
            leaves = ', '.join(html.escape(c) for c in m['codes'])
            mm += (f'<p class="mm">MISMATCH · {html.escape(m["op"])} {{{leaves}}} — '
                   f'{bi("配置のどの構成素とも一致しない", "coincides with no layout constituent")}</p>')
        return (f'<td class="layers-cell"><div class="layers">'
                f'{box(bi("層 A・配置（主要部なし）", "Layer A · layout (headless)"), a_inner)}'
                f'{box(bi("層 B・記号のはたらき", "Layer B · sign function"), b_inner)}'
                f'</div>{mm}</td>')
    def wrow(r):
        sg = r.get('codes', '')
        gl = ''.join((QW.gardiner_to_char(c) or '') for c in sg.split('-') if c)
        if not r.get('nSigns'):
            return f'<tr><td class="num">{r["i"]}</td><td>{html.escape(r["tr"])}</td><td colspan="4">{bi("TLA に記号なし", "no signs in the TLA data")}</td></tr>'
        roles_ = ' '.join(f'{c}:{ro}' for c, ro in zip(sg.split('-'), r['roles']))
        stj, ste = STATJA[r['status']]
        mq = '' if r.get('quadrats') is None else f'{r["quadrats"]}'
        return (f'<tr id="w{r["i"]}"><td class="num">{r["i"]}</td><td>{html.escape(r["tr"])}</td><td><span class="h">{gl}</span></td><td class="mono">{html.escape(roles_)}</td>'
                f'{trees(r)}<td>{bi(stj, ste)}{(" · " + mq + "q") if mq else ""}</td></tr>')
    det = ''
    for ln, rs in sorted(lines.items()):
        nd = sum(1 for r in rs if r.get('status') == 'decided'); n_ = sum(1 for r in rs if r.get('nSigns'))
        det += (f'<details><summary>{bi(f"{ln}行目· 語{len(rs)}・確定{nd}", f"Line {ln} · {len(rs)} tokens, {nd} decided")}</summary>'
                '<div class="table-scroll"><table class="words"><tr><th>#</th><th>TLA</th><th>' + bi('記号', 'signs') + '</th><th>' + bi('記号のはたらき', 'sign functions') + '</th><th>' + bi('層 A・層 B', 'layer A · layer B') +
                '</th><th>' + bi('状態・方形数', 'status · quadrats') + '</th></tr>' + ''.join(wrow(r) for r in rs) + '</table></div></details>')
    legend_rows = [('phon', 'PHON', '音（表音）', 'phonogram'), ('compl', 'COMPL', '補音', 'complement'),
                   ('det', 'DET', '限定符', 'determinative'), ('logo', 'LOGO', '表語', 'ideogram'),
                   ('pl', 'PL', '複数の印', 'plural mark'), ('infl', 'INFL', '語尾', 'ending'),
                   ('stroke', 'STROKE', '表語の線', 'ideogram stroke'), ('open', 'OPEN', '決められなかった記号', 'a sign not decided')]
    legend = '<ul class="role-legend">' + ''.join(
        f'<li><span class="sw r-{k}" aria-hidden="true"></span><b>{code}</b> {bi(ja, en)}</li>'
        for k, code, ja, en in legend_rows) + '</ul>'
    HR = D.get('hieroReading') or {'resolved': []}
    nres = sum(x['n'] for x in HR['resolved'])
    hja = '、'.join(f'{x["tla"]} を {x["allen"]} として {x["role"]}（{"・".join(x["words"])}）' for x in HR['resolved'])
    hen = ', '.join(f'{x["tla"]} read as {x["allen"]}, {x["role"]} ({", ".join(x["words"])})' for x in HR['resolved'])
    def n_of(code, role):
        return sum(1 for r in ROWS if r.get('roles') for c, ro in zip(r['codes'].split('-'), r['roles']) if c == code and ro == role)
    us_det, us_open = n_of('US248Y1VARB', 'DET'), n_of('US248Y1VARB', 'OPEN')

    ex_ok = ', '.join(r['tr'] for r in ROWS if r['status'] == 'decided' and r.get('hB', 0) >= 3)
    gtx = M['Bx_gt_in']; ltx = M['Bx_lt_in']; etx = M['Bx_eq_in']

    # Every OPEN sign, one cause. The counts are the whole of nopen.
    missing = set(D['signNotInAllen'])
    cause_of = []
    for r in ROWS:
        if not r.get('roles'): continue
        codes = r['codes'].split('-')
        for k, (c, ro, why) in enumerate(zip(codes, r['roles'], r['openWhy'])):
            if ro != 'OPEN': continue
            prev = r['roles'][k - 1] if k else None
            if why == 'emend' or r['status'] == 'emend': bk = 'brace'
            elif c in missing: bk = 'notlist'
            elif c == 'Z1' and prev in ('PHON', 'COMPL', 'INFL') and why == 0: bk = 'z1phon'
            elif c == 'Z4' and why == 'ambiguous': bk = 'z4'
            elif why == 'ambiguous': bk = 'twofit'
            else: bk = 'novalue'
            cause_of.append((bk, r, k))
    by_cause = {}
    for bk, r, k in cause_of: by_cause.setdefault(bk, []).append((r, k))
    assert sum(len(v) for v in by_cause.values()) == nopen
    # A Z1 filler after a phonogram: is it the only sign in its quadrat?
    _toks, _groups, _owned = RL._tokens_and_owned()
    from quadrat_census import leaves as _leaves
    _gsz = [len(_leaves(g)) for g in _groups]
    z1_alone = 0
    for r, k in by_cause.get('z1phon', []):
        codes = r['codes'].split('-'); own = _owned[r['i']]
        if len(own) == len(codes) and _gsz[own[k][0]] == 1: z1_alone += 1
    def exlink(i):
        r = next(x for x in ROWS if x['i'] == i)
        return f'<a href="#w{i}">{html.escape(r["tr"])}</a> (MdC {html.escape(r["codes"])})'
    d42_here = sum(1 for r, k in by_cause['novalue'] if r['codes'].split('-')[k] == 'D42')
    d42_tie = sum(1 for r, k in by_cause['twofit'] if r['codes'].split('-')[k] == 'D42')
    d50_tie = sum(1 for r, k in by_cause['twofit'] if r['codes'].split('-')[k] == 'D50')
    z1_else = sum(1 for r, k in by_cause['novalue'] if r['codes'].split('-')[k] == 'Z1')
    a_hr = html.escape(V[213]['a_bracket'] or '')
    a_pr = html.escape(V[140]['a_bracket'] or '')
    cause_rows = [
        ('z1phon',
         '表音の直後の Z1。記載の値がない',
         'Z1 straight after a phonogram, with no listed value',
         f'{exlink(213)}。層 A は {a_hr}。'),
        ('brace',
         '転写に編集記号 {} 〈〉 がある',
         'an editorial brace in the transliteration',
         f'{exlink(36)}。語全体を OPEN とし、層 B は作らない。'),
        ('twofit',
         '区切りがなく、二つの読みが同じ',
         'two equal fits, and no TLA mark separates them',
         f'{exlink(169)}。D50 の対は {d50_tie} 個で、同じ原因である（{exlink(138)}）。'),
        ('z4',
         'Z4。双数の限定符と、語尾の j',
         'Z4, the dual determinative or the ending j',
         f'{exlink(178)}。もう一つの Z4 は {exlink(165)} で、j をこの記号だけが覆うので双数の限定符とは並ばず、次の行にある。'),
        ('novalue',
         'この語に合う記載の値がない',
         'no listed value fits this word',
         f'{exlink(241)}。D42 の記載は mḥ の限定符だけで、この語は mꜣꜥ である。D42 の {d42_here + d42_tie} 個のうち {d42_here} 個がこの行で、{d42_tie} 個は二つの読みの行である。前の記号が表音でない Z1 が {z1_else} 個、ここにある。'),
        ('notlist',
         'Allen の記号表にない',
         'not in Allen’s sign list',
         f'{exlink(105)}。Ff4 は表にない。'),
    ]
    # English examples are the same links; the sentence around them is English in the en span.
    en_ex = {
        'z1phon': f'{exlink(213)}. Layer A is {a_hr}.',
        'brace': f'{exlink(36)}. The whole word is OPEN, and no layer B is built.',
        'twofit': f'{exlink(169)}. The D50 pair is {d50_tie} signs, the same cause ({exlink(138)}).',
        'z4': f'{exlink(178)}. The other Z4 is {exlink(165)}: that sign alone covers j, so it is not tied with the dual determinative, and it is in the next row.',
        'novalue': f'{exlink(241)}. D42 is listed only as the determinative of mḥ, and this word is mꜣꜥ. Of the {d42_here + d42_tie} D42, {d42_here} are in this row and {d42_tie} are in the two-fits row. {z1_else} Z1 whose preceding sign is not a phonogram are here.',
        'notlist': f'{exlink(105)}. Ff4 is not in the list.',
    }
    open_tbl = ('<div class="table-scroll"><table><tr><th>' + bi('原因', 'cause') + '</th><th class="num">' + bi('記号数', 'signs')
                + '</th><th>' + bi('例（転写と MdC）', 'example (transliteration and MdC)') + '</th></tr>'
                + ''.join(
                    f'<tr><td>{bi(ja, en)}</td><td class="num">{len(by_cause[key])}</td><td>{bi(jx, en_ex[key])}</td></tr>'
                    for key, ja, en, jx in cause_rows) + '</table></div>')
    n_z1 = len(by_cause['z1phon'])
    if z1_alone == 0:
        alone_ja, alone_en = 'どれも、その方形の唯一の記号ではない。', 'None of them is the only sign in its quadrat.'
    else:
        alone_ja = f'そのうち{z1_alone}個は、方形の唯一の記号である。'
        alone_en = f'{z1_alone} of them are the only sign in their quadrat.'
    open_sec = f'''
<h2>{bi("4. なぜ残りの" + str(nopen) + "は未決か", "4. Why the remaining " + str(nopen) + " stay OPEN")}</h2>
<p>{bi(
 f"OPEN は{nopen}個である。下の表はその全部を、一つの原因に一つずつ分けたものである。数を足すと{nopen}になる。例のリンクは、その語の木を開く。",
 f"There are {nopen} OPEN signs. The table puts each of them under one cause. The counts add up to {nopen}. A link opens that word's tree.")}</p>
{open_tbl}
<p>{bi(
 f"表音の直後で、どの読みでも子音を取らない Z1 は{n_z1}個である。{alone_ja}層 A が取れる語では、Z1 は方形の中の葉である。ḥr は {a_hr}、pr は {a_pr}。これは配置である。規格 v1 §3 の層 B の役割は PHON、SEM、DET、COMPL であり、埋め草はない。§1 の葉は字形と注釈で、注釈の種類はそこで決まっている。表語の直後の Z1 を STROKE とするのは規格の役割ではなく、このページの決め方であり、これらの Z1 は表語の直後ではない。層 B の役割は与えず、OPEN のままである。FILL（表音のあとに立ち、子音を読まない Z1）を提案する。承認はグラントに待つ。役割は加えていない。",
 f"There are {n_z1} Z1 that stand straight after a phonogram and cover no consonant in any reading. {alone_en} Where layer A is recovered, Z1 is a leaf inside the quadrat:  ḥr is {a_hr} and pr is {a_pr}. That is layout. Standard v1 §3 gives layer B the roles PHON, SEM, DET and COMPL, and no filler. §1's leaf is a glyph plus a gloss, and those glosses are fixed there. Calling a Z1 right after an ideogram STROKE is this page's rule, not a role in the standard, and these Z1 do not follow an ideogram. They are given no layer-B role and stay OPEN. A FILL role is proposed for a Z1 that follows a phonogram and reads no consonant. Approval waits on Grant. The role is not added.")}</p>
<script>
(function () {{
  function openWord() {{
    var id = location.hash.replace('#', '');
    if (!id) return;
    var el = document.getElementById(id);
    if (!el) return;
    var node = el;
    while (node) {{
      if (node.tagName === 'DETAILS') node.open = true;
      node = node.parentElement;
    }}
  }}
  window.addEventListener('hashchange', openWord);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', openWord);
  else openWord();
}})();
</script>
'''

    body = f'''
<p class="tag">{bi("探索・2026年12月2日", "Exploration · 2 Dec 2026")}</p>
<h1>{bi("走る本文の層 B：インテフの石碑の全語", "Layer B on running text: every word of Intef’s stela")}</h1>
<p class="lede">{bi(
 f"EA 581 の本文全体（TLA の{T['total']}語、記号のある{T['withSigns']}語、記号{nsign}個）に、語ごとの層 B を当てた。記号のはたらきは、TLA の転写と Allen の記号表の値が合うときだけ決め、合わなければ OPEN とした。決まったのは語の{pc(st['decided'], T['withSigns'])}（複数記号の語では{M['n']}/{len(multi)}）、記号では{pc(nsign - nopen, nsign)}で、OPEN は記号の{pc(nopen, nsign)}である。確定した複数記号の語の層 B の高さは平均{f2(M['meanHB'])}で、ラフマンの教材（{f2(ra['meanHB'])}）より低い。深さの置き場所も逆になった。ラフマンでは方形をまたぐ深さが大きかったが（hBx {f2(ra['meanHBx'])}、hBin {f2(ra['meanHBin'])}）、石碑の語では方形の中の深さが大きい（hBx {f2(M['meanHBx'])}、hBin {f2(M['meanHBin'])}）。",
 f"Layer B was applied to the whole text of EA 581 (the TLA's {T['total']} words, {T['withSigns']} with signs, {nsign} signs). A sign's function was decided only where the TLA transliteration and Allen's sign-list values fit, and left OPEN otherwise. {pc(st['decided'], T['withSigns'])} of the words with signs came out decided ({M['n']} of {len(multi)} words of two or more signs), {pc(nsign - nopen, nsign)} of the signs; OPEN is {pc(nopen, nsign)} of the signs. For decided words of two or more signs the height of layer B averages {f2(M['meanHB'])}, below Rahman's teaching examples ({f2(ra['meanHB'])}). The place of the depth also reverses. In Rahman the depth across quadrats was larger (hBx {f2(ra['meanHBx'])}, hBin {f2(ra['meanHBin'])}); in the stela's words the depth inside a quadrat is larger (hBx {f2(M['meanHBx'])}, hBin {f2(M['meanHBin'])}).")}</p>

<h2>{bi("1. データとライセンス", "1. Data and licence")}</h2>
<p>{bi(
 "語の区切りと記号は、TLA の EA 581（テキスト 5D5ST6HPRRG4FEQKZZEWHNX36E）を AES（Schweitzer、コミット 35276d25）経由で使う。ライセンスは CC BY-SA 4.0 で、AES の README に「All files: CC-BY-SA 4.0」とあり（2026年12月2日確認）、ファイルのハッシュも data/ea581-tla-words.json の記録と一致した。tla.digital の本文ページは今回も bot 検証の画面を返したので使っていない。この抜粋と、そこから作った data/running-text.json は CC BY-SA 4.0 のままとする。方形の符号化は HieroJax（GPL-3.0）である。",
 "Words and signs come from the TLA text of EA 581 (5D5ST6HPRRG4FEQKZZEWHNX36E) via AES (Schweitzer, commit 35276d25). The licence is CC BY-SA 4.0: the AES README says “All files: CC-BY-SA 4.0” (read 2 Dec 2026), and the file's hash matches the one recorded in data/ea581-tla-words.json. The tla.digital text page again returned a bot-verification screen and was not used. This extract and data/running-text.json made from it stay CC BY-SA 4.0. The quadrat encoding is HieroJax (GPL-3.0).")}</p>

<h2>{bi("2. 記号のはたらきをどう決めたか", "2. How a sign's function was decided")}</h2>
<p>{bi(
 "TLA は語ごとに、書かれたものの転写（written_form）と記号の列を与える。Allen の記号表（2010、pp. 425–454）は、記号ごとに音価、表語の語、限定符の用法を挙げる。ある語のすべての記号に役割を割り当て、次の条件がすべて満たされる割り当てが、OPEN の数が最小のものの中でただ一つのときだけ、その役割を採った。",
 "The TLA gives, per word, a transliteration of what is written (written_form) and the signs in order. Allen's sign list (2010, pp. 425–454) gives, per sign, its phonetic values, the words it is an ideogram for, and its determinative uses. A role was taken only when exactly one assignment of roles to all signs of the word, among those with the fewest OPEN signs, meets the conditions below.")}</p>
<ul>
<li>{bi("<b>PHON</b>：記載の音価が、次の書かれた子音と一致する。", "<b>PHON</b>: a listed value equals the next written consonants.")}</li>
<li>{bi("<b>COMPL</b>：記載の音価が、隣の二子音以上の記号がすでに読んだ子音の中にあり、音を足さない。", "<b>COMPL</b>: a listed value lies inside the consonants an adjacent multiliteral already reads, and adds no sound.")}</li>
<li>{bi("<b>LOGO</b>：記載の表語の語が、次の書かれた子音と一致し、同じ記号の音価では説明できない。Z1 が直後にあれば STROKE。", "<b>LOGO</b>: a listed ideogram word equals the next written consonants and no phonetic value of the same sign does; a Z1 right after it is STROKE.")}</li>
<li>{bi("<b>DET</b>：記号に限定符の用法が記載され（種類、または語が当該の語）、後ろに音や OPEN の記号がない。", "<b>DET</b>: the sign has a listed determinative use (a class, or this very word) and no phonetic or OPEN sign follows.")}</li>
<li>{bi("<b>PL</b>：TLA が図形的な複数を「.pl」で記し（BTS の転写の規則）、記号が複数の線（Z2・Z3 とその異体）である。", "<b>PL</b>: the TLA marks a graphic plural with “.pl” (BTS transliteration rule) and the sign is a plural stroke (Z2, Z3 and variants).")}</li>
<li>{bi("TLA の区切りの印も使う。「.」の後ろの子音だけを読む記号は INFL（語尾）、「,」の後ろは語幹の中の PHON、「-」「≡」は部分の結合 JOIN とした（「-」と「≡」の意味は BTS の説明にはなく、データから読んだ）。括弧の中（編集者が補った音）と i̯・ʾ は、覆わなくてよい。{} 〈〉 のある語は語全体を OPEN とした。", "The TLA's boundary marks are used too. A sign that reads only the consonants after “.” is INFL (ending); after “,” it is PHON inside the stem; “-” and “≡” join parts (JOIN; their meaning is read from the data, not defined in the BTS help). Letters in round brackets (phonemes added by the editor) and i̯, ʾ need not be covered. Words with {{}} or 〈〉 are left OPEN as a whole.")}</li>
</ul>
<p>{bi(
 "区切りの規則。OPEN の数が同じ読みが二つ以上あるとき、一つの記号が TLA の区切り（「.」「,」「-」「≡」）をまたがない読みだけを残す。BTS では「.」は文法的な語尾、「,」は語幹の中の語尾である。「.」の後ろだけを読む記号は INFL、「,」の後ろだけを読む記号は PHON である。区切りが読みを分けない記号は OPEN のままである。n.t の X1 は .t なので INFL。n-mrw,t と ꜣw-ḏr,t の X1 は ,t の PHON であり、D46 が ḏrt としてコンマをまたぐ読みは捨てる。D46 と Z1 は決まらない。jw,tj-n≡f の X1 も ,t の PHON だが、Z4 は双数の限定符と j の両方が残るので OPEN。Jwn,w では nw がコンマをまたぐ読みを捨て、O28 は jwn の PHON になる。W24 の値 nw は ,w ではないので OPEN のままである。Jni-jt≡f では ≡ の後ろの f を I9 が PHON として読む。N35 のある書き方では j と t のあいだに区切りがなく、N35 と X1 は OPEN。N35 のない書き方では W25 が jn の PHON になり、X1 は OPEN。Z1 が表語の直後でないとき（nb、pr、ḥr）、および nn の N35（二つの n のあいだに区切りがない）は OPEN のままである。",
 "The boundary rule. When two or more readings have the same number of OPEN signs, only a reading in which no sign crosses a TLA mark (“.”, “,”, “-”, “≡”) is kept. In the BTS help “.” is a grammatical ending and “,” is an ending inside the stem. A sign that reads only what follows “.” is INFL; one that reads only what follows “,” is PHON. A sign the marks do not separate stays OPEN. X1 in n.t is INFL, because of .t. X1 in n-mrw,t and in ꜣw-ḏr,t is PHON of ,t, and the reading of D46 as ḏrt, which crosses the comma, is dropped. D46 and Z1 stay undecided. X1 in jw,tj-n≡f is PHON of ,t too, but Z4 stays OPEN, since the dual determinative and j both remain. In Jwn,w the reading in which nw crosses the comma is dropped, so O28 is PHON of jwn. W24's value nw is not ,w, so W24 stays OPEN. In Jni-jt≡f, I9 is PHON of the f after ≡. Where N35 is written, there is no mark between j and t, so N35 and X1 stay OPEN. Where N35 is not written, W25 is PHON of jn and X1 stays OPEN. Z1 when it does not follow an ideogram (nb, pr, ḥr), and N35 in nn (no mark between the two n's), stay OPEN.")}</p>
<p>{bi(
 "第二の出典。Allen の記号表にその語へ合う値がない記号にだけ、Unicode Unikemet.txt の kEH_Func と kEH_FVal を使う（2026年12月2日に公開ファイルを読んだ。英語の説明からは値を作らない）。音価は PHON、表語の値は LOGO、分類符の値はその語と一致するときだけ DET である。kEH_FVal がないものは使わない。Allen の値がすでに合う記号は Allen のままである。この値を使った木は、層 B の根拠にその出典を記す。状態は HYPOTHESIS のままである。Unikemet は規格が層 B の SETTLED に求める文法書ではない。",
 "A second source. Only a sign for which Allen's list has no value that fits the word takes kEH_Func and kEH_FVal from Unicode Unikemet.txt (the public file, read 2 Dec 2026; no value is made up from the English description). A phonemogram is PHON, a logogram is LOGO, and a classifier is DET only when its value is this word. An entry with no kEH_FVal is not used. A sign Allen already fits stays with Allen. A tree that uses such a value records that source as the layer B basis. The status stays HYPOTHESIS: Unikemet is not a grammar of the kind standard §6 requires for a SETTLED layer B.")}</p>
<p>{bi(
 "同じ見出しの別の書き方。TLA の区切りがなく、二つの読みが同じ記号について、この石碑の別の箇所に同じ見出しがあり、そこで同じ記号が語幹の子音に対して同じ位置に、Allen または Unikemet で一つに決まっているとき、その読みを写す。決まった書き方が食い違うか、ないときは OPEN のままである。写した読みを、さらに別の語の根拠にはしない。状態は HYPOTHESIS のままである。層 B の根拠は same-lemma spelling elsewhere とし、元の語へリンクする。jm,j-rʾ-ꜥ-ẖn,wtj の W24 と X1 は、もう一方の書き方で PHON に決まっているので、それを写した。",
 "Another spelling of the same lemma. For a sign with two equal fits and no TLA mark, if another token of the same TLA lemma in this text decides the same sign at the same place among the stem consonants, by Allen or by Unikemet and with no tie, that reading is copied. If the decided spellings disagree, or none exist, the sign stays OPEN. A copied reading is never itself a source for a further word. The status stays HYPOTHESIS. The layer B basis is same-lemma spelling elsewhere, with a link to the source word. W24 and X1 in jm,j-rʾ-ꜥ-ẖn,wtj are copied as PHON from the other spelling of that lemma.")}</p>
<p>{bi(
 f"木の作り方はラフマンの導出と同じ道具立てである。語幹は一つの単位か SPELLk、多子音記号と補音は CMPLk、表語と線は LOGO、そのあとに記号の順で INFL・CLOSE（限定符が主要部）・PL が前にあるものを包む。高さの数え方は /depth と同じ（項数2以上の演算子の節点の最大数）。hBx は葉が二つ以上の方形に散る節点、hBin は一つの方形の中に収まる節点の、一本の道での最大数である。Allen の表の機械読みは、ページ画像と抜き取りで照らした（p. 432 の F20・F26・F34・F35・F39・F40、p. 447 の V13・V28〜V31 が一致）。全行を画像で確かめたわけではない。Gardiner 1957 でページ画像から確かめ済みの限定符の用法{len(gc)}記号は、Allen の記載と{g_agree}件が一致する（{gc_txt}）。",
 f"Trees use the same repertoire as the Rahman derivations: a stem is one unit or SPELLk; a multiliteral with complements is CMPLk; an ideogram with its stroke is LOGO; then, in sign order, INFL, CLOSE (the determinative is head) and PL wrap what precedes. Height is counted as on /depth (largest number of operator nodes of arity 2 or more on one path). hBx is the largest number on one path of nodes whose leaves fall in two or more quadrats, hBin of nodes whose leaves lie inside one quadrat. The machine reading of Allen's table was spot-checked against page images (F20, F26, F34, F35, F39, F40 on p. 432 and V13, V28–V31 on p. 447 match); not every row was checked on the image. For the {len(gc)} signs whose determinative use in Gardiner 1957 was already checked on the page image, Allen's entry agrees in {g_agree} cases ({gc_txt}).")}</p>

<h2>{bi("3. どこまで決まったか", "3. How much is decided")}</h2>
<p>{bi(
 f"記号のある{T['withSigns']}語のうち、確定{st['decided']}、一部 OPEN {st.get('partial', 0)}、編集記号による OPEN {st.get('emend', 0)}、合う値なし{st.get('noparse', 0)}。複数記号の{len(multi)}語では、確定{stm['decided']}、一部 OPEN {stm.get('partial', 0)}、そのほか{stm.get('emend', 0)}である。1記号の語{DEC['single']}語は、前置詞・代名詞が{one_pos}語を占め、層 B の高さは0である。OPEN の記号が多く集まるのは、{topopen}である。",
 f"Of the {T['withSigns']} words with signs, {st['decided']} are decided, {st.get('partial', 0)} partly OPEN, {st.get('emend', 0)} OPEN because of editorial marks and {st.get('noparse', 0)} have no fit. Of the {len(multi)} words of two or more signs, {stm['decided']} are decided, {stm.get('partial', 0)} partly OPEN and {stm.get('emend', 0)} otherwise. Of the {DEC['single']} one-sign words, {one_pos} are prepositions or pronouns; all have height 0. OPEN signs cluster in: {topopen}.")}</p>
{role_tbl}
{why_tbl}
<p><small>{bi("OPEN の数は「決められなかった」数であり、誤りの数ではない。", "The OPEN count is the number that could not be decided, not a count of errors.")}</small></p>
<p>{bi(
 f"表にない符号を、HieroJax の文字から読むことを試みた。Unicode がその文字に Gardiner 番号を与え、その番号が Allen の表にあり、語の残りの記号が一対一で合い、Unicode を持たない記号がその一つだけのときだけ、その記載を使った。役割は、一つに決まるときだけ採る。見出しの転写は、表が語を限っている音価と限定符に、これまでどおり使う。こうして決まったのは{nres}個である（{hja}）。D35A は Unicode では D35 だが、nn では表語 nn と N35 の n が同じ程度に合うので両方を OPEN とし、一記号の n は D35 の表語 nj・nn・jwt のどれとも一致しない。ḫ(ꜣ)ḫ の M104 は M12（音 ḫꜣ）だが、書かれた ḫḫ は二つの Aa1 がすでに読む。",
 f"Codes absent from the list were tried from the HieroJax character. Allen's entry was used only when Unicode names that character with a Gardiner number, that number is in Allen, the other signs of the word match one to one, and it is the only sign without a Unicode character of its own. A role was taken only when it is the single fit. The lemma is used, as before, where the list restricts a value or a determinative to a word. {nres} signs were decided this way ({hen}). D35A is D35 in Unicode, but in nn the ideogram nn and N35's n fit equally, so both stay OPEN, and the one-sign n equals none of D35's ideogram words nj, nn, jwt. M104 in ḫ(ꜣ)ḫ is M12 (value ḫꜣ), but the written ḫḫ is already read by the two Aa1.")}</p>
<p>{bi(
 f"拡張A（U+13460–U+143FF）は Unikemet.txt の kEH_JSesh・kEH_UniK・kEH_Desc・kEH_Func・kEH_FVal で読んだ（2026年12月2日）。U+143CF は Y001B、JSesh の US248Y1VARB で、紐で閉じたパピルスの巻物であり、抽象の語の分類符である。Allen の Y1 は同じ物で、限定符の種類は WRITING・ABSTRACT・CONCEPTS である。表語の語 dmḏ・mḏꜣt はこの符号の記録されたはたらきではないので使わない。一つに決まるときだけ DET とした。{us_det + us_open}個のうち{us_det}個が決まり、残る{us_open}個は OPEN である。šꜣ.n では後ろに N35 があり、nḏnḏ の前半も後ろに音が続き、bꜣk.t{{pl}} は編集記号がある。U+13A91（E145C）は台の上のジャッカルで、値は wp-wꜣ.wt である。語 Wp-wꜣ.wt の最後を限定符とした。音の分け方は一つに決まらず、F13 と N31 は OPEN のままである。U+1430F（AA023M、JSesh Aa23M）は mḏd の表語である。Allen は Aa23 を Aa24 の限定符とする。表語として読むと、mḏd は Aa23 の表語とそのあとの US248Y1VARB の限定符に一つに決まる。U+13D54（I9A）の値は ꜥḥꜥ、U+142E4（U91）の値は mḫꜣ.t、U+13989（D143C、D9 の位置）の値は rmj で、ここにある語 ḏd・ḏfꜣ・jws.w・rm.w とは一致しない。OPEN のままである。",
 f"Extended-A (U+13460–U+143FF) was read from Unikemet.txt, fields kEH_JSesh, kEH_UniK, kEH_Desc, kEH_Func and kEH_FVal (2 Dec 2026). U+143CF is Y001B, JSesh US248Y1VARB: a papyrus roll tied and sealed, classifier of abstract words. Allen's Y1 is the same object, with determinative classes WRITING, ABSTRACT and CONCEPTS. Its ideogram words dmḏ and mḏꜣt are not this sign's recorded function and are not used. DET was taken only where it is the single fit. Of the {us_det + us_open}, {us_det} are decided and {us_open} stay OPEN: in šꜣ.n an N35 follows, the first sign of nḏnḏ is followed by further phonetic signs, and bꜣk.t{{pl}} has editorial braces. U+13A91 (E145C) is a jackal on a standard, value wp-wꜣ.wt. The last sign of Wp-wꜣ.wt is the determinative. The split of the phonetic signs is not unique, so F13 and N31 stay OPEN. U+1430F (AA023M, JSesh Aa23M) is a logogram of mḏd. Allen lists Aa23 as a variant of Aa24, a determinative of mḏd. Read as a logogram, mḏd is uniquely Aa23 as logogram plus the following US248Y1VARB as determinative. U+13D54 (I9A) has the value ꜥḥꜥ, U+142E4 (U91) the value mḫꜣ.t, and U+13989 (D143C, where D9 stands) the value rmj. None of these equals the words here, ḏd, ḏfꜣ, jws.w and rm.w. They stay OPEN.")}</p>
<details><summary>{bi("よく出る30記号と、その役割（Allen のページつき）", "The 30 commonest signs and their roles (with Allen's page)")}</summary>{sign_tbl}</details>

{open_sec}
<h2>{bi("5. 高さの測定：ラフマンの教材と石碑の全語", "5. Measured heights: Rahman's selection and the whole stela")}</h2>
{cmp_tbl}
{dist_tbl}
<p>{bi(
 f"確定した複数記号の語では、層 B の高さの分布は1が{M['hB'].get('1', 0)}、2が{M['hB'].get('2', 0)}、3が{M['hB'].get('3', 0)}、4が{M['hB'].get('4', 0)}で、最大は{max(int(k) for k in M['hB'])}。限定符で閉じる語（CLOSE）は{M['withCLOSE']}語（{pc(M['withCLOSE'], M['n'])}）で、ラフマンでは25件のうち14件（56%）だった。補音をもつ語は{M['withCMPL']}語、語尾をもつ語は{M['withINFL']}語、複数の印をもつ語は{M['withPL']}語。限定符を二つもつ確定語はなく、CLOSE を入れ子にしても並列にしても高さは変わらない（backlog 14 は決まらないまま）。方形が一対一で合う{exact_n}語のうち{in_one}語は一つの方形に収まり、hBx が hBin より大きい語は{gtx}、等しいのが{etx}、小さいのが{ltx}である（ラフマンでは25件中17、5、3）。",
 f"For decided words of two or more signs, the heights of layer B are 1 in {M['hB'].get('1', 0)}, 2 in {M['hB'].get('2', 0)}, 3 in {M['hB'].get('3', 0)} and 4 in {M['hB'].get('4', 0)}; the maximum is {max(int(k) for k in M['hB'])}. Words closed by a determinative (CLOSE) number {M['withCLOSE']} ({pc(M['withCLOSE'], M['n'])}), against 14 of 25 (56%) in Rahman. {M['withCMPL']} words have a complement, {M['withINFL']} an ending and {M['withPL']} a plural mark. No decided word has two determinatives, so nested or flat CLOSE gives the same height (backlog 14 stays undecided). Of the {exact_n} words whose quadrats match one to one, {in_one} sit inside a single quadrat; hBx is larger than hBin in {gtx}, equal in {etx} and smaller in {ltx} (Rahman: 17, 5 and 3 of 25).")}</p>
<p>{bi(
 f"<b>読み取れること。</b>（1）石碑の語の層 B は、確定した複数記号の語で平均{f2(M['meanHB'])}、1記号の語を含めると{f2(DEC['all']['meanHB'])}で、漢字の字の中の木（平均{f2(k_mean)}、/depth）より低い。ただし測っているものが違い（語の機能の木と、字の中の配置の木）、直接の優劣ではない。（2）ラフマンの教材より低いのは、教材に限定符と補音の語が多いからだと考えられる。限定符で閉じる語は、石碑で{pc(M['withCLOSE'], M['n'])}、教材で56%である（推論）。（3）機能語は高さがほぼ1（hBx {f2(F['meanHBx'])}）で、内容語は{f2(C['meanHB'])}である。（4）「層 B の深さは方形をまたぐ」という /depth の観察は、ラフマンの教材についてのもので、石碑の語には当てはまらない。石碑では語の多くが一つか二つの方形に収まるので、層 B の節点も方形の中にある。",
 f"<b>What can be read off.</b> (1) In the stela, layer B averages {f2(M['meanHB'])} for decided words of two or more signs and {f2(DEC['all']['meanHB'])} counting one-sign words, below the tree inside a kanji (mean {f2(k_mean)}, /depth). The things measured differ (a function tree of a word against a layout tree inside a character), so this is not a ranking. (2) The lower value than Rahman's is probably because the teaching examples are rich in determinative and complement words: {pc(M['withCLOSE'], M['n'])} of the stela's decided words are closed by a determinative, 56% of the examples (inference). (3) Function words have height about 1 (hBx {f2(F['meanHBx'])}); content words average {f2(C['meanHB'])}. (4) The /depth observation that layer-B depth sits across quadrats is about Rahman's teaching examples; it does not hold for the stela's words. In the stela most words fit one or two quadrats, so the layer-B nodes lie inside a quadrat.")}</p>

<h2>{bi("6. 結果の信頼度と偏り", "6. How far the figures can be trusted, and their bias")}</h2>
<ul>
<li>{bi(f"<b>偏り。</b>確定した語は、記号表の値で説明できる単純な語に偏る。OPEN の語には、Y1 の異体で終わる語（以前の下限の帯の{dcp['previousOnly']}語のうち{prev_y1}語が該当）や、語順の入れ替えのある語が多い。一部 OPEN の複数記号の語（{PM['n']}語）の下限は{f2(PM['meanHB'])}で、これは測定ではない。", f"<b>Bias.</b> Decided words lean toward plain words that the sign list can explain. The OPEN words include many ending in the Y1 variant ({prev_y1} of the {dcp['previousOnly']} words that only the earlier determinative band counted contain the Y1 variant and are OPEN here) and words with a transposed order. The lower figure for the {PM['n']} partly OPEN words of two or more signs is {f2(PM['meanHB'])}; it is not a measurement.")}</li>
<li>{bi(f"<b>感度分析（出典あり）。</b>US248Y1VARB は JSesh の記号定義で「Y1 の第12王朝初めの異体」とされる（/y1-variant）。この符号に Y1 の項をそのまま写して再計算しても、確定する複数記号の語は{y1['n']}語、層 B の高さは平均{f2(y1['meanHB'])}、hBin は{f2(y1['meanHBin'])}で、主な計算と変わらない（異なる行は{Y['rowsDifferingFromMainRun']}）。結論の向き（ラフマンより低く、方形の中に深さがある）は変わらない。", f"<b>Sensitivity run (sourced).</b> The JSesh sign definition calls US248Y1VARB an “early 12th dynasty variant of Y1” (/y1-variant). Copying the whole Y1 entry onto the sign and recomputing leaves decided words of two or more signs at {y1['n']}, layer B at {f2(y1['meanHB'])} and hBin at {f2(y1['meanHBin'])}, the same as the main run ({Y['rowsDifferingFromMainRun']} rows differ). The direction of the result (lower than Rahman, depth inside the quadrat) does not change.")}</li>
<li>{bi(f"<b>以前の限定符の帯との比較。</b>/determinatives の下限の帯は{dcp['previousBand']}語だった。今回 DET が決まった語は{dcp['thisPassDetWords']}語で、両方に入るのが{dcp['both']}語、以前だけが{dcp['previousOnly']}語（{prev_y1}語が Y1 の異体を含み、ここでは OPEN）、今回だけが{dcp['thisOnly']}語（jw、ḥbs、mtn、smnḫ など、N23・S28・N31・U22 の限定符の用法を Allen の記号表で確かめられた語）である。", f"<b>Against the earlier determinative band.</b> The lower band on /determinatives had {dcp['previousBand']} words. {dcp['thisPassDetWords']} words now have a decided DET: {dcp['both']} are in both, {dcp['previousOnly']} only in the earlier band ({prev_y1} of them contain the Y1 variant, OPEN here) and {dcp['thisOnly']} only now (for example jw, ḥbs, mtn, smnḫ, where Allen's sign list confirms the determinative use of N23, S28, N31, U22).")}</li>
<li>{bi("<b>OPEN。</b>順序の入れ替え（例：mꜣꜣ の D4 と G2 の間）、Z1 が表語のあとにない語、F20・D42 などで書く称号 jmj-r…は、記載の値からは決められなかった。これらは語の構造が単純でないというより、記号表が語単位の用法を挙げていないということである（推論）。", "<b>OPEN.</b> Transposed order (for example D4 between U2 and G2 in mꜣꜣ), a Z1 that does not follow an ideogram, and the title jmj-r… written with F20, D42 and others could not be decided from the listed values. This is more likely because the sign list does not give word-level uses than because the words are structurally unusual (inference).")}</li>
<li>{bi("<b>方形との対応。</b>hBx と hBin は、TLA の記号列と Nederhof の記号列が一対一で合う語でだけ測った。合わない語は hB だけを使う。", "<b>Quadrat match.</b> hBx and hBin are measured only for words whose TLA sign sequence matches Nederhof's one to one. Other words contribute to hB only.")}</li>
</ul>

<h2>{bi("7. 全語の層 A と層 B（語ごと）", "7. Layer A and layer B, word by word")}</h2>
<p>{bi(
 "行ごとに開く。層 B は括弧の形を元にして描く。層 A は同じ語の配置で、EA 581 の HieroJax の方形から、その語の記号が一つの構成素として取れるときだけ描く。隣り合う方形にまたがるときは、結合子のない列として LINE を置く。取れないときは OPEN とし、配置は作らない。層 A に主要部はない。節の名は配置の演算子で、方形の中は ⿰・⿱・⿲・⿳、差し込みは INS_、データにあるものだけである。二つの木は同じ記号で結び、層 B の構成素が配置の構成素と一致しないときは、その場に記す。葉の色は層 B のはたらきで、下の凡例のとおりであり、PHON1・PHON2・PHON3 は同じ色である。記法は規格 v1 で、どの木も HYPOTHESIS である。JOIN は TLA の「-」「≡」で結ばれた部分、葉の OPEN は決められなかった記号である。層 A の OPEN は、方形からその語の木が取れなかったことであり、葉の OPEN とは別である。",
 "Open by line. Layer B is drawn from the bracket form, which is the source. Layer A is the same word's layout, drawn only when that word's signs can be taken from the HieroJax quadrats of EA 581 as one constituent. When the signs run across neighbouring quadrats, LINE names that row, which has no joiner. Otherwise layer A is OPEN, and no layout is made up. Layer A is headless. A node's name is the layout operator: ⿰, ⿱, ⿲ and ⿳ inside a quadrat, and INS_ for an insertion, only where the encoding has them. The two trees are linked by the same signs, and where a layer-B constituent coincides with no layout constituent, that is stated there. Leaf colour is the layer-B function, as in the legend below, and PHON1, PHON2 and PHON3 share one colour. The notation is standard v1, and every tree is HYPOTHESIS. JOIN joins parts that the TLA links with “-” or “≡” (their meaning is read from the data, not defined in the BTS help). OPEN on a leaf is a sign that could not be decided. OPEN on layer A means the word's tree could not be taken from the quadrats, which is separate from OPEN on a leaf.")}</p>
{legend}
{det}

<div class="flag spec">{bi(
 "<strong>並行関係（グラントの承認待ち）。</strong>漢字の形声字では、字を最初に二つに割る線が、ふつう意符と音符の境になる。常用漢字の形声・亦声・省声1,618字のうち、現行の字形で音符を確かめられる1,061字では、1,045字（98.5%）がそうである。残る557字は音符が現行字形で確かめられず、数えていない。EA 581 では、機能の境と方形の境が重なるかどうかは、限定符の置き方による。限定符が自分の方形をもつ5例では、限定符が閉じる語幹はいつも配置のまとまりになる。限定符が語幹の記号と同じ方形に積まれる10例では、まとまりになるのは3例にとどまる。方形は漢字一字のような語彙の単位ではない。複数記号の方形229のうち67は二つ以上の語の記号を含み、二つ以上の方形にまたがる確定語22語のうち15語は語尾・複数・複合の印をもたず、複合語は2語だけである。またがる率は記号の数とともに上がる（2記号で16%、4記号で64%）。それゆえ、一方形の語を漢字一字に、方形をまたぐ語を熟語に当てることはしない。これは書記の比較であり、統語の主張ではない。HYPOTHESIS。",
 "<strong>Parallel (for Grant to approve).</strong> In kanji 形声 characters, the line that first splits the character in two is usually the line between the signific and the phonetic. Of the 1,618 jōyō characters tagged 形声, 亦声 or 省声, 1,061 have a phonetic that can be found in today's form, and in 1,045 of them (98.5%) that is so. The other 557 have no phonetic that can be found in today's form and are not counted. In EA 581, whether the function boundary and the quadrat boundary coincide depends on where the determinative is put. In the 5 cases where the determinative has a quadrat of its own, the stem it closes is always a layout unit. In the 10 cases where it is stacked in the same quadrat as a stem sign, the stem is a layout unit in only 3. A quadrat is not a lexical unit like a kanji. Of the 229 multi-sign quadrats, 67 hold signs of two or more words, and of the 22 decided words that span two or more quadrats, 15 carry no mark of an ending, plural or compound, and only 2 are compounds. The rate of spanning rises with the number of signs (16% at two signs, 64% at four). So a word in one quadrat is not matched to one kanji, nor a word spanning quadrats to a compound. This is a comparison of writing, not a syntactic claim. HYPOTHESIS.")}</div>

<h2>{bi("未決の問い", "Open questions")}</h2>
<ul>
<li>{bi("US248Y1VARB を含む語は JSesh の定義と語ごとの確認で決めた（/y1-variant）。残るのは、写真で形を確かめることである。", "The words with US248Y1VARB were settled from the JSesh definition and a word-by-word check (/y1-variant). What remains is to check the shape on a photograph.")}</li>
<li>{bi("語順の入れ替え（図形的な転置）のある語を、石碑の写真または別の符号化と照らして決める。", "Decide the words with transposed order (graphic transposition) against a photograph of the stela or another encoding.")}</li>
<li>{bi("同じ方法を EA 162 とほかの石碑に当て、語が一つの方形に収まる割合と hBx・hBin の向きが保たれるかを見る。", "Apply the same method to EA 162 and the other stelae and see whether the share of words inside one quadrat and the direction of hBx and hBin hold.")}</li>
</ul>

<h2>{bi("主張しないこと", "What is not claimed")}</h2>
<div class="flag">{bi(
 "ここでの木は記号のはたらきの記述であり、統語・Merge・X バー・θ役割の主張ではない。JOIN や INFL は、TLA の転写の印（「-」「≡」「.」）をそのまま写した名前で、語の形態や意味の理論ではない。数えたのは、一つの石碑の TLA の語分割と、Allen の記号表に載っている値である。",
 "The trees here describe sign function. Nothing is claimed as syntax, Merge, X-bar or θ-roles. JOIN and INFL are names for the marks of the TLA transliteration as they stand, not a theory of word morphology or meaning. What was counted is one stela's TLA word division and the values listed in Allen's sign list.")}</div>

<h2>{bi("出典", "Sources")}</h2>
<ul>{''.join(f'<li>{t}' + (f' <a href="{u}">{u}</a>' if u else '') + '</li>' for t, u in SOURCES)}</ul>
<p><small>{bi("再現：<code>python3 tools/running_text.py [--rebuild-signs]</code> → data/running-text-signs.json、data/running-text.json。", "Reproduce: <code>python3 tools/running_text.py [--rebuild-signs]</code> → data/running-text-signs.json, data/running-text.json.")}</small></p>
'''
    return body
