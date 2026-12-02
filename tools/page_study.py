"""Morphosyntax and lexical notes for three Rosetta sections, plus the licence page.

The forms below are read off the transliteration and the Greek spelling.
A clause label that is not the spelling itself is marked HYPOTHESIS.
Thematic roles sit only in the parallel box.
"""
import html
import json
from pathlib import Path

import page_reader as PR

ROOT = Path(__file__).resolve().parent.parent


def _word(bi, section, translit):
    pilot = json.load(open(ROOT / 'data/rosetta/pilot-mdc.json', encoding='utf8'))
    w = next(x for x in pilot['wordsOut'] if x['section'] == section and x['translit'] == translit)
    roles = ' '.join(html.escape(r) for r in (w.get('b') or {}).get('roles') or [])
    bracket = (w.get('b') or {}).get('B') or ''
    try:
        bsvg = '<div class="svgscroll">' + PR._b_svg(bracket) + '</div>' if bracket else ''
    except Exception:
        bsvg = ''
    return f'''<article class="word">
<p><b>{html.escape(translit)}</b> <span class="mono">{html.escape("-".join(w.get("codes") or []))}</span>
· <a href="/read/{section}">{PR._label(section)}</a></p>
<div class="layers4">
<div><h3>{bi("書く層", "Writing layer")}</h3><p class="signs">{PR._glyphs(w.get("codes") or [], bi)}</p>{bsvg}</div>
<div><h3>{bi("語の層", "Word level")}</h3><p>{roles}</p><p class="meta">HYPOTHESIS</p></div>
</div></article>'''


