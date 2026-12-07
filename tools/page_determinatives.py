"""Page 'determinatives' (backlog item 7: determinatives as closure operators).
Imported by build_pages.py; numbers from data/determinatives.json (tools/determinatives.py)."""
import json
from pathlib import Path
import derivations as DV
import running_layout as RL
ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'data/determinatives.json', encoding='utf8'))
A, B, G = D['rahman'], D['intef'], D['gardiner']

SOURCES = [
 ('Gardiner, A. H. <i>Egyptian Grammar</i>, 3rd ed., Oxford: Griffith Institute, 1957. Checked on the page image: §23 and §24, p. 31 (determinative; many words have more than one); sign list, determinative uses of A1, A2 (p. 442), A19 (p. 444), A40 (p. 446), B1 (p. 448), D19 (p. 452), D54 (p. 457), G37 (p. 471), H8 (p. 474), N16/N17 (p. 487), N25 (p. 488), O1 (p. 492), O49 and P1 (p. 498), W3 (p. 527), Y1 (p. 533).', ''),
 ('Allen, J. P. <i>Middle Egyptian: An Introduction to the Language and Culture of Hieroglyphs</i>, 2nd ed., Cambridge University Press, 2010. Checked in the PDF: p. 3 (a determinative shows that the signs before it are phonograms, and gives the general idea of the word); p. 30 (determinatives and ideas such as motion or the mouth); p. 31 (determinatives help show where a word ends; “small” words such as prepositions never have them; the determinative adds a nuance, mjwt “mother” with a woman or with a falcon on a standard).', ''),
 ('JSesh documentation, “Importing new glyphs”: a user variant of a standard sign is named US + user id + Gardiner code + VAR + letter. Read 30 Nov 2026.', 'https://jseshdoc.qenherkhopeshef.org/en/jsesh8/extending_sign_list/importingglyphs'),
 ('JSesh news, “Old Kingdom signs by Serge Thomas” (8 May 2024): codes starting with US248 are variant characters and graphic experiments proposed by S. Thomas. Read 30 Nov 2026.', 'https://jsesh.qenherkhopeshef.org/news/news20240508'),
 ('TLA word division of EA 581 (via AES, CC BY-SA 4.0) and Nederhof’s quadrat encoding: see Quadrat and word boundaries. Rahman’s book (pp. cited on the derivations): paraphrased, no figures copied.', ''),
]

JA_ENTRY = {
 'A1': '表語「人」。限定符として人の関係や職業。「私」の用法（代名詞）もある。',
 'A2': '限定符：食べる・飲む・話す・考える・感じる（mri「愛する」）。',
 'A19': '表語または限定符「老いた」。限定符：老い、やせた。',
 'A40': '限定符：神（Ptḥ、Mntw）。神が語るときは「私」。',
 'B1': '限定符：女性、女神、女の関係。第19王朝から女性の「私の」にも使う。',
 'D19': '限定符：鼻、においをかぐ（sn「かぐ」）、顔、喜び。',
 'D54': '表語 iw「来る」。限定符：動き（「行く」「近づく」）。',
 'G37': '限定符：小さい、狭い、悪い、欠けた（nds「小さい」、bin「悪い」）。',
 'H8': 'swḥt「卵」の限定符。',
 'N17': 'N16 と同じ使い方。N16：土地の限定符、ḏt「領地」、そこから ḏt「永遠」にも。',
 'N25': '表語または限定符「丘陵地・異国」。限定符：砂漠（smt「砂漠」）。',
 'O1': '表語 pr「家」。限定符：家・建物（「部屋」）。st「座」にも挙がる。',
 'O49': '表語 niwt「村」。限定符：村・町（Wꜣst「テーベ」）。',
 'P1': '限定符：舟・船（dpt「船」）、航行。',
 'W3': '限定符「祭り」（ḥb）。未決の解決のページを見よ。',
 'Y1': '限定符：書くことと書かれたもの、抽象概念（rḫ「知る」）。',
}
EN_ENTRY = {
 'A1': "ideogram 'man'; determinative for a man's relationships or occupations; also a pronoun use 'I'.",
 'A2': "determinative: eat, drink, speak, think, feel (mri 'love').",
 'A19': "ideogram or determinative 'old'; determinative: old age, lean.",
 'A40': "determinative: god (Ptah, Mont); 'I' when a god speaks.",
 'B1': "determinative: female, goddess, a woman's relationships; also fem. 'my' from Dyn. XIX.",
 'D19': "determinative: nose, smell (sn 'smell'), face, joy.",
 'D54': "ideogram iw 'come'; determinative: movement ('go', 'approach').",
 'G37': "determinative: small, narrow, bad, defective (nds 'small', bin 'bad').",
 'H8': "determinative in swḥt 'egg'.",
 'N17': "used as N16; N16: determinative land, in ḏt 'estate', whence also ḏt 'eternity'.",
 'N25': "ideogram or determinative hill-country, foreign land; determinative: desert (smt 'desert').",
 'O1': "ideogram pr 'house'; determinative: house, building ('room'); also listed under st 'seat'.",
 'O49': "ideogram niwt 'village'; determinative: village, town (Wꜣst 'Thebes').",
 'P1': "determinative: boat, ship (dpt 'ship'); sailing.",
 'W3': "determinative 'feast' (ḥb); see the Resolutions page.",
 'Y1': "determinative: writing and things written; abstract notions (rḫ 'know').",
}
ROOTOP = {'SPELL': ('綴り', 'SPELL'), 'CMPL': ('補音', 'CMPL'), 'INFL': ('語尾', 'INFL'), 'GEN': ('属格', 'GEN')}
POSJA = {'verb': '動詞', 'substantive': '名詞', 'entity_name': '固有名', 'epitheton_title': '称号', 'adjective': '形容詞',
         'preposition': '前置詞', 'pronoun': '代名詞', 'particle': '小辞', 'adverb': '副詞', 'unknown': '不明'}


