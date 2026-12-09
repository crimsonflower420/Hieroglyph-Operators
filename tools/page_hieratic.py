"""Page 'hieratic' (backlog item 6: what AKU-PAL says about stroke sequences; is there a walk layer for hieratic?).
Imported by build_pages.py; numbers from data/hieratic-strokes.json (tools/hieratic_strokes.py)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'data/hieratic-strokes.json', encoding='utf8'))
S = D['summary']; OV = S['outlineView']; SRC = D['source']
KANJI = 'https://kanji-morphology.pages.dev/'

SOURCES = [
 ('AKU-PAL: Paläographie des Hieratischen und der Kursivhieroglyphen. Akademie der Wissenschaften und der Literatur Mainz, project “Altägyptische Kursivschriften”. Software 1.5.0, data of 27 Aug 2026; read 28 Nov 2026 through the JSON endpoints the site itself calls (/api/graphemes, /api/signs/&lt;id&gt;, /api/svg/ht_&lt;id&gt;.svg/outline). Facsimiles CC BY 4.0 per record; this site stores only ids, metadata and counts (data/hieratic-strokes.json).', 'https://aku-pal.uni-mainz.de/'),
 ('AKU-PAL, “Über AKU-PAL”: data statistics and version history (version 1.3, 23 Nov 2023: “Anzeige der Strichfolge als Vektorgrafik”). Read 28 Nov 2026.', 'https://aku-pal.uni-mainz.de/about'),
 ('Gülden, S. A. “Paläographien und Hieratogramme – digitale Herausforderungen.” In S. A. Gülden, K. van der Moezel and U. Verhoeven (eds), <i>Ägyptologische „Binsen“-Weisheiten III</i>, AAWLM Einzelveröffentlichung 15. Mainz/Stuttgart, 2018, 83–109. Checked: pp. 95 (with n. 31), 96, 98.', 'https://doi.org/10.25358/openscience-390'),
 ('Regulski, I. “Writing habits as identity marker: on sign formation in Papyrus Gardiner II.” In Gülden, van der Moezel and Verhoeven (eds), <i>Ägyptologische „Binsen“-Weisheiten III</i>, 2018, 235–265. Checked: pp. 235, 248, 250 (with n. 23), 252, 255.', 'https://doi.org/10.25358/openscience-395'),
 ('Polis, S. “Methods, Tools, and Perspectives of Hieratic Palaeography.” In V. Davies and D. Laboury (eds), <i>The Oxford Handbook of Egyptian Epigraphy and Palaeography</i>. Oxford University Press, 2020, 550–565. Checked: pp. 551, 555, 557 (citing Allen 2002, 76–78, 193–226).', 'https://orbi.uliege.be/bitstream/2268/220283/1/Polis_2020_HieraticPalaeography.pdf'),
]

LAB = {'source': ('出典', 'source'), 'obs': ('観察（このサイト）', 'observation (this site)'),
       'HYP': ('HYPOTHESIS', 'HYPOTHESIS'), 'OPEN': ('OPEN', 'OPEN')}
CLS = {'one outline': ('輪郭一つ', 'one outline'), 'several outlines, some overlapping': ('輪郭が複数・重なりあり', 'several outlines, some overlapping'),
       'several outlines, none overlapping': ('輪郭が複数・重なりなし', 'several outlines, none overlapping')}


# ------------------------------------------------------------------ item 13 (9 Dec 2026): Allen 2002 against the outline view
HP = json.load(open(ROOT / 'data/heqanakht-print.json', encoding='utf8'))

SOURCES += [
 ('Allen, J. P. <i>The Heqanakht Papyri</i>. Publications of the Metropolitan Museum of Art Egyptian Expedition 27. New York: The Metropolitan Museum of Art, 2002. Read 9 Dec 2026 in the Met Libraries digital copy (386 pdf pages; copyrighted, so only page references, paraphrase and derived data are used here). Checked on the page images: pp. xii, xvi, 76, 77, 193–226 (Appendix A, Sign List: pp. 193, 194, 195, 197, 198, 199, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 212, 215, 217, 222), 227 (Appendix B).', 'https://libmma.contentdm.oclc.org/digital/collection/p15324coll10/id/177421'),
 ('AKU – Altägyptische Kursivschriften, project page, tab “Kooperierende”: “James P. Allen, Brown University: Digitale Faksimiles (Vektorgrafiken) der Heqanacht-Papyri (Allen 2002)”. Read 9 Dec 2026.', 'https://aku.uni-mainz.de/'),
 ('Gülden, S. A. “Digitale Faksimiles oder: grafische Annotation – Teil 1: Einführung.” <i>Hieratisch AKUell</i> (blog), 12 Oct 2022. Read 9 Dec 2026 through the blog’s RSS feed (the page itself returned a bot-check page to a plain fetch).', 'https://aku.hypotheses.org/2700'),
]


def _p(x):
    if x is None:
        return '—'
    return 'p < 0.0001' if x < 0.0001 else f'p = {x:.4f}' if x < 0.001 else f'p = {x:.3f}' if x < 0.01 else f'p = {x:.2f}'


def allen_section(bi):
    A, O = HP['allen'], HP['other']
    fl, pr, ad = A['firstLast'], A['pairs'], A['adjacent']
    ofl, opr = O['firstLast'], O['pairs']
    ru, oru = A['firstLastRule'], O['firstLastRule']
    R = HP['records']
    nprint = HP['printedCount']
    contra = [r for r in R if r['firstLastRule'] == 'contradicts']
    rep = HP['repeats']; same = [k for k, v in rep.items() if len(set(v)) == 1]; diff = [k for k, v in rep.items() if len(set(v)) > 1]
    cl = ', '.join(f"{r['mdc']} ({r['doc']} {r['ref']})" for r in contra)
    dl = ', '.join(f"{k} ({'/'.join(map(str, rep[k]))})" for k in diff)
    RULE = {'agrees': ('合う', 'agrees'), 'mixed': ('半々', 'mixed'), 'contradicts': ('反する', 'contradicts'), 'tie': ('同位置', 'tie')}

    def row(r):
        pr_ = bi('あり', 'yes') if r['printed'] else bi('なし', 'no')
        return (f'<tr><td class="num"><a href="https://aku-pal.uni-mainz.de/signs/{r["ht"]}">{r["ht"]}</a></td><td>{r["mdc"]}</td>'
                f'<td>{r["doc"]} {r["ref"]}</td><td>{r["allenEntry"]}</td><td class="num">{r["allenPage"]}</td>'
                f'<td>{", ".join(r["allenRefs"])}</td><td>{pr_}</td><td class="num">{r["outlines"]}</td><td>{bi(*RULE[r["firstLastRule"]])}</td></tr>')
    table = (f'<div class="table-scroll"><table><tr><th class="num">AKU</th><th>MdC</th><th>{bi("文書・列", "doc., col.")}</th>'
             f'<th>{bi("Allen の項", "Allen entry")}</th><th class="num">{bi("頁", "p.")}</th><th>{bi("その文書で印刷された列", "columns printed for that document")}</th>'
             f'<th>{bi("同じ列", "same col.")}</th><th class="num">{bi("輪郭", "outl.")}</th><th>{bi("最初→最後と規則", "first→last vs rule")}</th></tr>'
             + ''.join(row(r) for r in R) + '</table></div>')

    def trow(lab_ja, lab_en, t, n):
        return (f'<tr><td>{bi(lab_ja, lab_en)}</td><td class="num">{n}</td>'
                f'<td class="num">{t["lower"]} / {t["higher"]} / {t["vtie"]}</td><td>{_p(t["pLower"])}</td>'
                f'<td class="num">{t["right"]} / {t["left"]} / {t["htie"]}</td><td>{_p(t["pRight"])}</td></tr>')
    rtable = (f'<div class="table-scroll"><table><tr><th>{bi("比べる組", "pairs compared")}</th><th class="num">n</th>'
              f'<th class="num">{bi("あとが下 / 上 / 同じ", "later lower / higher / tie")}</th><th>{bi("二項検定", "binomial")}</th>'
              f'<th class="num">{bi("あとが右 / 左 / 同じ", "later right / left / tie")}</th><th>{bi("二項検定", "binomial")}</th></tr>'
              + trow('Allen：最初と最後', 'Allen: first and last', fl, fl['n'])
              + trow('Allen：すべての組', 'Allen: all pairs', pr, pr['n'])
              + trow('Allen：隣り合う組', 'Allen: adjacent pairs', ad, ad['n'])
              + trow(f'ほかの模写者（{O["n"]}点）：最初と最後', f'other facsimilists ({O["n"]}): first and last', ofl, ofl['n'])
              + trow('ほかの模写者：すべての組', 'other facsimilists: all pairs', opr, opr['n'])
              + '</table></div>')

    return f'''
<h2 id="allen-print">{bi("8. Allen の印刷と輪郭表示の順（2026年12月9日、項目13）", "8. Allen’s print against the outline-view order (9 Dec 2026, item 13)")}</h2>
<p>{bi(
 "Allen（2002）の本を、メトロポリタン美術館図書館のデジタル版（PDF、386頁）で読んだ。本文の印刷頁は PDF の頁から19を引いた数であり、pp. 76, 77, 193, 227 の頁画像で確かめた。字形表（付録 A）は pp. 193–226 にあり、個々の記号が pp. 193–217、合字が pp. 217–222、数字が pp. 222–226 である。<b>字形表には筆の番号も矢印もなく、記号ごとの筆順を述べる文もない</b>（34頁すべてを頁画像で見た）。印刷されているのは、文書ごとの代表的な字形と、その字形がある列・行の番号である。字形は図版（pls. 27–57）の模写からそのまま取り、重なる筆の配置が見えるように輪郭で描いてある（p. 193）。字形表は AKU の輪郭表示と同じ見せ方をとるが、どの筆が先に書かれたかは記していない（出典）。",
 "Allen (2002) was read in the Metropolitan Museum Libraries’ digital copy (PDF, 386 pages). In the body, the printed page is the pdf page minus 19, checked on the page images of pp. 76, 77, 193 and 227. The sign list (Appendix A) runs over pp. 193–226: single signs pp. 193–217, ligatures pp. 217–222, numerals pp. 222–226. <b>It prints no stroke numbers, no arrows and no statement of stroke order for any sign</b> (all 34 pages were looked at on the page images). What it prints is a typical form of each sign in each document, with the column or line where that form occurs. The forms are taken directly from the facsimile plates (pls. 27–57) and drawn in outline so that the arrangement of overlapping strokes can be seen (p. 193). So the sign list uses the same device as the AKU outline view, but it does not say which stroke was written first (source).")}</p>
<ul class="ev">
<li><span class="k">{bi("出典", "source")}</span>{bi("<b>Allen 2002, p. xvi</b>：図版の模写は、高解像度のスキャンの上に CorelDraw で描いた。筆が見える所では一本一本の筆を描いた。図版では濃淡の塗りのため筆が見えにくく、字形表の白抜きの例のほうが見やすい。", "<b>Allen 2002, p. xvi</b>: the plates were drawn in CorelDraw over high-resolution scans, with the individual strokes drawn wherever they could be seen; the shaded fill of the plates hides them, and they show more clearly in the white-filled examples of the Sign List.")}</li>
<li><span class="k">{bi("出典", "source")}</span>{bi("<b>Allen 2002, p. 77</b>：たいていの記号は1〜4筆で、E16 は9つの要素まである。インクの濃さと要素の重なり（顕微鏡で見える）から、記号はふつう上から下へ、また右から左への斜線を除いて左から右へ描かれたようである。筆の数と順は同じ記号ならおおむね一定だが、同じ書き手の中でも例外がある（N35, Z7, O29, Q3, V23）。", "<b>Allen 2002, p. 77</b>: most signs have one to four strokes, E16 up to nine elements. From the weight of ink and the overlap of elements (visible under the microscope), signs appear to have been drawn normally from top to bottom and, except for right-to-left diagonals, from left to right. The number and order of strokes are generally consistent for each sign, with exceptions even within one hand (N35, Z7, O29, Q3, V23).")}</li>
<li><span class="k">{bi("出典", "source")}</span>{bi("<b>Allen 2002, p. 76</b>：書簡 I と III の裏は逆行の列（左から右へ）で書かれ、書簡 II の裏はふつうの順である。AKU の記録でも、Allen の模写のうち裏のもの（22.3.516 と 22.3.518）はすべて「Kolumnen, rechtsläufig retrograd」とされ、これと合う（観察）。", "<b>Allen 2002, p. 76</b>: the versos of Letters I and III are in retrograde columns (left to right), the verso of Letter II in normal order. The AKU records agree: every Allen facsimile from a verso (22.3.516 and 22.3.518) is marked “Kolumnen, rechtsläufig retrograd” (observation).")}</li>
<li><span class="k">{bi("出典", "source")}</span>{bi("<b>Allen 2002, p. 227（付録 B）</b>：墨継ぎごとの筆の数を列ごとに数えるが、記号の中の筆の順は書かない。", "<b>Allen 2002, p. 227 (Appendix B)</b>: counts the strokes made with each dip of the brush, column by column; it gives no order of strokes inside a sign.")}</li>
<li><span class="k">{bi("出典", "source")}</span>{bi("<b>Gülden 2018, p. 95 注32</b>：筆ごとの輪郭を写す先例として Allen, Heqanakht, 193–226 を挙げる。この項目の頁の範囲はここから来ており、筆順の印刷を指したものではない。", "<b>Gülden 2018, p. 95 n. 32</b>: cites Allen, Heqanakht, 193–226 as a precedent for outlining single strokes. That is where this item’s page range came from; it does not point to printed stroke order.")}</li>
</ul>
<p>{bi(
 "AKU の Allen の模写は Allen 自身の描いたものである。AKU のプロジェクトのページは、協力者として「James P. Allen, Brown University：ヘカナクト・パピルスのデジタル模写（ベクトル画像）（Allen 2002）」を挙げ（「Kooperierende」の欄、2026年12月9日に読んだ）、記録の模写の出所も「Kooperationspartner」である（出典）。F31（I vo. 15）と O6（III 6）では、印刷の字形と AKU の輪郭が同じ図に見える（この解像度での観察）。したがって輪郭表示のファイル順は、Allen の描いた図の中の重ね順をそのまま受けついだものと考えられる（HYPOTHESIS）。",
 "AKU’s Allen facsimiles are Allen’s own drawings. The AKU project page lists as a cooperating partner “James P. Allen, Brown University: digital facsimiles (vector graphics) of the Heqanakht papyri (Allen 2002)” (tab “Kooperierende”, read 9 Dec 2026), and the records give the facsimile origin as “Kooperationspartner” (source). For F31 (I vo. 15) and O6 (III 6) the printed form and the AKU outline look like the same drawing (observation at this resolution). The file order of the outline view is therefore most likely the stacking order inherited from Allen’s own drawing (HYPOTHESIS).")}</p>

<h3>{bi("比べられること、比べられないこと", "What can and cannot be compared")}</h3>
<ul>
<li>{bi("<b>記号ごとの印刷の筆順</b>：Allen は印刷していないので、記号ごとの一致・不一致は数えられない（<b>OPEN</b>）。", "<b>Printed stroke order sign by sign</b>: Allen does not print it, so agreements and disagreements sign by sign cannot be counted (<b>OPEN</b>).")}</li>
<li>{bi(f"<b>印刷の重なり</b>：AKU の45点のうち{nprint}点は、同じ文書の同じ列の字形が字形表に印刷されている（同じ列であり、同じ一字とは確かめていない。下の表）。しかし PDF の字形表の頁画像は約96 ppi で（p. 193 で795×1275画素）、高さ1 cm の記号は30〜40画素ほどにしかならず、どの輪郭が上かを読みとることはできない。しかも AKU の模写は Allen 自身の図なので、重なりが一致しても独立した確かめにはならない（<b>OPEN</b>）。", f"<b>Overlaps in the print</b>: for {nprint} of the 45 AKU facsimiles, a form from the same document and column is printed in the sign list (same column, not checked to be the same token; table below). But the sign-list page images in the PDF are about 96 ppi (795×1275 px on p. 193), so a 1 cm sign is only some 30–40 px high, and which outline lies on top cannot be read. And since the AKU facsimiles are Allen’s own drawings, agreement in the overlaps would not be an independent check (<b>OPEN</b>).")}</li>
<li>{bi("<b>p. 77 の一般的な規則</b>：比べられる。規則を記号の中の筆の順として読むと、あとの筆ほど下に、また右にあることになる。輪郭のパスには筆を動かした向きがないので、規則を一本の筆の動く向きとして読む場合は比べられない（右から左への斜線の例外は、むしろ動く向きを指しているようにも読める）。", "<b>The general rule of p. 77</b>: this can be compared. Read as an order of the strokes inside a sign, it says a later stroke lies lower and further right. Outline paths carry no direction of movement, so the rule cannot be tested if it is read as the direction in which each single stroke moved (the exception for right-to-left diagonals may well point to that reading).")}</li>
</ul>

<h3>{bi("ファイル順と p. 77 の規則", "File order against the rule of p. 77")}</h3>
<p>{bi(
 f"各パスの面の重心で位置を比べた（SVG の y は下へ増える。記号の長いほうの辺の{HP['method']['tie']:.0%}未満の差は「同じ」とする）。Allen の45点では、ファイル順で最後の筆が最初の筆より下にあるのが{fl['lower']}点、上が{fl['higher']}点、右が{fl['right']}点、左が{fl['left']}点である。両方の向きで規則に合うか一方が合って他方が同じなのが{ru['agrees']}点、一方が合い他方が反するのが{ru['mixed']}点、規則に反するのが{ru['contradicts']}点（{cl}）である。すべての筆の組で見ても、あとの筆は下に{pr['lower']}組・上に{pr['higher']}組、右に{pr['right']}組・左に{pr['left']}組ある。ファイル順が筆の上端の順とそのまま一致するのは{A['fileEqualsTopOrder']}点で、偶然なら約{A['fileEqualsTopOrderChance']:.0f}点である（観察）。",
 f"Positions are compared by the area centroid of each path (SVG y grows downward; a difference below {HP['method']['tie']:.0%} of the sign’s longer side counts as a tie). In Allen’s 45, the last stroke in file order is lower than the first in {fl['lower']} and higher in {fl['higher']}, to the right in {fl['right']} and to the left in {fl['left']}. {ru['agrees']} agree with the rule (both directions, or one with the other tied), {ru['mixed']} agree in one direction and go against it in the other, and {ru['contradicts']} go against it ({cl}). Over all stroke pairs, the later stroke is lower in {pr['lower']} and higher in {pr['higher']}, to the right in {pr['right']} and to the left in {pr['left']}. The file order equals the order of the strokes’ top edges in {A['fileEqualsTopOrder']}, against about {A['fileEqualsTopOrderChance']:.0f} expected by chance (observation).")}</p>
{rtable}
<p>{bi(
 f"Allen の模写のファイル順は、上から下へ、左から右へ進むことが偶然より多く、p. 77 の規則と同じ向きである。ほかの模写者の{O['n']}点も上から下への傾きは同じだが、すべての組で見ると左から右への傾きはない（右{opr['right']}・左{opr['left']}）。<b>ただし、これはファイル順が書いた順であることを示さない</b>。模写する人の描く順も同じ傾きを生みうるし、Allen の規則そのものが重なりから引き出されており、その重なりは彼の図の重ね順に写されている。規則は一般論で、記号ごとの順は印刷されていないので、記号ごとに照らすことはできない。輪郭表示の順が書いた順かどうかは <b>OPEN</b> のままである。",
 f"The file order of Allen’s facsimiles runs top to bottom and left to right more often than chance, the same direction as his rule on p. 77. The other facsimilists’ {O['n']} share the top-to-bottom tendency but, over all pairs, not the left-to-right one (right {opr['right']}, left {opr['left']}). <b>This does not show that the file order is the order of writing.</b> A facsimilist’s drawing order could produce the same tendency, and Allen’s rule is itself drawn partly from overlaps that his drawing’s stacking records. The rule is general and no per-sign order is printed, so nothing can be checked sign by sign. Whether the outline-view order is the order of writing stays <b>OPEN</b>.")}</p>
<p>{bi(
 f"Allen は筆の数と順が記号ごとにおおむね一定だと言う。AKU に二点以上ある記号{len(rep)}種のうち{len(same)}種は輪郭の数が同じで、違うのは {dl} である。Q3 は Allen が例外に挙げる記号であり、N29 と V28 は挙げられていない。O29（I 4）も例外の一つで、これは規則に反する4点に入る。輪郭の数が筆の数と同じだとは言わない（観察）。",
 f"Allen says the number and order of strokes are generally consistent for each sign. Of the {len(rep)} signs with two or more AKU facsimiles, {len(same)} have the same number of outlines in each; the ones that differ are {dl}. Q3 is one of the signs Allen names as exceptions; N29 and V28 are not. O29 (I 4), another named exception, is among the four that go against the rule. Outline counts are not claimed to equal stroke counts (observation).")}</p>
<details><summary>{bi("45点の一覧（AKU の記録と Allen の字形表）", "All 45 (AKU records and Allen’s sign list)")}</summary>
{table}
<p class="meta">{bi("文書は MMA 22.3.516 = 書簡 I、22.3.517 = 書簡 II、22.3.518 = 書簡 III（Allen 2002, p. xii）。「その文書で印刷された列」は字形表のその項にあるその文書の列・行の番号を頁画像から読んだもの。AKU の P1 は Allen では P1c、Aa15 は Aa13–16 の項、Z2 は「M33 を見よ」（p. 215）なので M33 の項（p. 203）を見た。", "Documents: MMA 22.3.516 = Letter I, 22.3.517 = Letter II, 22.3.518 = Letter III (Allen 2002, p. xii). “Columns printed” are the column or line numbers Allen prints for that document under that entry, read on the page images. AKU’s P1 is Allen’s P1c, Aa15 falls under his entry Aa13–16, and Z2 is “See M33” (p. 215), so the M33 entry (p. 203) was used.")}</p>
</details>
<p>{bi("計算は <code>tools/heqanakht_print.py</code>、結果は <code>data/heqanakht-print.json</code> にある（AKU のキャッシュから再計算できる）。Allen の本の頁画像や図は保存していない。", "The script is <code>tools/heqanakht_print.py</code> and the results are in <code>data/heqanakht-print.json</code> (recomputed from the AKU cache). No page image or figure from Allen’s book is stored.")}</p>
<div class="flag">{bi(
 "<b>模写の指針（Gülden 2018, p. 95 注31）、2026年12月9日の検索。</b>公開版は見つからない。AKU-PAL の「Über AKU-PAL」と文献一覧、AKU のプロジェクトのページ、ブログ Hieratisch AKUell（RSS の15件、2019〜2025年）とウェブ検索を見た。もっとも近い公開の文は Gülden 2022（ブログ、「Teil 1」）であり、記号の筆の順（Strichfolge）が見分けられるなら模写で記録し見せることができる（Allen 2002 を参照）、SVG の模写は筆の順・筆の層位（Strichstratigrafie）の分析を可能にするが、その道具はまだない、と述べる。続きの回は RSS に見当たらない。",
 "<b>The facsimile guideline (Gülden 2018, p. 95 n. 31), searched 9 Dec 2026.</b> No published version was found. Checked: AKU-PAL’s “Über AKU-PAL” page and bibliography, the AKU project page, the Hieratisch AKUell blog (its RSS feed, 15 posts, 2019–2025) and web search. The closest published statement is Gülden 2022 (blog, “Teil 1”): where a sign’s stroke sequence (Strichfolge) is recognisable, the facsimile can document and show it (with a reference to Allen 2002), and SVG facsimiles allow analyses of stroke order and stroke stratigraphy (Strichstratigrafie), for which tools do not yet exist. No later part of the series appears in the feed.")}</div>
'''


def pc(a, b): return f'{100 * a / b:.0f}%' if b else '—'


def pages(bi):
    k = S['kept']; bc = S['byClass']
    one, ovl, sep = bc.get('one outline', 0), bc.get('several outlines, some overlapping', 0), bc.get('several outlines, none overlapping', 0)
    G = D['graphemes']
    codes = sorted({g['mdc'] for g in G})
    fo = OV['orderFixedByOverlapByPaths']
    two = fo.get('2', [0, 0]); three = fo.get('3', [0, 0])
    four_up = [sum(v[0] for kk, v in fo.items() if int(kk) >= 4), sum(v[1] for kk, v in fo.items() if int(kk) >= 4)]
    cr = S['byCreator']

    def crow(name):
        c = cr.get(name, {}); n = sum(c.values())
        return (f'<tr><td>{name}</td><td class="num">{n}</td><td class="num">{c.get("one outline", 0)}</td>'
                f'<td class="num">{c.get("several outlines, some overlapping", 0)}</td><td class="num">{c.get("several outlines, none overlapping", 0)}</td></tr>')
    top_creators = [n for n in cr if sum(cr[n].values()) >= 20]
    ctable = (f'<div class="table-scroll"><table><tr><th>{bi("模写の作成者（AKU-PAL の記録）", "facsimile by (AKU-PAL record)")}</th><th class="num">n</th>'
              f'<th class="num">{bi(*CLS["one outline"])}</th><th class="num">{bi(*CLS["several outlines, some overlapping"])}</th><th class="num">{bi(*CLS["several outlines, none overlapping"])}</th></tr>'
              + ''.join(crow(n) for n in top_creators) + '</table></div>')

    def grow(g):
        b = g['byClass']
        return (f'<tr><td>{g["mdc"]}</td><td>{", ".join(f"<a href=\"rahman#{d}\">{d}</a>" for d in g["derivations"])}</td>'
                f'<td class="num"><a href="https://aku-pal.uni-mainz.de/graphemes/{g["grapheme"]}">{g["grapheme"]}</a></td>'
                f'<td class="num">{g["hieratogramsAll"]:,}</td><td class="num">{g["sampled"]}</td><td class="num">{g["kept"]}</td>'
                f'<td class="num">{b.get("one outline", 0)}</td><td class="num">{b.get("several outlines, some overlapping", 0)}</td><td class="num">{b.get("several outlines, none overlapping", 0)}</td>'
                f'<td class="num">{g["pathsMax"]}</td><td class="num">{g["outlineView"]}</td><td class="num">{g["orderFixedByOverlap"]}</td></tr>')
    gtable = (f'<div class="table-scroll"><table><tr><th>MdC</th><th>{bi("導出", "deriv.")}</th><th class="num">{bi("AKU 字素", "AKU GR")}</th>'
              f'<th class="num">{bi("全例", "all")}</th><th class="num">{bi("抽出", "sampled")}</th><th class="num">{bi("採用", "kept")}</th>'
              f'<th class="num">{bi("輪郭一つ", "one")}</th><th class="num">{bi("重なりあり", "overlap")}</th><th class="num">{bi("重なりなし", "apart")}</th>'
              f'<th class="num">{bi("最大輪郭数", "max")}</th><th class="num">{bi("輪郭表示", "outline view")}</th><th class="num">{bi("順が決まる", "order fixed")}</th></tr>'
              + ''.join(grow(g) for g in G if g['sampled']) + '</table></div>')
    hist = S['pathsHistogram']
    htable = ('<div class="table-scroll"><table><tr><th>' + bi("輪郭の数", "outlines") + '</th>' + ''.join(f'<th class="num">{kk}</th>' for kk in hist) +
              '</tr><tr><td>' + bi("模写の数", "facsimiles") + '</td>' + ''.join(f'<td class="num">{v}</td>' for v in hist.values()) + '</tr></table></div>')
    gx = {g['mdc']: g for g in G}
    x1, z1, n35 = gx['X1'], gx['Z1'], gx['N35']
    dropped = S['dropped']
    no_g = [c for c in ['V31'] if c not in gx]

    def ev(items):
        out = ''
        for lab, sja, tja, sen, ten in items:
            l = LAB[lab]
            out += f'<li><span class="k">{bi(*l)}</span>{bi(f"<b>{sja}</b>：{tja}", f"<b>{sen}</b>: {ten}")}</li>'
        return f'<ul class="ev">{out}</ul>'

    lit = ev([
     ('source', 'Polis 2020, p. 557', 'Allen（2002, 76–78, 193–226）は、字形の全体の形だけでなく、筆の運び（ductus）と、一つの記号を描く筆の数と順を調べるべきだと示した。字形表では、重なった筆の配置が見えるように記号を輪郭で描いている。ヘカナクト文書の A1 は2〜4筆で書かれる（Allen 2002, 193 の図）。',
      'Polis 2020, p. 557', 'Allen (2002, 76–78, 193–226) showed that one should look not only at the overall shape but at the ductus, the number and the order of the strokes in drawing each sign; his sign list draws signs in outline so that the arrangement of overlapping strokes can be seen. In the Heqanakht papers A1 takes two to four strokes (figure after Allen 2002, 193).'),
     ('source', 'Regulski 2018, p. 248', 'この調査は記号の形だけでなく、記号を組み立てる筆の順も見る。ただし、質のよい液状のインクでは筆から筆へインクが流れ、線の重なりが見えなくなる。その場合は、筆を上げたかどうかを線の角度の違いで判断するほかない。',
      'Regulski 2018, p. 248', 'The survey looks at the sequence of brush strokes that build a sign, not only at its shape. Such detail is not always recognisable: good liquid ink flows from one stroke into the next and hides the superimposition, and then only the angles of the strokes show whether the scribe lifted the brush.'),
     ('source', 'Regulski 2018, p. 248', 'パピルス Gardiner II（BM EA 10676）で ḥr（D2）は191例あり、そのうち85例に補音 r（D21）が続く。85例のうち41例が合字（リガチャー）、39例が別々の記号で、4例は不確か（注22）。',
      'Regulski 2018, p. 248', "In Papyrus Gardiner II (BM EA 10676), ḥr (D2) occurs 191 times; 85 are followed by the phonetic complement r (D21). Of these 85, 41 are ligatures and 39 separate signs; four cases are uncertain (n. 22)."),
     ('source', 'Regulski 2018, p. 250', '記号が合字になると、筆の運びはもはや個々のヒエログリフに対応しない。D2 の顔は二つの半円で書かれ、右の線が首へ続く。重なりから、左の線が先に書かれたと推される（行全体は右から左へ書くのに、記号は左側から始まる。注23）。合字 D2+D21 では、首の右の線を筆を上げずに D21 まで延ばす。',
      'Regulski 2018, p. 250', 'When hieroglyphs are combined into a ligature, the brush strokes no longer correspond with individual hieroglyphs. The face of D2 is written with two half-circles, the right one continuing into the neck; the superimposition suggests the left stroke came first (so the sign starts on its left despite the right-to-left writing direction, n. 23). In the ligature D2+D21 the right stroke of the neck is extended down into D21 without lifting the brush.'),
     ('source', 'Regulski 2018, pp. 252, 255', 'wr（G36+D21）はこのパピルスに72回現れ、第2紙葉以降は大部分が合字で、二つの記号を別々に書くのは10例だけである。合字ではツバメの脚が一筆になり、その筆が一続きの動きで r に延びる。略した形では、体の下の線・脚・口の記号の大部分を、右上から始まる一つの動きで書く。',
      'Regulski 2018, pp. 252, 255', 'wr (G36+D21) occurs 72 times; from sheet 2 on it is mostly a ligature, and only ten spellings show the two signs separately. In the ligature the swallow’s legs are reduced to one stroke, which runs on into r in a single movement; in an abbreviated form the lower line of the body, the legs and most of the mouth sign are written in one movement starting from the top right.'),
     ('source', 'Polis 2020, p. 555', 'ヒエラティックでは方形の配置は必須ではなく、記号は合字に結びつき、合字の中では記号がはっきり分かれない。',
      'Polis 2020, p. 555', 'In hieratic, quadrat arrangement is not mandatory, and graphemes combine into ligatures within which the signs are not neatly individualised.'),
     ('source', 'Polis 2020, p. 551', '第18王朝には、牛の耳 F21 に一本の線を足して、sḏm「聞く」（線一本）と jdn「耳」（線二本）を見分けることがある。',
      'Polis 2020, p. 551', "In the Eighteenth Dynasty a stroke may be added to the bovine ear F21 to hint at sḏm 'hear' (one stroke) as against jdn 'ear' (two strokes)."),
    ])

    body = f'''
<p class="tag">{bi("探索・2026年11月29日", "Exploration · 29 Nov 2026")}</p>
<h1>{bi("ヒエラティックの筆：歩きの層はあるか", "Hieratic strokes: is there a walk layer?")}</h1>
<p class="lede">{bi(
 f"マインツの AKU-PAL は、ヒエラティックの記号を筆ごとの輪郭で写している。だから、記号がいくつの筆に分かれ、どの筆どうしが重なるかはデータにある。しかし筆の順を記す欄はない。順が読めるのは、輪郭表示で上に描かれる筆だけであり、それが紙の上の書いた順かどうかは記録されていない。ラフマンの導出に出る記号の模写{k}点では、{pc(ovl, k)}が重なる複数の輪郭で描かれ、輪郭表示のある{OV['multi']}点のうち{OV['orderFixedByOverlap']}点（{pc(OV['orderFixedByOverlap'], OV['multi'])}）で、重なりだけから筆の順がすべて決まる。ヒエラティックの歩きの層（WALK_stroke）は、記号の中では部分的に読める候補があるにとどまり（HYPOTHESIS）、一般には OPEN である。",
 f"AKU-PAL in Mainz draws hieratic signs as outlines of single strokes. So the data says how many strokes a sign is split into and which strokes overlap. It has no field for stroke order. An order can be read only from which stroke is painted on top in the outline view, and the records do not say whether that is the order of writing on the papyrus. Over {k} facsimiles of the signs in the Rahman derivations, {pc(ovl, k)} are drawn as several overlapping outlines; of the {OV['multi']} with an outline view, {OV['orderFixedByOverlap']} ({pc(OV['orderFixedByOverlap'], OV['multi'])}) have their whole stroke order fixed by the overlaps alone. A walk layer for hieratic (WALK_stroke) is therefore at most a partial candidate inside signs (HYPOTHESIS), and OPEN in general.")}</p>

<div class="flag">{bi("<b>2026年12月9日の追記（項目13）。</b>Allen 2002 の本を読んだ。字形表は記号ごとの筆順を印刷していない。p. 77 の一般的な規則（上から下へ、左から右へ）と比べると、Allen の模写の輪郭表示のファイル順はその向きに合うことが多いが、書いた順かどうかは OPEN のままである（<a href=\"#allen-print\">§8</a>）。", "<b>Update, 9 December 2026 (item 13).</b> Allen 2002 was read. His sign list prints no per-sign stroke order. Against his general rule on p. 77 (top to bottom, left to right), the outline-view file order of his facsimiles mostly runs the same way, but whether it is the order of writing stays OPEN (<a href=\"#allen-print\">§8</a>).")}</div>

<h2>{bi("1. AKU-PAL に何があるか", "1. What AKU-PAL holds")}</h2>
<ul>
<li>{bi(f"<b>規模</b>：字素（grapheme）{SRC['graphemesTotal']:,}、ヒエラトグラム（一つ一つの書かれた記号の模写）{SRC['hieratogramsTotal']:,}（API の一覧、2026年11月28日。データ更新日は2026年8月27日、ソフトウェア版1.5.0）。", f"<b>Size</b>: {SRC['graphemesTotal']:,} graphemes and {SRC['hieratogramsTotal']:,} hieratograms, i.e. facsimiles of single written signs (API list, 28 Nov 2026; data of 27 Aug 2026, software 1.5.0).")}</li>
<li>{bi("<b>模写の作り方</b>：AKU の模写は、記号全体の輪郭ではなく、記号を組み立てる個々の筆の輪郭を描く。ただし個々の筆が見分けられる場合に限る（Gülden 2018, p. 95）。輪郭の面は黒で塗り、筆の配置（Strichanordnung）を記録するときは、さらに白で塗った版を作る（p. 96）。作業手順の第一段は「輪郭、または一つの記号の筆の順（Einzelstrichfolge）の描き取り」である（p. 98）。手順の指針は準備中とされている（p. 95 注31）。", "<b>How the facsimiles are made</b>: AKU facsimiles draw the outline of each single stroke that makes up a sign instead of the outline of the whole sign, where the single strokes are recognisable (Gülden 2018, p. 95). The areas are filled black, and to document the stroke arrangement (Strichanordnung) a further version is filled white (p. 96). Step 1 of the workflow is “drawing the outline, or the single-stroke sequence (Einzelstrichfolge), of a sign” (p. 98). The guideline for this is described as in preparation (p. 95 n. 31).")}</li>
<li>{bi("<b>筆の順の表示</b>：版1.3（2023年11月23日）の変更点に「筆の順をベクトル画像で表示」とある（「Über AKU-PAL」）。いまの API では、これは一部の記録にある「輪郭」（Umriss）表示であり、同じ SVG の同じパスを同じ順で、薄い灰色の面と黒い輪郭で描く。あとのパスが前のパスの上に描かれる。", "<b>Showing stroke order</b>: the change list of version 1.3 (23 Nov 2023) has “display of stroke sequence as vector graphic” (“Über AKU-PAL”). In the API today this is the “outline” (Umriss) view offered on some records: the same SVG paths in the same order, drawn with a pale grey fill and black outlines, so a later path is painted over an earlier one.")}</li>
<li>{bi(f"<b>筆の順の欄はない</b>：抽出した{S['sampled']}点の記録にある詳細の欄は{len(S['detailKeys'])}種（文書、行、書く向き、保存状態、大きさ、年代、模写の種類、ライセンスなど）で、筆の数や順の欄はない。ライセンスは{S['sampled']}点すべて CC BY 4.0 である。", f"<b>No stroke-order field</b>: the {S['sampled']} sampled records carry {len(S['detailKeys'])} kinds of detail field (text, line, writing direction, preservation, size, dating, facsimile type, licence and so on), none for the number or order of strokes. All {S['sampled']} are licensed CC BY 4.0.")}</li>
</ul>

<h2>{bi("2. 測り方", "2. How it is measured")}</h2>
<ol>
<li>{bi(f"<a href=\"rahman\">ラフマン再読</a>の26件の導出に出る Gardiner 番号{len(codes) + len(no_g)}種のうち、AKU の標準の MdC 番号として現れる{len(codes)}種（字素{len(G)}。A19 は二つの字素）を取る。V31 は標準番号としては見つからない。", f"Of the {len(codes) + len(no_g)} Gardiner codes in the 26 derivations of the <a href=\"rahman\">Rahman re-read</a>, the {len(codes)} that occur as an AKU standard MdC code are used ({len(G)} graphemes; A19 has two). V31 is not found as a standard code.")}</li>
<li>{bi("字素ごとに、Georg Möller の字形表の再デジタル化（スキャンの輪郭で、筆の輪郭ではない）を除き、ヒエラトグラムを番号順に並べて等間隔に最大20点を抜き出す。", "For each grapheme, the retro-digitised plates of Georg Möller's palaeography (scan outlines, not stroke outlines) are left out; the remaining hieratograms are sorted by id and up to 20 are taken at even spacing.")}</li>
<li>{bi(f"各点の記録（/api/signs）と SVG を読み、模写の種類が「Digitalisat」で保存状態が「完全」のものだけを数える（{S['sampled']}点中{k}点。除いたのは、完全でないもの{dropped.get('not complete', 0)}、再デジタル化{dropped.get('retro-digitised', 0)}、ベクトルの模写がなく写真だけのもの{dropped.get('no vector facsimile', 0)}）。", f"Each record (/api/signs) and its SVG are read; only facsimiles of type “Digitalisat” with preservation “complete” are counted ({k} of {S['sampled']}; left out: {dropped.get('not complete', 0)} not complete, {dropped.get('retro-digitised', 0)} retro-digitised, {dropped.get('no vector facsimile', 0)} with a photograph but no vector facsimile).")}</li>
<li>{bi(f"SVG の &lt;path&gt; 一つを輪郭一つとし、面の形に直して、重なりの面積が小さいほうの輪郭の{D['method']['overlapMin']:.0%}以上なら「重なる」とする。", f"Each SVG &lt;path&gt; is one outline. It is turned into an area, and two outlines “overlap” if their shared area is at least {D['method']['overlapMin']:.0%} of the smaller one.")}</li>
</ol>
<p>{bi("計算は <code>tools/hieratic_strokes.py</code>（<code>--fetch</code> で一度に一件ずつ取得し、キャッシュする）、結果は <code>data/hieratic-strokes.json</code> にある。画像は保存していない。", "The script is <code>tools/hieratic_strokes.py</code> (<code>--fetch</code> downloads one request at a time and caches); the results are in <code>data/hieratic-strokes.json</code>. No image is stored.")}</p>

<h2>{bi("3. 筆の分かれ方", "3. How signs split into strokes")}</h2>
<p>{bi(
 f"採用した{k}点のうち、輪郭一つが{one}点（{pc(one, k)}）、輪郭が複数で重なりのあるものが{ovl}点（{pc(ovl, k)}）、複数で重なりのないものが{sep}点（{pc(sep, k)}）である。重なる輪郭の組は全部で{S['overlapPairsTotal']}組ある（観察）。輪郭一つは「一筆」か「筆が見分けられない」かのどちらかであり、データは両者を区別しない。",
 f"Of the {k} kept facsimiles, {one} ({pc(one, k)}) are one outline, {ovl} ({pc(ovl, k)}) are several outlines with some overlap, and {sep} ({pc(sep, k)}) several outlines with none. There are {S['overlapPairsTotal']} overlapping pairs in all (observation). One outline means either one stroke or strokes that could not be told apart; the data does not distinguish the two.")}</p>
{htable}
<p>{bi(
 f"分かれ方は模写した人によって大きく違う。たとえば Allen（ヘカナクト文書）の模写は重なりのある複数の輪郭が多く、Meeks の模写は輪郭一つが多い。つまりこの数は、書記の筆の数であると同時に、模写の方針の数でもある（観察）。",
 f"The split depends heavily on who drew the facsimile. Allen's (the Heqanakht papers) are mostly several overlapping outlines; Meeks's are mostly one outline. So these counts measure facsimile practice as much as the scribe's strokes (observation).")}</p>
{ctable}
<p>{bi(
 f"機能の小さな記号は一つの輪郭で描かれる。X1（t、女性形の語尾など）は{x1['kept']}点すべて、Z1（表語の線）は{z1['kept']}点すべてが輪郭一つであり、N35（n）は{n35['kept']}点中{n35['byClass'].get('one outline', 0)}点が輪郭一つである。重なる複数の輪郭は、絵の部分の多い記号（鳥・人・道具）に多い（観察）。",
 f"Small function signs are drawn as one outline: all {x1['kept']} of X1 (t, e.g. the feminine ending) and all {z1['kept']} of Z1 (the logogram stroke), and {n35['byClass'].get('one outline', 0)} of {n35['kept']} of N35 (n). Several overlapping outlines are common in signs with more pictorial parts (birds, people, implements) (observation).")}</p>

<h2>{bi("4. 輪郭表示から読める順", "4. The order that can be read from the outline view")}</h2>
<p>{bi(
 f"輪郭表示がある記録は、抽出した{S['sampled']}点のうち{OV['sampledWithView']}点、採用した{k}点のうち{OV['keptWithView']}点である。作成者は van der Moezel（{OV['byCreator'].get('Kyra van der Moezel', 0)}）と Allen（{OV['byCreator'].get('James P. Allen', 0)}）が大半を占める。{OV['keptWithView']}点はすべて輪郭が複数で、{OV['byClass'].get('several outlines, some overlapping', 0)}点に重なりがある。",
 f"The outline view is offered on {OV['sampledWithView']} of the {S['sampled']} sampled records and {OV['keptWithView']} of the {k} kept. Most are by van der Moezel ({OV['byCreator'].get('Kyra van der Moezel', 0)}) and Allen ({OV['byCreator'].get('James P. Allen', 0)}). All {OV['keptWithView']} have several outlines, and {OV['byClass'].get('several outlines, some overlapping', 0)} have overlaps.")}</p>
<p>{bi(
 f"この表示では、重なる二つの筆のうち、ファイルで後にある筆が上に見える。上の筆があとに書かれた筆だとすれば（HYPOTHESIS）、重なる組ごとに順が一つ決まる。{OV['multi']}点の筆は合わせて{OV['strokes']}本、筆の組は{OV['pairs']}組で、そのうち重なる組は{OV['overlappingPairs']}組（{pc(OV['overlappingPairs'], OV['pairs'])}）である。重なりだけで筆の順がすべて決まる（ファイル順で隣り合う筆がどれも重なる）のは{OV['orderFixedByOverlap']}点（{pc(OV['orderFixedByOverlap'], OV['multi'])}）で、二筆の記号では{two[1]}点中{two[0]}点、三筆では{three[1]}点中{three[0]}点、四筆以上では{four_up[1]}点中{four_up[0]}点である。残りの組の順は、表示の上でも見えない。",
 f"In this view, of two overlapping strokes the one later in the file is seen on top. If the stroke on top is the one written later (HYPOTHESIS), each overlapping pair fixes one order. The {OV['multi']} facsimiles have {OV['strokes']} strokes and {OV['pairs']} stroke pairs, of which {OV['overlappingPairs']} ({pc(OV['overlappingPairs'], OV['pairs'])}) overlap. The overlaps alone fix the whole stroke order (every two strokes adjacent in file order overlap) in {OV['orderFixedByOverlap']} ({pc(OV['orderFixedByOverlap'], OV['multi'])}): {two[0]} of {two[1]} two-stroke signs, {three[0]} of {three[1]} three-stroke signs, {four_up[0]} of {four_up[1]} with four or more. The order of the other pairs is not visible even in the view.")}</p>
<p>{bi(
 f"ファイル順の最初の筆と最後の筆の位置を比べると、最後の筆が下にあるのが{OV['lastBelowFirst']}点、上にあるのが{OV['lastAboveFirst']}点、右にあるのが{OV['lastRightOfFirst']}点、左にあるのが{OV['lastLeftOfFirst']}点である（観察）。ヒエラティックは右から左へ書くが、ファイル順は上から下、左から右へ進むことが多い。Regulski（2018, p. 250 注23）も D2 が左側から書き始められることを記すが、ここでのファイル順が書いた順なのか、模写する人の描いた順なのかは OPEN である。",
 f"Comparing the first and last stroke in file order, the last is lower in {OV['lastBelowFirst']} and higher in {OV['lastAboveFirst']}, to the right in {OV['lastRightOfFirst']} and to the left in {OV['lastLeftOfFirst']} (observation). Hieratic is written right to left, yet the file order more often runs top to bottom and left to right. Regulski (2018, p. 250 n. 23) also notes that D2 is begun on its left side; but whether the file order here is the order of writing or the order in which the facsimile was drawn is OPEN.")}</p>

<h2>{bi("5. 文献が筆の順について言うこと", "5. What the literature says about stroke order")}</h2>
{lit}
<p class="meta">{bi("パピルス Gardiner II は AKU-PAL に10点しかなく、D2・D21・G36 は含まれない。そのため Regulski の観察を AKU のデータで確かめることはできない。", "Papyrus Gardiner II has only ten hieratograms in AKU-PAL, none of them D2, D21 or G36, so Regulski's observations cannot be checked against the AKU data.")}</p>

<h2>{bi("6. 二層の導出にとっての意味", "6. What this means for the two-layer derivations")}</h2>
<div class="table-scroll"><table>
<tr><th>{bi("問い", "Question")}</th><th>{bi("答え", "Answer")}</th><th>{bi("ラベル", "Label")}</th></tr>
<tr><td>{bi("AKU-PAL に筆の数と重なりはあるか", "Does AKU-PAL record strokes and overlaps?")}</td><td>{bi(f"ある。ただし筆が見分けられる場合だけで、模写する人によって大きく違う（{k}点中{ovl + sep}点が複数の輪郭）。", f"Yes, where strokes are recognisable, and very unevenly by facsimilist ({ovl + sep} of {k} have several outlines).")}</td><td>{bi("出典（Gülden 2018, p. 95）・観察", "source (Gülden 2018, p. 95); observation")}</td></tr>
<tr><td>{bi("筆の順の欄はあるか", "Is there a stroke-order field?")}</td><td>{bi("ない。", "No.")}</td><td>{bi("観察", "observation")}</td></tr>
<tr><td>{bi("記号の中の歩き（WALK_stroke）は読めるか", "Can a walk inside a sign (WALK_stroke) be read?")}</td><td>{bi(f"輪郭表示の上の重なりからなら部分的に読める。{OV['multi']}点中{OV['orderFixedByOverlap']}点で順がすべて決まる。上に描かれた筆があとに書いた筆だという前提は記録されていない。", f"Partly, from the overlaps in the outline view; the whole order is fixed in {OV['orderFixedByOverlap']} of {OV['multi']}. That the stroke drawn on top was written later is not documented.")}</td><td>HYPOTHESIS</td></tr>
<tr><td>{bi("筆の歩きは層 A の葉の上の歩きになるか", "Is a stroke walk a walk over the leaves of layer A?")}</td><td>{bi("合字ではならない。一つの筆が二つの記号（たとえば補音 D21 とその主の記号）を通って描かれ、筆は個々の記号に対応しなくなる。", "Not in ligatures: one stroke runs through two signs (for example the complement D21 and its host), and strokes no longer correspond to single signs.")}</td><td>{bi("出典（Regulski 2018, pp. 250, 255）", "source (Regulski 2018, pp. 250, 255)")}</td></tr>
<tr><td>{bi("ヒエラティックに歩きの層はあるか", "Is there a walk layer for hieratic?")}</td><td>{bi("規格の意味での歩き（木の上の線形化、§4）としては OPEN。書くなら、層 A の葉の下に筆の層を置き、筆と葉を多対多でつなぐ必要がある。", "As a walk in the standard's sense (a linearization over the tree, §4): OPEN. Writing one would need a stroke layer below the leaves of layer A, with a many-to-many link between strokes and leaves.")}</td><td>OPEN</td></tr>
</table></div>
<p>{bi(
 f"ラフマンの導出で補音 D21 を含むのは d05（mri）・d07（Snfrw）・d10（nfrt）である。ヒエラティックでこれらの補音が主の記号と合字になるなら、層 B の CMPL の節点が、筆の層では一本の筆の中に入ることになる（HYPOTHESIS）。AKU-PAL の字素はほぼすべて単独の記号であり（標準の MdC 番号で二つ以上の記号を結ぶ字素は{SRC['compositeGraphemes']}、たとえば O6&amp;G36）、D2+D21 や G36+D21 のような補音との合字は字素として立てられていないので、この点はデータでは確かめられない（OPEN）。また d06・d18 の sḏm に出る F21 については、第18王朝に線一本を足して sḏm と jdn を見分ける例がある（Polis 2020, p. 551）。筆一本が読みを分ける例であり、層 B にどう書くかは OPEN である。",
 f"Among the Rahman derivations, the complement D21 occurs in d05 (mri), d07 (Snfrw) and d10 (nfrt). If such complements ligate with their host in hieratic, a CMPL node of layer B would fall inside a single stroke in the stroke layer (HYPOTHESIS). AKU-PAL's graphemes are almost all single signs ({SRC['compositeGraphemes']} graphemes whose standard MdC code joins two or more signs, e.g. O6&amp;G36) and complement ligatures such as D2+D21 or G36+D21 are not set up as graphemes, so the data cannot check this (OPEN). And for F21 in sḏm (d06, d18), Eighteenth-Dynasty scribes could add one stroke to tell sḏm from jdn (Polis 2020, p. 551): a single stroke that separates readings; how to write it in layer B is OPEN.")}</p>

<h2>{bi("7. 字素ごとの数", "7. Counts per grapheme")}</h2>
{gtable}
<p class="meta">{bi("「全例」は AKU-PAL のその字素のヒエラトグラムの数（Möller を含む）。「順が決まる」は、輪郭表示があり、重なりだけで筆の順がすべて決まる点の数。", "“all” is the number of hieratograms of the grapheme in AKU-PAL (Möller included). “order fixed” counts facsimiles with an outline view whose stroke order is fixed by overlaps alone.")}</p>

{allen_section(bi)}

<div class="flag spec">{bi(
 f"<strong>並行関係（グラントの承認待ち）。</strong>漢字では、KanjiVG が筆の一本一本に番号をつけており、筆順はデータそのものである。筆はおおむね部品の中に収まるので、筆順は部品の木の上の歩きとして書ける（<a href=\"{KANJI}walk-permutation\">書き順と歩き順</a>）。ヒエラティックでは、筆の分かれ方はデータにあるが順はなく、合字では筆が記号の境目をまたぐ。歩きの層の違いとして書けるが、文字の層の話であり、統語の主張ではない。",
 f"<strong>Parallel (for Grant to approve).</strong> In kanji, KanjiVG numbers every stroke, so stroke order is itself data, and since strokes mostly stay inside a component, stroke order can be written as a walk over the component tree (<a href=\"{KANJI}walk-permutation\">written order vs walk order</a>). In hieratic, the split into strokes is in the data but the order is not, and in ligatures a stroke crosses the boundary between signs. This can be written as a difference in the walk layer; it is about the writing layer and is not a syntactic claim.")}</div>

<h2>{bi("未決の問い", "Open questions")}</h2>
<ul>
<li>{bi("輪郭表示の重ね順は、模写した人が紙の上の重なりを写したものか。Gülden（2018, p. 95 注31）が準備中とする模写の指針が公開されれば決まる。2026年12月9日の時点で公開版は見つからない（<a href=\"#allen-print\">§8</a>）。", "Does the painting order in the outline view copy the superimposition on the papyrus? The facsimile guideline that Gülden (2018, p. 95 n. 31) describes as in preparation would decide it. As of 9 Dec 2026 no published version was found (<a href=\"#allen-print\">§8</a>).")}</li>
<li>{bi("ファイル順を、筆の順が文献に書かれている記号と突き合わせること。Allen 2002 の字形表は記号ごとの筆順を印刷しておらず、一般的な規則（p. 77）としか比べられない（<a href=\"#allen-print\">§8</a>）。筆順を番号や矢印で示す刊行物が要る。", "Check the file order against signs whose stroke order is stated in print. Allen 2002’s sign list prints no per-sign stroke order, so only his general rule (p. 77) can be compared (<a href=\"#allen-print\">§8</a>); a publication that numbers strokes or draws arrows is needed.")}</li>
<li>{bi("補音の合字が CMPL の節点を一本の筆に入れるかどうか（記号の組み合わせのデータが要る）。", "Whether complement ligatures put a CMPL node inside one stroke (needs data on sign groups).")}</li>
</ul>

<h2>{bi("主張しないこと", "What is not claimed")}</h2>
<div class="flag">{bi(
 "筆の順は書記の手の動きの記述であり、心理的な導出ではない。筆の層・層 A・層 B のどれについても、統語・Merge・X バー・θ役割の主張はしない。輪郭の数は模写の数であり、書記の筆の数と同じだとは言わない。",
 "Stroke order is a description of the scribe's hand, not a psychological derivation. Nothing about the stroke layer, layer A or layer B is claimed as syntax, Merge, X-bar or θ-roles. Outline counts are counts of facsimiles and are not claimed to equal the scribe's strokes.")}</div>
'''
    return body