def morphosyntax(bi):
    return f'''
<p class="tag">{bi("三つの節・2026年12月2日", "Three sections · 2 Dec 2026")}</p>
<h1>{bi("形態と clause", "Morphology and the clause")}</h1>
<p class="lede">{bi(
 "最初の範囲は §37、§38、§45 である。三つの文字が揃い、ギリシア語の形が綴りから読める。書く層は各語の節のページにあり、ここで取り上げる語だけ再掲する。句の層と clause の層は、綴りに現れている形についてだけ書く。記号の並びは clause の順ではない。",
 "The first range is §37, §38 and §45. All three scripts are present, and the Greek forms can be read from the spelling. The writing layer of every word is on that section’s page. Only the words discussed here are repeated. Phrase level and clause level are written only for forms visible in the spelling. The order of the signs is not the order of a clause.")}</p>
<p>{bi(
 "文法書は言い換えて引く。頁は、この作業では開いて確かめていない。James P. Allen, Middle Egyptian。Antonio Loprieno, Ancient Egyptian。R. S. Simpson, Demotic Grammar in the Ptolemaic Sacerdotal Decrees。Herbert Weir Smyth, Greek Grammar。",
 "The grammars are paraphrased. Their pages were not checked in this pass. James P. Allen, Middle Egyptian. Antonio Loprieno, Ancient Egyptian. R. S. Simpson, Demotic Grammar in the Ptolemaic Sacerdotal Decrees. Herbert Weir Smyth, Greek Grammar.")}</p>

<h2><a href="/read/section-37">§37</a></h2>
<p>{bi(
 "ギリシア語は ἔδοξεν で始まる決議の形である。ἔδοξεν は δοκέω のアオリスト・直説法・三人称単数である。τοῖς ἱερεῦσι は与格の複数で、決議をした人々を指す。τῶν … ἱερῶν は属格で、「国中の神殿の」である。ἐπαύξειν は現在不定詞で、決議の中身を受ける。Smyth は、決定を表す動詞の補いとして不定詞を説明する。ここはその形である。",
 "The Greek opens in the shape of a resolution, ἔδοξεν. ἔδοξεν is the aorist indicative, third person singular, of δοκέω. τοῖς ἱερεῦσι is a dative plural, the people who resolved. τῶν … ἱερῶν is a genitive, “of the temples throughout the country”. ἐπαύξειν is a present infinitive and carries what was resolved. Smyth describes the infinitive as the complement of verbs of deciding. This is that shape.")}</p>
<p>{bi(
 "ヒエログリフの転写は ꜥq =s m jb と続く。ꜥq のあとに接尾代名詞 =s があり、そのあとに前置詞 m と jb がある。m jb は前置詞句、n wꜥb.w は n に名詞が続く属格の書き方である。Allen は、中エジプト語の動詞の clause を、動詞、その次に主語、として記述する。この並びは動詞の語幹、接尾代名詞、前置詞の順である。プトレマイオス時代のこの箇所にその記述を当てることは HYPOTHESIS である。方形の中の記号の順から読んだものではない。",
 "The hieroglyphic transliteration continues ꜥq =s m jb. The suffix pronoun =s is written after ꜥq, and the preposition m and jb follow. m jb is a prepositional phrase. n wꜥb.w is the genitive writing, n followed by a noun. Allen describes a Middle Egyptian verbal clause as the verb and then the subject. This stretch is stem, then suffix pronoun, then preposition. Applying that description to this Ptolemaic passage is HYPOTHESIS. It is not read from the order of signs inside a quadrat.")}</p>
{_word(bi, 'section-37', 'ꜥq')}

<h2><a href="/read/section-38">§38</a></h2>
<p>{bi(
 "ギリシア語 στῆσαι は ἵστημι のアオリスト不定詞である。§37 の ἔδοξεν から続く決議の不定詞である。ἐν ἑκάστῳ ἱερῷ は前置詞句である。διδούς は δίδωμι の現在分詞である。",
 "Greek στῆσαι is the aorist infinitive of ἵστημι. It continues the resolution’s infinitive after ἔδοξεν in §37. ἐν ἑκάστῳ ἱερῷ is a prepositional phrase. διδούς is the present participle of δίδωμι.")}</p>
<p>{bi(
 "ヒエログリフの転写は mtw =tw s:ꜥḥꜥ で始まる。s: は語幹 ꜥḥꜥ の上の使役の接頭辞である。mtw は、Simpson がプトレマイオス時代の神官布告のデモティックで接続法として扱う形と同形である。この節のヒエログリフにその呼び方を当てることは HYPOTHESIS である。",
 "The hieroglyphic transliteration begins mtw =tw s:ꜥḥꜥ. s: is the causative prefix on the stem ꜥḥꜥ. mtw has the same shape as the form Simpson treats as the conjunctive in the Demotic of the Ptolemaic priestly decrees. Applying that name to the hieroglyphs of this section is HYPOTHESIS.")}</p>
{_word(bi, 'section-38', 's:ꜥḥꜥ')}

<h2><a href="/read/section-45">§45</a></h2>
<p>{bi(
 "ギリシア語は ὅπως に続き、συντελεσθῇ で受ける。συντελεσθῇ はアオリスト・受動・接続法である。ὅπως と接続法は、目的を表す clause の書き方として Smyth が扱う形である。",
 "The Greek continues with ὅπως and συντελεσθῇ. συντελεσθῇ is the aorist passive subjunctive. ὅπως with the subjunctive is a shape Smyth treats as a purpose clause.")}</p>
<p>{bi(
 "ヒエログリフの転写に šsp.n =f がある。語幹、n、接尾代名詞の順である。Allen はこの形を sdm.n.f と呼ぶ。ここではその呼び方を、綴りの形に対して使う。clause の中での働きは決めていない。",
 "The hieroglyphic transliteration has šsp.n =f. The order is stem, n, suffix pronoun. Allen calls that shape the sdm.n.f. The name is used here for the shape of the spelling. Its role inside the clause is not decided.")}</p>
{_word(bi, 'section-45', 'šsp.n')}
'''


