"""Page 'stacked' (backlog item 14: stacked determinatives). Imported by build_pages.py;
numbers from data/stacked-determinatives.json (tools/stacked_dets.py)."""
import json
from pathlib import Path
from quadrat_word_align import gardiner_to_char
ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'data/stacked-determinatives.json', encoding='utf8'))
G = D['gardiner']
NAMES = {k: v['name'] for k, v in D['texts'].items()}

SOURCES = [
 ('Gardiner, A. H. <i>Egyptian Grammar</i>, 3rd ed., Oxford: Griffith Institute, 1957. Checked on the page images (pdf page = printed page + 36): §23–§24, p. 31 (determinative; “many … have more than one”; the generic determinatives “man, person”, “woman”, “people”); sign list N5 (p. 485), N18 and N16/N17 (p. 487), N23 and N25 (p. 488), N26 (p. 489), O36 (p. 496), S28 (p. 507), I3–I5 (p. 475), W24 (pp. 530–531), X2 (p. 531), X3 and X4 (p. 532), Y1 and Y2 (p. 533), plus the pages named on the determinatives page.', ''),
 ('TLA word division and sign strings of BM EA 581, 162, 614, 567, 562, 101 and 574 (via AES, CC BY-SA 4.0): the files data/ea*-tla-words.json; Nederhof’s HieroJax quadrat encodings (GPL-3.0) for the layout of the stacked words. See Quadrat and word boundaries and Crossing rate.', ''),
 ('Layer B of EA 581 from the running-text pass (data/running-text.json; Allen 2010 sign list) for the two-determinative words listed in §6; those were not re-checked against Gardiner here.', 'running-text'),
]

JA_E = {
 'N5': '表語または限定符：rꜥ「太陽」「日」、hrw「日」。限定符：太陽や太陽の動き、時一般（wnwt「時」、ḥꜥw「期間」、(n)ḥḥ「永遠」、sf「昨日」）。',
 'N23': '限定符：土地（tꜣ「土地」、tꜣš「境界」）。第18王朝には N21 が取って代わる傾向がある。',
 'N18': '表語：jw「島」。限定符：砂漠、異国（ꜣḫt「地平」、Ṯḥnw「リビア」）。',
 'O36': '表語または限定符：jnb「壁」。限定符：壁（sbty「囲い壁」、wmt.t「堡塁」）。',
 'S28': '限定符：ḫbs（ḥbs）「着せる」「衣」。限定符：布、衣に関わる事柄（「裸の」「隠す」「あらわにする」）。',
 'X2': '限定符：パン（t「パン」）。パン（とビール）の記号の組は、総称限定符「食べ物」として現れる（prt-ḫrw）。',
 'X4': '限定符：パン、食べ物（t「パン」、prt-ḫrw「呼び出しの供物」）。',
 'I5': '限定符：sḳ（sḳ）「集める」。ꜣd「攻撃的である」は I5 ではなく I3 の項に載る（p. 475）。',
 'W24': '音 nw。kd「建てる」「形」の「音を伴う限定符」（中王国）。中王国以降 nd「守る」「尋ねる」で Aa27 に伴う。限定符「壺」の代わりに現れることもある（p. 531）。',
 'N26': '表語 dw「山」。音 ḏw（ḏwi「呼ぶ」、ꜣbḏw「アビュドス」）。ꜣbḏw では音を表し、限定符ではない。',
 'Y2': 'Y1 の古王国の形（「最後と同じに使う」）。Y1：書くことと書かれたものの限定符、抽象概念（mꜣꜥt「真理」、rḫ「知る」）。',
}
EN_E = {
 'N5': "ideogram or determinative: rꜥ 'sun', 'day', hrw 'day'; determinative: the sun or its actions, time generally (wnwt 'hour', ḥꜥw 'period', (n)ḥḥ 'eternity', sf 'yesterday').",
 'N23': "determinative: land (tꜣ 'land', tꜣš 'boundary'); in Dyn. XVIII N21 tends to replace it.",
 'N18': "ideogram: jw 'island'; determinative: desert, foreign country (ꜣḫt 'horizon', Ṯḥnw 'Libya').",
 'O36': "ideogram or determinative: jnb 'wall'; determinative: wall (sbty 'surrounding wall', wmt.t 'bulwark').",
 'S28': "determinative: ḫbs (ḥbs) 'clothe', 'clothing'; determinative: cloth, notions of clothing ('naked', 'conceal', 'uncover').",
 'X2': "determinative: bread (t 'bread'); groups of bread (and beer) signs occur as a generic determinative 'food' (prt-ḫrw).",
 'X4': "determinative: bread, food (t 'bread', prt-ḫrw 'invocation offerings').",
 'I5': "determinative: sḳ (sḳ) 'collect', 'gather together'; ꜣd 'be aggressive' is listed under I3, not I5 (p. 475).",
 'W24': "phonogram nw; 'phonetic determinative' in kd 'build', 'form' (M.K.); from M.K. accompanies Aa27 in nd 'protect', 'ask'; occasionally replaces the determinative 'pot' (p. 531).",
 'N26': "ideogram dw 'mountain'; phonogram ḏw (ḏwi 'call', ꜣbḏw 'Abydos'): in ꜣbḏw it is a phonogram, not a determinative.",
 'Y2': "O.K. form of Y1 ('use as last'); Y1: determinative of writing and things written, abstract notions (mꜣꜥt 'truth', rḫ 'know').",
}


