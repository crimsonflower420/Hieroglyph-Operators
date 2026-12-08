"""Page 'crossing' (does the quadrat-crosses-word rate track rows vs columns?). Imported by build_pages.py;
numbers from data/boundaries-more.json (tools/boundaries_more.py) and data/quadrat-word.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'data/boundaries-more.json', encoding='utf8'))
QW = {t['key']: t for t in json.load(open(ROOT / 'data/quadrat-word.json', encoding='utf8'))['texts']}
T = {t['key']: t for t in D['texts']}
TS = D['tests']

SOURCES = [
 ('Thesaurus Linguae Aegyptiae (TLA), texts GLCG5C5XVNA3PMRCGRE5WK2Y5Y (BM EA 614, Tjetji), FSMWDOZPEZHRZKFQAD7IKXPGPU (BM EA 567), TWJLZ7UEV5BX3FGMNX7VBQFNH4 (BM EA 562), VH26IO57S5AYZEZKTIW4F2FE4Q (BM EA 101), 2GXUSFOY5VCF7ELOBFKJUN3US4 (BM EA 574). The IDs are those linked from the HieroJax pages; the word division was read from the AES copy below (tla.digital answers with a bot-verification page).', 'https://tla.digital/text/GLCG5C5XVNA3PMRCGRE5WK2Y5Y'),
 ('Schweitzer, S. D. AES – Ancient Egyptian Sentences, files/aes/_aes_sawlit.json at commit 35276d25 (CC BY-SA 4.0), read again 3 Dec 2026 for the five texts above.', 'https://github.com/simondschweitzer/aes/tree/35276d2527cca1a055e31ed5f6683e777717170f'),
 ('Nederhof, M.-J. HieroJax, “British Museum EA574” (Stela of Khentyemsemyt), Unicode encoding, commit da318801 (GPL-3.0); data/ea574-lines.json. The other four stelae are those of the <a href="second-text">second-text</a> page.', 'https://nederhof.github.io/hierojax/texts/BritishMuseumEA574.html'),
]

def pc(a, b): return f'{100 * a / b:.0f}%' if b else '—'
def fp(p): return '&lt; 0.0001' if p < 0.0001 else f'{p:.3f}'

ORDER = ['ea581', 'ea614', 'ea567', 'ea562', 'ea101', 'ea574', 'ea162']
NAMES = {'ea581': 'EA 581', 'ea614': 'EA 614', 'ea567': 'EA 567', 'ea562': 'EA 562', 'ea101': 'EA 101', 'ea574': 'EA 574', 'ea162': 'EA 162'}

def counts(k, unit):
    """(quadrats, inside, across, open) in the lines used."""
    if k in T:
        c = T[k][unit]['quadrat']
    else:
        q = QW[k]['byToken' if unit == 'token' else 'byWord']['quadrats']
        c = q
    i, a, o = c.get('inside', 0), c.get('across', 0), c.get('open', 0)
    return i + a + o, i, a, o

def pages(bi):
    rows = []
    for k in ORDER:
        n, i, a, o = counts(k, 'token'); nw, iw, aw, ow = counts(k, 'word')
        rows.append(f'<tr><td>{NAMES[k]}</td><td class="num">{n}</td><td class="num">{i}</td><td class="num">{a}</td><td class="num">{o}</td>'
                    f'<td class="num">{pc(a, i + a)}</td><td class="num">{aw}</td><td class="num">{pc(aw, iw + aw)}</td></tr>')
    t1 = (f'<div class="table-scroll"><table><tr><th>{bi("テキスト", "Text")}</th><th class="num">{bi("方形", "quadrats")}</th>'
          f'<th class="num">{bi("一語の中", "inside")}</th><th class="num">{bi("またぐ", "across")}</th><th class="num">OPEN</th>'
          f'<th class="num">{bi("またぐ割合（要素）", "across share (token)")}</th><th class="num">{bi("またぐ（語＋接尾）", "across (word + suffix)")}</th>'
          f'<th class="num">{bi("割合（語）", "share (word)")}</th></tr>' + ''.join(rows) + '</table></div>')

    tk = TS['token']
    def orow(k, unit='token'):
        x = TS[unit].get(k)
        if x is None: return ''
        r, c = x['row'], x['col']
        cell = lambda v: f'{v[0]} / {v[1]} ({pc(v[0], v[1])})' if v[1] else '—'
        perm = f'{x["pExact"]:.3f}（{x["splits"]:,}）' if x.get('pExact') is not None else bi('—（片方だけ）', '— (one side only)')
        return (f'<tr><td>{NAMES[k]}</td><td class="num">{cell(r)}</td><td class="num">{cell(c)}</td><td class="num">{perm}</td></tr>')
    t2 = (f'<div class="table-scroll"><table><tr><th>{bi("テキスト（要素で数える）", "Text (token unit)")}</th><th class="num">{bi("行：またぐ／全体", "rows: across / all")}</th>'
          f'<th class="num">{bi("列：またぐ／全体", "columns: across / all")}</th><th class="num">{bi("並べ替え p（列が高い側）", "permutation p (columns higher)")}</th></tr>'
          + ''.join(orow(k) for k in ['ea581', 'ea614', 'ea567', 'ea562', 'ea101']) + '</table></div>')
    t3 = (f'<div class="table-scroll"><table><tr><th>{bi("テキスト（語＋接尾で数える）", "Text (word + suffix unit)")}</th><th class="num">{bi("行", "rows")}</th><th class="num">{bi("列", "columns")}</th>'
          f'<th class="num">p</th></tr>' + ''.join(orow(k, 'word') for k in ['ea614', 'ea567', 'ea562', 'ea101']) + '</table></div>')

    R = {k: TS['token'][k] for k in ('ea581', 'ea614', 'ea567')}
    rr = [sum(R[k]['row'][0] for k in R), sum(R[k]['row'][1] for k in R)]
    cc = [sum(R[k]['col'][0] for k in R), sum(R[k]['col'][1] for k in R)]
    P = TS['token']['pooled']; PW = TS['word']['pooled']
    e614, e567, e581 = R['ea614'], R['ea567'], R['ea581']
    lo_t = min(100 * counts(k, 'token')[2] / (counts(k, 'token')[1] + counts(k, 'token')[2]) for k in ORDER)
    hi_t = max(100 * counts(k, 'token')[2] / (counts(k, 'token')[1] + counts(k, 'token')[2]) for k in ORDER)
    unused = [(k, l['n']) for k in T for l in T[k]['lines'] if not l['used']]
    cov = ''.join(f'<tr><td>{NAMES[k]}</td><td class="num">{T[k]["tlaLabels"]}</td><td class="num">{T[k]["hierojaxLines"]}</td><td class="num">{T[k]["linesUsed"]}</td>'
                  f'<td class="num">{sum(l["exact"] for l in T[k]["lines"] if l["used"])} / {sum(l["nederhofSigns"] for l in T[k]["lines"] if l["used"])}</td>'
                  f'<td class="num">{T[k]["token"]["enclosure"].get("across", 0)} / {sum(T[k]["token"]["enclosure"].values())}</td></tr>' for k in T)
    t4 = (f'<div class="table-scroll"><table><tr><th>{bi("テキスト", "Text")}</th><th class="num">{bi("TLA の行ラベル", "TLA line labels")}</th><th class="num">{bi("HieroJax の行", "HieroJax lines")}</th>'
          f'<th class="num">{bi("使った行", "lines used")}</th><th class="num">{bi("完全一致の記号", "exactly matched signs")}</th><th class="num">{bi("カルトゥーシュ：またぐ／全体", "cartouches: across / all")}</th></tr>{cov}</table></div>')
    uj = '、'.join(f'{NAMES[k]} 第{n}行' for k, n in unused); ue = ', '.join(f'{NAMES[k]} line {n}' for k, n in unused)

    return f'''
<h1>{bi("またぐ割合は行と列で変わるか", "Does the crossing rate follow rows or columns?")}</h1>
<p class="meta">{bi("バックログ10。更新：2026年12月3日。", "Backlog item 10. Updated 3 December 2026.")}</p>
<p>{bi(
 f"<a href=\"boundaries\">方形の境目と語の境目</a>では、EA 581 で方形の{counts('ea581','token')[2]}個（{pc(counts('ea581','token')[2], counts('ea581','token')[1] + counts('ea581','token')[2])}）が二つ以上の語の記号を収めた（OPEN を除く）。ここでは同じ数え方を HieroJax の石碑五つ（EA 614・567・562・101・574）に広げ、またぐ割合が横の行と縦の列で違うかを調べる。結論は、違わない、である。",
 f"<a href=\"boundaries\">Quadrat and word boundaries</a> found that {counts('ea581','token')[2]} quadrats of EA 581 ({pc(counts('ea581','token')[2], counts('ea581','token')[1] + counts('ea581','token')[2])}) hold signs of two or more words (OPEN left out). Here the same count is extended to five more HieroJax stelae (EA 614, 567, 562, 101, 574) to see whether the crossing rate differs between horizontal rows and vertical columns. It does not.")}</p>

<h2>{bi("1. 方法", "1. Method")}</h2>
<p>{bi(
 "語の区切りは AES が写した TLA の抜粋（2018年1月、CC BY-SA 4.0）による。TLA の行ラベルは HieroJax の行と一対一に対応しない（一行が二つのラベルにわたることも、片方にしかない行もある）ので、対応表は仮定せず計算した。記号の編集距離を最小にする単調な対応を動的計画法で求め、一つの HieroJax 行に連続する1〜3個のラベルを許し、どちらの側の行も飛ばせる。対応した行のうち、Nederhof の記号の60%以上が TLA の記号と完全に一致する行だけを数える。数え方は<a href=\"boundaries\">前のページ</a>と同じである（一語の中・またぐ・OPEN）。カルトゥーシュは方形とは別に数え、その中の方形は個別に分類する。行と列の違いは、HieroJax の見出しまたは大英博物館の記録が述べている行だけに付ける。",
 "Word division is taken from the TLA excerpt as copied in AES (January 2018, CC BY-SA 4.0). The TLA line labels do not map one to one to HieroJax lines (a line can span two labels, and some lines exist on one side only), so the map is computed, not assumed. A monotone dynamic programme minimises the sign edit distance; one HieroJax line may take 1–3 consecutive labels, and lines on either side may be skipped. Of the mapped lines, only those where at least 60% of Nederhof's signs match a TLA sign exactly are counted. Counting is as on the <a href=\"boundaries\">earlier page</a> (inside one word, across, OPEN). Cartouches are counted apart from quadrats, and the quadrats inside them are classified on their own. Row or column is assigned only to lines that the HieroJax headings or the British Museum record say are rows or columns.")}</p>
{t4}
<p>{bi(
 f"使わなかった行は {uj} である（記号の一致が60%に満たない。原因は調べていない）。EA 574 の第2行は、HieroJax に符号化のない TLA の [A.2] の語を一緒に取り込み、TLA だけにある記号が6個残る。EA 574 は行の向きの記録がないため、全体の割合だけに使う。",
 f"Lines not used: {ue} (under 60% exact matches; the cause was not examined). EA 574 line 2 took in the TLA words of [A.2], which HieroJax does not encode, leaving 6 TLA-only signs. EA 574 has no stated orientation and is used only for the whole-text rate.")}</p>

<h2>{bi("2. 各テキストでまたぐ割合", "2. Crossing rate in each text")}</h2>
{t1}
<p>{bi(
 f"割合は OPEN を除いた「またぐ／（一語の中＋またぐ）」である。要素で数えると{lo_t:.0f}%（EA 162）から{hi_t:.0f}%（EA 614）まで、テキストによって開きがある。語＋接尾代名詞で数えると全体に低くなる。EA 581 と EA 162 は前のページの数（全行）である。カルトゥーシュは上の表の最後の列に別に数えた。",
 f"Shares are across / (inside + across), with OPEN left out. By token the rate runs from {lo_t:.0f}% (EA 162) to {hi_t:.0f}% (EA 614), so texts differ. Counting word + suffix pronoun lowers every rate. EA 581 and EA 162 are the numbers of the earlier page (all lines). Cartouches are counted separately, in the last column of the coverage table above.")}</p>

<h2>{bi("3. 行と列", "3. Rows against columns")}</h2>
{t2}
<p>{bi(
 f"EA 614 では行で{e614['row'][0]} / {e614['row'][1]}（{pc(*e614['row'])}）、列で{e614['col'][0]} / {e614['col'][1]}（{pc(*e614['col'])}）で、差は0.1ポイントに満たない。EA 581 は行{pc(*e581['row'])}、列{pc(*e581['col'])}。EA 567 では列が{e567['col'][0]} / {e567['col'][1]}で、行（{pc(*e567['row'])}）より低いが、列は4本・方形{e567['col'][1]}個しかなく判断できない。三つの石碑を合わせると行{rr[0]} / {rr[1]}（{pc(*rr)}）、列{cc[0]} / {cc[1]}（{pc(*cc)}）である。テキストごとに行ラベルと列ラベルを入れ替える厳密な並べ替え（行を単位とする）でも、列の方が高いという向きの p は EA 614 で{e614['pExact']:.2f}、EA 581 で{e581['pExact']:.2f}、EA 567 で{e567['pExact']:.2f}、テキスト内の並べ替えを20万回行った合算で{P['p']:.2f}である。一方の向きだけの EA 562（行{pc(*TS['token']['ea562']['row'])}）と EA 101（列{pc(*TS['token']['ea101']['col'])}、ただし OPEN が{T['ea101']['token']['quadrat'].get('open', 0)}個）は、比べる相手がないので並べない。",
 f"In EA 614 the rows give {e614['row'][0]} / {e614['row'][1]} ({pc(*e614['row'])}) and the columns {e614['col'][0]} / {e614['col'][1]} ({pc(*e614['col'])}), a difference of under 0.1 point. EA 581 gives {pc(*e581['row'])} in rows and {pc(*e581['col'])} in columns. In EA 567 the columns have {e567['col'][0]} / {e567['col'][1]}, lower than the rows ({pc(*e567['row'])}), but there are only 4 columns and {e567['col'][1]} quadrats, too few to judge. Pooling the three stelae gives rows {rr[0]} / {rr[1]} ({pc(*rr)}) and columns {cc[0]} / {cc[1]} ({pc(*cc)}). In the exact permutation of row and column labels within each text (lines are the units), the p for columns being higher is {e614['pExact']:.2f} for EA 614, {e581['pExact']:.2f} for EA 581 and {e567['pExact']:.2f} for EA 567, and {P['p']:.2f} for the sum over the three texts in 200,000 within-text permutations. EA 562 (rows {pc(*TS['token']['ea562']['row'])}) and EA 101 (columns {pc(*TS['token']['ea101']['col'])}, with {T['ea101']['token']['quadrat'].get('open', 0)} OPEN quadrats) carry one orientation only, so they have nothing to be compared with and are left out of the test.")}</p>
{t3}
<p>{bi(
 f"語＋接尾代名詞で数えても同じである（EA 614 の行{pc(*TS['word']['ea614']['row'])}、列{pc(*TS['word']['ea614']['col'])}。二つの石碑の合算 p = {PW['p']:.2f}）。",
 f"Counting word + suffix pronoun gives the same result (EA 614 rows {pc(*TS['word']['ea614']['row'])}, columns {pc(*TS['word']['ea614']['col'])}; sum over the two stelae p = {PW['p']:.2f}).")}</p>
<p>{bi(
 "<a href=\"second-text\">二つ目のテキスト</a>では、水平の結合（二つの記号が横に並ぶ）の割合が列で上がった。それと対照的に、方形が語の境目をまたぐ割合は行と列で変わらない。つまり、列で横の結合が増えたことに、またぐ割合の上昇は伴わない。",
 "On the <a href=\"second-text\">second texts</a> the share of horizontal joins (two signs side by side) rose in columns. The share of quadrats that cross a word boundary, by contrast, does not change between rows and columns. So the rise in horizontal joins in columns is not accompanied by a rise in crossing.")}</p>

<h2>{bi("4. 限界", "4. Caveats")}</h2>
<ul>
<li>{bi("行と列は、それぞれ本文の違う部分を担う。語の種類（称号・祈りの定型・名）が割合に効く可能性は除けない（バックログ11：同じ定型を行と列で比べる）。", "Rows and columns carry different parts of each text. An effect of word type (titles, offering formula, names) on the rate cannot be excluded (backlog item 11: the same formula in rows and in columns).")}</li>
<li>{bi("符号化はすべて Nederhof のもの、語の区切りは TLA 2018年の抜粋のものである。現行の TLA は確かめていない。", "All encodings are Nederhof's, and the word division is the TLA 2018 excerpt; the current TLA was not checked.")}</li>
<li>{bi("列の標本は小さい（EA 567 は方形18個、EA 614 は114個。OPEN を除く）。差が小さいことは、差がないことの証明ではない。", "The column samples are small (EA 567: 18 quadrats; EA 614: 114; OPEN left out). A small difference is not a proof of none.")}</li>
<li>{bi("OPEN：テキストごとの割合の開き（EA 162 の17%から EA 614 の36%）の原因。方形の大きさか、語の種類か、符号化者か。ここでは決めない。<b>2026年12月8日の更新：</b><a href=\"crossing-rate\">またぐ割合はなぜ石碑で違うか</a>で調べた。方形の大きさと語の種類で開きの大部分が説明できる。符号化者は OPEN のままである。", "OPEN: what sets the spread between texts (17% in EA 162 to 36% in EA 614): quadrat size, word type or encoder. Not decided here. <b>Update 8 Dec 2026:</b> tested on <a href=\"crossing-rate\">Why the crossing rate differs between stelae</a>; quadrat size and word type account for most of the spread. The encoder stays OPEN.")}</li>
</ul>
<div class="note"><p>{bi(
 "<strong>並行関係（グラントの承認待ち）。</strong>漢字では字の境目が語の境目の内側にあり、書く向き（縦か横か）はその関係を変えない。ヒエログリフの方形がまたぐ割合も、同じ石碑の行と列でほぼ同じ（三つの石碑の合算で33%と31%）であり、漢字との違いを書字の向きで説明することはできない。統語の主張ではない。",
 "<strong>Parallel (for Grant to approve).</strong> In kanji, character boundaries lie inside word boundaries, and the writing direction (vertical or horizontal) does not change that relation. The crossing rate of hieroglyphic quadrats is likewise about the same in the rows and the columns of one stela (33% and 31% pooled over three stelae), so the difference from kanji cannot be put down to writing direction. This is not a syntactic claim.")}</p></div>
'''
