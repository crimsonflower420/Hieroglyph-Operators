"""Parallel box on /ptolemy (t141u, for Grant to approve): d20 layer A in X-bar notation, with the partial group
drawn at every intermediate node. HYPOTHESIS. Notation over graphic layout, not syntax. Figures from tools/d20_xbar.py.
Counts: /workspace/glyphs/xbar-check/REPORT.md (HieroJax corpus @ 0f75507)."""
import html, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
X = json.loads((ROOT / 'data/trees/d20x.json').read_text(encoding='utf8'))
FIGS = ['d20x-cart', 'd20x-q7', 'd20x-pt', 'd20x-lm']
CAPS = {'d20x-cart': ('並行（HYPOTHESIS）：X-bar で見るカルトゥーシュ全体', 'Parallel (HYPOTHESIS): the whole cartouche in X-bar notation'),
        'd20x-q7': ('並行（HYPOTHESIS）：X-bar で見る方形7 ꜥnḫ ḏt', 'Parallel (HYPOTHESIS): quadrat 7, ꜥnḫ ḏt, in X-bar notation'),
        'd20x-pt': ('並行（HYPOTHESIS）：X-bar で見る方形 p/t', 'Parallel (HYPOTHESIS): quadrat p/t in X-bar notation'),
        'd20x-lm': ('並行（HYPOTHESIS）：X-bar で見る方形 l/m', 'Parallel (HYPOTHESIS): quadrat l/m in X-bar notation')}

def svg(name, lang): return (ROOT / f'data/trees/{name}.{lang}.svg').read_text(encoding='utf8').strip()

def steps(bi, name, open_=False):
    li = lambda lang: ''.join(f'<li>{html.escape(s)}</li>' for s in X[name][lang]['steps'])
    return (f'<details class="xsteps"{" open" if open_ else ""}><summary>{bi("組み立ての順（図の番号）", "The merge steps (numbers in the figure)")}</summary>'
            f'<ol class="ja" lang="ja">{li("ja")}</ol><ol class="en" lang="en">{li("en")}</ol></details>')

def bracket(bi, name):
    b = lambda lang: f'<p class="tree-bracket {lang}" lang="{lang}" translate="no">{html.escape(X[name][lang]["bracket"])}</p>'
    return f'<details class="tree-alt"><summary>{bi("括弧表記", "Bracket notation")}</summary>{b("ja")}{b("en")}</details>'

def fig(bi, name, cap_ja, cap_en, extra='', full=False):
    from page_ptolemy import enlarge
    pair = (f'<span class="ja" lang="ja">{svg(name, "ja")}</span><span class="en" lang="en">{svg(name, "en")}</span>')
    return (f'<figure class="tree-figure xbar{extra}" id="fig-{name}"><div class="tree-scroll" role="region" tabindex="0" aria-labelledby="cap-{name}">{pair}</div>'
            f'<figcaption id="cap-{name}">{bi(cap_ja, cap_en)}{(" " + enlarge(bi, name)) if full else ""}</figcaption>'
            f'{steps(bi, name, name != "d20x-cart")}{bracket(bi, name)}</figure>')

