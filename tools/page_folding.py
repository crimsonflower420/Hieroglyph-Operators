"""Page 'folding': writing order against reading order, and quadrats that cross word cuts, on the Rosetta
hieroglyphs, set against the Demotic and the Greek. Imported by build_pages.py; numbers from data/folding.json
(tools/folding.py)."""
import html
import json
from collections import Counter
from pathlib import Path

from quadrat_word_align import gardiner_to_char

ROOT = Path(__file__).resolve().parent.parent
F = json.load(open(ROOT / 'data/folding.json', encoding='utf8'))

REL = {'S': ('同じ', 'same'), 'X': ('違う', 'different'), 'U': ('対応なし', 'unaligned')}
KIND = {'honorific': ('敬意の転置', 'honorific'), 'graphic': ('書記上の転置', 'graphic')}
CLASS = {
    'suffix': ('接尾代名詞（＝で始まる語）', 'suffix pronoun (word begins with =)'),
    'nb': ('nb「各」（名詞のあと）', 'nb “each” (after a noun)'),
    'prep': ('前置詞と次の語', 'preposition and the next word'),
    'gen': ('n(ï) と次の語', 'n(ï) and the next word'),
    'conj': ('mtw と ＝tw', 'mtw and =tw'),
    'epithet': ('nb- と nfr.w', 'nb- and nfr.w'),
    'other': ('そのほかの隣り合う語', 'any other adjacent pair'),
}
SOURCES = [
 ('Werning, D. A., Lincke, E.-S., Georgakopoulos, Th. et al. <i>The Rosetta Stone</i>, TEI/EpiDoc v1.1 (Humboldt-Universität zu Berlin; Rosetta Stone Online, RSO). CC BY-SA 4.0. The layout of the stone: data/rosetta/rso-v1.1.epidoc.xml, hieroglyphic_version zone. Every quadrat count here is taken from this layout; the tables on this page are derived from it and are shared under CC BY-SA 4.0.', 'https://creativecommons.org/licenses/by-sa/4.0/'),
 ('RSO word analysis (spelling and transliteration of each word, and the Demotic and Greek lines of each section): used for counts and for the short word labels in the tables, and not republished in bulk. Permission for any wider use is Werning’s to give; this page does not ask it.', 'https://rosetta.dh.hu-berlin.de/'),
 ('Thesaurus Linguae Aegyptiae, Demotic v18 premium (CC BY-SA 4.0), through the sentences already located on the section pages. Short Demotic forms only. The TLA hieroglyphic data is not published here.', 'https://huggingface.co/thesaurus-linguae-aegyptiae'),
 ('Dittenberger, W. <i>Orientis Graeci Inscriptiones Selectae</i> I, no. 90 (1903), Greek text (public domain), through data/rosetta/greek-map.json.', 'https://inscriptions.packhum.org/'),
 ('Honorific transposition: Gardiner, <i>Egyptian Grammar</i>, 3rd ed. (1957), §57, p. 51; Allen 2010, §4.15, p. 44 (mry-jmn as the example); Peust, C. 2007, “Die honorative Transposition in der ägyptischen Schrift”, pp. 93–94. As cited on <a href="ptolemy">d20 on the stone</a>, where the three cartouches are read.', 'ptolemy'),
]


def gl(c):
    return gardiner_to_char(c) or c


def glyphs(codes):
    out = []
    for c in codes:
        g = gardiner_to_char(c)
        out.append(f'<span class="h" title="{html.escape(c)}">{g}</span>' if g else f'<span class="mono">{html.escape(c)}</span>')
    return ' '.join(out)


def pc(a, b):
    return f'{100 * a / b:.0f}%' if b else '—'


def sec(label):
    return label