def pc(a, b): return f'{100 * a / b:.0f}%' if b else '—'


def med(vals):
    s = sorted(vals); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def pages(bi):
    rows = A['rows']; brows = B['rows']
    strict = [r for r in brows if not r['y1variant']]; yv = [r for r in brows if r['y1variant']]
    nA = A['n']
    sg = {r['id']: r for r in rows}

    def rrow(r):
        ctx = {'root': ('語の根', 'word root'), 'PL': ('PL の中', 'inside PL'), 'ATTR': ('ATTR の中', 'inside ATTR')}[r['closeContext']]
        gp = G[r['det']]['page']
        place = bi('単独の方形', 'own quadrat') if r['detAlone'] else bi('語の記号と同じ方形', 'same quadrat as word signs')
        return (f'<tr><td><a href="rahman#{r["id"]}">{r["id"]}</a></td><td class="mono">{r["closed"]}</td>'
                f'<td><span class="h">{r["detGlyph"]}</span> {r["det"]}<br><small>p. {gp}</small></td>'
                f'<td class="num">{r["rootArity"]}</td><td class="num">{r["signs"]}</td><td class="num">{r["heightB"]}</td>'
                f'<td class="num">{r["hBtotal"]} → {r["hBwithoutClose"]}</td><td>{bi(*ctx)}</td><td>{place}</td></tr>')
    atable = ('<div class="table-scroll"><table><tr><th>id</th><th>' + bi('閉じられる語（層 B）', 'closed word (layer B)') + '</th><th>' +
              bi('限定符', 'determinative') + '</th><th class="num">' + bi('根の項数', 'root arity') + '</th><th class="num">' + bi('記号数', 'signs') +
              '</th><th class="num">' + bi('語の高さ', 'word height') + '</th><th class="num">hB → ' + bi('CLOSE なし', 'no CLOSE') + '</th><th>CLOSE</th><th>' +
              bi('限定符の位置', 'determinative placed') + '</th></tr>' + ''.join(rrow(r) for r in rows) + '</table></div>')
    drv = {d['id']: d for d in DV.load(ROOT / 'data/derivations/rahman.drv')}
    forest = RL.legend_html(bi)
    for r in rows:
        d = drv[r['id']]
        b_tree = d['B_tree']
        forest += (f'<h3>{r["id"]}</h3>' + RL.layers_html(
            bi, d['signs_list'], d['A_tree'], d['A'], b_tree, d['B'] if b_tree else None, d.get('mismatch')))

    gused = sorted({r['det'] for r in rows} | set(B['detSigns']) | {'Y1'}, key=lambda c: (c[0], int(''.join(ch for ch in c if ch.isdigit()))))
    gtable = ('<div class="table-scroll"><table><tr><th>' + bi('記号', 'sign') + '</th><th class="num">Gardiner 1957</th><th>' + bi('記号表の記述（要約）', 'sign-list entry (summary)') +
              '</th></tr>' + ''.join(f'<tr><td>{c}</td><td class="num">p. {G[c]["page"]}</td><td>{bi(JA_ENTRY[c], EN_ENTRY[c])}</td></tr>' for c in gused if c in G) + '</table></div>')

    ex = {}
    for r in strict: ex.setdefault(r['dets'], []).append(r['tr'])
    def exs(c): return ', '.join(dict.fromkeys(ex[c]))
    itable = ('<div class="table-scroll"><table><tr><th>' + bi('限定符', 'determinative') + '</th><th class="num">' + bi('語数', 'tokens') + '</th><th>' + bi('語（TLA の転写）', 'words (TLA transliteration)') +
              '</th></tr>' + ''.join(f'<tr><td>{c}</td><td class="num">{n}</td><td>{exs(c)}</td></tr>' for c, n in sorted(B['detSigns'].items(), key=lambda x: -x[1])) +
              f'<tr><td>US248Y1VARB</td><td class="num">{B["y1varTokens"]}</td><td>{bi("別帯（下を見よ）", "separate band (see below)")}</td></tr></table></div>')

    bd = B['base']; bdy = B['baseY1']
    btable = ('<div class="table-scroll"><table><tr><th>' + bi('限定符の前の記号数', 'signs before the determinative') + '</th>' + ''.join(f'<th class="num">{k}</th>' for k in ['1', '2', '3', '4', '5+']) +
              '<th class="num">' + bi('平均', 'mean') + '</th></tr>'
              '<tr><td>' + bi('下限（検証済みの限定符）', 'lower band (checked determinatives)') + '</td>' + ''.join(f'<td class="num">{bd.get(k, 0)}</td>' for k in ['1', '2', '3', '4']) +
              f'<td class="num">{sum(v for k, v in bd.items() if int(k) >= 5)}</td><td class="num">{B["meanBase"]}</td></tr>'
              '<tr><td>' + bi('Y1 の異体だけ', 'Y1-variant tokens only') + '</td>' + ''.join(f'<td class="num">{bdy.get(k, 0)}</td>' for k in ['1', '2', '3', '4']) +
              f'<td class="num">{sum(v for k, v in bdy.items() if int(k) >= 5)}</td><td class="num">{B["meanBaseY1"]}</td></tr>'
              '<tr><td>' + bi('ラフマン（閉じられる語の記号数）', 'Rahman (signs of the closed word)') + '</td>' +
              ''.join(f'<td class="num">{A["signs"].get(k, 0)}</td>' for k in ['1', '2', '3', '4']) +
              f'<td class="num">{sum(v for k, v in A["signs"].items() if int(k) >= 5)}</td><td class="num">{A["meanSigns"]}</td></tr></table></div>')
    ptable = ('<div class="table-scroll"><table><tr><th>' + bi('品詞（TLA）', 'part of speech (TLA)') + '</th><th class="num">' + bi('書かれた語', 'written') + '</th><th class="num">' +
              bi('下限', 'lower') + '</th><th class="num">' + bi('Y1 異体を含む', 'with Y1 variant') + '</th></tr>' +
              ''.join(f'<tr><td>{bi(POSJA.get(p, p), p)}</td><td class="num">{n}</td><td class="num">{B["pos"].get(p, 0)}</td><td class="num">{B["posAll"].get(p, 0)}</td></tr>'
                      for p, n in sorted(B['posWritten'].items(), key=lambda x: -x[1])) + '</table></div>')
    st = B['strict']; wy = B['withY1var']
    place = B['detPlace']
    fo = B['finalOther']
    top_final = ', '.join(f'{k} ({v})' for k, v in list(fo.items())[:10])
    own = place.get('with its own base', 0); alone = place.get('alone', 0); oth = place.get('with other words only', 0); opn = place.get('OPEN', 0)
    n_strict = st['tokens']
    n_stroke = sum(1 for r in strict if r['strokesAfter'])

    body = f'''
<p class="tag">{bi("探索・2026年11月30日", "Exploration · 30 Nov 2026")}</p>
<h1>{bi("限定符は語を閉じる演算子か", "Determinatives as closure operators")}</h1>
<p class="lede">{bi(
 f"限定符は語の終わりに置かれ、その語の種類を示す記号である。この規格では、語と限定符を取って「閉じた語」を作る演算子 CLOSE として書く。ラフマンの26の導出のうち{nA}件が CLOSE をもち、EA 581（インテフ）では、記号表で限定符の用法が確かめられる記号で終わる語が、少なくとも{st['tokens']}語ある。閉じられる語の項数は、数え方を三通りに分けて定義する。",
 f"A determinative stands at the end of a word and shows its kind. In this standard it is written as the operator CLOSE, which takes a word and a determinative and gives a closed word. {nA} of the 26 Rahman derivations contain a CLOSE, and in EA 581 (Intef) at least {st['tokens']} words end in a sign whose determinative use the sign list confirms. The arity of the closed word is defined below in three separate counts.")}</p>

<h2>{bi("1. 定義", "1. Definitions")}</h2>
<ul>
<li>{bi("<b>CLOSE</b>：層 B の演算子で、第一の娘が閉じられる語、第二の娘が限定符（_H の印をもつ）である。項数は演算子で固定され、CLOSE は常に二項である（規格 v1 §1）。", "<b>CLOSE</b>: a layer-B operator whose first daughter is the closed word and whose second is the determinative (marked _H). Arity is fixed by the operator, so CLOSE is always binary (standard v1 §1).")}</li>
<li>{bi("<b>閉じられる語の項数</b>は三つに分けて数える。(a) <b>根の項数</b>：閉じられる語の根の節点がもつ娘の数。(b) <b>記号数</b>：その語の下にある葉の数。(c) <b>語の高さ</b>：項数2以上の節点の最大の連なり（「深さの在りか」と同じ数え方）。", "<b>The arity of the closed word</b> is counted three ways. (a) <b>Root arity</b>: the number of daughters of the closed word's root node in layer B. (b) <b>Signs</b>: the number of leaves under the closed word. (c) <b>Word height</b>: the longest chain of nodes with two or more daughters (the rule of Where the depth sits).")}</li>
<li>{bi("(a) は木の書き方に依存する。SPELLk の娘はつねに k 個で、INFL2 は下の記号の数を隠す。そのため記号数（b）のほうが中立であり、比較には (b) を使う。", "(a) depends on how the tree is written: SPELLk always has k daughters, and INFL2 hides the signs below it. Signs (b) is the more neutral count, so comparisons use (b).")}</li>
<li>{bi("<b>EA 581</b> の層 B は OPEN である（走っている本文に層 B を書く作業は未着手）。したがって EA 581 では項数は出せず、限定符の前の記号数（<b>基底</b>）だけを数える。これは (b) に対応するが、項数ではない。", "<b>EA 581</b> has no layer B yet (writing layer B on running text has not been done). So no arity can be given for EA 581; only the number of signs before the determinative (the <b>base</b>) is counted. It corresponds to (b) but is not an arity.")}</li>
</ul>
<p>{bi("木はすべて HYPOTHESIS である（記法 v1）。限定符の用法の根拠は Gardiner 1957 の記号表で、ページは下に示す。", "Every tree is HYPOTHESIS (notation v1). The basis for each determinative use is Gardiner's 1957 sign list; pages are given below.")}</p>

<h2>{bi("2. ラフマンの26の導出のなかの CLOSE", "2. CLOSE in the 26 Rahman derivations")}</h2>
<p>{bi(
 f"層 B が OPEN の d25 を除く25件のうち、CLOSE をもつのは{nA}件（{', '.join(r['id'] for r in rows)}）である。残る{A['nNoCloseWithB']}件（{', '.join(x['id'] for x in A['noClose'] if x['why'] == 'no CLOSE')}）には CLOSE がない（本の図に限定符は描かれていない）。{nA}件のうち{A['context'].get('root', 0)}件では CLOSE が語の根にあり、d15 では PL の中、d20 では ATTR の中にある（句の一部の語を閉じる）。",
 f"Of the 25 derivations with a layer B (d25 is OPEN), {nA} contain a CLOSE ({', '.join(r['id'] for r in rows)}). The other {A['nNoCloseWithB']} ({', '.join(x['id'] for x in A['noClose'] if x['why'] == 'no CLOSE')}) have no CLOSE (the book's figure shows no determinative). In {A['context'].get('root', 0)} of the {nA}, CLOSE is the root of the word; in d15 it sits inside PL, and in d20 inside ATTR (it closes one word of a phrase).")}</p>
{atable}
<h3>{bi("これらの導出の木", "These derivations, drawn")}</h3>
<p>{bi(
 "下の木は、表の id の導出そのものである。閉じられる語の括弧と、項数・記号数・高さの数は変えていない。層 A に主要部はない。葉の色は層 B のはたらきである。どの木も HYPOTHESIS である。",
 "The trees below are the derivations named in the table. The bracket of the closed word, and the counts of arity, signs and height, are unchanged. Layer A is headless. Leaf colour is the layer-B function. Every tree is HYPOTHESIS.")}</p>
{forest}
<p>{bi(
 f"閉じられる語の根の項数は、2が{A['rootArity'].get('2', 0)}件、3が{A['rootArity'].get('3', 0)}件で、平均{A['meanRootArity']}である。記号数は2が{A['signs'].get('2', 0)}件、3が{A['signs'].get('3', 0)}件、4が{A['signs'].get('4', 0)}件、10が{A['signs'].get('10', 0)}件（d26 クレオパトラ）で、平均{A['meanSigns']}、中央値{med([r['signs'] for r in rows]):g}である。語尾の節点 INFL が根になる{A['rootOp'].get('INFL', 0)}件では、根の項数はつねに2だが、記号数は2から10まで動く。つまり根の項数は記号数をほとんど反映しない（観察）。",
 f"The root arity of the closed word is 2 in {A['rootArity'].get('2', 0)} cases and 3 in {A['rootArity'].get('3', 0)}, mean {A['meanRootArity']}. The sign count is 2 in {A['signs'].get('2', 0)}, 3 in {A['signs'].get('3', 0)}, 4 in {A['signs'].get('4', 0)} and 10 in {A['signs'].get('10', 0)} (d26 Cleopatra), mean {A['meanSigns']}, median {med([r['signs'] for r in rows]):g}. In the {A['rootOp'].get('INFL', 0)} cases where the ending node INFL is the root, the root arity is always 2 while the sign count runs from 2 to 10. So root arity hardly reflects sign count (observation).")}</p>
<p>{bi(
 f"CLOSE を外す（閉じられる語だけにする）と、この{nA}件の層 B の高さの平均は{A['meanHBwithClose']}から{A['meanHBwithoutClose']}に下がり、{A['closeAddsLevel']}件すべてで1段下がる。CLOSE のない{A['nNoCloseWithB']}件の平均は{A['meanHBnoClose']}である。つまり「深さの在りか」で見た層 B の深さの一部は、限定符が語を閉じる一段である（観察。ただし CLOSE は二項で、どの語でも根に近い位置にあるので、必ず1段足すのは書き方の帰結でもある）。",
 f"Removing CLOSE (keeping only the closed word) lowers the mean layer-B height of these {nA} from {A['meanHBwithClose']} to {A['meanHBwithoutClose']}, by one level in all {A['closeAddsLevel']}. The {A['nNoCloseWithB']} without CLOSE average {A['meanHBnoClose']}. So part of the layer-B depth seen in Where the depth sits is the one level at which a determinative closes the word (observation; but CLOSE is binary and sits near the word root, so adding exactly one level is also a consequence of how it is written).")}</p>
<p>{bi(
 f"配置では、限定符が語のほかの記号と同じ方形に入るのは{nA}件中{A['detWithBase']}件（d19・d20・d26）だけで、{A['detAlone']}件は限定符が単独の方形を占める。{A['detLastInRead']}件すべてで、限定符は語の読み順の最後に来る（観察。ラフマンの図は教えるために選ばれた例で、石の上の頻度ではない）。",
 f"In layout, the determinative shares a quadrat with other signs of the word in only {A['detWithBase']} of {nA} (d19, d20, d26); in {A['detAlone']} it fills its own quadrat. In all {A['detLastInRead']} it comes last in the word's reading order (observation; Rahman's figures are teaching examples, not frequencies from a stone).")}</p>

<h2>{bi("3. 記号表で確かめた限定符", "3. Determinatives checked in the sign list")}</h2>
<p>{bi("次の記号について、Gardiner 1957 の記号表の該当ページを画像で読み、限定符の用法が書かれていることを確かめた。記述は要約であり、引用ではない。", "For the signs below I read the sign-list page of Gardiner 1957 on the page image and confirmed that a determinative use is stated. The entries are summaries, not quotations.")}</p>
{gtable}
<p>{bi("定義の根拠：Gardiner 1957 §23・§24（p. 31）は、表意文字が一つ以上の表音文字のあとに来て語を終えるときこれを限定符と呼び、限定符を二つ以上もつ語もあるとする。Allen 2010（p. 3）は、限定符が、前の記号を表語でなく表音として読ませる働きと、語の大まかな意味を示す働きをもつとする。p. 31 は、限定符が語の終わりを見つける手がかりになること、前置詞のような小さな語には限定符がつかないことを述べる。CLOSE という名は、この「語を終える」働きを書いたものである。", "Basis of the definition: Gardiner 1957, §23 and §24 (p. 31) calls an ideogram a determinative when it follows one or more phonograms and ends the word, and notes that some words have more than one. Allen 2010 (p. 3) gives a determinative two functions: it shows that the preceding signs are read as phonograms rather than ideograms, and it gives the general idea of the word; p. 31 adds that determinatives help show where a word ends and that small words such as prepositions never have them. The name CLOSE writes down this word-ending function.")}</p>

<h2>{bi("4. インテフ（EA 581）の語", "4. Words of the Intef stela (EA 581)")}</h2>
<p>{bi(
 f"TLA の語分割（{B['tokens']}語、記号が書かれた語は{B['written']}語、うち記号が2つ以上ある語は{B['multiSign']}語）の各語について、数詞の線（Z1–Z5A）を除いた最後の記号の並びを調べた。上の表の記号のうち<code>A1 A40 B1 D19 D54 G37 N25 O49 O1</code>で終わる語を数える。ただし、代名詞の語（A1・B1 は接尾代名詞でもある）、pr と pr-nswt（O1 が語そのもの）、語の最初の記号（基底であり限定符でない。nds「小さい」の G37 は記号表が略記と呼ぶ）は除く。",
 f"For each word of the TLA division ({B['tokens']} tokens, {B['written']} with signs, {B['multiSign']} of them with two or more signs) I looked at the last run of signs after dropping number strokes (Z1–Z5A). Words ending in <code>A1 A40 B1 D19 D54 G37 N25 O49 O1</code>, signs from the table above, are counted, except pronoun tokens (A1 and B1 are also suffix pronouns), pr and pr-nswt (O1 is the word itself) and the first sign of a word (the base, not a determinative; G37 in nds 'small', which the sign list calls an abbreviation).")}</p>
<p>{bi(
 f"<b>下限</b>：{st['tokens']}語（書かれた語の{pc(st['tokens'], B['written'])}、複数記号の語の{pc(st['tokens'], B['multiSign'])}、内容語{B['openClassWritten']}語の{pc(B['openClassStrict'], B['openClassWritten'])}）。限定符が二つ続く語はない。確かめていない用法をもつ記号（たとえば N23・O36・S28・X4）は数えていないので、実数はこれより多い。",
 f"<b>Lower band</b>: {st['tokens']} words ({pc(st['tokens'], B['written'])} of the words with signs, {pc(st['tokens'], B['multiSign'])} of the multi-sign words, {pc(B['openClassStrict'], B['openClassWritten'])} of the {B['openClassWritten']} content words). No word has two determinatives in a row. Signs whose determinative uses were not checked (for example N23, O36, S28, X4) are not counted, so the true number is higher.")}</p>
{itable}
<p>{bi(
 f"<b>上限の帯（HYPOTHESIS）</b>：TLA は{B['y1varTokens']}語（動詞{B['y1varPos'].get('verb', 0)}、名詞{B['y1varPos'].get('substantive', 0)}）を、Gardiner の表にない符号 US248Y1VARB で終えている。JSesh の命名規則では、US＋利用者番号（248）＋基準の Gardiner 符号（Y1）＋VAR＋異体の文字（B）であり、Y1 の異体を指す。Y1 は書くことと抽象概念の限定符である（Gardiner 1957, p. 533、rḫ「知る」を例に挙げる）。JSesh の記号定義は「Y1 の第12王朝初めの異体」とし、語ごとの確認は /y1-variant にある（12月7日に追記）。含めると{wy['tokens']}語（書かれた語の{pc(wy['tokens'], B['written'])}、複数記号の語の{pc(wy['tokens'], B['multiSign'])}、内容語の{pc(B['openClassAll'], B['openClassWritten'])}）になる。方形の中の位置は、この符号に Unicode の字形がなく、整列で不定の記号として扱うため、OPEN とする。",
 f"<b>Upper band (HYPOTHESIS)</b>: the TLA ends {B['y1varTokens']} words (verbs {B['y1varPos'].get('verb', 0)}, nouns {B['y1varPos'].get('substantive', 0)}) with US248Y1VARB, a code not in Gardiner's list. By JSesh's naming rule it reads US + user id (248) + base Gardiner code (Y1) + VAR + variant letter (B), i.e. a variant of Y1. Y1 is the determinative of writing and abstract notions (Gardiner 1957, p. 533, citing rḫ 'know'). The JSesh sign definition calls it an “early 12th dynasty variant of Y1”, and the word-by-word check is on /y1-variant (added 7 Dec). Including them gives {wy['tokens']} words ({pc(wy['tokens'], B['written'])} of the words with signs, {pc(wy['tokens'], B['multiSign'])} of the multi-sign words, {pc(B['openClassAll'], B['openClassWritten'])} of the content words). Their place in a quadrat is OPEN, because the alignment treats the code as a wildcard.")}</p>
{ptable}
<p>{bi(
 f"閉じた類の語（前置詞・代名詞・小辞・副詞）{B['closedClassWritten']}語のうち、限定符で終わるのは{B['closedClassWithDet']}語、m-ẖnw「〜の中に」（O1）だけである。これは名詞 ẖnw「内部」を含む綴りで、Gardiner の O1 の項（p. 492）は ẖnw「内部」を O1 の限定符の例に挙げる（観察）。Allen 2010（p. 31）が前置詞のような小さな語に限定符はつかないとするのと合う。",
 f"Of the {B['closedClassWritten']} closed-class words (prepositions, pronouns, particles, adverbs), {B['closedClassWithDet']} ends in a determinative: m-ẖnw 'inside' (O1). It is written with the noun ẖnw 'interior', and Gardiner's O1 entry (p. 492) lists ẖnw 'interior' among the determinative uses of O1 (observation). This fits Allen 2010 (p. 31), who says small words such as prepositions never have determinatives.")}</p>
<h3>{bi("基底の長さ", "Length of the base")}</h3>
{btable}
<p>{bi(
 f"基底は下限の帯で平均{B['meanBase']}記号（中央値{med([r['base'] for r in strict]):g}）、ラフマンの閉じられる語は平均{A['meanSigns']}記号（中央値{med([r['signs'] for r in rows]):g}）である。ラフマンの例は補音と語尾を含む教材で、d26 の10記号が平均を押し上げている。二つの数は同じ選び方の標本ではないので、差の大きさは主張しない（観察）。",
 f"The base averages {B['meanBase']} signs in the lower band (median {med([r['base'] for r in strict]):g}); Rahman's closed words average {A['meanSigns']} signs (median {med([r['signs'] for r in rows]):g}). Rahman's examples are teaching items with complements and endings, and the 10 signs of d26 pull the mean up. The two are not samples chosen the same way, so no claim is made about the size of the difference (observation).")}</p>
<h3>{bi("方形のなかでの限定符", "The determinative inside the quadrat")}</h3>
<p>{bi(
 f"下限の{n_strict}語のうち、最後の限定符が自分の語のほかの記号と同じ方形にあるのは{own}語、単独の方形（または単独の記号）が{alone}語、他の語の記号とだけ同じ方形にあるのが{oth}語（ḫ(ꜣ)ḫ）、決められない（OPEN）のが{opn}語である。ラフマンの{nA}件では同じ方形が{A['detWithBase']}件だったので、石の上では限定符が自分の語の記号と方形を作るほうが多い（観察。二つの標本は選び方が違う）。限定符のあとに線の記号（Z1・Z2・Z2A・Z3）が続くのは下限の帯で{n_stroke}語である（観察）。",
 f"Of the {n_strict} words in the lower band, the last determinative shares a quadrat with other signs of its own word in {own}, fills a quadrat (or a lone sign) by itself in {alone}, shares a quadrat only with another word's signs in {oth} (ḫ(ꜣ)ḫ), and is OPEN in {opn}. In Rahman's {nA} the share was {A['detWithBase']}; so on the stone a determinative more often forms a quadrat with signs of its own word (observation; the two samples are chosen differently). A stroke sign (Z1, Z2, Z2A or Z3) follows the determinative in {n_stroke} words of the lower band (observation).")}</p>
<p class="meta">{bi(f"限定符として数えなかった最後の記号（数詞の線を除く）の上位：{top_final}。これらは表音・表語として働くものが大半だが、確かめていない限定符の用法を含みうる。", f"The most frequent final signs not counted (number strokes dropped): {top_final}. Most work as phonograms or logograms, but some may carry determinative uses that were not checked.")}</p>

<h2>{bi("5. 何が言えて、何が言えないか", "5. What can and cannot be said")}</h2>
<div class="table-scroll"><table>
<tr><th>{bi("問い", "Question")}</th><th>{bi("答え", "Answer")}</th><th>{bi("ラベル", "Label")}</th></tr>
<tr><td>{bi("限定符は語の終わりに来るか", "Does the determinative come at the end of the word?")}</td><td>{bi(f"ラフマンの{nA}件すべてで読み順の最後。EA 581 では定義上最後（数詞の線を除く）。", f"Last in reading order in all {nA} Rahman cases; in EA 581 last by definition (number strokes aside).")}</td><td>{bi("観察", "observation")}</td></tr>
<tr><td>{bi("閉じられる語の項数は", "Arity of the closed word")}</td><td>{bi(f"根の項数は2か3（平均{A['meanRootArity']}）、記号数は2〜10（中央値{med([r['signs'] for r in rows]):g}）。三つの数え方は別の数である。", f"Root arity 2 or 3 (mean {A['meanRootArity']}); signs 2–10 (median {med([r['signs'] for r in rows]):g}). The three counts are different numbers.")}</td><td>{bi("観察（木は HYPOTHESIS）", "observation (trees are HYPOTHESIS)")}</td></tr>
<tr><td>{bi("EA 581 での項数は", "Arity in EA 581")}</td><td>{bi("出せない。層 B が OPEN である。基底の長さだけを数えた。", "Cannot be given: layer B is OPEN. Only the base length was counted.")}</td><td>OPEN</td></tr>
<tr><td>{bi("限定符を二つもつ語は CLOSE を入れ子にするか、並べるか", "Does a word with two determinatives nest CLOSE or keep them flat?")}</td><td>{bi("Gardiner（§23, p. 31）は複数の限定符をもつ語があるとする。CLOSE は二項なので入れ子になるが、この規格は並列の可能性を決めていない。ラフマンの導出にも EA 581 の下限の帯にも該当例がない。", "Gardiner (§23, p. 31) says some words have more than one. CLOSE is binary, so stacking nests, but the standard does not decide between nesting and a flat list. Neither the Rahman derivations nor the EA 581 lower band contain a case.")}</td><td>OPEN</td></tr>
<tr><td>{bi("Y1 の異体は限定符として働いているか", "Does the Y1 variant work as a determinative?")}</td><td>{bi("Y1 の異体という命名からの推定で、語ごとには確かめていない。", "Inferred from the variant-of-Y1 naming; not checked word by word.")}</td><td>HYPOTHESIS</td></tr>
</table></div>

<div class="flag spec">{bi(
 "<strong>並行関係（グラントの承認待ち）。</strong>漢字の形声字では、意符（部首）が字の意味の種類を示し、音符が音を示す。ヒエログリフの限定符と意符はどちらも「種類を示す部品」であるが、置かれる場所が違う。漢字では意符が一つの字の内部に入るのに対し、ヒエログリフでは限定符が複数の記号からなる語の外側に置かれる（この表の CLOSE は、語の根にあることが多い）。この違いは「深さの在りか」で見た、漢字が字の内部、エジプト語が語と方形をまたいで深いという違いと同じ向きである。HYPOTHESIS。どちらも統語の主張ではなく、漢字側の数はここでは確かめていない。",
 "<strong>Parallel (for Grant to approve).</strong> In kanji phono-semantic compounds, the semantic component (radical) shows the kind of meaning and the phonetic component shows the sound. A hieroglyphic determinative and a radical are both parts that show a kind, but they sit in different places: in kanji the radical is inside one character, while the determinative stands outside a word of several signs (CLOSE in the table above is usually the word root). This difference points the same way as the one seen in Where the depth sits, where kanji are deep inside the character and Egyptian is deep across words and quadrats. HYPOTHESIS. Neither is a claim about syntax, and the kanji side was not counted here.")}</div>

<h2>{bi("未決の問い", "Open questions")}</h2>
<ul>
<li>{bi("EA 581 の本文に層 B を書けば、閉じられる語の項数が EA 581 でも数えられる。", "Writing layer B on the EA 581 text would let the arity of the closed word be counted there too.")}</li>
<li>{bi("Y1 の異体（US248Y1VARB）が各語で限定符として働くかを、TLA の語ごとに確かめる。", "Check word by word that the Y1 variant (US248Y1VARB) works as a determinative in each TLA word.")}</li>
<li>{bi("N23・O36・S28・X4 などの用法を記号表で確かめ、下限の帯を広げる。", "Check N23, O36, S28, X4 and similar signs in the sign list and widen the lower band.")}</li>
<li>{bi("複数の限定符をもつ語（Gardiner §23）を、ほかのテキストで探し、CLOSE の入れ子と並列のどちらかを決める。", "Find words with several determinatives (Gardiner §23) in other texts and decide between nested and flat CLOSE.")}</li>
</ul>

<h2>{bi("主張しないこと", "What is not claimed")}</h2>
<div class="flag">{bi(
 "ここでの木は配置と記号のはたらきの記述であり、統語・Merge・X バー・θ役割の主張ではない。CLOSE は限定符の働きを書く演算子の名であり、語の形態や意味の理論ではない。数えたのは、ラフマンの教材と、一つの石碑の TLA の語分割である。",
 "The trees here describe arrangement and sign function. Nothing is claimed as syntax, Merge, X-bar or θ-roles. CLOSE names an operator that writes down what a determinative does; it is not a theory of word morphology or meaning. What was counted is Rahman's teaching examples and the TLA word division of one stela.")}</div>
'''
    return body