ROWS = [
 ('射影', 'Projection',
  '主要部（演算子）が句全体の形を決める。', 'The head (the operator) fixes the shape of the whole group.',
  '形は演算子で決まらない。方形の幅÷高さの中央値は ⿱ 1.21（四分位 0.86–1.65）、⿰ 1.04（0.77–1.24）で重なる。親は娘のラベルではなく形に反応する：⿱ の中では単独の記号も ⿰ の組も横長（2.13・1.40）、⿰ の中ではどちらも縦長（0.57・0.84）。',
  'The shape is not fixed by the operator. Median width/height is 1.21 for ⿱ (IQR 0.86–1.65) and 1.04 for ⿰ (0.77–1.24): the ranges overlap. The parent responds to a daughter\'s shape, not its label: inside ⿱ single signs and ⿰-groups are both wide (2.13, 1.40), inside ⿰ both narrow (0.57, 0.84).',
  '平ら', 'flat'),
 ('選択', 'Selection',
  '主要部が娘の種類を選ぶ。', 'The head selects what its daughters may be.',
  '⿱ と ⿰：選ぶのは記号の形の側である。⿱ の娘は 51.2% が横長（単独の記号では 16.1%）。正方形に詰める一つの規則が演算子を 86.3% 当てる（多数派の基準 71.1%）。挿入：宿主は 1,450 例すべてで一つの記号であり、宿主が分かれば隅の不確かさは 1.849 → 0.517 ビットに下がる。98.8%（1,432）は宿主に許された隅である。',
  '⿱ and ⿰: the choosing runs from the signs\' shapes to the operator. 51.2% of ⿱ members are low and broad (16.1% of lone signs). One squareness rule predicts the operator 86.3% of the time (majority baseline 71.1%). Insertion: the host is a single sign in all 1,450 nodes, and knowing it cuts the corner uncertainty from 1.849 to 0.517 bits; 98.8% (1,432) of corners are ones the host licenses.',
  '⿱/⿰ は平ら。挿入は宿主が主要部', '⿱/⿰ flat; insertion headed by the host'),
 ('指定部と補部', 'Specifier vs complement',
  '二つの枠の一方が主要部に近く、より強く縛られる。', 'One slot is closer to the head and more tightly constrained.',
  '片寄りはある。二項の ⿱ では下が 4.95 ビット・上が 5.99、上位10の記号の占める割合は 68.2% 対 49.6%。⿰ では後ろが 5.07 対 5.66。ただし両方の演算子で同じ向きで、下・後ろに来るのは語末の要素である。挿入の二つの隅（80例）は順序のない組である。',
  'There is an asymmetry. Binary ⿱: bottom 4.95 bits vs top 5.99; top-10 share 68.2% vs 49.6%. ⿰: end slot 5.07 vs 5.66. But it runs the same way for both operators, and the bottom/end fillers are word-final elements. The two corners of an insertion (80 nodes) form an unordered set.',
  '弱く X-bar（語末で説明できる）', 'weakly X-bar (word endings explain it)'),
 ('X′ の段', 'An X′ level',
  'X⁰ と XP の間に構成素がある。', 'There is a constituent between X⁰ and XP.',
  '見つからない。「一つの項＋演算子」という単位が繰り返し現れたり、共有されたり、片側に広げられたりすることはない。',
  'None found. A unit "one argument + the operator" never recurs, is never shared, and is never extended on one side.',
  '平ら', 'flat'),
 ('二分岐', 'Binary branching',
  'すべての節は二つに分かれる。', 'Every node has two daughters.',
  '同じ向きの演算子が直接入れ子になる例は 0。3つ以上の娘を持つ節が 4,793 あり、二分すると見分けのつかない括り方が 67,655 生じる。X-bar の木は 128,142 節を要し、平らな木の 37,362 の 3.43 倍である。',
  'Same-direction operators never nest directly (0 cases). 4,793 nodes have 3 or more members, and binarising them creates 67,655 bracketings nothing can tell apart. X-bar needs 128,142 nodes against 37,362 flat (3.43×).',
  '平ら（n 項）', 'flat (n-ary)'),
]

