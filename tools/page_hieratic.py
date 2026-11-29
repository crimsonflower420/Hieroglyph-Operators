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

<div class="flag spec">{bi(
 f"<strong>並行関係（グラントの承認待ち）。</strong>漢字では、KanjiVG が筆の一本一本に番号をつけており、筆順はデータそのものである。筆はおおむね部品の中に収まるので、筆順は部品の木の上の歩きとして書ける（<a href=\"{KANJI}walk-permutation\">書き順と歩き順</a>）。ヒエラティックでは、筆の分かれ方はデータにあるが順はなく、合字では筆が記号の境目をまたぐ。歩きの層の違いとして書けるが、文字の層の話であり、統語の主張ではない。",
 f"<strong>Parallel (for Grant to approve).</strong> In kanji, KanjiVG numbers every stroke, so stroke order is itself data, and since strokes mostly stay inside a component, stroke order can be written as a walk over the component tree (<a href=\"{KANJI}walk-permutation\">written order vs walk order</a>). In hieratic, the split into strokes is in the data but the order is not, and in ligatures a stroke crosses the boundary between signs. This can be written as a difference in the walk layer; it is about the writing layer and is not a syntactic claim.")}</div>

<h2>{bi("未決の問い", "Open questions")}</h2>
<ul>
<li>{bi("輪郭表示の重ね順は、模写した人が紙の上の重なりを写したものか。Gülden（2018, p. 95 注31）が準備中とする模写の指針が公開されれば決まる。", "Does the painting order in the outline view copy the superimposition on the papyrus? The facsimile guideline that Gülden (2018, p. 95 n. 31) describes as in preparation would decide it.")}</li>
<li>{bi("ファイル順を、筆の順が文献に書かれている記号（Allen 2002 の字形表など）と突き合わせること。", "Check the file order against signs whose stroke order is stated in print (e.g. the sign list of Allen 2002).")}</li>
<li>{bi("補音の合字が CMPL の節点を一本の筆に入れるかどうか（記号の組み合わせのデータが要る）。", "Whether complement ligatures put a CMPL node inside one stroke (needs data on sign groups).")}</li>
</ul>

<h2>{bi("主張しないこと", "What is not claimed")}</h2>
<div class="flag">{bi(
 "筆の順は書記の手の動きの記述であり、心理的な導出ではない。筆の層・層 A・層 B のどれについても、統語・Merge・X バー・θ役割の主張はしない。輪郭の数は模写の数であり、書記の筆の数と同じだとは言わない。",
 "Stroke order is a description of the scribe's hand, not a psychological derivation. Nothing about the stroke layer, layer A or layer B is claimed as syntax, Merge, X-bar or θ-roles. Outline counts are counts of facsimiles and are not claimed to equal the scribe's strokes.")}</div>
'''
    return body
