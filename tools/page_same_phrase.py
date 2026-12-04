"""Page 'same-phrase' (backlog #11: the same words in rows and in columns). Imported by build_pages.py;
numbers from data/same-phrase.json (tools/same_phrase.py)."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'data/same-phrase.json', encoding='utf8'))
T = {t['key']: t for t in D['texts']}
P = D['pooled']
NAMES = {'ea581': 'EA 581', 'ea614': 'EA 614', 'ea567': 'EA 567', 'ea162': 'EA 162', 'ea562': 'EA 562', 'ea101': 'EA 101'}
BOTH = ['ea581', 'ea614', 'ea567', 'ea162']

SOURCES = [
 ('Thesaurus Linguae Aegyptiae (TLA), texts 5D5ST6HPRRG4FEQKZZEWHNX36E (BM EA 581), GLCG5C5XVNA3PMRCGRE5WK2Y5Y (BM EA 614), FSMWDOZPEZHRZKFQAD7IKXPGPU (BM EA 567), RGI3F7G3OFDJ5A44XJ7DOFL55U (BM EA 162), VH26IO57S5AYZEZKTIW4F2FE4Q (BM EA 101), TWJLZ7UEV5BX3FGMNX7VBQFNH4 (BM EA 562): word division, lemma IDs (ḥtp-ḏi̯-nswt = lemma 111510) and the sign string of each word (field “hiero”), as copied in AES; the files are data/ea*-tla-words.json of this repository.', 'https://tla.digital/text/GLCG5C5XVNA3PMRCGRE5WK2Y5Y'),
 ('Schweitzer, S. D. AES – Ancient Egyptian Sentences, files/aes/_aes_sawlit.json at commit 35276d25 (CC BY-SA 4.0); TLA database excerpt of January 2018.', 'https://github.com/simondschweitzer/aes/tree/35276d2527cca1a055e31ed5f6683e777717170f'),
 ('Nederhof, M.-J. HieroJax text pages for BM EA 581, 614, 567, 162, 101 and 562, Unicode encodings, commit da318801 (GPL-3.0); orientation evidence as on the <a href="second-text">second-text</a> page (data/second-text-lines.json; EA 581 from the St Andrews RES).', 'https://nederhof.github.io/hierojax/texts/BritishMuseumEA614.html'),
 ('British Museum, collection record EA614 (stela of Tjetji): the rows are “a fourteen-line autobiographical inscription”, the columns “an elaborate offering prayer written in five vertical rows”. Read 23 Nov 2026.', 'https://www.britishmuseum.org/collection/object/Y_EA614'),
]

def pc(a, b): return f'{100 * a / b:.0f}%' if b else '—'

def fp(p):
    if p is None: return '—'
    if p < 0.0001: return '&lt; 0.0001'
    if p < 0.001: return f'{p:.4f}'
    return f'{p:.3f}'

def hn(x): return f'{x["hor"]} / {x["nodes"]} ({pc(x["hor"], x["nodes"])})' if x['nodes'] else f'0 / 0'

def ptxt(t, bi):
    if not t: return '—'
    if t['exact']: return f'{fp(t["p"])}' + bi('（厳密、', ' (exact, ') + f'{t["relabellings"]:,}' + bi('通り）', ')')
    return f'{fp(t["p"])}' + bi('（20万回）', ' (200,000 draws)')

def pages(bi):
    F = D['formula']
    # --- formula table
    fr = []
    for f in F:
        o = {'row': bi('行', 'row'), 'col': bi('列', 'column'), None: bi('記録なし（除外）', 'not stated (excluded)')}[f['orientation']]
        qs = ' '.join(f'{q["u"]}' for q in f['quadrats'])
        fr.append(f'<tr><td>{NAMES[f["key"]]}</td><td>{f["tlaLine"]}</td><td><i>{f["tr"]}</i></td><td><code>{f["hiero"]}</code></td>'
                  f'<td class="num">{f["line"]}</td><td>{o}</td><td>{qs}</td><td class="num">{f["inside"][0]} / {f["inside"][1]}</td>'
                  f'<td class="num">{f["touching"][0]} / {f["touching"][1]}</td></tr>')
    tf = (f'<div class="table-scroll"><table><tr><th>{bi("石碑", "Stela")}</th><th>{bi("TLA の行", "TLA line")}</th><th>{bi("TLA の語形", "TLA form")}</th>'
          f'<th>{bi("TLA の記号列", "TLA signs")}</th><th class="num">{bi("HieroJax の行", "HieroJax line")}</th><th>{bi("向き", "orientation")}</th>'
          f'<th>{bi("この語の記号を含む方形", "quadrats holding its signs")}</th><th class="num">{bi("横／節点（語の中）", "hor / nodes (inside)")}</th>'
          f'<th class="num">{bi("横／節点（触れる）", "hor / nodes (touching)")}</th></tr>' + ''.join(fr) + '</table></div>')
    fo = [f for f in F if f['orientation']]
    fcol = [f for f in fo if f['orientation'] == 'col']; frow = [f for f in fo if f['orientation'] == 'row']

    # --- main table (same lemma, same spelling)
    def mrow(k):
        t = T[k]
        return (f'<tr><td>{NAMES[k]}</td><td class="num">{len(t["strata"])}</td><td class="num">{t["strataWithNodes"]}</td>'
                f'<td class="num">{t["inside"]["row"]["occurrences"]} / {t["inside"]["col"]["occurrences"]}</td>'
                f'<td class="num">{hn(t["inside"]["row"])}</td><td class="num">{hn(t["inside"]["col"])}</td><td class="num">{ptxt(t["insideTest"], bi)}</td>'
                f'<td class="num">{ptxt(t["insideTestByLine"], bi)}</td></tr>')
    nstr = sum(len(T[k]['strata']) for k in BOTH); nsw = sum(T[k]['strataWithNodes'] for k in BOTH)
    pr_ = (f'<tr><td><b>{bi("合算", "pooled")}</b></td><td class="num">{nstr}</td><td class="num">{nsw}</td>'
           f'<td class="num">{P["inside"]["row"]["occurrences"]} / {P["inside"]["col"]["occurrences"]}</td>'
           f'<td class="num">{hn(P["inside"]["row"])}</td><td class="num">{hn(P["inside"]["col"])}</td><td class="num">{ptxt(P["insideTest"], bi)}</td>'
           f'<td class="num">{ptxt(P["insideTestByLine"], bi)}</td></tr>')
    tm = (f'<div class="table-scroll"><table><tr><th>{bi("石碑", "Stela")}</th><th class="num">{bi("語（層）", "words (strata)")}</th>'
          f'<th class="num">{bi("語の中に節点がある語", "words with nodes inside")}</th><th class="num">{bi("出現：行／列", "occurrences: rows / columns")}</th>'
          f'<th class="num">{bi("行：横／節点", "rows: hor / nodes")}</th><th class="num">{bi("列：横／節点", "columns: hor / nodes")}</th>'
          f'<th class="num">{bi("p（出現が単位）", "p (occurrence units)")}</th><th class="num">{bi("p（行ごとにまとめる）", "p (summed per line)")}</th></tr>'
          + ''.join(mrow(k) for k in BOTH) + pr_ + '</table></div>')

    # --- variants
    def vrow(k):
        t = T[k]; L = t['lemmaOnly']
        return (f'<tr><td>{NAMES[k]}</td><td class="num">{hn(t["touching"]["row"])}</td><td class="num">{hn(t["touching"]["col"])}</td>'
                f'<td class="num">{ptxt(t["touchingTest"], bi)}</td><td class="num">{L["strata"]}</td><td class="num">{hn(L["inside"]["row"])}</td>'
                f'<td class="num">{hn(L["inside"]["col"])}</td><td class="num">{ptxt(L["insideTest"], bi)}</td></tr>')
    nlem = sum(T[k]['lemmaOnly']['strata'] for k in BOTH)
    pv = (f'<tr><td><b>{bi("合算", "pooled")}</b></td><td class="num">{hn(P["touching"]["row"])}</td><td class="num">{hn(P["touching"]["col"])}</td>'
          f'<td class="num">{ptxt(P["touchingTest"], bi)}</td><td class="num">{nlem}</td><td class="num">{hn(P["lemmaOnlyInside"]["row"])}</td>'
          f'<td class="num">{hn(P["lemmaOnlyInside"]["col"])}</td><td class="num">{ptxt(P["lemmaOnlyInsideTest"], bi)}</td></tr>')
    tv = (f'<div class="table-scroll"><table><tr><th rowspan="2">{bi("石碑", "Stela")}</th><th colspan="3">{bi("変種1：語に触れる方形（同じ綴り）", "Variant 1: quadrats touching the word (same spelling)")}</th>'
          f'<th colspan="4">{bi("変種2：見出し語だけ一致（綴りは問わない、語の中の方形）", "Variant 2: same lemma, any spelling (quadrats inside the word)")}</th></tr>'
          f'<tr><th class="num">{bi("行", "rows")}</th><th class="num">{bi("列", "columns")}</th><th class="num">p</th><th class="num">{bi("語", "words")}</th>'
          f'<th class="num">{bi("行", "rows")}</th><th class="num">{bi("列", "columns")}</th><th class="num">p</th></tr>'
          + ''.join(vrow(k) for k in BOTH) + pv + '</table></div>')

    # --- word list (strata with nodes inside)
    wl = []
    for k in BOTH:
        for s in T[k]['strata']:
            if not any(o['inside'][1] for o in s['occurrences']): continue
            def side(o_):
                xs = [o for o in s['occurrences'] if o['orientation'] == o_]
                q = ' '.join(u for o in xs for u in o['insideQuadrats']) or '—'
                h = sum(o['inside'][0] for o in xs); n = sum(o['inside'][1] for o in xs)
                return f'<td class="num">{len(xs)}</td><td>{q}</td><td class="num">{h} / {n}</td>'
            wl.append(f'<tr><td>{NAMES[k]}</td><td><i>{s["lemmaForm"]}</i></td><td><code>{s["hiero"]}</code></td>{side("row")}{side("col")}</tr>')
    tw = (f'<div class="table-scroll"><table><tr><th>{bi("石碑", "Stela")}</th><th>{bi("見出し語", "lemma")}</th><th>{bi("TLA の記号列", "TLA signs")}</th>'
          f'<th class="num">{bi("行の出現", "row occ.")}</th><th>{bi("行での方形", "quadrats in rows")}</th><th class="num">{bi("横／節点", "hor / nodes")}</th>'
          f'<th class="num">{bi("列の出現", "col. occ.")}</th><th>{bi("列での方形", "quadrats in columns")}</th><th class="num">{bi("横／節点", "hor / nodes")}</th></tr>'
          + ''.join(wl) + '</table></div>')

    W = {k: T[k]['wholeText'] for k in BOTH}
    def whole(k, o): return pc(W[k][o]['hor'], W[k][o]['nodes'])
    e614 = T['ea614']; L614 = e614['lemmaOnly']; L162 = T['ea162']['lemmaOnly']
    mis = sum(len(T[k]['lineTotalMismatches']) for k in T)

    body = f'''
<h1>{bi("同じ語を行と列で比べる", "The same words in rows and in columns")}</h1>
<p class="meta">{bi("バックログ11。更新：2026年12月4日。", "Backlog item 11. Updated 4 December 2026.")}</p>
<p>{bi(
 "<a href=\"second-text\">二つ目のテキスト</a>では、縦の列で横の結合（二つの記号を左右に並べる演算）の割合が上がった（EA 614 で行22%・列46%）。しかし行と列には本文の別の部分が書かれている。EA 614 では、大英博物館の記録によれば、行が自伝、列が供物の祈りである。そこで本ページは、文言を固定して向きだけを変える。供物の定型句は石碑どうしで比べ、ほかの語は、同じ語が同じ石碑の行と列の両方に出るところだけを数える。",
 "On the <a href=\"second-text\">second texts</a> the share of horizontal joins (the operator that sets two signs side by side) rose in vertical columns (EA 614: 22% in rows, 46% in columns). But rows and columns carry different parts of each text: on EA 614, according to the British Museum record, the rows are an autobiography and the columns an offering prayer. This page therefore holds the wording fixed and lets only the orientation vary. The offering formula is compared between stelae; for other words, only places where the same word is written in both the rows and the columns of one stela are counted.")}</p>

<h2>{bi("1. 方法", "1. Method")}</h2>
<ul>
<li>{bi("<b>語の照合。</b>語の区切り、見出し語の番号（lemma ID）、語ごとの記号列（TLA の「hiero」欄）は AES が写した TLA（2018年1月の抜粋、CC BY-SA 4.0）による。記号の並びから語を推測することはしない。語の記号は、行ごとの編集距離の対応（<code>tools/quadrat_word_align.py</code> の align）で Nederhof の方形の記号に割り当てる。行の対応表は<a href=\"crossing\">またぐ割合</a>のページと同じで、記号の一致が60%に満たない行は使わない。", "<b>Matching words.</b> Word division, lemma IDs and each word's sign string (the TLA field “hiero”) come from the TLA as copied in AES (January 2018 excerpt, CC BY-SA 4.0). Words are not guessed from the signs. A word's signs are assigned to the signs of Nederhof's quadrats by the line-by-line edit-distance alignment (align in <code>tools/quadrat_word_align.py</code>). The line map is that of the <a href=\"crossing\">crossing</a> page, and lines with under 60% exact sign matches are not used.")}</li>
<li>{bi("<b>照合の規則。</b>F：供物の定型句 = TLA の見出し語 111510（ḥtp-ḏi̯-nswt）の要素。L（主）：同じ石碑の中で、見出し語の番号と TLA の記号列がともに同じ語が、行と列の両方に一度以上出るもの。一つの石碑×一つの語が一つの層である。L′（変種）：見出し語の番号だけをそろえ、綴りは問わない。", "<b>Matching rules.</b> F: the offering formula = the TLA token with lemma 111510 (ḥtp-ḏi̯-nswt). L (main): within one stela, a word with the same lemma ID and the same TLA sign string that occurs at least once in a row and at least once in a column. One stela × one such word is one stratum. L′ (variant): the lemma ID alone, any spelling.")}</li>
<li>{bi("<b>どの方形を数えるか。</b>主：割り当てられた記号がすべてその語のもので、割り当てのない記号もない方形（語の中の方形）。変種1：その語の記号を一つでも含む方形（語に触れる方形。二つの語に触れる方形は両方に数える）。", "<b>Which quadrats count.</b> Main: quadrats whose assigned signs all belong to that word, with no unassigned sign (quadrats inside the word). Variant 1: quadrats with at least one sign of the word (quadrats touching the word; a quadrat touching two words counts for both).")}</li>
<li>{bi("<b>数え方。</b><a href=\"second-text\">二つ目のテキスト</a>と同じで、節点は項数2以上の演算子の適用、カルトゥーシュの中の節点は数えず、統計は「横の結合／全節点」である。行ごとの合計は data/second-text.json と照合し、食い違いは" + str(mis) + "行であった。", "<b>Counting.</b> As on the <a href=\"second-text\">second texts</a>: a node is an operator application of arity 2 or more, nodes inside cartouches are not counted, and the statistic is horizontal joins / all nodes. Line totals were checked against data/second-text.json: " + str(mis) + " lines differ.")}</li>
<li>{bi("<b>検定。</b>片側で、列の方が高いかを見る。層の中で行と列のラベルを出現どうしで入れ替え（文言は固定）、統計は列の出現の合計の割合から行の出現の合計の割合を引いたもの。入れ替えの数が200万通り以下なら全部数え、それより多ければ20万回の無作為の入れ替え（種 20261204）で p を見積もる。同じ行の出現は互いに独立ではないので、一つの層の同じ行の出現を一つにまとめた検定も並べる。", "<b>Tests.</b> One-sided, columns higher. Within each stratum the row and column labels are permuted among the occurrences (the wording stays fixed); the statistic is the pooled share in column occurrences minus that in row occurrences. If there are at most 2,000,000 relabellings all are counted; otherwise p is estimated from 200,000 random relabellings (seed 20261204). Occurrences in one line are not independent, so a test with the occurrences of one stratum in one line summed into one unit is shown beside it.")}</li>
<li>{bi("<b>向き。</b>行か列かは、HieroJax の見出し・注、または大英博物館の記録が述べている行だけに付ける（EA 581 は St Andrews の RES の向き）。EA 562 は行だけ、EA 101 は列だけなので、同じ語を両方で比べることはできない。", "<b>Orientation.</b> Row or column only where the HieroJax headings or notes, or the British Museum record, say so (EA 581: the direction in the St Andrews RES). EA 562 has rows only and EA 101 columns only, so no word can be compared in both there.")}</li>
</ul>
<p>{bi("計算は <code>tools/same_phrase.py</code>、結果は <code>data/same-phrase.json</code> にある。", "The script is <code>tools/same_phrase.py</code>; the results are in <code>data/same-phrase.json</code>.")}</p>

<h2>{bi("2. 供物の定型句 ḥtp-ḏi̯-nswt", "2. The offering formula ḥtp-ḏi̯-nswt")}</h2>
{tf}
<p>{bi(
 f"TLA の語の区切りでは、定型句（見出し語 111510）は EA 614・567・162・101 に一度ずつ出て、EA 581 と EA 562 には出ない。どの石碑でも一度しか書かれていないので、同じ石碑の中で行と列を比べることはできない。向きの記録がある三つでは、列が一つ（EA 614）、行が二つ（EA 567・EA 162）である。行の二つは同じ組み方で、M23 が一つで立ち、X1 が R4 の上に縦に重なり、X8 が一つで立つ（縦の結合1、横の結合0）。列の EA 614 は TLA の綴りが違い（M23-X8-R4、X1 がない）、M23 と X8 を横に並べ、R4 は次の語 Wsjr の D4 の上に重なる（語の中の方形では横1 / 1）。比べられるのは石碑どうしだけで、石碑と向き、さらに綴りが重なっている。三つの節点で判断することはできない。EA 101 の定型句（下段第5行）は向きの記録がないので数えない。",
 f"In the TLA word division the formula (lemma 111510) occurs once each on EA 614, 567, 162 and 101, and not on EA 581 or EA 562. Since no stela writes it more than once, rows and columns cannot be compared within a stela. Of the three with stated orientation, one is in a column (EA 614) and two in rows (EA 567, EA 162). The two row writings have the same layout: M23 stands alone, X1 is stacked over R4, X8 stands alone (1 vertical join, 0 horizontal). The column writing on EA 614 has a different TLA spelling (M23-X8-R4, no X1); it sets M23 and X8 side by side, and R4 is stacked over the D4 of the next word, Wsjr (inside the word: 1 horizontal of 1). Only stelae can be compared here, so stela, orientation and spelling are confounded. Three nodes cannot decide anything. The EA 101 formula (lower register, line 5) has no stated orientation and is not counted.")}</p>
<p>{bi("<b>source</b>：語形・記号列・行は TLA（AES 経由）、方形は Nederhof の符号化。", "<b>source</b>: form, sign string and line from the TLA (via AES); quadrats from Nederhof's encoding.")}</p>

<h2>{bi("3. 同じ語・同じ綴りを行と列で（主）", "3. The same word, same spelling, in rows and in columns (main)")}</h2>
{tm}
<p>{bi(
 f"行と列の両方に同じ綴りで出る語は四つの石碑で{nstr}語あるが、その多くは一つの記号で書く短い語（=f、n、n.j、r など）で、語の中に方形をもたない。語の中に節点がある語は{nsw}語だけである。合算すると、行の出現の節点{P['inside']['row']['nodes']}個のうち横の結合は{P['inside']['row']['hor']}個（{pc(P['inside']['row']['hor'], P['inside']['row']['nodes'])}）、列では{P['inside']['col']['nodes']}個のうち{P['inside']['col']['hor']}個（{pc(P['inside']['col']['hor'], P['inside']['col']['nodes'])}）で、層の中の入れ替えで p ≈ {P['insideTest']['p']:.3f}（行ごとにまとめても {P['insideTestByLine']['p']:.3f}）である。ほぼすべてが EA 614 から来る（行{hn(e614['inside']['row'])}、列{hn(e614['inside']['col'])}、p ≈ {e614['insideTest']['p']:.3f}）。EA 581 では同じ綴りの語の中に方形が一つもなく、EA 567 と EA 162 では語の中の節点が1〜4個しかないので、判断できない。",
 f"Across the four stelae {nstr} words occur with the same spelling in both rows and columns, but most are short words written with one sign (=f, n, n.j, r and the like) and have no quadrat inside the word. Only {nsw} words have nodes inside the word. Pooled, horizontal joins make up {P['inside']['row']['hor']} of {P['inside']['row']['nodes']} nodes in the row occurrences ({pc(P['inside']['row']['hor'], P['inside']['row']['nodes'])}) and {P['inside']['col']['hor']} of {P['inside']['col']['nodes']} in the column occurrences ({pc(P['inside']['col']['hor'], P['inside']['col']['nodes'])}); within-stratum relabelling gives p ≈ {P['insideTest']['p']:.3f} ({P['insideTestByLine']['p']:.3f} with occurrences summed per line). Nearly all of this comes from EA 614 (rows {hn(e614['inside']['row'])}, columns {hn(e614['inside']['col'])}, p ≈ {e614['insideTest']['p']:.3f}). EA 581 has no quadrat inside a same-spelling word, and EA 567 and EA 162 have only 1–4 such nodes, too few to judge.")}</p>
<details><summary>{bi("語の中に節点がある語と、その方形", "The words with nodes inside, and their quadrats")}</summary>{tw}</details>

<h2>{bi("4. 変種", "4. Variants")}</h2>
{tv}
<p>{bi(
 f"語に触れる方形まで広げると（変種1）、合算は行{hn(P['touching']['row'])}、列{hn(P['touching']['col'])}で、p ≈ {P['touchingTest']['p']:.3f}（行ごとにまとめて {P['touchingTestByLine']['p']:.3f}）である。向きは同じだが差は小さい。EA 581（行{hn(T['ea581']['touching']['row'])}、列{hn(T['ea581']['touching']['col'])}）と EA 162 では差がほとんどない。触れる方形は隣の語の記号も含むので、文言の固定は弱くなる。見出し語だけをそろえると（変種2）、語が増え、合算は行{hn(P['lemmaOnlyInside']['row'])}、列{hn(P['lemmaOnlyInside']['col'])}、p ≈ {fp(P['lemmaOnlyInsideTest']['p'])}（行ごとにまとめて {fp(P['lemmaOnlyInsideTestByLine']['p'])}）となる。EA 614 は行{hn(L614['inside']['row'])}、列{hn(L614['inside']['col'])}（p ≈ {fp(L614['insideTest']['p'])}）、EA 162 は行{hn(L162['inside']['row'])}、列{hn(L162['inside']['col'])}（厳密 p = {fp(L162['insideTest']['p'])}）である。ただし綴りの違い（たとえば jmꜣḫ.w は EA 614 の行で M17-U1-F39-Aa1-G43、列で F39-Aa1-G43）も入る。",
 f"Widening to quadrats that touch the word (variant 1) gives rows {hn(P['touching']['row'])} and columns {hn(P['touching']['col'])} pooled, p ≈ {P['touchingTest']['p']:.3f} ({P['touchingTestByLine']['p']:.3f} summed per line): the same direction, but a smaller difference. EA 581 (rows {hn(T['ea581']['touching']['row'])}, columns {hn(T['ea581']['touching']['col'])}) and EA 162 show almost none. A touching quadrat also holds signs of the neighbouring word, so the wording is held fixed less tightly. Matching the lemma alone (variant 2) adds words: pooled rows {hn(P['lemmaOnlyInside']['row'])}, columns {hn(P['lemmaOnlyInside']['col'])}, p ≈ {fp(P['lemmaOnlyInsideTest']['p'])} ({fp(P['lemmaOnlyInsideTestByLine']['p'])} summed per line). EA 614 gives rows {hn(L614['inside']['row'])}, columns {hn(L614['inside']['col'])} (p ≈ {fp(L614['insideTest']['p'])}); EA 162 rows {hn(L162['inside']['row'])}, columns {hn(L162['inside']['col'])} (exact p = {fp(L162['insideTest']['p'])}). But spelling differences come in as well (for example jmꜣḫ.w is M17-U1-F39-Aa1-G43 in an EA 614 row and F39-Aa1-G43 in its columns).")}</p>

<div class="flag spec">{bi(
 f"<b>HYPOTHESIS.</b> EA 614 では、同じ語を同じ綴りで書いても、語の中の方形は列の方が横の結合を多く使う（{e614['inside']['row']['hor']}/{e614['inside']['row']['nodes']} 対 {e614['inside']['col']['hor']}/{e614['inside']['col']['nodes']}）。したがって、この石碑で列に横の結合が多いことは、列に供物の祈りが書かれているという文言の違いだけでは説明できない。ただし節点は{e614['inside']['row']['nodes'] + e614['inside']['col']['nodes']}個しかなく、ほかの石碑では語の中の方形が少なすぎて判断できない。語に触れる方形まで広げると差は小さくなり（{pc(P['touching']['row']['hor'], P['touching']['row']['nodes'])} 対 {pc(P['touching']['col']['hor'], P['touching']['col']['nodes'])}）、行全体の差（EA 614 で{whole('ea614', 'row')}対{whole('ea614', 'col')}）のどれだけが向きで、どれだけが文言や隣の語との組み方によるかは分けられない（OPEN）。",
 f"<b>HYPOTHESIS.</b> On EA 614, even when the same word is written with the same spelling, its quadrats use more horizontal joins in the columns ({e614['inside']['row']['hor']}/{e614['inside']['row']['nodes']} against {e614['inside']['col']['hor']}/{e614['inside']['col']['nodes']}). So the higher share of horizontal joins in that stela's columns is not explained by wording alone (the columns carrying the offering prayer). But there are only {e614['inside']['row']['nodes'] + e614['inside']['col']['nodes']} nodes, and on the other stelae there are too few quadrats inside words to judge. Widened to touching quadrats the difference shrinks ({pc(P['touching']['row']['hor'], P['touching']['row']['nodes'])} against {pc(P['touching']['col']['hor'], P['touching']['col']['nodes'])}), and how much of the whole-line difference (EA 614: {whole('ea614', 'row')} against {whole('ea614', 'col')}) is orientation and how much wording or the grouping with neighbouring words cannot be separated (OPEN).")}</div>

<h2>{bi("5. 限界", "5. Caveats")}</h2>
<ul>
<li>{bi("<b>数が少ない。</b>主の比較の節点は合わせて" + str(P['inside']['row']['nodes'] + P['inside']['col']['nodes']) + "個で、そのうち" + str(e614['inside']['row']['nodes'] + e614['inside']['col']['nodes']) + "個が EA 614 である。p は20万回の無作為な入れ替えによる見積もりで、多くの層では入れ替えても統計が変わらない（節点のない出現）。", "<b>Small numbers.</b> The main comparison has " + str(P['inside']['row']['nodes'] + P['inside']['col']['nodes']) + " nodes in all, " + str(e614['inside']['row']['nodes'] + e614['inside']['col']['nodes']) + " of them on EA 614. p is estimated from 200,000 random relabellings, and in many strata relabelling changes nothing (occurrences without nodes).")}</li>
<li>{bi("<b>編者は一人。</b>方形の組み方はすべて Nederhof の符号化で、石の写しではない。同じ語の組み方が行と列で違うのが石の上のことか、符号化の癖かは、別の編者の符号化と比べるまで OPEN である。", "<b>One encoder.</b> Every quadrat layout is Nederhof's encoding, not a facsimile of the stone. Whether the same word is laid out differently in rows and columns on the stone, or only in the encoding, stays OPEN until another editor's encoding is compared.")}</li>
<li>{bi("<b>綴りの一致は TLA の欄による。</b>「同じ綴り」は TLA の記号列が同じことで、Nederhof の記号が同じことではない。記号の割り当ては計算によるもので、校訂ではない。", "<b>Spelling identity is the TLA field.</b> “Same spelling” means the same TLA sign string, not the same signs in Nederhof's encoding. The assignment of signs to words is computed, not an edition.")}</li>
<li>{bi("<b>使った行。</b>EA 614 の第12行（記号の一致が13 / 94）と EA 567 の第4の列（TLA に対応する行ラベルがなく、対応表に入らない）は使っていない。行全体の割合（上の HYPOTHESIS の値）は、使った行だけで数え直したものである。", "<b>Lines used.</b> EA 614 line 12 (13 of 94 signs match) and the fourth column of EA 567 (the TLA has no line label for it, so it is not in the line map) are not used. The whole-line shares (the values in the HYPOTHESIS above) are recounted over the lines used.")}</li>
</ul>

<div class="note"><p>{bi(
 "<strong>並行関係（グラントの承認待ち）。</strong>HYPOTHESIS。漢字では、縦書きでも横書きでも一字の中の組み立て（⿰・⿱）は普通変わらない。向きが変えるのは字の並びだけである。EA 614 の数は、ヒエログリフでは同じ語でも向きによって方形の中の組み方（横か縦か）が変わりうることを示す。深さが字の中ではなく字と字のあいだにある、という<a href=\"depth\">深さの在りか</a>の見方と合う。統語の主張ではない。",
 "<strong>Parallel (for Grant to approve).</strong> HYPOTHESIS. In kanji the composition inside a character (⿰, ⿱) normally stays the same in vertical and horizontal writing; direction changes only the sequence of characters. The EA 614 counts suggest that in hieroglyphs the same word can change the layout inside its quadrats (side by side or stacked) with orientation. This fits the view of <a href=\"depth\">Where the depth sits</a> that the depth lies between signs rather than inside one character. This is not a syntactic claim.")}</p></div>

<h2>{bi("未決の問い", "Open questions")}</h2>
<ul>
<li>{bi("OPEN：同じ定型句が一つの石碑の行と列の両方に書かれた例（たとえば行の祈りと列の祈りをもつ石碑）を、HieroJax の外の符号化（JSesh の文書、St Andrews の RES）から探すこと。", "OPEN: find a stela that writes the same formula in both rows and columns (for example one prayer in rows and one in columns) in encodings outside HieroJax (JSesh documents, the St Andrews RES).")}</li>
<li>{bi("OPEN：EA 614 の語の組み方の違いが石の上のものか、写真または別の編者の符号化で確かめること。", "OPEN: check against a photograph or another editor's encoding whether the EA 614 layout differences are on the stone.")}</li>
</ul>
'''
    glyphs = re.compile('([\U00013000-\U000143FF]+)')
    body = re.sub(r'>([^<]+)<', lambda m: '>' + glyphs.sub(r'<span class="h">\1</span>', m.group(1)) + '<', body)
    return body