def box(bi):
    rows = ''.join(f'<tr><td>{bi(a, b)}</td><td>{bi(c, d)}</td><td>{bi(e, f)}</td><td>{bi(g, h)}</td></tr>' for a, b, c, d, e, f, g, h in ROWS)
    op = lambda sym, ja, en: f'<li><span class="idc">{sym}</span> {bi(ja, en)}</li>'
    return f'''
<div class="flag spec wide" id="xbar">
<h3>{bi("並行（グラントの承認待ち）：X-bar で見る、カルトゥーシュの組み立て", "Parallel (for Grant to approve): X-bar view, watching the cartouche assemble")} <span class="badge hyp">HYPOTHESIS</span></h3>
<p>{bi(
 "図1と同じ層 A を、X-bar の記法で描き直す。ねらいは、記号が一つずつ合わさって方形になり、方形が行になり、行が輪に囲まれる過程を、途中の段ごとに見せることである。これは図の配置についての記法であって、統語ではない。図1（SETTLED）は変えない。",
 "This redraws the same layer A as Fig. 1 in X-bar notation. The aim is to show, step by step, how signs merge into quadrats, quadrats into a line, and the line into the ring. It is notation over graphic layout, not syntax. Fig. 1 (SETTLED) is unchanged.")}</p>

<h4>{bi("はじめに：ヒエログリフの読み方の最小限", "First: the least you need to read hieroglyphs")}</h4>
<ul class="primer">
<li>{bi("<b>記号</b>：一つの絵が一つの記号である。多くは音を表す（コブラ → ḏ、パン → t）。読まずに語の種類だけを示す記号もあり、決定詞という（ここでは「細長い土地」）。",
        "<b>Sign</b>: each picture is one sign. Most stand for sounds (cobra → ḏ, bread loaf → t). Some are not read aloud and only mark what kind of word it is: determinatives (here, the strip of land).")}</li>
<li>{bi("<b>方形</b>：記号は一列に並べず、見えない正方形の枠に二つ三つずつ詰めて書く。この枠を方形（quadrat）という。小さな記号は積み、細い記号は並べて、すき間を残さない。",
        "<b>Quadrat</b>: signs are not written in single file; two or three at a time are packed into an invisible square, the quadrat. Small flat signs are stacked, thin tall ones set side by side, so that no gaps are left.")}</li>
<li>{bi("<b>読む向き</b>：この石では右から左に読み、動物は行の始まりの方を向く。方形の中は上から下へ読む。ここの図は Unicode の符号表の向き（左向き）で描くので、木の左が行の始まりである。",
        "<b>Reading direction</b>: on this stone you read right to left, and animals face the start of the line. Inside a quadrat you read top to bottom. The figures here use the Unicode code-chart orientation (facing left), so the left of a tree is the start of the line.")}</li>
<li>{bi("<b>組み方（演算子）</b>：", "<b>The ways of joining (operators)</b>:")}<ul>
{op("⿱", "上に載せる。上のものから読む。", "put one on top of the other; read the top one first.")}
{op("⿰", "横に並べる。行の始まりに近い方から読む。", "set side by side; read the one nearer the line start first.")}
{op("I10P", "差し込み：大きな記号の下の空いた隅に、小さな記号を入れる。ここではコブラの頭の下と胴の下。", "insertion: tuck small signs into the empty corners under a big sign; here under the cobra's head and under its body.")}
{op("⿴", "囲む：カルトゥーシュの輪が王の名を囲む。", "enclose: the cartouche ring goes round a king's name.")}
{op("L", "方形を行に並べる（LINE。図では L と略す）。", "line the quadrats up into a row (LINE, shortened to L in the figures).")}
</ul></li>
<li>{bi("<b>X-bar の読み方</b>：演算子を主要部 X⁰ とし、点線の箱は書かれない主要部である（中は組み方の記号、漢字のサイトと同じ）。主要部はまず一つの項（補部）と合わさって X′ になり、次にもう一つの項（指定部）と合わさって XP になる。各節の下の小さな絵が、そこまでにできた部分であり、点線の四角はまだ空いている場所である。丸の番号が組み立ての順で、図の下に一文ずつ説明がある。葉の下には、絵の名と音を「コブラ → ḏ」の形で書く。",
        "<b>Reading X-bar</b>: each operator is a head X⁰; a dashed box is a head that is not written (the joining mark is inside it, as on the kanji site). The head first merges with one argument (the complement) to make X′, then with another (the specifier) to make XP. The small picture under each node is the part built so far; a dashed square is a place still empty. The circled numbers give the order of building, with one sentence each below the figure. Under each leaf is the picture's name and its sound, as in 'cobra → ḏ'.")}</li>
</ul>

{fig(bi, "d20x-cart", "図1x カルトゥーシュ全体を X-bar で（方形は完成した姿で示す。中の組み立ては図1y–1z）。輪 Frame が指定部、行 LP が補部、書かれない ⿴ が主要部である。HYPOTHESIS。", "Fig. 1x The whole cartouche in X-bar notation (quadrats shown finished; their insides are in Figs. 1y–1z). The ring (Frame) is the specifier, the line LP the complement, an unwritten ⿴ the head. HYPOTHESIS.", " wide", True)}
<p class="note">{bi(
 "行（12の方形）と、3つ以上の娘を持つ組は、表示のために二分した（前半を指定部、後半を補部とし、半分ずつに割る）。二分の順は表示の選択であり、データは何も決めない。コーパスでは 3つ以上の娘を持つ節が 4,793 あり、二分すると見分けのつかない括り方が 67,655 生じる。",
 "The line (12 quadrats) and any group with 3 or more members are binarised for display (front half as specifier, back half as complement, split in halves). The order of binarisation is a display choice; the data decide nothing. In the corpus 4,793 nodes have 3 or more members, and binarising them creates 67,655 bracketings that nothing can tell apart.")}</p>

<h4>{bi("方形の中を拡大する", "Close-ups of three quadrats")}</h4>
{fig(bi, "d20x-q7", "図1y 方形7 ꜥnḫ ḏt「永遠に生きる」。差し込みは主要部のある唯一の組み方なので、ここではコブラ I10 を書かれた主要部とする（宿主が主要部の読み）。石ではアンクがコブラの頭の下、t と土地が胴の下にある。二つの隅のどちらを補部とするかは表示の選択である（コーパスの二つの隅の80例は順序のない組）。図1と主データは ⿱ のままである。HYPOTHESIS。", "Fig. 1y Quadrat 7, ꜥnḫ ḏt 'living forever'. Insertion is the one way of joining that has a head, so here the cobra I10 is a written head (the host-headed reading). On the stone the ankh sits under the cobra's head and t over land under its body. Which corner counts as the complement is a display choice (the 80 two-corner nodes in the corpus form unordered sets). Fig. 1 and the main data keep ⿱. HYPOTHESIS.", " wide", True)}
<div class="tree-row pair">
{fig(bi, "d20x-pt", "図1z 方形1と8 p/t：腰掛け p の下にパン t。HYPOTHESIS。", "Fig. 1z Quadrats 1 and 8, p/t: the bread loaf t under the stool p. HYPOTHESIS.")}
{fig(bi, "d20x-lm", "図1z′ 方形3 l/m：伏せたライオン l の下に平たい記号 m。HYPOTHESIS。", "Fig. 1z′ Quadrat 3, l/m: the flat sign m under the lying lion l. HYPOTHESIS.")}
</div>

<h4>{bi("コーパスはどちらを支持するか", "What the corpus favours")}</h4>
<p>{bi(
 "X-bar の見方は読みやすいが、データの上では ⿱ と ⿰ には平らな n 項の木の方が合う。主要部があるのは差し込み（宿主の記号が主要部）だけで、輪は印の付いた項である。下の数は HieroJax のコーパス（Nederhof、122テキスト、72,683群、演算子の節 37,362）から数えた。",
 "The X-bar view is easier to read, but on the data flat n-ary trees fit ⿱ and ⿰ better. Only insertion is headed (by the host sign), and the ring is a marked argument. The counts below are from the HieroJax corpus (Nederhof; 122 texts, 72,683 groups, 37,362 operator nodes).")}</p>
<div class="table-scroll"><table class="sem diag"><tr><th>{bi("診断", "Diagnostic")}</th><th>{bi("X-bar の予測", "X-bar predicts")}</th><th>{bi("コーパス", "Corpus")}</th><th>{bi("支持", "Favours")}</th></tr>{rows}</table></div>
<p>{bi(
 "出典：<span class=\"cite\">Sproat 2000, §2.1, pp. 35–36</span>（同じ向きの連結は結合的）；<span class=\"cite\">Nederhof, Polis &amp; Rosmorduc 2023, §4</span>（群の大きさは全員から決まる）；<span class=\"cite\">Unicode 17.0, §11.4.3</span>（宿主は「容器」）；<span class=\"cite\">Gardiner 1957, §16, p. 25</span>（すき間を残さない）。",
 "Sources: <span class=\"cite\">Sproat 2000, §2.1, pp. 35–36</span> (catenation in one direction is associative); <span class=\"cite\">Nederhof, Polis &amp; Rosmorduc 2023, §4</span> (a group's size depends on all its members); <span class=\"cite\">Unicode 17.0, §11.4.3</span> (the host is the 'container'); <span class=\"cite\">Gardiner 1957, §16, p. 25</span> (no unsightly gaps).")}</p>
<p><b>{bi("図の配置についての記法であって、統語ではない。", "Notation over graphic layout, not syntax.")}</b> {bi("この囲みは HYPOTHESIS のままである。", "This box stays HYPOTHESIS.")}</p>
</div>'''

def figure_pages(bi):
    from page_ptolemy import svgfile
    out = []
    back = lambda name: f'<p class="meta"><a href="ptolemy#fig-{name}">{bi("← d20 石で読む に戻る", "← Back to d20 on the stone")}</a></p>'
    for name in ['d20x-cart', 'd20x-q7']:
        j, e = CAPS[name]
        pair = f'<span class="ja" lang="ja">{svg(name, "ja")}</span><span class="en" lang="en">{svg(name, "en")}</span>'
        body = (f'<div class="study figpage">{back(name)}<h1>{bi("d20 " + j, "d20 " + e)}</h1>'
                f'<figure class="tree-figure full xbar" id="fig-{name}"><div class="tree-scroll" role="region" tabindex="0" aria-label="{html.escape(e)}">{pair}</div>'
                f'{steps(bi, name, True)}{bracket(bi, name)}</figure></div>')
        out.append((f'fig-{name}', 'd20 ' + j, 'd20 ' + e, body))
    return out