CLS_JA = {'same class (man + woman)': '同じ種類（男＋女）', 'same class (bread, food)': '同じ種類（パン、食べ物）',
          'different classes (movement + god)': '別の種類（動き＋神）', 'phonetic determinative + determinative': '音を伴う限定符＋通常の限定符'}


def gl(c): return gardiner_to_char(c) or c
def pc(a, b): return f'{100 * a / b:.0f}%' if b else '—'


def pages(bi):
    T = D['texts']
    nt = sum(v['tokens'] for v in T.values()); nd = sum(v['detFinal'] for v in T.values())
    n1 = sum(v['runLengths'].get('1', 0) for v in T.values()); n2 = sum(v['runLengths'].get('2', 0) for v in T.values())
    S = D['stacked']; NS = D['notStacked']
    ntok = D['stackedTokens']; nw = D['stackedLemmas']
    E = D['ea581']

    rev_by = {k: sum(g['texts'].get(k, 0) for g in S) for k in T}
    trow = ''.join(
        f'<tr><td>{v["name"]}</td><td class="num">{v["tokens"]}</td><td class="num">{v["detFinal"]}</td>'
        f'<td class="num">{v["runLengths"].get("1", 0)}</td><td class="num">{v["runLengths"].get("2", 0)}</td>'
        f'<td class="num">{rev_by[k]}</td><td>{", ".join(v["repeated"]) or "—"}</td></tr>' for k, v in T.items())
    ttot = (f'<tr><td><b>{bi("合計", "total")}</b></td><td class="num">{nt}</td><td class="num">{nd}</td><td class="num">{n1}</td>'
            f'<td class="num">{n2}</td><td class="num">{ntok}</td><td></td></tr>')
    ttab = ('<div class="table-scroll"><table><tr><th>' + bi('石碑', 'stela') + '</th><th class="num">' + bi('語（TLA）', 'tokens (TLA)') + '</th><th class="num">' +
            bi('限定符で終わる語', 'words ending in a determinative') + '</th><th class="num">' + bi('うち限定符1つ', 'with one') + '</th><th class="num">' +
            bi('終わりに限定符の連なり2', 'with a run of two') + '</th><th class="num">' + bi('重なる語（確認後）', 'stacked after review') + '</th><th>' +
            bi('うち同じ記号の反復', 'of these, same sign repeated') + '</th></tr>' + trow + ttot + '</table></div>')

    def where(g): return ', '.join(f'{NAMES[k]}×{n}' for k, n in g['texts'].items())
    def lay(g):
        w = [x for x in g['layout'] if x['how'] == 'whole token']
        if not w: return bi('見つからない', 'not found')
        same = sum(x['detQuadrats'] == 1 for x in w)
        return bi(f'{len(w)}件中、同じ方形{same}・別の方形{len(w) - same}', f'{len(w)} matches: same quadrat {same}, different quadrats {len(w) - same}')
    srow = ''
    for g in sorted(S, key=lambda x: -x['tokens']):
        rv = D['review']['|'.join(g['pair'])]
        srow += (f'<tr><td><i>{g["tr"]}</i><br><small>{rv["word"]}</small></td><td><code>{g["hiero"]}</code></td>'
                 f'<td><span class="h">{gl(g["pair"][0])}{gl(g["pair"][1])}</span> {g["pair"][0]} + {g["pair"][1]}</td>'
                 f'<td>{where(g)}</td><td>{bi(CLS_JA[rv['cls']], rv['cls'])}</td>'
                 f'<td>{bi(rv["note_ja"], rv["note_en"])}</td><td>{lay(g)}</td></tr>')
    stab = ('<div class="table-scroll"><table><tr><th>' + bi('語（TLA）', 'word (TLA)') + '</th><th>' + bi('TLA の記号列', 'TLA signs') + '</th><th>' +
            bi('重なる限定符', 'stacked pair') + '</th><th>' + bi('所在', 'where') + '</th><th>' + bi('種類', 'class') + '</th><th>' +
            bi('記号表での根拠', 'sign-list basis') + '</th><th>' + bi('Nederhof の配置', 'layout in Nederhof') + '</th></tr>' + srow + '</table></div>')

    near = ''.join(f'<tr><td><code>{x["sign"]}</code></td><td>{x["word"]}</td><td>{bi(x["ja"], x["en"])}</td></tr>' for x in D['near'])
    exc = ''.join(f'<tr><td><code>{x["sign"]}</code></td><td>{x["word"]}</td><td>{bi(x["why_ja"], x["why_en"])}</td></tr>' for x in D['excluded'])
    for g in NS:
        rv = D['review']['|'.join(g['pair'])]
        exc += f'<tr><td><code>{g["hiero"]}</code></td><td>{rv["word"]} ({NAMES[next(iter(g["texts"]))]})</td><td>{bi(rv["note_ja"], rv["note_en"])} OPEN</td></tr>'
    ntab = ('<div class="table-scroll"><table><tr><th>' + bi('記号列', 'signs') + '</th><th>' + bi('語', 'word') + '</th><th>' + bi('なぜ重なりではないか', 'why it is not stacked') +
            '</th></tr>' + near + exc + '</table></div>')

    def hrow(g):
        return (f'<tr><td><i>{g["tr"]}</i></td><td class="num">{g["baseSigns"]}</td><td class="num">{g["hSingle"]}</td>'
                f'<td class="num">{g["hNested"]}</td><td class="num">{g["hFlat"]}</td></tr>')
    htab = ('<div class="table-scroll"><table><tr><th>' + bi('語', 'word') + '</th><th class="num">' + bi('基底の記号数', 'base signs') + '</th><th class="num">' +
            bi('限定符1つ：CLOSE', 'one determinative: CLOSE') + '</th><th class="num">' + bi('入れ子 CLOSE(CLOSE(語 d₁) d₂)', 'nested CLOSE(CLOSE(w d₁) d₂)') +
            '</th><th class="num">' + bi('並列 CLOSE(語 PAIR(d₁ d₂))', 'flat CLOSE(w PAIR(d₁ d₂))') + '</th></tr>' + ''.join(hrow(g) for g in S) + '</table></div>')
    wl = [x for g in S for x in g['layout'] if x['how'] == 'whole token']
    same_q = sum(x['detQuadrats'] == 1 for x in wl)
    xx_l = [x for g in S if g['pair'] == ['X2', 'X4'] for x in g['layout'] if x['how'] == 'whole token']
    xx_same = sum(x['detQuadrats'] == 1 for x in xx_l)
    ab = next(g for g in S if g['pair'] == ['A1', 'B1'])
    ab_l = [x for x in ab['layout'] if x['how'] == 'whole token']
    ab_diff = sum(x['detQuadrats'] == 2 for x in ab_l)

    gs = ['N5', 'N23', 'S28', 'X4', 'X2', 'O36', 'I5', 'Y2', 'W24', 'N26', 'N18']
    gtab = ('<div class="table-scroll"><table><tr><th>' + bi('記号', 'sign') + '</th><th class="num">Gardiner 1957</th><th>' + bi('記号表の記述（要約）', 'sign-list entry (summary)') + '</th></tr>' +
            ''.join(f'<tr><td><span class="h">{gl(c)}</span> {c}</td><td class="num">p. {G[c]["page"]}</td><td>{bi(JA_E[c], EN_E[c])}</td></tr>' for c in gs if c in G) + '</table></div>')
    w581 = ''
    for s, lst in E['words'].items():
        for x in lst:
            role = {'determinative (counted)': bi('限定符（数える）', 'determinative (counted)'),
                    'first sign: the word itself': bi('語の最初の記号（語そのもの）', 'first sign: the word itself'),
                    'not counted': bi('数えない（I5 の項に ꜣd は載らない）', 'not counted (ꜣd is not listed under I5)')}[x['role']]
            w581 += f'<tr><td><span class="h">{gl(s)}</span> {s}</td><td><i>{x["tr"]}</i></td><td><code>{x["hiero"]}</code></td><td>{x["gloss"]}</td><td>{role}</td></tr>'
    wtab = ('<div class="table-scroll"><table><tr><th>' + bi('記号', 'sign') + '</th><th>' + bi('語（TLA）', 'word (TLA)') + '</th><th>TLA ' + bi('記号列', 'signs') + '</th><th>' +
            bi('TLA の訳', 'TLA gloss') + '</th><th>' + bi('扱い', 'treatment') + '</th></tr>' + w581 + '</table></div>')
    two = E['runningTextTwoDet']
    old, new, y = E['lowerBandOld'], E['lowerBandNew'], E['withY1var']

    body = f'''
<p class="tag">{bi("探索・2026年12月6日", "Exploration · 6 Dec 2026")}</p>
<h1>{bi("重なる限定符", "Stacked determinatives")}</h1>
<p class="lede">{bi(
 f"ガーディナーは、限定符を二つ以上もつ語が多いと述べる（§23、p. 31）。TLA の語の区切りがある七つの石碑（{nt}語）で数えると、限定符で終わる語は{nd}語、そのうち異なる限定符が二つ重なる語は、記号表で確かめた後で{nw}種（{ntok}例）しかない。EA 581 には、確かめた記号では一つもない。重なりは稀であり、見つかった組は同じ種類（男と女、パンとパン）のものが多い。層 B では CLOSE を入れ子にして書く。並列にする根拠は、この資料からは出ない。",
 f"Gardiner says that many words have more than one determinative (§23, p. 31). Counting the seven stelae with a TLA word division ({nt} words), {nd} words end in a determinative, and only {nw} words ({ntok} occurrences) have two different determinatives stacked once the sign list has been checked. EA 581 has none among the checked signs. Stacking is rare, and most of the pairs found are of one class (man and woman, bread and bread). In layer B we write CLOSE nested. These data give no ground for a flat reading.")}</p>

<h2>{bi("1. 問いと方法", "1. Question and method")}</h2>
<ul>
<li>{bi("<b>問い。</b>(a) 限定符が二つ以上ある語は、EA 162 と二つ目のテキスト群にどれだけあるか。(b) その語で CLOSE は入れ子になるか、並列か。(c) N23・O36・S28・X4・N5・I5 と Y1 の異体の限定符の用法を、EA 581 で語ごとに確かめて、下限の帯を広げられるか。", "<b>Question.</b> (a) How many words have two or more determinatives in EA 162 and the second-text stelae? (b) Does CLOSE nest or stay flat there? (c) Can the determinative uses of N23, O36, S28, X4, N5, I5 and the Y1 variant be checked word by word in EA 581, to widen the lower band?")}</li>
<li>{bi("<b>数え方。</b>TLA の記号列（AES が写したもの）の終わりにある限定符の連なりを、数詞の線を除いて取る。限定符と認める記号は、<a href=\"determinatives\">限定符のページ</a>の九つに、記号表で確かめた N23・N5・S28・X4・X2・O36・Y1・Y2を加えたものである。語の最初の記号は数えない。代名詞の A1・B1、<i>pr</i> の O1、rꜥ と hrw の N5 は、その記号が語そのものなので数えない。同じ記号の反復（D54 D54 D54）は重なりではなく反復として分ける。", "<b>Counting.</b> The determinative run at the end of each TLA sign string (as copied in AES), number strokes dropped. The signs accepted as determinatives are the nine of the <a href=\"determinatives\">determinatives page</a> plus N23, N5, S28, X4, X2, O36, Y1 and Y2, each checked in the sign list. The first sign of a word is never counted. A1 and B1 on pronouns, O1 in <i>pr</i> and N5 in rꜥ and hrw are not counted, because there the sign is the word itself. A repeated sign (D54 D54 D54) is set apart as repetition, not stacking.")}</li>
<li>{bi("<b>人の目による確認。</b>異なる限定符が二つ続く語は、すべて記号表の記述に照らして一つずつ読んだ。ある語で限定符の記号が、別の語では音や表語になるからである（W24 は音 nw、N26 は ꜣbḏw で音）。", "<b>Review by hand.</b> Every word with two different determinatives in a row was read against the sign-list entries one by one, because a sign that is a determinative in one word is a phonogram or ideogram in another (W24 is nw; N26 is a sound in ꜣbḏw).")}</li>
<li>{bi("<b>配置。</b>重なる語の記号列を、その石碑の Nederhof の行から探し、二つの限定符が同じ方形にあるかを見た。見つからなければ「見つからない」と書く。同じ記号列をもつ別の語に当たることがあるので、件数は TLA の語数と一致しない場合がある。", "<b>Layout.</b> The sign string of each stacked word was searched in the stela's Nederhof lines to see whether the two determinatives share a quadrat. No match is written “not found”. A string can also match another word with the same signs, so the match count can differ from the TLA token count.")}</li>
</ul>

<h2>{bi("2. 七つの石碑での数", "2. Counts on the seven stelae")}</h2>
{ttab}
<p class="meta">{bi("数は下限である。限定符として数えた記号は記号表で確かめたものだけで、確かめていない用法は含まない。", "These are lower bounds: only signs whose determinative use was checked are counted; unchecked uses are not.")}</p>

<h2>{bi("3. 重なる限定符をもつ語", "3. Words with stacked determinatives")}</h2>
{stab}
<p>{bi(
 f"{nw}種の語のうち、A1+B1（rmṯ）は一つの石碑（EA 562）に5回出て、全体の半分を占める。同じ種類の組（A1+B1、X2+X4）と、種類の違う組（D54+A40）と、音を伴う限定符＋通常の限定符（W24+Y2）がある。D54+A40 で A40 が「神の」を表すのかは、記号表に書かれておらず、OPEN である。",
 f"Of the {nw} words, A1+B1 (rmṯ) occurs five times in one stela (EA 562), half of all the tokens. There are pairs of one class (A1+B1, X2+X4), a pair of different classes (D54+A40), and a phonetic determinative plus a plain one (W24+Y2). Whether A40 in D54+A40 stands for “of the god” is not written in the sign list and is OPEN.")}</p>
<h3>{bi("重なりに見えて、重なりではないもの", "What looks stacked and is not")}</h3>
{ntab}

<h2>{bi("4. CLOSE は入れ子か、並列か", "4. Does CLOSE nest or stay flat?")}</h2>
<p>{bi(
 "規格 v1 では CLOSE は二項である。限定符が二つあるとき、新しい演算子を足さずに書けるのは入れ子 CLOSE(CLOSE(語 d₁) d₂) だけである。並列にするには、二つの限定符をまとめる節点（ここでは PAIR と仮に呼ぶ）が要る。下の表は、基底の記号数ごとに層 B の高さを比べたものである（機能の名は付けず、構造だけ）。",
 "In standard v1 CLOSE is binary. With two determinatives, the only way to write it without a new operator is the nested CLOSE(CLOSE(w d₁) d₂). A flat form needs a node that groups the two determinatives (here provisionally called PAIR). The table compares the layer-B heights for each base size (structure only, no function labels).")}</p>
{htab}
<p>{bi(
 "入れ子は、基底が二つ以上の記号からなる語で、限定符1つの場合より層 B の高さを1だけ上げる。並列は高さを上げない。基底が一つの記号（tʾ）では、二つの書き方で高さは同じである。したがって、入れ子か並列かは、<a href=\"depth\">深さの在りか</a>や<a href=\"running-text\">走る本文の層 B</a>の hB の数に1段の差を生む。",
 "For a base of two or more signs, nesting raises the layer-B height by one over a single determinative; the flat form does not. For a one-sign base (tʾ) the two give the same height. So the choice between nested and flat moves the hB figures of <a href=\"depth\">Where the depth sits</a> and <a href=\"running-text\">Layer B on running text</a> by one level.")}</p>
<ul>
<li>{bi(f"<b>配置の証拠は割れている。</b>rmṯ では A1 と B1 は{len(ab_l)}件中{ab_diff}件で別の方形にある。X2+X4 では、照合できた{len(xx_l)}件中{xx_same}件で二つが同じ方形にある（基底は別の方形の場合を含む）。二層の規格では配置（層 A）は層 B の節点を決めないので、これは参考の証拠にとどめる。", f"<b>The layout evidence is split.</b> In rmṯ, A1 and B1 sit in different quadrats in {ab_diff} of {len(ab_l)} matches. For X2+X4 the two share a quadrat in {xx_same} of {len(xx_l)} matches. In the two-layer standard layout (layer A) does not fix the nodes of layer B, so this is recorded as evidence only.")}</li>
<li>{bi("<b>記号表は A1+B1 を一つの単位とする。</b>ガーディナーは「人々」を、男・女とは別に総称限定符として挙げる（§24、p. 31）。これは並列の単位を支持する唯一の証拠であり、一語（rmṯ）に限られる。", "<b>The sign list treats A1+B1 as one unit.</b> Gardiner lists “people” as a generic determinative of its own, beside “man” and “woman” (§24, p. 31). That is the only evidence for a flat unit, and it covers one word (rmṯ).")}</li>
<li>{bi("<b>種類の違う組（D54+A40）では</b>、動きと神という別の種類を一つに束ねる理由がない。", "<b>For the pair of different classes (D54+A40)</b> there is no reason to bundle a movement determinative and a god determinative into one.")}</li>
</ul>
<div class="flag">{bi(
 "<strong>決定（記法）。</strong>層 B では限定符が二つ以上あるとき CLOSE を入れ子にして書く。規格 v1 を変えず、新しい演算子も足さない。並列の PAIR は、記号表が一つの単位として挙げる「人々」（A1+B1）についてだけ、HYPOTHESIS として残す。EA 581 の走る本文の層 B（二つの限定符をもつ語が{0}語）の入れ子の扱いは、このままでよい。".format(len(two)),
 "<strong>Decision (notation).</strong> In layer B, two or more determinatives nest CLOSE. Standard v1 is unchanged and no operator is added. A flat PAIR stays only as a HYPOTHESIS for “people” (A1+B1), the one unit the sign list names. The nested treatment of the running-text layer B of EA 581 ({0} words with two determinatives) can stay as it is.".format(len(two)))}</div>

<h2>{bi("5. EA 581：N23・O36・S28・X4・N5・I5 を語ごとに", "5. EA 581: N23, O36, S28, X4, N5 and I5, word by word")}</h2>
<p>{bi(
 "EA 581 でこれらの記号を含む語は、記号ごとに一つか二つしかない。記号表の記述（下表）に照らして一語ずつ扱いを決めた。",
 "In EA 581 each of these signs occurs in only one or two words. Each word was treated against the sign-list entry (table below).")}</p>
{gtab}
{wtab}
<p>{bi(
 f"結果：N23（jw「島」）、N5（rk「時」）、S28（ḥbs）、X4（ḏfꜣ「食べ物」）の4語を、限定符として数える。O36 は jnb「壁」の最初の記号で語そのものであり、限定符ではない。I5 は ꜣd では記号表に載らず（I3 の項）、sꜣq では語の最初の記号なので、数えない。Y2 は Y1 の古形と記号表に書かれ（p. 533）、sgr・bnr・mꜥr の3語を数える。下限の帯は{old}語から{new}語になり、Y1 の異体を含めた上限の帯は{y}語である。",
 f"Result: N23 (jw 'island'), N5 (rk 'time'), S28 (ḥbs) and X4 (ḏfꜣ 'food') are counted as determinatives in four words. O36 is the first sign of jnb 'wall' and so the word itself, not a determinative. I5 is not counted: ꜣd is not listed under I5 (it is under I3), and in sꜣq I5 is the first sign. Y2 is written in the sign list as the O.K. form of Y1 (p. 533), and three words (sgr, bnr, mꜥr) are counted. The lower band goes from {old} to {new} words; with the Y1 variant the upper band is {y}.")}</p>
<p>{bi(
 "N23 の jw「島」は、記号表で N18 が jw の表語、N23 が「土地」の限定符とされるので、島が土地の一種であるという意味の範囲による扱いである（記号表は jw と N23 を結んでいない）。Y1 の異体（US248Y1VARB）を各語で限定符と認めるかは OPEN のままである。",
 "For jw 'island', the sign list gives N18 as the word-sign and N23 as the determinative 'land'; counting N23 there rests on an island being a kind of land (the sign list does not connect jw with N23). Whether the Y1 variant (US248Y1VARB) is a determinative in each word stays OPEN.")}</p>
<p>{bi(
 f"走る本文の層 B（Allen 2010 の記号表による）は、EA 581 で二つの限定符をもつ語を{len(two)}語出している：" + '、'.join(f'{x["tr"]}（<code>{x["codes"]}</code>、{x["status"]}）' for x in two) + "。上の数え方では EA 581 に重なりがないのは、この二語が Y1 の異体と、ここで確かめていない F37・I9 に頼るからである。ガーディナーでは確かめていない。",
 f"The running-text layer B (from Allen's 2010 sign list) gives {len(two)} words with two determinatives in EA 581: " + ', '.join(f'{x["tr"]} (<code>{x["codes"]}</code>, {x["status"]})' for x in two) + ". The count above finds none in EA 581 because these two depend on the Y1 variant and on F37 and I9, which were not checked here. They were not checked against Gardiner.")}</p>

<div class="flag spec">{bi(
 "<strong>並行関係（グラントの承認待ち）。</strong>漢字には、意符を二つもつ字（会意字）がある。限定符の重なりも、種類を示す部品が一つの語に二つ付く点で似ている。ただし漢字では二つの部品が一つの字の内部で組み合わさって新しい意味を作るのに対し、ここでは二つの限定符は別の方形にあることが多く、一つの語の外側に付く。HYPOTHESIS。統語の主張ではなく、漢字側の数はここでは数えていない。",
 "<strong>Parallel (for Grant to approve).</strong> Kanji include characters with two semantic components (ideogrammic compounds). A stack of determinatives is similar in that two kind-showing parts attach to one word. But in kanji the two parts combine inside one character to make a new meaning, whereas here the two determinatives often sit in different quadrats and attach outside one word. HYPOTHESIS. It is not a claim about syntax, and the kanji side was not counted here.")}</div>

<h2 id="pairs-2026-12-11">{bi("追記 2026-12-11：対の順序と配置、EA 581 の二語", "Update 2026-12-11: pair order and layout, and the two EA 581 words")}</h2>
<p>{bi("ガーディナー（1957）のページ画像で確かめた（source）。F37（p. 465）は「M21 との混同により」sm「助ける」の音の限定符であり、注は Brit. Mus. 581（EA 581）を挙げる。I9（p. 476）は jt「父」について p. 43 注1 を指し、そこでは見かけの f は「意味の確かめられない象徴的な限定符」とされる。したがって sm（F37＋Y1 異体）は qd（W24＋Y2）と同じく音の限定符＋限定符、jt.pl（I9＋A40）は限定符二つであり、/stacked の規則に F37 と I9 を加えると EA 581 は 2語・2回となる。走る本文の数（2語）と一致し、差は F37・I9 が点検済みの記号の集合に入っていなかったことだけによる。",
 "Checked on the Gardiner (1957) page images (source). F37 (p. 465) is, “by confusion with M 21”, a phonetic determinative in sm “succour”, and the note cites Brit. Mus. 581 (EA 581). I9 (p. 476) refers jt “father” to p. 43 n. 1, which says the apparent f is “a determinative with some unascertained symbolic meaning”. So sm (F37 + Y1 variant) is phonetic determinative + determinative, like qd (W24 + Y2), and jt.pl (I9 + A40) has two determinatives. With F37 and I9 added to the /stacked rule, EA 581 has 2 words, 2 occurrences. This agrees with the running-text count (2 words); the earlier difference came only from F37 and I9 not being in the checked set.")}</p>
<p>{bi("順序（our count、七つの石碑の TLA 記号列）：A1 が B1 の前 5/5（すべて EA 562 の rmṯ）、X2 が X4 の前 6/6（うち2回は EA 567 の ḥtp,t で間に Q3 などが入り、重なりではない）、逆順は 0。配置（Nederhof の HieroJax で見つかったもの）：A1+B1 は同じ方形に 0/5、X2+X4 は 3/4、jt.pl の I9+A40 は別の方形、sm は文字列検索で見つからず配置は OPEN。順序が一つの語に偏る点は変わらない（rmṯ 5回）。",
 "Order (our count, TLA sign strings of the seven stelae): A1 before B1 5/5 (all rmṯ in EA 562), X2 before X4 6/6 (two of them ḥtp,t in EA 567 with Q3 etc. in between, so not stacked), reversed 0. Layout (where found in Nederhof's HieroJax lines): A1+B1 share a quadrat 0/5, X2+X4 3/4, I9+A40 of jt.pl in different quadrats, sm not found by the string search, so its layout is OPEN. The order count still leans on one word (rmṯ, 5 times).")}</p>
<div class="flag">{bi("OPEN：Wb での šms.w（D54+A40）と qd（W24+Y2）の確認は、この箱で確かめられる Wb の版がないため行っていない。順序が石碑を越えて保たれるかは、TLA の語分割のない 65 テキストでの照合が要る。I9 の「象徴的」意味はガーディナーも未確定とする。データ：data/stacked-pairs.json（tools/stacked_pairs.py）。",
 "OPEN: šms.w (D54+A40) and qd (W24+Y2) were not looked up in the Wb, because no verified copy of the Wb is on the box. Whether the order holds beyond these stelae needs the 65 texts without TLA word division. Gardiner himself leaves the “symbolic” meaning of I9 unascertained. Data: data/stacked-pairs.json (tools/stacked_pairs.py).")}</div>

<h2>{bi("未決の問い", "Open questions")}</h2>
<ul>
<li>{bi("D54+A40（šms.w）で A40 が語を「神の」として閉じるのかを、辞書の用例（Wb）で確かめる。", "Check in the dictionary (Wb) whether A40 in D54+A40 (šms.w) closes the word as “of the god”.")}</li>
<li>{bi("重なりの記号の順序（A1 が B1 の前、X2 が X4 の前）が、石碑の違いを越えて保たれるかを、より多くのテキストで確かめる。ここでの数は一つの語に偏っている（rmṯ は EA 562 の5回）。", "Check on more texts whether the order of the stacked signs (A1 before B1, X2 before X4) holds across stelae. The counts here lean on one word (rmṯ, five times in EA 562).")}</li>
</ul>

<h2>{bi("主張しないこと", "What is not claimed")}</h2>
<div class="flag">{bi(
 "ここでの木は配置と記号のはたらきの記述であり、統語・Merge・X バー・θ役割の主張ではない。CLOSE の入れ子は記法の取り決めであり、語の構造の理論ではない。数えたのは、TLA の語分割がある七つの石碑の語であり、エジプト語全体ではない。",
 "The trees here describe arrangement and sign function. Nothing is claimed as syntax, Merge, X-bar or θ-roles. Nesting CLOSE is a notation convention, not a theory of word structure. What was counted is the words of seven stelae with a TLA word division, not Egyptian as a whole.")}</div>
'''
    return body