def lexical(bi):
    return f'''
<p class="tag">{bi("三つの節・2026年12月2日", "Three sections · 2 Dec 2026")}</p>
<h1>{bi("語の意味", "Lexical semantics")}</h1>
<p class="lede">{bi(
 "§37、§38、§45 で、三つの言語にまたがって見える述語を三つだけ取る。立てる、与える、栄誉を増やす。項の役割の話は、下の並行の枠だけに置く。記号の順が統語だとは言わない。",
 "From §37, §38 and §45, three predicates that can be seen across the scripts: to set up, to give, and to increase honours. Talk of argument roles is only in the parallel box below. The order of the signs is not treated as syntax.")}</p>
<ul>
<li>{bi(
 "立てる。ギリシア語 στῆσαι（ἵστημι のアオリスト不定詞）。ヒエログリフは s:ꜥḥꜥ で、立つことを表す語幹に使役の s: が付く。対象は像、場所は神殿、とギリシア語の ἐν 句が書く。",
 "To set up. Greek στῆσαι, the aorist infinitive of ἵστημι. The hieroglyphs write s:ꜥḥꜥ, the stem “stand” with the causative s:. The Greek ἐν phrase writes the place as the temple, and the thing set up is the image.")}</li>
<li>{bi(
 "与える。ギリシア語 διδούς（δίδωμι の現在分詞）。与えるものと、与えられるものは、分詞の隣の名詞句として現れる。ヒエログリフ側の一語への対応は、ここでは決めない。",
 "To give. Greek διδούς, the present participle of δίδωμι. What is given, and the person it is given to, appear as noun phrases next to the participle. A one-word match on the hieroglyphic side is not decided here.")}</li>
<li>{bi(
 "栄誉を増やす。ギリシア語 ἐπαύξειν（αὐξάνω の現在不定詞に ἐπι-）。§37 の決議の不定詞である。目的語は τὰ ὑπάρχοντα τίμια、「今ある栄誉」である。",
 "To increase honours. Greek ἐπαύξειν, the present infinitive of αὐξάνω with ἐπι-. It is the infinitive of the resolution in §37. The object is τὰ ὑπάρχοντα τίμια, the honours already in place.")}</li>
</ul>
<div class="flag spec"><h3>{bi("並行（グラントの承認待ち）", "Parallel (for Grant to approve)")}</h3>
<p>{bi(
 "στῆσαι は、立てられるもの（像）と、場所（神殿）を項に取る、と役割で言うことができる。διδούς は、与えるもの、与えられるもの、受け取る者を項に取る、と役割で言うことができる。これは項の役割の言い方であり、方形の中の記号の順の記述ではない。承認されるまで、層の定義には入れない。",
 "στῆσαι can be described, in terms of roles, as taking the thing set up (the image) and the place (the temple). διδούς can be described as taking the thing given, the person it is given to, and the giver. That is a description of argument roles. It is not a description of the order of signs inside a quadrat. It is not part of the definition of the layers until it is approved.")}</p></div>
<p>{bi(
 "書く層の記号と木は、<a href=\"/read/section-37\">§37</a>、<a href=\"/read/section-38\">§38</a>、<a href=\"/read/section-45\">§45</a> にある。",
 "The signs and trees of the writing layer are on <a href=\"/read/section-37\">§37</a>, <a href=\"/read/section-38\">§38</a> and <a href=\"/read/section-45\">§45</a>.")}</p>
'''


def licences(bi):
    return f'''
<h1>{bi("出典とライセンス", "Sources and licences")}</h1>
<p class="lede">{bi(
 "ロゼッタの研究で公開する資料と、公開しない資料を分ける。字形の参照の出典は<a href=\"/hieroglyphs/sources\">ヒエログリフの出典</a>にある。",
 "What the Rosetta study publishes, and what it does not. The sources of the glyph reference are on <a href=\"/hieroglyphs/sources\">Hieroglyph sources</a>.")}</p>
<ul>
<li>{bi(
 "デモティックの文。Hugging Face の tla-demotic-v18-premium、train。TLA、Daniel A. Werning / BBAW。CC BY-SA 4.0。ドイツ語訳はページに載せない。",
 "The Demotic sentences. tla-demotic-v18-premium on Hugging Face, train split. TLA, Daniel A. Werning / BBAW. CC BY-SA 4.0. The German translation is not put on the page.")}</li>
<li>{bi(
 "ギリシア語。Wilhelm Dittenberger, Orientis Graeci Inscriptiones Selectae I, no. 90, 1903。パブリックドメイン。2026年12月2日に PHI Greek Inscriptions の本文 219002 から読んだ。",
 "The Greek. Wilhelm Dittenberger, Orientis Graeci Inscriptiones Selectae I, no. 90, 1903. Public domain. Read on 2 Dec 2026 from PHI Greek Inscriptions, text 219002.")}</li>
<li>{bi(
 "ヒエログリフの石の符号。Rosetta Stone Online の TEI（Werning ほか、OSF）。CC BY-SA 4.0。",
 "The hieroglyphic sign codes of the stone. The TEI of Rosetta Stone Online (Werning et al., OSF). CC BY-SA 4.0.")}</li>
<li>{bi(
 "TLA のヒエログリフ本文は、学術的な引用の範囲で、節のページの転写と版の配置に使う。ドイツ語訳は載せない。",
 "The TLA hieroglyphic text is used, within academic quotation, for the transliteration and the edition layout on the section pages. The German translation is not given.")}</li>
<li>{bi(
 "RSO のウェブサイトの注釈と、tla-lemmas.json は内部資料である。公開しない。節のページに RSO のグロスはない。",
 "The annotations on the RSO website, and tla-lemmas.json, are internal. They are not published. The section pages do not carry the RSO glosses.")}</li>
</ul>
<p>{bi(
 "Allen、Loprieno、Simpson、Smyth は著作権のある文法書である。ページでは言い換える。頁番号は、開いて確かめたときだけ書く。",
 "Allen, Loprieno, Simpson and Smyth are copyrighted grammars. The pages paraphrase them. A page number is given only when the printed page was checked.")}</p>
'''
