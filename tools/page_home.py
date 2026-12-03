"""Home: the Rosetta Stone study. The glyph reference lives under /hieroglyphs/."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _label(sec):
    body = sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')
    return '§' + body


def pages(bi):
    align = json.load(open(ROOT / 'data/rosetta/alignment.json', encoding='utf8'))
    dem = json.load(open(ROOT / 'data/rosetta/demotic-map.json', encoding='utf8'))
    grk = json.load(open(ROOT / 'data/rosetta/greek-map.json', encoding='utf8'))
    dem_on = set(dem['counts']['sectionsCoveredList'])
    grk_on = set(grk['counts']['sectionsCoveredList'])
    import suffix_role as SR
    kept = SR.report()
    form_n = {sec: cell['after'] for sec, cell in kept['per'].items()}
    name_n = {}
    for p in grk['nameMatched']:
        name_n[p['section']] = name_n.get(p['section'], 0) + 1
    rows = ''
    both = []
    for u in align['units']:
        sec = u['rsoSection']
        lab = _label(sec)
        d = 'あり' if sec in dem_on else '—'
        g = 'あり' if sec in grk_on else '—'
        extra = []
        if form_n.get(sec):
            extra.append(f'form-matched {form_n[sec]}')
        if name_n.get(sec):
            extra.append(f'name-matched {name_n[sec]}')
        note = '、'.join(extra)
        if sec in dem_on and sec in grk_on and sec in (
                'section-37', 'section-38', 'section-43', 'section-45', 'section-47', 'section-48'):
            both.append(lab)
        rows += (f'<tr><td class="mono"><a href="/read/{sec}">{lab}</a></td><td>{bi("あり", "yes")}</td>'
                 f'<td>{bi(d, "yes" if d == "あり" else "—")}</td>'
                 f'<td>{bi(g, "yes" if g == "あり" else "—")}</td>'
                 f'<td class="mono">{note}</td></tr>')
    start = '、'.join(both)
    return f'''
<p class="tag">{bi("ロゼッタ・ストーン・2026年12月2日", "Rosetta Stone · 2 Dec 2026")}</p>
<h1>{bi("ロゼッタ・ストーンを読む", "Reading the Rosetta Stone")}</h1>
<p class="lede">{bi(
 "大英博物館 EA 24（メンフィス布告、紀元前196年）を、三つの文字と、字形の層とで読み直す。字形はここでも第一の対象であり、奥の参照は<a href=\"/hieroglyphs/\">ヒエログリフ</a>に置く。",
 "British Museum EA 24, the Memphis decree of 196 BCE, re-read through its three scripts and through the writing of the signs. Glyph shape stays a first object of the study. The deep reference is <a href=\"/hieroglyphs/\">Hieroglyphs</a>.")}</p>

<h2 id="path">{bi("読み方", "How to read this")}</h2>
<ol class="steps">
<li>{bi(
 "<strong>まず手引きを読む。</strong>あとのページで使う言葉は、<a href=\"/guide\">読み方の手引き</a>に、石の短い例とともにまとめてある。",
 "<strong>Read the guide first.</strong> The words used on the later pages are gathered, each with a short example from the stone, in the <a href=\"/guide\">reader’s guide</a>.")}</li>
<li>{bi(
 "<strong>次に、ここまでの数を見る。</strong>三つの文字で分かったことは、<a href=\"/findings\">所見</a>に、話題ごとの数と、未決の問いとしてまとめてある。",
 "<strong>Then the counts so far.</strong> What the three scripts have established is on <a href=\"/findings\">Findings</a>, one count per topic, with the open questions.")}</li>
<li>{bi(
 "<strong>次に、定動詞の順を見る。</strong>逐語から数えた順は、<a href=\"/order\">順</a>にある。時制と相は<a href=\"/tense\">時制</a>にある。",
 "<strong>Then the order of the finite verb.</strong> The order counted from the interlinear is on <a href=\"/order\">Order</a>. Tense and aspect are on <a href=\"/tense\">Tense</a>.")}</li>
<li>{bi(
 "<strong>次にこのページ。</strong>石が何か、三つの文字、層の分け方を読む。",
 "<strong>Then this page.</strong> What the stone is, the three scripts, and how the layers are kept apart.")}</li>
<li>{bi(
 "<strong>次に一つの節を選ぶ。</strong>下の表で、ヒエログリフ・デモティック・ギリシア語の揃いを見る。まず " + start + " のいずれかから入る。節を開くページでは、三つの文字を並べ、語ごとに記号と方形と層 B を添える。逐語は節のページの中にあり、<a href=\"/read/section-37#interlinear\">§37</a> から読める。",
 "<strong>Then one section.</strong> The table below shows where the hieroglyphic, Demotic and Greek texts are present. Begin with " + start + ". The section page sets the three scripts side by side, and with each word its signs, its quadrat and its layer B. The interlinear is on the section page, and it can be read from <a href=\"/read/section-37#interlinear\">§37</a>.")}</li>
<li>{bi(
 "<strong>そのあと層をこの順に読む。</strong>書く層は節のページにある。方形の境目が語の境目とどこで合うかは<a href=\"/layers\">方形と語</a>に数えてある。語の層、句の層、clause の層は<a href=\"/morphosyntax\">形態と clause</a>、述語は<a href=\"/lexical\">語の意味</a>である。四つの層は並べるだけで、混ぜない。記号の並びを clause の順だとは言わない。書く層の詳しい参照は<a href=\"/hieroglyphs/\">ヒエログリフ</a>にある。",
 "<strong>Then the layers, in this order.</strong> The writing layer is on the section page. Where a block boundary meets a word boundary is counted on <a href=\"/layers\">Blocks and words</a>. Word level, phrase level and clause level are on <a href=\"/morphosyntax\">Morphology and the clause</a>, and the predicates are on <a href=\"/lexical\">Lexical semantics</a>. The four layers stay side by side and are not folded together. The order of the signs is not treated as the order of the clause. The deep account of the writing layer is <a href=\"/hieroglyphs/\">Hieroglyphs</a>.")}</li>
</ol>

<h2>{bi("石", "The stone")}</h2>
<p>{bi(
 "EA 24 は、メンフィスの神官が紀元前196年に出した布告を、ヒエログリフとデモティックとギリシア語で刻んだ石である。ヒエログリフは石の上の方が欠け、残っているのは RSO が切った28の節である。デモティックとギリシア語は、その範囲を越えて上の方まで残る。",
 "EA 24 carries the decree the priests of Memphis issued in 196 BCE, cut in hieroglyphs, Demotic and Greek. The upper hieroglyphs are lost. What remains is the 28 sections as Rosetta Stone Online divides them. Demotic and Greek continue above that range.")}</p>

<h2>{bi("三つの文字", "The three scripts")}</h2>
<ul>
<li>{bi(
 "ヒエログリフ。残る28節。版の配置と機能の木の試しは<a href=\"/hieroglyphs/rosetta\">ロゼッタのヒエログリフ</a>にある。字形の側であり、clause の主張ではない。",
 "Hieroglyphic. The 28 surviving sections. The edition layout and the function-tree pilot are on <a href=\"/hieroglyphs/rosetta\">Rosetta hieroglyphs</a>. That page is the glyph side, and it makes no claim about clauses.")}</li>
<li>{bi(
 f"デモティック。TLA の v18（CC BY-SA 4.0）から、布告の文を{dem['counts']['sentencesFound']}文取り、RSO の節のデモティック見出し番号で{dem['counts']['sectionsCovered']}節に置いた。",
 f"Demotic. {dem['counts']['sentencesFound']} decree sentences from TLA v18 (CC BY-SA 4.0), placed on {dem['counts']['sectionsCovered']} sections by the Demotic lemma numbers RSO records for those sections.")}</li>
<li>{bi(
 f"ギリシア語。Dittenberger の OGIS I 90（1903年、パブリックドメイン）。石の行は{grk['counts']['greekLines']}行で、ヒエログリフのある節のうち節を持つのは{grk['counts']['sectionsCovered']}である。§33 には、分かれたギリシア語の節がない。ヒエログリフが欠けている1–26行は<a href=\"/read/opening\">冒頭</a>にある。",
 f"Greek. Dittenberger, OGIS I 90 (1903, public domain). The stone has {grk['counts']['greekLines']} lines, and {grk['counts']['sectionsCovered']} of the hieroglyphic sections have a Greek clause. §33 has no Greek clause of its own. Lines 1–26, where the hieroglyphs are lost, are on the <a href=\"/read/opening\">opening</a>.")}</li>
</ul>

<h2>{bi("層", "Layers")}</h2>
<p>{bi(
 "一つの語について、次の四つを並べる。書く層は、描かれた記号と、方形の配置（層 A）と、層 B の役割である。語の層は、語形とグロスである。句の層は、名詞句・前置詞句・属格のまとまりである。clause の層は、clause の種類と、そこに現れている語順である。層のあいだに、記号の順が統語であるという橋は渡さない。",
 "For one word, four layers sit side by side. The writing layer is the signs as drawn, the quadrat layout (layer A), and the layer-B roles. The word level is the form and the gloss. The phrase level is the noun phrase, the prepositional phrase, and the genitive group. The clause level is the kind of clause and the word order attested in it. No bridge is drawn from the order of the signs to syntax.")}</p>

<h2>{bi("節の一覧", "The sections")}</h2>
<p>{bi(
 "表は RSO の28節である。「あり」はその文字の節がデータにあることである。form-matched はデモティックとヒエログリフの見出しの形の対応、name-matched はギリシア語の名前とヒエログリフの見出しの対応で、どちらも HYPOTHESIS である。接尾の役割が違う組を外す前の form-matched は <span data-k=\"form-before\">" + str(kept['before']) + "</span>、外したあとは <span data-k=\"form-after\">" + str(kept['after']) + "</span> である。表の数は、外したあとの数である。",
 "The table is the 28 RSO sections. “Yes” means that script’s clause is in the data. form-matched pairs a Demotic lemma with a hieroglyphic lemma by citation form. name-matched pairs a Greek name with a hieroglyphic lemma. Both are HYPOTHESIS. Before unlike suffix roles are left out, form-matched pairs are <span data-k=\"form-before\">" + str(kept['before']) + "</span>, and after, <span data-k=\"form-after\">" + str(kept['after']) + "</span>. The table gives the count after.")}</p>
<div class="table-scroll wide"><table>
<tr><th>{bi("節", "section")}</th><th>{bi("ヒエログリフ", "hieroglyphic")}</th><th>{bi("デモティック", "Demotic")}</th><th>{bi("ギリシア語", "Greek")}</th><th>{bi("対応", "pairs")}</th></tr>
{rows}
</table></div>
'''
