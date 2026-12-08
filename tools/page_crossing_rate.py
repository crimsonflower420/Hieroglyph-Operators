"""Page 'crossing-rate' (backlog item 17: why the crossing rate differs between stelae). Imported by build_pages.py;
numbers from data/crossing-rate.json (tools/crossing_rate.py)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'data/crossing-rate.json', encoding='utf8'))
M, MW, MO = D['model'], D['modelWord'], D['modelOpenAsInside']
ORDER = D['order']
NAMES = {k: 'EA ' + k[2:] for k in ORDER}
TYPES = [('content', '内容語', 'content word'), ('function', '機能語', 'function word'), ('name', '名', 'name'),
         ('title', '称号・形容辞', 'title / epithet'), ('formula', '供物定型', 'offering formula'), ('other', 'その他', 'other')]

SOURCES = [
 ('Thesaurus Linguae Aegyptiae (TLA) word division of the seven stelae (texts as on the Quadrat and word boundaries and Crossing rate pages), read from the AES copy: Schweitzer, S. D. AES – Ancient Egyptian Sentences, files/aes/_aes_sawlit.json at commit 35276d25 (CC BY-SA 4.0). Fields used for word type: <code>pos</code> of each token, and <code>lemmaID</code> 111510 (ḥtp-ḏi̯-nswt) and 850238 (pr.t-ḫrw) for the offering formula.', 'https://github.com/simondschweitzer/aes/tree/35276d2527cca1a055e31ed5f6683e777717170f'),
 ('Nederhof, M.-J. HieroJax, Unicode encodings of BM EA 581, 162, 614, 567, 562, 101 and 574, commit da318801 (GPL-3.0): the quadrats and their sizes.', 'https://github.com/nederhof/hierojax/tree/da318801e00b10b4b5c5ec8d9cc6f8fddcc9eb5a'),
 ('Our count: tools/crossing_rate.py → data/crossing-rate.json (logistic regression and permutation tests, seed 20261208, 2,000 permutations).', 'crossing'),
]


def pc(a, b=None):
    if b is None: return f'{100 * a:.0f}%'
    return f'{100 * a / b:.0f}%' if b else '—'


def fp(p):
    if p <= 1 / (M['perms'] + 1) + 1e-12: return f'≤ {p:.4f}'
    return f'{p:.4f}' if p < 0.001 else f'{p:.3f}' if p < 0.01 else f'{p:.2f}'


def rng(d): v = [d[k] for k in ORDER]; return min(v), max(v)


def pages(bi):
    P = D['perStela']; PO = D['pooled']; dv = M['deviance']
    raw = {k: M['raw'][k][0] / M['raw'][k][1] for k in ORDER}
    rlo, rhi = rng(raw); slo, shi = rng(M['standardised']); zlo, zhi = rng(M['sizeStandardised'])
    lo_k = min(ORDER, key=lambda k: raw[k]); hi_k = max(ORDER, key=lambda k: raw[k])
    shrink = 1 - dv['D_S|C'] / dv['D_S']
    rows = ''.join(
        f'<tr><td>{NAMES[k]}</td><td class="num">{P[k]["quadrats"]}</td><td class="num">{P[k]["across"]}</td><td class="num">{pc(raw[k])}</td>'
        f'<td class="num">{P[k]["meanSize"]:.2f}</td><td class="num">{pc(P[k]["share3plus"])}</td><td class="num">{pc(P[k]["fwShare"])}</td>'
        f'<td class="num">{pc(P[k]["typeShare"]["name"] + P[k]["typeShare"]["title"])}</td>'
        f'<td class="num">{pc(M["sizeStandardised"][k])}</td><td class="num">{pc(M["standardised"][k])}</td></tr>' for k in ORDER)
    t1 = (f'<div class="table-scroll"><table><tr><th>{bi("石碑", "Stela")}</th><th class="num">{bi("方形", "quadrats")}</th><th class="num">{bi("またぐ", "across")}</th>'
          f'<th class="num">{bi("そのままの割合", "raw rate")}</th><th class="num">{bi("平均の記号数", "mean signs")}</th><th class="num">{bi("3記号以上", "3+ signs")}</th>'
          f'<th class="num">{bi("機能語の割合（要素）", "function-word share (tokens)")}</th><th class="num">{bi("名・称号が主の方形", "name / title anchors")}</th>'
          f'<th class="num">{bi("大きさで標準化", "size-standardised")}</th><th class="num">{bi("三つで標準化", "standardised (all three)")}</th></tr>{rows}</table></div>')
    srow = ''.join(f'<tr><td>{b}</td><td class="num">{a} / {n}</td><td class="num">{pc(a, n)}</td></tr>' for b, (a, n) in PO['bySize'].items())
    t2a = (f'<div class="table-scroll"><table><tr><th>{bi("方形の記号数", "signs in the quadrat")}</th><th class="num">{bi("またぐ／全体", "across / all")}</th><th class="num">{bi("割合", "share")}</th></tr>{srow}</table></div>')
    trow = ''.join(f'<tr><td>{bi(j, e)}</td><td class="num">{PO["byType"][t][0]} / {PO["byType"][t][1]}</td><td class="num">{pc(*PO["byType"][t])}</td></tr>' for t, j, e in TYPES)
    t2b = (f'<div class="table-scroll"><table><tr><th>{bi("主の語の種類（TLA の pos）", "anchor word type (TLA pos)")}</th><th class="num">{bi("またぐ／全体", "across / all")}</th><th class="num">{bi("割合", "share")}</th></tr>{trow}</table></div>')
    brow = ''.join(f'<tr><td>{NAMES[k]}</td>' + ''.join(f'<td class="num">{M["bySize"][k][b][0]} / {M["bySize"][k][b][1]} ({pc(*M["bySize"][k][b])})</td>' for b in ('2', '3', '4+')) + '</tr>' for k in ORDER)
    t3 = (f'<div class="table-scroll"><table><tr><th>{bi("石碑", "Stela")}</th><th class="num">{bi("2記号", "2 signs")}</th><th class="num">{bi("3記号", "3 signs")}</th><th class="num">{bi("4記号以上", "4+ signs")}</th></tr>{brow}</table></div>')
    X = dv['D_S|x']
    def drow(j, e, d, p=''): return f'<tr><td>{bi(j, e)}</td><td class="num">{d:.1f}</td><td class="num">{p}</td></tr>'
    t4 = (f'<div class="table-scroll"><table><tr><th>{bi("石碑の差（逸脱度、自由度6）", "stela difference (deviance, 6 df)")}</th><th class="num">{bi("逸脱度", "deviance")}</th><th class="num">{bi("並べ替え p（行単位）", "permutation p (by line)")}</th></tr>'
          + drow('何も揃えない', 'nothing controlled', dv['D_S'], fp(dv['p_S']))
          + drow('大きさを揃えた後', 'after size', X['size']) + drow('語の種類を揃えた後', 'after word type', X['type'])
          + drow('行の機能語の割合を揃えた後', 'after line function-word share', X['fw']) + drow('大きさ＋語の種類の後', 'after size + word type', X['size+type'])
          + drow('三つすべてを揃えた後', 'after all three', dv['D_S|C'], fp(dv['p_S|C'])) + '</table></div>')
    W = M['within']
    wl = [('size', '方形の大きさ', 'quadrat size'), ('type', '主の語の種類', 'anchor word type'), ('fw', '行の機能語の割合', 'line function-word share')]
    t5 = (f'<div class="table-scroll"><table><tr><th>{bi("石碑を揃えたうえでの予測子", "predictor, given the stela")}</th><th class="num">{bi("逸脱度の減り", "deviance drop")}</th><th class="num">{bi("並べ替え p（石碑の中）", "permutation p (within stela)")}</th></tr>'
          + ''.join(f'<tr><td>{bi(j, e)}</td><td class="num">{W[k]["deviance"]:.1f}</td><td class="num">{fp(W[k]["p"])}</td></tr>' for k, j, e in wl) + '</table></div>')
    A = D['acrossStelae']
    al = [('meanSize', '平均の記号数', 'mean signs per quadrat'), ('share3plus', '3記号以上の方形の割合', 'share of 3+-sign quadrats'),
          ('fwShare', '機能語の割合（要素）', 'function-word share (tokens)'), ('nameTitleShare', '名・称号が主の方形の割合', 'share of name / title anchors'),
          ('functionAnchorShare', '機能語が主の方形の割合', 'share of function-word anchors')]
    t6 = (f'<div class="table-scroll"><table><tr><th>{bi("石碑ごとの値（7点）", "stela value (7 points)")}</th><th class="num">{bi("スピアマンの ρ", "Spearman ρ")}</th><th class="num">{bi("厳密 p（5,040通り）", "exact p (5,040 orders)")}</th></tr>'
          + ''.join(f'<tr><td>{bi(j, e)}</td><td class="num">{A[k]["rho"]:+.2f}</td><td class="num">{fp(A[k]["p"])}</td></tr>' for k, j, e in al) + '</table></div>')
    def rrow(j, e, m):
        d = m['deviance']; r = {k: m['raw'][k][0] / m['raw'][k][1] for k in ORDER}; a, b = rng(r); c, e2 = rng(m['standardised'])
        return (f'<tr><td>{bi(j, e)}</td><td class="num">{pc(a)}–{pc(b)}</td><td class="num">{pc(c)}–{pc(e2)}</td><td class="num">{d["D_S"]:.1f} (p {fp(d["p_S"])})</td>'
                f'<td class="num">{d["D_S|C"]:.1f} (p {fp(d["p_S|C"])})</td></tr>')
    t7 = (f'<div class="table-scroll"><table><tr><th>{bi("数え方", "counting")}</th><th class="num">{bi("そのままの幅", "raw range")}</th><th class="num">{bi("標準化後の幅", "standardised range")}</th>'
          f'<th class="num">{bi("石碑の逸脱度", "stela deviance")}</th><th class="num">{bi("三つを揃えた後", "after all three")}</th></tr>'
          + rrow('要素（TLA のトークン）', 'token (TLA token)', M) + rrow('語＋接尾代名詞', 'word + suffix pronoun', MW) + rrow('OPEN を一語の中と数える', 'OPEN counted as inside', MO) + '</table></div>')
    hf, nf = PO['hasFw'], PO['noFw']
    TS = D['tokenSigns']
    f1 = TS['function']['dist'].get('1', 0)
    c = M['coefC_S']
    mw = {k: MW['raw'][k][0] / MW['raw'][k][1] for k in ORDER}; mwlo, mwhi = rng(mw); mslo, mshi = rng(MW['standardised'])
    p162 = P['ea162']; b162 = M['bySize']['ea162']['2']
    top2 = sorted(ORDER, key=lambda k: -M['standardised'][k])[:2]

    return f'''
<p class="tag">{bi("探索・2026年12月8日", "Exploration · 8 Dec 2026")}</p>
<h1>{bi("またぐ割合はなぜ石碑で違うか", "Why the crossing rate differs between stelae")}</h1>
<p class="meta">{bi("バックログ17。更新：2026年12月8日。", "Backlog item 17. Updated 8 December 2026.")}</p>
<p>{bi(
 f"<a href=\"crossing\">またぐ割合</a>のページでは、方形が二つ以上の語の記号を収める割合が、同じ石碑の行と列ではほとんど変わらないのに、石碑の間では{pc(rlo)}（{NAMES[lo_k]}）から{pc(rhi)}（{NAMES[hi_k]}）まで開くことを見た。ここでは、その開きを方形ごとに三つの予測子で説明できるかを調べる。方形の大きさ（記号の数）、方形の主の語の種類（TLA の品詞欄）、そして周りの行で短い機能語が占める割合である。",
 f"The <a href=\"crossing\">crossing-rate</a> page found that the share of quadrats holding signs of two or more words hardly changes between the rows and columns of one stela, yet runs from {pc(rlo)} ({NAMES[lo_k]}) to {pc(rhi)} ({NAMES[hi_k]}) between stelae. Here we test, quadrat by quadrat, whether three predictors account for that spread: quadrat size (number of signs), the word type of the quadrat's main word (from the TLA part-of-speech field), and the share of short function words in the surrounding line.")}</p>
<div class="flag">{bi(
 f"<strong>結論。</strong>石碑の差の大部分は、方形の大きさと語の種類で説明できる。三つの予測子を揃えると、石碑ごとの割合の幅は{pc(rlo)}〜{pc(rhi)}から{pc(slo)}〜{pc(shi)}に縮み、石碑の逸脱度は{dv['D_S']:.1f}から{dv['D_S|C']:.1f}に下がる（{pc(shrink)}減。行を単位とする並べ替えで p は{fp(dv['p_S'])}から{fp(dv['p_S|C'])}へ）。残る差は行ごとの揺れと区別しにくいが、消えたとまでは言えない。いちばん大きく効くのは大きさで、2記号の方形は{pc(*PO['bySize']['2'])}、4記号の方形は{pc(*PO['bySize']['4'])}がまたぐ。",
 f"<strong>Finding.</strong> Most of the difference between stelae is accounted for by quadrat size and word type. With the three predictors controlled, the range of stela rates shrinks from {pc(rlo)}–{pc(rhi)} to {pc(slo)}–{pc(shi)}, and the stela deviance falls from {dv['D_S']:.1f} to {dv['D_S|C']:.1f} ({pc(shrink)} less; permutation p by line from {fp(dv['p_S'])} to {fp(dv['p_S|C'])}). What remains is hard to tell apart from line-to-line variation, but it cannot be said to have gone. Size matters most: {pc(*PO['bySize']['2'])} of 2-sign quadrats cross, against {pc(*PO['bySize']['4'])} of 4-sign quadrats.")}</div>

<h2>{bi("1. データと方法", "1. Data and method")}</h2>
<p>{bi(
 "方形と、記号から語への割り当ては、前のページと同じコードで計算し直した（EA 581・162 は tools/quadrat_word_align.py、ほかの五つは tools/boundaries_more.py。記号の一致が60%に満たない行は除く）。またぐ・一語の中・OPEN の数は、保存されている data/quadrat-word.json と data/boundaries-more.json に一致することをスクリプトで確かめている。OPEN の方形は除く。方形とは、Nederhof の符号化で演算子の節をもつ群であり、記号は必ず2個以上ある。",
 "The quadrats and the assignment of signs to words were recomputed with the code of the earlier pages (EA 581 and 162: tools/quadrat_word_align.py; the other five: tools/boundaries_more.py, lines with under 60% exact matches left out). The script checks that its across / inside / OPEN counts equal the stored data/quadrat-word.json and data/boundaries-more.json. OPEN quadrats are left out. A quadrat is a group with an operator node in Nederhof's encoding, so it always holds two or more signs.")}</p>
<ul>
<li>{bi("<b>大きさ</b>：方形の記号の数（2・3・4・5以上）。", "<b>Size</b>: number of signs in the quadrat (2, 3, 4, 5+).")}</li>
<li>{bi("<b>語の種類</b>：方形の記号を最も多く持つ TLA の要素（同数なら符号化の順で最初の記号の要素）を「主の語」とし、その <code>pos</code> 欄だけで分けた。entity_name は名、epitheton_title は称号・形容辞（TLA の下位欄 epitheton は title・epith_god・epith_king）、preposition・pronoun・particle は機能語、substantive・verb・adjective・adverb・numeral・interjection は内容語、unknown と空欄はその他。ただし <code>lemmaID</code> 111510（ḥtp-ḏi̯-nswt）と 850238（pr.t-ḫrw）は供物定型とした。この二つが、これらの本文にある供物定型の見出し語である。", "<b>Word type</b>: the TLA token that owns most of the quadrat's signs (on a tie, the token of the first sign in the encoding's order) is the quadrat's “anchor”, typed from its <code>pos</code> field alone: entity_name = name; epitheton_title = title / epithet (TLA sub-field epitheton: title, epith_god, epith_king); preposition, pronoun, particle = function word; substantive, verb, adjective, adverb, numeral, interjection = content word; unknown or empty = other. The exception is <code>lemmaID</code> 111510 (ḥtp-ḏi̯-nswt) and 850238 (pr.t-ḫrw), typed offering formula; these are the two offering-formula lemmas in these texts.")}</li>
<li>{bi(f"<b>機能語の割合</b>：方形のある行に対応する TLA の要素（記号のあるもの）のうち、機能語の割合。方形自身の分類ではなく、周りの本文の性質である。機能語は短い。{TS['function']['n']}個のうち{f1}個が1記号で、中央値は{TS['function']['median']}記号（ほかの要素は{TS['other']['median']}記号）である。", f"<b>Function-word share</b>: among the TLA tokens (with signs) of the quadrat's line, the share that are function words. It is a property of the surrounding text, not of the quadrat's own class. Function words are short: {f1} of {TS['function']['n']} have one sign, median {TS['function']['median']} sign (other tokens: median {TS['other']['median']}).")}</li>
</ul>
<p>{bi(
 f"モデルは最尤のロジスティック回帰である（numpy による IRLS、罰則なし）。石碑だけのモデルと、三つの予測子のモデルに石碑を足したモデルを比べ、石碑の逸脱度（自由度6）を出す。p 値は石碑の名を行ごとに並べ替えて求めた（行の方形はまとめて動き、予測子は方形に残る。同じ行の方形は独立でないため、方形ではなく行を単位とする）。乱数の種は20261208、並べ替えは2,000回、使った方形は{M['n']}個、行は{M['lines']}本である。標準化した割合は、全石碑の方形をまとめ、石碑をその石碑に置き換えたときの予測確率の平均である。",
 f"The model is a maximum-likelihood logistic regression (IRLS in numpy, no penalty). A stela-only model and a model with the three predictors plus stela are compared to give the stela deviance (6 df). p values come from permuting the stela names over whole lines (a line's quadrats move together and the predictors stay with the quadrats; quadrats of one line are not independent, so lines, not quadrats, are the units). Seed 20261208, 2,000 permutations, {M['n']} quadrats in {M['lines']} lines. A standardised rate is the mean predicted probability over all pooled quadrats with the stela set to that stela.")}</p>

<h2>{bi("2. 方形ごとに見た三つの予測子", "2. The three predictors, quadrat by quadrat")}</h2>
{t2a}
{t2b}
<p>{bi(
 f"大きいほどまたぐ。主の語が名か称号の方形はめったにまたがない（名{pc(*PO['byType']['name'])}、称号{pc(*PO['byType']['title'])}）。名や称号は一つの語として方形を満たすことが多い。主の語が機能語の方形は{pc(*PO['byType']['function'])}がまたぐ。供物定型は{PO['byType']['formula'][1]}個しかなく判断できない。機能語の記号を一つでも含む方形は{hf[0]} / {hf[1]}（{pc(*hf)}）がまたぎ、含まない方形は{nf[0]} / {nf[1]}（{pc(*nf)}）である。ただし、またぐ方形は定義上二つの語を含むので、この対比は一部が定義そのものであり、予測子には使わない。",
 f"Larger quadrats cross more. Quadrats whose anchor is a name or a title rarely cross (names {pc(*PO['byType']['name'])}, titles {pc(*PO['byType']['title'])}); a name or title often fills a quadrat as one word. Quadrats anchored on a function word cross in {pc(*PO['byType']['function'])} of cases. The offering formula has only {PO['byType']['formula'][1]} quadrats, too few to judge. Quadrats holding any sign of a function word cross in {hf[0]} / {hf[1]} ({pc(*hf)}), others in {nf[0]} / {nf[1]} ({pc(*nf)}). But a crossing quadrat holds two words by definition, so this contrast is partly the definition itself and is not used as a predictor.")}</p>

<h2>{bi("3. 石碑ごと", "3. Stela by stela")}</h2>
{t1}
<p>{bi(
 f"{NAMES['ea162']} の割合が低いのは、主に方形の作りによる。方形{p162['quadrats']}個のうち2記号のものが{b162[1]}個（{pc(b162[1], p162['quadrats'])}）で、名・称号が主の方形が{pc(p162['typeShare']['name'] + p162['typeShare']['title'])}ある。大きさを揃えるだけで{pc(raw['ea162'])}は{pc(M['sizeStandardised']['ea162'])}になる。逆に {NAMES['ea614']} は3記号以上の方形が{pc(P['ea614']['share3plus'])}で、名・称号が主の方形は{pc(P['ea614']['typeShare']['name'] + P['ea614']['typeShare']['title'])}（{NAMES['ea162']} は{pc(p162['typeShare']['name'] + p162['typeShare']['title'])}）である。大きさで標準化した幅は{pc(zlo)}〜{pc(zhi)}、三つで標準化した幅は{pc(slo)}〜{pc(shi)}である。",
 f"{NAMES['ea162']}'s low rate comes mainly from how its quadrats are made: {b162[1]} of its {p162['quadrats']} quadrats ({pc(b162[1], p162['quadrats'])}) have two signs, and {pc(p162['typeShare']['name'] + p162['typeShare']['title'])} are anchored on a name or title. Standardising by size alone moves its {pc(raw['ea162'])} to {pc(M['sizeStandardised']['ea162'])}. {NAMES['ea614']}, by contrast, has {pc(P['ea614']['share3plus'])} quadrats of 3+ signs and {pc(P['ea614']['typeShare']['name'] + P['ea614']['typeShare']['title'])} of name or title anchors (against {pc(p162['typeShare']['name'] + p162['typeShare']['title'])} in {NAMES['ea162']}). The size-standardised range is {pc(zlo)}–{pc(zhi)}; standardised by all three, {pc(slo)}–{pc(shi)}.")}</p>
{t3}
<p class="meta">{bi("大きさで標準化した割合は、各石碑の大きさ別の割合（2・3・4以上）を、全体の大きさの分布で重みづけた平均である。", "The size-standardised rate weights each stela's rate per size bin (2, 3, 4+) by the pooled size distribution.")}</p>

<h2>{bi("4. 石碑の差は縮むか", "4. Does the stela difference shrink?")}</h2>
{t4}
<p>{bi(
 f"何も揃えないと、石碑の差ははっきりしている（逸脱度{dv['D_S']:.1f}、p {fp(dv['p_S'])}。2,000回の並べ替えで一度も届かない）。大きさだけで{X['size']:.1f}、大きさと語の種類で{X['size+type']:.1f}、三つで{dv['D_S|C']:.1f}（p = {fp(dv['p_S|C'])}）に下がる。モデルの中では、3記号の方形は2記号よりまたぐ対数オッズが{c['size:3']:.2f}高く、4記号で{c['size:4']:.2f}、5記号以上で{c['size:5+']:.2f}高い。名は内容語より{-c['type:name']:.2f}、称号は{-c['type:title']:.2f}低い。三つを揃えた後でも、{NAMES[top2[0]]} と {NAMES[top2[1]]} が最も高い（{pc(M['standardised'][top2[0]])}、{pc(M['standardised'][top2[1]])}）。",
 f"With nothing controlled the stela difference is clear (deviance {dv['D_S']:.1f}, p {fp(dv['p_S'])}; no permutation of 2,000 reached it). It falls to {X['size']:.1f} after size alone, {X['size+type']:.1f} after size and word type, and {dv['D_S|C']:.1f} after all three (p = {fp(dv['p_S|C'])}). In the model, a 3-sign quadrat has log-odds of crossing {c['size:3']:.2f} higher than a 2-sign quadrat, a 4-sign one {c['size:4']:.2f} and a 5+-sign one {c['size:5+']:.2f} higher; names are {-c['type:name']:.2f} and titles {-c['type:title']:.2f} lower than content words. Even with all three controlled, {NAMES[top2[0]]} and {NAMES[top2[1]]} stay highest ({pc(M['standardised'][top2[0]])}, {pc(M['standardised'][top2[1]])}).")}</p>

<h2>{bi("5. 石碑の中と石碑の間", "5. Within and across stelae")}</h2>
{t5}
<p>{bi(
 "石碑の中では、三つの予測子がそれぞれはっきり効く（大きさと語の種類は方形を、機能語の割合は行を、石碑の中で並べ替えた）。大きさの効き目が最も大きい。",
 "Within stelae each of the three predictors has a clear effect (size and word type permuted over quadrats, function-word share over lines, inside each stela). Size has the largest effect.")}</p>
{t6}
<p>{bi(
 "石碑の間（7点）では、どの値も割合と同じ向きに並ぶが（大きさと機能語は正、名・称号は負）、7点では有意とは言えない。石碑の間の比較だけでは、原因を決められない。方形ごとのモデルが必要なのはそのためである。",
 "Across stelae (7 points) every value lines up with the rate in the expected direction (size and function words positive, names and titles negative), but seven points are too few for significance. Comparing stelae alone cannot settle the cause, which is why the per-quadrat model is needed.")}</p>

<h2>{bi("6. 頑健性", "6. Robustness")}</h2>
{t7}
<p>{bi(
 f"語＋接尾代名詞で数えると、どの石碑も割合が下がり（{pc(mwlo)}〜{pc(mwhi)}）、三つを揃えた後の石碑の差はさらに小さい（p = {fp(MW['deviance']['p_S|C'])}）。接尾代名詞を前の語に含めると、短い機能語の一部が語の内側に入るためである。OPEN を一語の中と数えても、結果はほとんど変わらない。",
 f"Counting word + suffix pronoun lowers every stela's rate ({pc(mwlo)}–{pc(mwhi)}), and after the three predictors the stela difference is smaller still (p = {fp(MW['deviance']['p_S|C'])}): attaching suffix pronouns to the preceding word moves some short function words inside a word. Counting OPEN quadrats as inside changes almost nothing.")}</p>

<h2>{bi("7. 読み", "7. Reading")}</h2>
<ul>
<li>{bi("<b>我々の数。</b>上の表の数はすべて計算した値であり、規則ではない。", "<b>Our count.</b> All numbers above are computed values, not rules.")}</li>
<li>{bi("石碑ごとの割合の開きは、主に方形の作りの違いである。大きな方形を多く作る石碑、名や称号の少ない本文、短い機能語の多い行では、方形が語の境目をまたぎやすい。", "The spread of rates between stelae is mainly a difference in how the quadrats are made. Stelae that build many large quadrats, texts with few names or titles, and lines with many short function words have more quadrats across a word boundary.")}</li>
<li>{bi(f"<b>HYPOTHESIS。</b>揃えた後も {NAMES[top2[0]]} と {NAMES[top2[1]]} が高いのは、ここで測っていない何か（記号の詰め方の癖、時代、本文の種類）によると考える。三つの予測子では測れていない。", f"<b>HYPOTHESIS.</b> That {NAMES[top2[0]]} and {NAMES[top2[1]]} stay high after the adjustment comes, we suggest, from something not measured here (habits of packing signs, period, kind of text). The three predictors do not capture it.")}</li>
<li>{bi("<b>OPEN。</b>符号化者の影響。七つの石碑はすべて Nederhof の符号化なので、符号化者の差は試せない。方形の大きさそのものも、石の上の配置ではなく符号化者が決めた群である。", "<b>OPEN.</b> The effect of the encoder. All seven stelae are Nederhof's encodings, so encoder differences cannot be tested. Quadrat size itself is a grouping the encoder chose, not checked against the stone.")}</li>
</ul>

<h2>{bi("8. 限界", "8. Caveats")}</h2>
<ul>
<li>{bi("石碑は七つ、符号化者は一人（Nederhof）、語の区切りは TLA 2018年の抜粋だけである。", "Seven stelae, one encoder (Nederhof), and only the TLA 2018 excerpt for word division.")}</li>
<li>{bi("「主の語」の決め方は一つの選択である。同数のときは符号化の順の最初の記号を取る（読む順とは限らない）。", "The anchor rule is one choice; on a tie it takes the first sign in the encoding's order (not necessarily the reading order).")}</li>
<li>{bi("機能語の割合は行全体から取るので、方形自身の要素も含む。行あたりの要素は少ないため、その分の重なりは残る。", "The function-word share is taken over the whole line, so it includes the quadrat's own tokens; with few tokens per line, some overlap remains.")}</li>
<li>{bi(f"供物定型の方形は{PO['byType']['formula'][1]}個、その他は{PO['byType']['other'][1]}個しかない。語の種類の効果は主に名・称号と、内容語・機能語の対比である。", f"There are only {PO['byType']['formula'][1]} offering-formula quadrats and {PO['byType']['other'][1]} 'other' ones; the word-type effect is mainly names and titles against content and function words.")}</li>
<li>{bi("石碑の中の予測子の検定は方形を単位に並べ替えたもの（機能語の割合は行単位）であり、同じ行の方形の結びつきの分だけ甘い。効き目が大きいので結論は変わらない。", "The within-stela tests of size and word type permute quadrats (function-word share: lines), so they are somewhat optimistic about lines; the effects are large enough that this does not change the conclusion.")}</li>
<li>{bi("割り当ては計算した対応であり、版ではない。", "The sign-to-word assignment is a computed alignment, not an edition.")}</li>
</ul>

<div class="flag spec">{bi(
 "<strong>並行関係（グラントの承認待ち）。</strong>日本語の表記では、助詞のような短い機能語は仮名で書かれ、漢字の字の中には入らないので、字の境目が語の境目をまたぐことは原則としてない。ヒエログリフでは逆に、1記号の機能語が隣の語と同じ方形に収まることが、またぐ方形の大きな源である。短い機能語を独立した字にするか、隣の方形に詰めるかという書き方の違いとして比べられる。HYPOTHESIS。書記の配置についての比較であり、統語の主張ではない。日本語の側は数えていない。",
 "<strong>Parallel (for Grant to approve).</strong> In Japanese writing, short function words such as particles are written in kana and never enter a kanji, so as a rule a character boundary does not cross a word boundary. In hieroglyphs, by contrast, one-sign function words packed into the same quadrat as a neighbouring word are a large source of crossing quadrats. The two can be compared as a difference in writing practice: giving short function words their own characters, or packing them into a neighbour's quadrat. HYPOTHESIS. This compares the layout of writing and is not a claim about syntax; the Japanese side was not counted.")}</div>

<h2>{bi("未決の問い", "Open questions")}</h2>
<ul>
<li>{bi("別の符号化者（JSesh や St Andrews の RES）が同じ石碑をどう群に分けるかを比べ、方形の大きさと符号化者を分ける。", "Compare how another encoder (JSesh, St Andrews RES) groups the same stelae, to separate quadrat size from the encoder.")}</li>
<li>{bi("揃えた後も高い EA 614 と EA 574 の残りの差を、写真の上の配置で確かめる（写真が要る）。", "Check the residual excess of EA 614 and EA 574 against the layout in photographs (needs photographs).")}</li>
</ul>

<h2>{bi("主張しないこと", "What is not claimed")}</h2>
<div class="flag">{bi(
 "ここで数えたのは方形と語の境目の関係であり、統語・Merge・X バー・θ役割の主張ではない。語の種類は TLA の品詞欄をそのまま使った分類であり、語の構造の理論ではない。数えたのは七つの石碑であり、エジプト語全体ではない。",
 "What is counted here is how quadrats relate to word boundaries. Nothing is claimed as syntax, Merge, X-bar or θ-roles. Word type is the TLA part-of-speech field used as it stands, not a theory of word structure. What was counted is seven stelae, not Egyptian as a whole.")}</div>
'''