def pages(bi):
    cases = F['cases']
    cr = F['crossing']
    rd = [x for x in cr if x['readable']]
    dm = [x for x in cr if not x['readable']]
    qc = F['quadratClasses']['readable']
    nq = qc['oneWord'] + qc['partOfWord'] + qc['crossing']
    nh = sum(1 for c in cases if c['kind'] == 'honorific')
    ng = len(cases) - nh
    dcount = Counter(c['D']['rel'] for c in cases)
    gcount = Counter(c['G']['rel'] for c in cases)
    rdD = Counter(x['D']['rel'] for x in rd)
    rdG = Counter(x['G']['rel'] for x in rd)
    dmD = Counter(x['D']['rel'] for x in dm)
    dmG = Counter(x['G']['rel'] for x in dm)
    fv = F['finiteVerbInitial']
    st = F['sectionTest']
    pcl = F['pairClasses']
    ncl = sum(v['pairs'] for v in pcl.values())
    ncr = sum(v['inOneQuadrat'] for v in pcl.values())
    n_nested = len(F['nested'])
    n_ins = F['insertQuadrats']
    meta = F['meta']
    n_dam_sec = 28 - len(meta['readableSections'])
    n_cart = sum(1 for x in cr if x['cartouche'])
    rdc = sum(1 for x in rd if x['cartouche'])
    nonc = [x for x in cr if not x['cartouche']]

    # (a) table
    rows = []
    for i, c in enumerate(cases, 1):
        d, g = c['D'], c['G']
        rows.append(
            f'<tr><td class="num">{i}</td><td>{c["secLabel"]}</td><td><b>{html.escape(c["label"])}</b></td>'
            f'<td>{bi(*KIND[c["kind"]])}</td><td class="signs">{glyphs(c["writtenSigns"])}</td>'
            f'<td>{bi(*REL[d["rel"]])}<br><small>{html.escape(d["note"])}</small></td>'
            f'<td>{bi(*REL[g["rel"]])}<br><small>{html.escape(g["note"])}</small></td></tr>')
    ta = ('<div class="table-scroll"><table><tr><th class="num">#</th><th>' + bi('節', 'section') + '</th><th>' + bi('語（RSO の転写）', 'word (RSO transliteration)')
          + '</th><th>' + bi('種類', 'kind') + '</th><th>' + bi('先に書かれる記号', 'signs written first') + '</th><th>' + bi('デモティック', 'Demotic')
          + '</th><th>' + bi('ギリシア語', 'Greek') + '</th></tr>' + ''.join(rows) + '</table></div>')

    # summary of the cross-check
    def srow(ja, en, D, G, n):
        return (f'<tr><td>{bi(ja, en)}</td><td class="num">{n}</td><td class="num">{D.get("S", 0)}</td><td class="num">{D.get("X", 0)}</td><td class="num">{D.get("U", 0)}</td>'
                f'<td class="num">{G.get("S", 0)}</td><td class="num">{G.get("X", 0)}</td><td class="num">{G.get("U", 0)}</td></tr>')
    ts = ('<div class="table-scroll"><table><tr><th rowspan="2">' + bi('数えたもの', 'what was counted') + '</th><th class="num" rowspan="2">' + bi('件', 'n') + '</th><th colspan="3">'
          + bi('デモティック', 'Demotic') + '</th><th colspan="3">' + bi('ギリシア語', 'Greek') + '</th></tr><tr>'
          + ''.join('<th class="num">' + bi(*REL[k]) + '</th>' for k in 'SXU') * 2 + '</tr>'
          + srow('書いた順と読む順が違う例', 'writing order differs from reading order', dcount, gcount, len(cases))
          + srow('語の境目をまたぐ方形（読める節）', 'quadrats across a word cut (readable sections)', rdD, rdG, len(rd))
          + srow('語の境目をまたぐ方形（傷んだ節）', 'quadrats across a word cut (damaged sections)', dmD, dmG, len(dm))
          + '</table></div>')

    # (b) by class
    crow = ''
    for k in ('suffix', 'nb', 'prep', 'gen', 'conj', 'epithet', 'other'):
        v = pcl.get(k)
        if not v:
            continue
        crow += (f'<tr><td>{bi(*CLASS[k])}</td><td class="num">{v["pairs"]}</td><td class="num">{v["inOneQuadrat"]}</td>'
                 f'<td class="num">{pc(v["inOneQuadrat"], v["pairs"])}</td></tr>')
    crow += (f'<tr><td><b>{bi("合計", "all")}</b></td><td class="num">{ncl}</td><td class="num">{ncr}</td><td class="num">{pc(ncr, ncl)}</td></tr>')
    tc = ('<div class="table-scroll"><table><tr><th>' + bi('隣り合う二語の種類', 'kind of adjacent word pair') + '</th><th class="num">' + bi('二語の組', 'pairs')
          + '</th><th class="num">' + bi('同じ方形に入る', 'in one quadrat') + '</th><th class="num">' + bi('割合', 'share') + '</th></tr>' + crow + '</table></div>')

    # per section
    secs = {}
    for x in cr:
        secs.setdefault(x['sec'], []).append(x)
    def skey(s): return s.replace('sections-', 'section-')
    prow = ''
    for s_ in sorted(secs, key=skey):
        xs = secs[s_]
        prow += (f'<tr><td>{xs[0]["secLabel"]}</td><td>{bi("読める", "readable") if xs[0]["readable"] else bi("傷んでいる", "damaged")}</td>'
                 f'<td class="num">{len(xs)}</td><td class="num">{sum(1 for x in xs if x["transposed"])}</td></tr>')
    tp = ('<div class="table-scroll"><table><tr><th>' + bi('節', 'section') + '</th><th>' + bi('節の状態', 'state of the section') + '</th><th class="num">' + bi('語の境目をまたぐ方形', 'quadrats across a word cut')
          + '</th><th class="num">' + bi('うち転置の例を含む', 'of which hold a transposition case') + '</th></tr>' + prow + '</table></div>')

    # full list
    lrow = ''
    for x in cr:
        lrow += (f'<tr><td>{x["secLabel"]}</td><td>{html.escape(x["line"])}</td><td>{html.escape(" · ".join(x["words"]))}</td>'
                 f'<td class="signs">{glyphs(x["signs"]) if len(x["signs"]) <= 8 else bi("カルトゥーシュ", "cartouche")}</td></tr>')
    tl = ('<div class="table-scroll"><table><tr><th>' + bi('節', 'section') + '</th><th>' + bi('行', 'line') + '</th><th>' + bi('方形にある語', 'words in the quadrat')
          + '</th><th>' + bi('記号（TEI の順）', 'signs (TEI order)') + '</th></tr>' + lrow + '</table></div>')

    srcs = ''.join(f'<li>{t}</li>' for t, _u in SOURCES)
    g_md = sum(1 for c in cases if c['G']['rel'] == 'X')
    d_cmp = dcount['S'] + dcount['X']
    g_cmp = gcount['S'] + gcount['X']
    lowclass = pcl['other']
    return f'''
<p class="tag">{bi("折りたたみ・2026年12月7日", "Folding · 7 Dec 2026")}</p>
<h1>{bi("折りたたみと読み順：ロゼッタのヒエログリフ", "Folding and reading order on the Rosetta hieroglyphs")}</h1>
<p class="lede">{bi(
 f"層 A は、演算子の木を一つの方形に置いた配置である。ここではその置き方を「折りたたみ」、方形を読んで順序にすることを「広げる」と呼ぶ。折りたたみが語の境目と読み順について何かを教えるかを、ロゼッタのヒエログリフだけで数えた。結論は、書いた順と読む順が違う例は{len(cases)}例（敬意の転置{nh}、書記上の転置{ng}）、語の境目をまたぐ方形は{len(rd)}（読める節）で、どちらも、デモティックやギリシア語が構成素の置き場を変える所には集まらない、である。",
 f"Layer A is the layout that puts an operator tree into one quadrat. Here that placing is called folding, and reading a quadrat into a sequence is called unfolding. This page counts, on the Rosetta hieroglyphs alone, whether the folding tells us anything about word cuts and reading order. Result: writing order differs from reading order in {len(cases)} cases ({nh} honorific, {ng} graphic), and {len(rd)} quadrats cross a word cut (readable sections). Neither group gathers where the Demotic or the Greek change the place of a constituent.")}</p>

<div class="flag">{bi(
 f"<strong>数の出どころ。</strong>前の<a href=\"crossing\">またぐ割合のページ</a>の33％（行 200 / 599）と31％（列 93 / 302）は、中王国の石碑三つ（EA 614・581・567）の数であり、ロゼッタの数ではない。ロゼッタは、読める{len(meta['readableSections'])}節の方形{nq}のうち{qc['crossing']}（{pc(qc['crossing'], nq)}）が語の境目をまたぐ。<a href=\"/layers\">方形と語</a>と同じ数である。",
 f"<strong>Where the numbers come from.</strong> The 33% (rows 200 / 599) and 31% (columns 93 / 302) on <a href=\"crossing\">the crossing page</a> are counts for three Middle Kingdom stelae (EA 614, 581, 567), not for the Rosetta. On the Rosetta, {qc['crossing']} of the {nq} quadrats in the {len(meta['readableSections'])} readable sections ({pc(qc['crossing'], nq)}) cross a word cut. This is the same count as on <a href=\"/layers\">Blocks and words</a>.")}</div>

<h2>{bi("1. 問いと方法", "1. Question and method")}</h2>
<ul>
<li>{bi("<b>問い。</b>(a) ロゼッタのヒエログリフで、書いた順が読む順と違うのはどこか。(b) 語の境目をまたぐ方形はどこか。(c) その場所で、同じ節のデモティックとギリシア語の構成素の順は、ヒエログリフの読む順と同じか、違うか、対応がないか。", "<b>Question.</b> (a) Where, in the Rosetta hieroglyphs, does the writing order differ from the reading order? (b) Which quadrats cross a word cut? (c) At those places, is the order of the constituents in the Demotic and the Greek of the same section the same as the hieroglyphic reading order, different from it, or unaligned?")}</li>
<li>{bi(f"<b>書いた順。</b>RSO の TEI（石の配置）にある記号の順である。TEI は{meta['teiSigns']}記号、RSO の語は{meta['rsoSlots']}の記号枠をもつ。記号の順に合わせると18が違い、TEI だけにある記号が6あり、そのうち{meta['unassignedTeiSigns']}はどの語にも付かなかった。", f"<b>Writing order.</b> The order of the signs in the RSO TEI (the layout of the stone). The TEI has {meta['teiSigns']} signs and the RSO words have {meta['rsoSlots']} sign slots. Lined up in sign order, 18 differ and 6 TEI signs have no slot; {meta['unassignedTeiSigns']} of those were assigned to no word.")}</li>
<li>{bi("<b>読む順。</b>RSO の語の転写である。次の規則で、二つを突き合わせた。H1：複合語の終わりにある敬意の要素（nṯr「神」、nsw「王」、Ḥr）の記号が、語の最初の記号である。H2：同じ型で、複合語が RSO では二語に分かれている（ḥm- と nṯr）。H3：カルトゥーシュで、Ptḥ の記号が mr.y の記号より前にある。G1：カルトゥーシュで、ḏ のコブラ（I10）が ꜥnḫ（S34）より前にある。G2：mtw と ＝tw が一つの方形に入り、m・w・w・t・t と並ぶ。", "<b>Reading order.</b> The RSO transliteration of the word. The two were compared with these rules. H1: the signs of an honorific element at the end of a compound (nṯr “god”, nsw “king”, Ḥr) are the first signs of the word. H2: the same, where the RSO divides the compound into two words (ḥm- and nṯr). H3: in a cartouche, the signs of Ptḥ come before those of mr.y. G1: in a cartouche, the cobra of ḏ (I10) comes before ꜥnḫ (S34). G2: mtw and =tw share one quadrat written m, w, w, t, t.")}</li>
<li>{bi("<b>またぐ方形。</b>一つの方形に、RSO の二つ以上の語の記号がある方形である。方形は TEI の最上位の組で、<a href=\"/layers\">方形と語</a>と同じである。", "<b>Crossing quadrats.</b> A quadrat that holds signs of two or more RSO words. A quadrat is an outermost group of the TEI, as on <a href=\"/layers\">Blocks and words</a>.")}</li>
<li>{bi("<b>デモティックとギリシア語との照合。</b>ヒエログリフの語とデモティック・ギリシア語の語を一語ずつ結ぶ表は、形の一致、名の一致、枠の行で結んだ対を除いて、ない。だから、(a) の各例は同じ節のデモティックとギリシア語の語を読んで判定した。(b) の方形は、その二語がどちらも結ばれた対に入っているときだけ、対応があると数えた。", "<b>Cross-check with the Demotic and the Greek.</b> There is no word-to-word table linking the hieroglyphic words to the Demotic and Greek words, apart from the pairs made by form match, name match and frame rows. So each case in (a) was judged by reading the Demotic and the Greek of the same section. A quadrat in (b) counts as aligned only when two of its words are both in such pairs.")}</li>
</ul>

<h2>{bi("2. 書いた順と読む順が違う例", "2. Where writing order differs from reading order")}</h2>
<p>{bi(
 f"ロゼッタのヒエログリフには{len(cases)}例ある。敬意の転置が{nh}例、書記上の転置が{ng}例である。敬意の転置は、神や王を表す語を、結ばれた語より先に書いて、あとで読む。書記上の転置は、敬意とは関係なく、記号の並びが読みの順と違う。ガーディナーは、敬意の転置を純粋に書記上のものとし、話す順に読むとする（§57、p. 51）。Peust は、これを書法上の転置から分けて論じる（出典）。カルトゥーシュの{n_cart}つ（§38・§52・§58）は、<a href=\"ptolemy\">d20 を石で読む</a>で石に当たって読んだ三つと同じである。",
 f"The Rosetta hieroglyphs have {len(cases)} cases: {nh} honorific and {ng} graphic. In honorific transposition a word for a god or king is written ahead of the word it is bound to and read after it. In graphic transposition the order of the signs differs from the reading for a reason that has nothing to do with respect. Gardiner treats honorific transposition as purely graphic and read in spoken order (§57, p. 51); Peust treats it separately from calligraphic transpositions (sources). The {n_cart} cartouches (§38, §52, §58) are the three read against the stone on <a href=\"ptolemy\">d20 on the stone</a>.")}</p>
{ta}
<p class="meta">{bi("デモティックとギリシア語の欄の「同じ」は、ヒエログリフの読む順と同じ、の意味である。「対応なし」は、その句が節にない、または一語になっていて順がない、の意味である。ギリシア語の語は OGIS 90 の本文である。", "“Same” in the Demotic and Greek columns means the same as the hieroglyphic reading order. “Unaligned” means that the phrase is not in the clause, or is one word and so has no order. The Greek words are the text of OGIS 90.")}</p>
<p>{bi(
 f"<b>数えなかったもの。</b>ḥw.t-nṯr で nṯr が ḥwt の記号の内側に入るもの（§34・§45・§51）が{n_nested}例ある。記号の順は O6、R8 で、読む順と同じなので数えない。方形が INS_ の挿入を使うものは{n_ins}ある（カルトゥーシュと上の{n_nested}例を含む）。これは配置の符号化で、語の読む順の問題としては数えない。",
 f"<b>Not counted.</b> In ḥw.t-nṯr, {n_nested} cases (§34, §45, §51) set nṯr inside the ḥwt sign. The signs run O6, R8, which is the reading order, so they are not counted. {n_ins} quadrats use an INS_ insertion (including the cartouches and those {n_nested} cases). That is a layout encoding and is not counted as a question of the reading order of words.")}</p>

<h2>{bi("3. 語の境目をまたぐ方形", "3. Quadrats that cross a word cut")}</h2>
<p>{bi(
 f"読める{len(meta['readableSections'])}節では、方形{nq}のうち、一語の全体を収めるものが{qc['oneWord']}、一語の一部のものが{qc['partOfWord']}、二つ以上の語の記号を収めるものが{qc['crossing']}（{pc(qc['crossing'], nq)}）である。傷んだ{n_dam_sec}節には、さらに{len(dm)}ある。合わせて{len(cr)}で、そのうちカルトゥーシュが{n_cart}である。全部を下の「全{len(cr)}の一覧」に置いた。",
 f"In the {len(meta['readableSections'])} readable sections, of {nq} quadrats {qc['oneWord']} hold the whole of one word, {qc['partOfWord']} hold part of one word, and {qc['crossing']} ({pc(qc['crossing'], nq)}) hold signs of two or more words. The {n_dam_sec} damaged sections have {len(dm)} more. That makes {len(cr)} in all, {n_cart} of them cartouches. All of them are in the list “All {len(cr)} quadrats” below.")}</p>
{tp}
<h3>{bi("隣り合う語の種類ごとの割合", "The share by kind of adjacent word pair")}</h3>
<p>{bi(
 f"読める節で隣り合う二語（{ncl}組）を、種類ごとに数えた。同じ方形に入る組は{ncr}（{pc(ncr, ncl)}）である。接尾代名詞（{pcl['suffix']['inOneQuadrat']} / {pcl['suffix']['pairs']}）と nb「各」（{pcl['nb']['inOneQuadrat']} / {pcl['nb']['pairs']}）は、そのほかの組（{lowclass['inOneQuadrat']} / {lowclass['pairs']}、{pc(lowclass['inOneQuadrat'], lowclass['pairs'])}）よりずっと同じ方形に入りやすい。一つの方形に二組以上が入る場合があるので、組の数は方形の数と一致しない。",
 f"The adjacent word pairs of the readable sections ({ncl} pairs) were counted by kind. {ncr} pairs ({pc(ncr, ncl)}) share a quadrat. Suffix pronouns ({pcl['suffix']['inOneQuadrat']} / {pcl['suffix']['pairs']}) and nb “each” ({pcl['nb']['inOneQuadrat']} / {pcl['nb']['pairs']}) share a quadrat far more often than the other pairs ({lowclass['inOneQuadrat']} / {lowclass['pairs']}, {pc(lowclass['inOneQuadrat'], lowclass['pairs'])}). A quadrat can hold two or more pairs, so the number of pairs is not the number of quadrats.")}</p>
{tc}
<details><summary>{bi(f"全{len(cr)}の一覧", f"All {len(cr)} quadrats")}</summary>
{tl}
</details>

<h2>{bi("4. デモティックとギリシア語との照合", "4. Cross-check with the Demotic and the Greek")}</h2>
{ts}
<ul>
<li>{bi(f"<b>書いた順と読む順が違う{len(cases)}例。</b>デモティックに比べられる語があるのは{d_cmp}例で、{dcount['S']}例がヒエログリフの読む順と同じ、書いた順と同じだけで読む順と違うものは{dcount['X']}例である。ギリシア語で比べられるのは{g_cmp}例で、読む順と同じ{gcount['S']}、違う{gcount['X']}である。違う一例は §58 の md(w).(w)-nṯr で、ギリシア語は形容詞を先に置く（「聖なる文字」）。これは別の構文であり、順が偶然、ヒエログリフの書いた順に合う。", f"<b>The {len(cases)} cases where writing differs from reading.</b> The Demotic has a comparable phrase in {d_cmp} of them; in {dcount['S']} of those it has the hieroglyphic reading order and in {dcount['X']} it differs. The Greek is comparable in {g_cmp}: {gcount['S']} follow the reading order and {gcount['X']} differs. The one that differs is md(w).(w)-nṯr in §58, where the Greek puts the adjective first (“sacred letters”). That is a different construction, and its order happens to match the hieroglyphic writing order.")}</li>
<li>{bi(f"<b>またぐ{len(rd)}方形（読める節）。</b>二つの語がどちらも結ばれた対に入るのは、デモティックで{rdD['S'] + rdD['X']}方形（同じ{rdD['S']}、違う{rdD['X']}）、ギリシア語で{rdG['S'] + rdG['X']}方形（同じ{rdG['S']}、違う{rdG['X']}）だけである。残りは、比べる語の対がない。傷んだ{len(dm)}方形は、すべて比べられない。", f"<b>The {len(rd)} crossing quadrats (readable sections).</b> Two of the words are both in linked pairs in only {rdD['S'] + rdD['X']} quadrats for the Demotic ({rdD['S']} same, {rdD['X']} different) and {rdG['S'] + rdG['X']} for the Greek ({rdG['S']} same, {rdG['X']} different). For the rest there is no pair of words to compare. None of the {len(dm)} quadrats in the damaged sections can be compared.")}</li>
<li>{bi(f"<b>節ごとの比較。</b>定動詞の clause の順は、ヒエログリフが{fv['H'][0]} / {fv['H'][1]}、デモティックが{fv['D'][0]} / {fv['D'][1]}で、動詞が先である。ギリシア語は{fv['G'][0]} / {fv['G'][1]}で、違うのはギリシア語だけである（<a href=\"/order\">順</a>）。読める節のうち、またぐ方形がある割合と、ギリシア語で動詞が先でない clause の割合を{st['n']}節で比べると、順位相関は {st['rho']:+.2f}、並べ替え検定の p は {st['pPermutation']:.2f} で、関係は見えない。", f"<b>Section by section.</b> The finite clauses are verb-initial in {fv['H'][0]} / {fv['H'][1]} for the hieroglyphic and {fv['D'][0]} / {fv['D'][1]} for the Demotic. The Greek has {fv['G'][0]} / {fv['G'][1]}, so only the Greek differs (<a href=\"/order\">Order</a>). Over the {st['n']} readable sections that have both, the share of quadrats that cross a word cut against the share of Greek clauses that are not verb-initial gives a rank correlation of {st['rho']:+.2f} and a permutation p of {st['pPermutation']:.2f}. No relation shows.")}</li>
</ul>

<h2>{bi("5. 判定", "5. Verdict")}</h2>
<div class="flag">{bi(
 f"<strong>集まらない。</strong>転置の{len(cases)}例は、すべて語の中か短い句の中（複合語、称号、mtw ＋代名詞）にあり、動詞・主語・目的語の順を動かすものはない。デモティックが比べられる{d_cmp}例では、どれも読む順に従い、書いた順だけに従うものはない。ギリシア語は{g_cmp}例中{gcount['S']}例が読む順に従う。またぐ方形は、語の種類に従う。接尾代名詞と nb は{pc(pcl['suffix']['inOneQuadrat'], pcl['suffix']['pairs'])}と{pc(pcl['nb']['inOneQuadrat'], pcl['nb']['pairs'])}で同じ方形に入るが、そのほかは{pc(lowclass['inOneQuadrat'], lowclass['pairs'])}である。言語が違う場所で多いのではなく、短い文法語で多い。ただし、語を一語ずつ結ぶ表がなく、またぐ{len(rd)}方形のうち比べられたのは{rdD['S'] + rdD['X']}方形だけなので、この検定は弱い。",
 f"<strong>They do not cluster.</strong> All {len(cases)} transposition cases sit inside a word or a short phrase (a compound, a title, mtw plus a pronoun); none moves a verb, a subject or an object relative to the others. Where the Demotic is comparable ({d_cmp} cases) every one follows the reading order, and none follows the writing order alone. The Greek follows the reading order in {gcount['S']} of {g_cmp}. Crossing follows the kind of word. Suffix pronouns and nb share a quadrat {pc(pcl['suffix']['inOneQuadrat'], pcl['suffix']['pairs'])} and {pc(pcl['nb']['inOneQuadrat'], pcl['nb']['pairs'])} of the time, against {pc(lowclass['inOneQuadrat'], lowclass['pairs'])} for the rest. It is high on short grammatical words, not at the places where the languages differ. But there is no word-by-word table, and only {rdD['S'] + rdD['X']} of the {len(rd)} crossing quadrats could be compared, so the test is weak.")}</div>

<h2>{bi("6. 傷みと不確かさ", "6. Damage and uncertainty")}</h2>
<ul>
<li>{bi(f"ヒエログリフが残るのは28節で、方形と語を安全に突き合わせられるのは{len(meta['readableSections'])}節である。残りの{n_dam_sec}節（§25・§26・§32・§33・§34・§49・§52・§54–55・§58）では、語の区切りが一部だけである。ここに{len(dm)}の方形がある。", f"Hieroglyphic text survives in 28 sections, and quadrats and words can be matched safely in {len(meta['readableSections'])}. In the other {n_dam_sec} (§25, §26, §32, §33, §34, §49, §52, §54–55, §58) the word division is partial. They hold {len(dm)} of the quadrats.")}</li>
<li>{bi("§52 と §58 のカルトゥーシュは、TEI に記号があり、RSO の語に記号がない所（§52 の Ptḥ と mr.y の記号）を含む。敬意の転置と書記上の転置の判定は、TEI の記号の順による。", "The cartouches of §52 and §58 include signs that are in the TEI but not in the RSO words (the signs of Ptḥ and mr.y in §52). The honorific and graphic calls there rest on the order of the TEI signs.")}</li>
<li>{bi("デモティックとギリシア語の欄は、節の語を読んだ私の判定であり、語の対応表ではない。「対応なし」が多いのは、二つの言語が同じ句をヒエログリフと同じ語で言わないからである。", "The Demotic and Greek columns are my judgement from reading the words of the section, not a word alignment. “Unaligned” is common because the other two languages do not say the same phrase with the same words as the hieroglyphs.")} <span class="badge hyp">HYPOTHESIS</span></li>
<li>{bi("ヒエログリフの本文は、各行の端が欠けている。語の数は、残った語の数である。", "Every surviving hieroglyphic line is damaged at its edges, so the counts are of the words that survive.")}</li>
</ul>

<div class="flag spec"><h3>{bi("並行（グラントの承認待ち）", "Parallel (for Grant to approve)")}</h3><p>{bi(
 "このページは、書いた順と読む順を数えただけで、その違いが何であるかは言わない。一つの読みは、敬意の転置を一つの木の上の歩きの並べ替え（規格 v1 §5(b)、WALK_write ≠ WALK_read）として扱う。これが既定で、統語の主張を要らない。もう一つの読みは、先に書かれた要素を移動したものとして扱う（二つの階層位置、Merge や X バーの読み、§5(a)）。これは層 B の議論がそれを求めるときだけ支えられる。ここで数えたのは、デモティックとギリシア語が比べられるとき、読む順に従い、書いた順だけに従うことはない、ということである（デモティック "
 + f"{dcount['S']} / {d_cmp}、ギリシア語 {gcount['S']} / {g_cmp}）。純粋に書記上の並べ替えならそうなると予想できるが、移動の分析がこれと違う予想をするわけではない。折りたたみ（層 A が木を方形に畳み、読むことが広げる）という枠組みと、この{len(cases)}例をデモティックとギリシア語の構成素の移動に結ぶことは、グラントが承認するまでここに置く。",
 "This page counts writing order and reading order and does not say what the difference is. One reading treats honorific transposition as a reorder of the walk over one tree (standard v1 §5(b), WALK_write ≠ WALK_read). That is the default and needs no syntactic claim. A second reading would treat the element written first as moved (two hierarchical positions, a Merge or X-bar reading, §5(a)); that is supported only if a layer-B argument asks for it. What is counted here is that where the Demotic and the Greek are comparable they follow the reading order and never the writing order alone (Demotic "
 + f"{dcount['S']} / {d_cmp}, Greek {gcount['S']} / {g_cmp}). A purely graphic reordering predicts that, but a movement analysis need not predict anything different. The framing of folding (layer A folds a tree into a square and reading unfolds it) and any link from these {len(cases)} cases to constituent movement in the Demotic and the Greek stay here until Grant approves.")}</p></div>

<h2>{bi("主張しないこと", "What is not claimed")}</h2>
<div class="flag">{bi(
 "ここでの木と配置は、字形の置き方の記述であり、ヒエログリフが統語をもつという主張ではない。数えたのは、ロゼッタのヒエログリフの本文であり、中王国の石碑ではない。語の結びつきはデモティックとギリシア語の全体には及ばない。「折りたたみ」は、この頁の用語である。",
 "The trees and layouts here describe how signs are placed. They are not a claim that hieroglyphs have syntax. What was counted is the Rosetta hieroglyphic text, not the Middle Kingdom stelae. The links to the Demotic and the Greek do not cover either text as a whole. “Folding” is this page’s term.")}</div>

<h2>{bi("出典", "Sources")}</h2>
<ul>{srcs}</ul>
<p class="meta">{bi("関連：<a href=\"ptolemy\">d20 石で読む</a>、<a href=\"crossing\">またぐ割合</a>、<a href=\"rosetta\">ロゼッタのヒエログリフ</a>、<a href=\"/layers\">方形と語</a>、<a href=\"/order\">順</a>、<a href=\"/calque\">なぞり</a>。", "Related: <a href=\"ptolemy\">d20 on the stone</a>, <a href=\"crossing\">Crossing rate</a>, <a href=\"rosetta\">Rosetta hieroglyphs</a>, <a href=\"/layers\">Blocks and words</a>, <a href=\"/order\">Order</a>, <a href=\"/calque\">Calque</a>.")}</p>
'''
