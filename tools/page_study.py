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
<p class="tag">{bi("五つの節・2026年12月2日", "Five sections · 2 Dec 2026")}</p>
<h1>{bi("形態と clause", "Morphology and the clause")}</h1>
<p class="lede">{bi(
 "範囲は §37、§38、§43、§45、§47 である。書く層は各語の節のページにあり、ここで取り上げる語だけ再掲する。句の層と clause の層は、綴りに現れている形についてだけ書く。記号の並びは clause の順ではない。",
 "The range is §37, §38, §43, §45 and §47. The writing layer of every word is on that section’s page. Only the words discussed here are repeated. Phrase level and clause level are written only for forms visible in the spelling. The order of the signs is not the order of a clause.")}</p>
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

<h2><a href="/read/section-43">§43</a></h2>
<p>{bi(
 "ヒエログリフに現れている順は jr、jrf、ḫpr、ḥꜣb.w、wr.w である。動詞 ḫpr が名詞 ḥꜣb.w より前にある。ḥꜣb.w wr.w は名詞と直後の形容詞である。うしろで m qb.t =f は前置詞句と接尾代名詞、mtw =tw sḫꜥ は接続の標識が動詞より前にある。デモティックでは nꜣ ḥb.w ꜥꜣ.w が ḫpr より前に書かれる。同じ節でも、名詞と動詞の順は二つの文字で揃わない。ギリシア語は ἐν ταῖς μεγάλαις πανηγύρεσιν で始まる。前置詞と与格の名詞句が最初で、γίνονται は関係節の中の現在三人称複数、συνεξοδεύειν は不定詞である。",
 "The hieroglyphic order attested is jr, jrf, ḫpr, ḥꜣb.w, wr.w. The verb ḫpr is written before the noun ḥꜣb.w. ḥꜣb.w wr.w is a noun and the adjective straight after it. Later, m qb.t =f is a prepositional phrase and a suffix pronoun, and mtw =tw sḫꜥ has the conjunctive marker before the verb. In the Demotic, nꜣ ḥb.w ꜥꜣ.w is written before ḫpr. In the same section, the order of noun and verb is not the same in the two scripts. The Greek begins with ἐν ταῖς μεγάλαις πανηγύρεσιν. A preposition and a dative noun phrase come first. γίνονται is a present third-person plural inside the relative clause, and συνεξοδεύειν is an infinitive.")}</p>
{_cmp(bi, [
    ('動詞の形', 'verb form', 'ḫpr、のちに sḫꜥ', 'ḫpr、のちに dy ḫꜥ', 'γίνονται（現在）、συνεξοδεύειν（不定詞）'),
    ('態', 'voice', bi('受動の印は綴りにない。', 'No passive mark is written.'), bi('受動の印は綴りにない。', 'No passive mark is written.'), bi('γίνονται は中・受動の形。不定詞は能動の形。', 'γίνονται is middle or passive in form. The infinitive is active in form.')),
    ('項の書き方', 'how arguments are written', bi('名詞句 ḥꜣb.w wr.w、前置詞 m、接尾 =f。', 'Noun phrase ḥꜣb.w wr.w, preposition m, suffix =f.'), bi('冠詞 nꜣ の名詞句、mtw =w。', 'A noun phrase with nꜣ, and mtw =w.'), bi('与格の ἐν 句、属格 τῶν ναῶν、対格 τὸν ναόν。', 'An ἐν phrase in the dative, genitive τῶν ναῶν, accusative τὸν ναόν.')),
    ('現れている順', 'order attested', bi('小辞、動詞、名詞。のちに接続標識、動詞。', 'Particles, verb, noun. Later, conjunctive marker, verb.'), bi('名詞句、動詞。のちに接続標識、動詞。', 'Noun phrase, verb. Later, conjunctive marker, verb.'), bi('前置詞句、関係節、不定詞。', 'Prepositional phrase, relative clause, infinitive.')),
])}
{_word(bi, 'section-43', 'ḫp(r)')}

<h2><a href="/read/section-47">§47</a></h2>
<p>{bi(
 "ギリシア語は ὅτι ἐστίν で、ἐστίν は εἰμί の現在直説法三人称単数である。τοῦ βασιλέως は属格で、ποιήσαντος はアオリストの分詞で、その属格の名詞に続く。ヒエログリフは wḥꜥ =f pw と書く。名詞、接尾代名詞、pw の順である。Allen は、名詞句のあとに pw が続く clause を述べる。ここはその形である。動詞が最初の語ではない。デモティックは mtw =w ḫꜣꜥ で始まり、接続の標識が動詞より前にある。うしろに j.jr sḥḏ と書く。",
 "The Greek is ὅτι ἐστίν. ἐστίν is the present indicative, third person singular, of εἰμί. τοῦ βασιλέως is a genitive, and ποιήσαντος is an aorist participle written after that genitive noun. The hieroglyphs write wḥꜥ =f pw. The order is noun, suffix pronoun, pw. Allen describes a clause in which pw follows a noun phrase. This is that shape. The verb is not the first word. The Demotic begins mtw =w ḫꜣꜥ, with the conjunctive marker before the verb. Later it writes j.jr sḥḏ.")}</p>
{_cmp(bi, [
    ('動詞の形', 'verb form', 'pw の前は名詞。のちに s:ḥḏ（使役）', 'ḫꜣꜥ、のちに sḥḏ', 'ἐστίν（現在直説法）、ποιήσαντος（アオリスト分詞）'),
    ('態', 'voice', bi('s:ḥḏ は使役の接頭辞。pw に受動の印はない。', 's:ḥḏ has the causative prefix. pw has no passive mark.'), bi('受動の印は ḫꜣꜥ にない。', 'ḫꜣꜥ has no passive mark.'), bi('ἐστίν は中動の形。ποιήσαντος は能動の分詞。', 'ἐστίν is middle in form. ποιήσαντος is an active participle.')),
    ('項の書き方', 'how arguments are written', bi('接尾 =f、名詞 šmꜥ.w mḥ.w。', 'Suffix =f, the nouns šmꜥ.w mḥ.w.'), bi('mtw =w、名詞句。', 'mtw =w, a noun phrase.'), bi('属格 τοῦ βασιλέως、対格 τὴν χώραν。', 'Genitive τοῦ βασιλέως, accusative τὴν χώραν.')),
    ('現れている順', 'order attested', bi('名詞、接尾、pw。', 'Noun, suffix, pw.'), bi('接続標識、接尾、動詞。', 'Conjunctive marker, suffix, verb.'), bi('ὅτι、動詞、属格の名詞句、分詞。', 'ὅτι, verb, genitive noun phrase, participle.')),
])}
{_word(bi, 'section-47', 's:ḥḏ')}
'''


def lexical(bi):
    return f'''
<p class="tag">{bi("五つの節・2026年12月2日", "Five sections · 2 Dec 2026")}</p>
<h1>{bi("語の意味", "Lexical semantics")}</h1>
<p class="lede">{bi(
 "§37、§38、§43、§45、§47 で、綴りに見える述語を取る。立てる、与える、栄誉を増やす、現す、解釈する。二つの文字の述語を一つに結ぶことは、そう書いたところだけ HYPOTHESIS である。項の役割の話は、下の並行の枠だけに置く。記号の順が統語だとは言わない。",
 "From §37, §38, §43, §45 and §47, the predicates visible in the spelling: to set up, to give, to increase honours, to cause to appear, and to interpret. Joining a predicate across two scripts is HYPOTHESIS, and only where it is marked. Talk of argument roles is only in the parallel box below. The order of the signs is not treated as syntax.")}</p>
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
<li>{bi(
 "現す。§43 のヒエログリフは sḫꜥ、デモティックは dy ḫꜥ と書く。ギリシア語は συνεξοδεύειν である。同じ出来事を指すと読むことは HYPOTHESIS である。綴りが同じだとは言わない。",
 "To cause to appear. §43 writes sḫꜥ in hieroglyphs and dy ḫꜥ in Demotic. The Greek writes συνεξοδεύειν. Reading them as one event is HYPOTHESIS. The spellings are not the same.")}</li>
<li>{bi(
 "解釈する。§47 のヒエログリフは wḥꜥ =f pw と書く。ギリシア語は ἐστίν と属格で、「誰のものか」を書く。二つを一つの述語だとは、ここでは言わない。使役 s:ḥḏ とギリシア語の ἐπιφανῆ を一つに結ぶことも、HYPOTHESIS にとどめる。",
 "To interpret. §47 writes wḥꜥ =f pw in hieroglyphs. The Greek writes ἐστίν and a genitive, saying whose it is. They are not called one predicate here. Joining the causative s:ḥḏ with Greek ἐπιφανῆ also stays HYPOTHESIS.")}</li>
</ul>
<div class="flag spec"><h3>{bi("並行（グラントの承認待ち）", "Parallel (for Grant to approve)")}</h3>
<p>{bi(
 "στῆσαι は、立てられるもの（像）と、場所（神殿）を項に取る、と役割で言うことができる。διδούς は、与えるもの、与えられるもの、受け取る者を項に取る、と役割で言うことができる。これは項の役割の言い方であり、方形の中の記号の順の記述ではない。承認されるまで、層の定義には入れない。",
 "στῆσαι can be described, in terms of roles, as taking the thing set up (the image) and the place (the temple). διδούς can be described as taking the thing given, the person it is given to, and the giver. That is a description of argument roles. It is not a description of the order of signs inside a quadrat. It is not part of the definition of the layers until it is approved.")}</p></div>
<p>{bi(
 "書く層の記号と木は、<a href=\"/read/section-37\">§37</a>、<a href=\"/read/section-38\">§38</a>、<a href=\"/read/section-43\">§43</a>、<a href=\"/read/section-45\">§45</a>、<a href=\"/read/section-47\">§47</a> にある。",
 "The signs and trees of the writing layer are on <a href=\"/read/section-37\">§37</a>, <a href=\"/read/section-38\">§38</a>, <a href=\"/read/section-43\">§43</a>, <a href=\"/read/section-45\">§45</a> and <a href=\"/read/section-47\">§47</a>.")}</p>
'''


ANALYSED = {'section-37', 'section-38', 'section-45'}

# id -> (leipzig, phrase ja, phrase en)
_GLOSS = {
    'PTOL_0805': ('sḫn\\nplan\\nN', '名詞句の頭。あとの nfr がかかる。', 'Head of a noun phrase. nfr follows it.'),
    'PTOL_0810': ('nfr\\ngood\\nADJ', '名詞の直後の形容詞。', 'Adjective straight after the noun.'),
    'PTOL_0815': ('ꜥq\\nenter\\nV', '動詞の語幹。接尾代名詞が直後に付く。', 'Verb stem. The suffix pronoun is written next.'),
    'PTOL_0820': ('=s\\n3SG.F\\nSUF', '動詞 ꜥq の接尾代名詞。', 'Suffix pronoun on the verb ꜥq.'),
    'PTOL_0825': ('m\\nin\\nPREP', '前置詞句 m jb の頭。', 'Head of the prepositional phrase m jb.'),
    'PTOL_0830': ('jb\\nheart\\nN', '前置詞 m の目的語。', 'Object of the preposition m.'),
    'PTOL_0835': ('n(j)\\nof\\nGEN', '間接属格。n(j) のあとに名詞。', 'Indirect genitive: n(j) followed by a noun.'),
    'PTOL_0840': ('wꜥb.w\\npriest\\nN.PL', '間接属格の名詞。', 'Noun of the indirect genitive.'),
    'PTOL_0845': ('n(j)\\nof\\nGEN', 'もう一つの間接属格。', 'A second indirect genitive.'),
    'PTOL_0850': ('jtr.tj\\nchapel\\nN.DU', '間接属格の名詞。うしろは並置。', 'Noun of the indirect genitive. What follows is juxtaposition.'),
    'PTOL_0855': ('Šmꜥ.w\\nUpper.Egypt\\nN', 'jtr.tj の直後。n(j) を挟まない。', 'Straight after jtr.tj, with no n(j) between them.'),
    'PTOL_0860': ('Mḥ.w\\nLower.Egypt\\nN', 'Šmꜥ.w と並ぶ名詞。', 'Noun coordinated with Šmꜥ.w.'),
    'PTOL_0935': ('mtw\\nCNJ', '接続の標識。動詞より前に書かれる。', 'Conjunctive marker, written before the verb.'),
    'PTOL_0936': ('=tw\\nIMPRS\\nSUF', 'mtw に付く非人称の接尾。', 'Impersonal suffix on mtw.'),
    'PTOL_0940': ('s:ꜥḥꜥ\\nCAUS-stand\\nV', '使役の s: と語幹。項はうしろの名詞。', 'Causative s: plus the stem. The noun follows.'),
    'PTOL_0945': ('ẖn.tj\\nstatue\\nN', '動詞のうしろの名詞句。', 'Noun phrase after the verb.'),
    'PTOL_0950': ('n(j)\\nof\\nGEN', '間接属格。王名にかかる。', 'Indirect genitive, on the royal name.'),
    'PTOL_0955': ('nsw-bjtj\\nking\\nN', '間接属格の名詞。', 'Noun of the indirect genitive.'),
    'PTOL_1855': ('ḫft\\nwhen\\nPREP', '前置詞句の頭。šsp.n にかかる。', 'Head of a prepositional phrase, on šsp.n.'),
    'PTOL_1860': ('šsp.n\\nreceive\\nV.n', '語幹 + n。Allen の sdm.n.f の形。', 'Stem plus n. The shape Allen calls sdm.n.f.'),
    'PTOL_1865': ('=f\\n3SG.M\\nSUF', 'šsp.n の接尾代名詞。', 'Suffix pronoun on šsp.n.'),
    'PTOL_1870': ('jꜣw.t\\noffice\\nN', 'šsp.n のうしろの名詞。', 'Noun after šsp.n.'),
    'PTOL_1880': ('wr.t\\ngreat\\nADJ.F', 'jꜣw.t の直後の形容詞。', 'Adjective straight after jꜣw.t.'),
}


def _pre(text):
    return '<pre class="mono">' + html.escape(text).replace('\\n', '\n') + '</pre>'


def _cmp(bi, rows):
    head = ('<div class="table-scroll wide"><table><tr><th>' + bi('項目', 'item')
            + '</th><th>' + bi('ヒエログリフ', 'hieroglyphic')
            + '</th><th>' + bi('デモティック', 'Demotic')
            + '</th><th>' + bi('ギリシア語', 'Greek') + '</th></tr>')
    body = ''
    for ja, en, h, d, g in rows:
        body += '<tr><th>' + bi(ja, en) + '</th><td>' + h + '</td><td>' + d + '</td><td>' + g + '</td></tr>'
    return head + body + '</table></div>'


def reader_block(bi, sec):
    """Phrase, clause and the comparison table for three sections. None elsewhere."""
    if sec == 'section-37':
        phrase = bi(
            'ヒエログリフ。sḫn nfr は名詞と直後の形容詞である。m jb は前置詞句である。n(j) wꜥb.w と n(j) jtr.tj は間接属格で、Allen が n(j) による属格として述べる形である。jtr.tj と Šmꜥ.w のあいだに n(j) はなく、名詞の並置である。デモティック。n ḥꜣty は前置詞句、(n) nꜣ wꜥb.w は冠詞 nꜣ のある名詞句に n が付く。Simpson は、布告のデモティックで n が前置詞にも属格にも書かれる、と扱う。ギリシア語。ἀγαθῆι τύχηι は与格の名詞句、τοῖς ἱερεῦσι も与格、τῶν ἱερῶν は属格、τὰ ὑπάρχοντα τίμια は対格である。',
            'Hieroglyphic. sḫn nfr is a noun and the adjective written straight after it. m jb is a prepositional phrase. n(j) wꜥb.w and n(j) jtr.tj are indirect genitives, the genitive with n(j) as Allen describes it. There is no n(j) between jtr.tj and Šmꜥ.w: the nouns are juxtaposed. Demotic. n ḥꜣty is a prepositional phrase, and (n) nꜣ wꜥb.w is n on a noun phrase with the article nꜣ. Simpson treats n in the Demotic of the decrees as both the preposition and the genitive. Greek. ἀγαθῆι τύχηι is a dative noun phrase, τοῖς ἱερεῦσι is dative too, τῶν ἱερῶν is genitive, and τὰ ὑπάρχοντα τίμια is accusative.')
        clause = bi(
            'ヒエログリフで、この範囲に現れている順は sḫn、nfr、ꜥq、=s、m、jb である。動詞の語幹 ꜥq の直後が接尾代名詞 =s で、そのあとが前置詞である。デモティックで、この範囲に現れている順は pḥ、=s、n、ḥꜣty である。動詞が接尾代名詞より前にある。ギリシア語では ἀγαθῆι τύχηι が ἔδοξεν より前にあり、動詞が最初の語ではない。ἔδοξεν はアオリスト直説法で、ἐπαύξειν は現在不定詞である。Smyth は、決定の動詞の補いを不定詞として述べる。三つの文字で、動詞が最初かどうかは揃わない。',
            'In the hieroglyphs the order attested in this stretch is sḫn, nfr, ꜥq, =s, m, jb. The suffix pronoun =s is written straight after the stem ꜥq, and the preposition follows. In the Demotic the order attested in this stretch is pḥ, =s, n, ḥꜣty. The verb is written before the suffix pronoun. In the Greek, ἀγαθῆι τύχηι stands before ἔδοξεν, so the verb is not the first word. ἔδοξεν is an aorist indicative and ἐπαύξειν is a present infinitive. Smyth describes the infinitive as the complement of a verb of deciding. Whether the verb comes first is not the same in the three scripts.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'ꜥq（語幹）', 'pḥ（語幹）+ =s', 'ἔδοξεν（アオリスト直説法）、ἐπαύξειν（現在不定詞）'),
            ('態', 'voice', bi('受動の印は綴りにない。', 'No passive mark is written.'), bi('受動の印は綴りにない。', 'No passive mark is written.'), bi('ἔδοξεν は能動の形。', 'ἔδοξεν is active in form.')),
            ('項の書き方', 'how arguments are written', bi('接尾 =s、前置詞 m、間接属格 n(j)。', 'Suffix =s, preposition m, indirect genitive n(j).'), bi('接尾 =s、前置詞 n、冠詞 nꜣ の名詞句。', 'Suffix =s, preposition n, a noun phrase with nꜣ.'), bi('与格、属格、対格、不定詞。', 'Dative, genitive, accusative, infinitive.')),
            ('現れている順', 'order attested', bi('名詞、形容詞、動詞、接尾、前置詞。', 'Noun, adjective, verb, suffix, preposition.'), bi('動詞、接尾、前置詞。', 'Verb, suffix, preposition.'), bi('与格の句、動詞、与格の名詞句、不定詞。', 'Dative phrase, verb, dative noun phrase, infinitive.')),
        ])
        gloss = _pre('sḫn   nfr   ꜥq     =s\\nm     jb\\nn(j)  wꜥb.w\\nplan  good  enter  3SG.F\\nin    heart\\nof   priest.PL')
        return phrase, clause, table, gloss
    if sec == 'section-38':
        phrase = bi(
            'ヒエログリフ。ẖn.tj n(j) nsw-bjtj は名詞と間接属格である。デモティック。wꜥ twtw (n) pr-ꜥꜣ は名詞句と n である。ギリシア語。εἰκόνα は対格の名詞、ἐν ἑκάστῳ ἱερῷ は前置詞と与格、τοῦ βασιλέως は属格である。',
            'Hieroglyphic. ẖn.tj n(j) nsw-bjtj is a noun and an indirect genitive. Demotic. wꜥ twtw (n) pr-ꜥꜣ is a noun phrase and n. Greek. εἰκόνα is an accusative noun, ἐν ἑκάστῳ ἱερῷ is a preposition and a dative, and τοῦ βασιλέως is a genitive.')
        clause = bi(
            'ヒエログリフに現れている順は mtw、=tw、s:ꜥḥꜥ、ẖn.tj、n(j) である。接続の標識が動詞より前にある。動詞が最初の語ではない。デモティックも mtw =w のあとに dy.t-ꜥḥꜥ と書く。ギリシア語のこの節は στῆσαι で始まる。アオリスト不定詞が最初の語で、§37 の ἔδοξεν から続く。Smyth の、決議の不定詞にあたる形である。',
            'The hieroglyphic order attested is mtw, =tw, s:ꜥḥꜥ, ẖn.tj, n(j). The conjunctive marker is written before the verb. The verb is not the first word. The Demotic also writes dy.t-ꜥḥꜥ after mtw =w. This Greek clause begins with στῆσαι. An aorist infinitive is the first word, continuing ἔδοξεν in §37. That is the infinitive of a resolution, as Smyth describes it.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 's:ꜥḥꜥ（使役の s: + 語幹）', 'dy.t-ꜥḥꜥ（mtw =w のあと）', 'στῆσαι（アオリスト不定詞）、διδούς（現在分詞）'),
            ('態', 'voice', bi('使役の接頭辞がある。受動の印はない。', 'A causative prefix is written. No passive mark.'), bi('受動の印は綴りにない。', 'No passive mark is written.'), bi('στῆσαι は能動の不定詞。', 'στῆσαι is an active infinitive.')),
            ('項の書き方', 'how arguments are written', bi('名詞 ẖn.tj、間接属格 n(j)。', 'The noun ẖn.tj, indirect genitive n(j).'), bi('名詞 twtw、n と pr-ꜥꜣ。', 'The noun twtw, n and pr-ꜥꜣ.'), bi('対格 εἰκόνα、与格の ἐν 句、属格。', 'Accusative εἰκόνα, an ἐν phrase in the dative, a genitive.')),
            ('現れている順', 'order attested', bi('接続標識、接尾、動詞、名詞。', 'Conjunctive marker, suffix, verb, noun.'), bi('接続標識、接尾、動詞。', 'Conjunctive marker, suffix, verb.'), bi('不定詞、属格、対格、前置詞句。', 'Infinitive, genitive, accusative, prepositional phrase.')),
        ])
        gloss = _pre('mtw   =tw    s:ꜥḥꜥ       ẖn.tj   n(j)\\nCNJ   IMPRS  CAUS-stand  statue  of')
        return phrase, clause, table, gloss
    if sec == 'section-45':
        phrase = bi(
            'ヒエログリフ。r ḥw.t-nṯr は前置詞と名詞で、ḥw.t-nṯr は二つの名詞の並置（直接の属格の形）である。jꜣw.t wr.t は名詞と直後の形容詞である。ギリシア語。τὰ νομιζόμενα は対格の名詞句、τῇ παραλήψει は与格、τῆς βασιλείας は属格である。',
            'Hieroglyphic. r ḥw.t-nṯr is a preposition and a noun, and ḥw.t-nṯr is two nouns juxtaposed, the shape of a direct genitive. jꜣw.t wr.t is a noun and the adjective straight after it. Greek. τὰ νομιζόμενα is an accusative noun phrase, τῇ παραλήψει is dative, and τῆς βασιλείας is genitive.')
        clause = bi(
            'ヒエログリフに šsp.n =f がある。語幹、n、接尾代名詞の順で、Allen が sdm.n.f と呼ぶ形である。ḫft がその前に書かれる。この形の時制は、ここでは決めない。ギリシア語は ὅπως のあとに συντελεσθῇ と書く。アオリスト受動の接続法である。Smyth は ὅπως と接続法を、目的の clause の形として述べる。動詞が ὅπως より前にはない。',
            'The hieroglyphs write šsp.n =f. The order is stem, n, suffix pronoun, the shape Allen calls the sdm.n.f. ḫft is written before it. The tense of this shape is not decided here. The Greek writes συντελεσθῇ after ὅπως. It is the aorist passive subjunctive. Smyth describes ὅπως with the subjunctive as the shape of a purpose clause. The verb is not written before ὅπως.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'šsp.n（sdm.n.f の形）+ =f', 'ḫpr（mtw pꜣ sḫnt のあと）', 'συντελεσθῇ（アオリスト受動接続法）'),
            ('態', 'voice', bi('受動の印は šsp.n にない。', 'šsp.n has no passive mark.'), bi('受動の印は ḫpr にない。', 'ḫpr has no passive mark.'), bi('συντελεσθῇ は受動の形。', 'συντελεσθῇ is passive in form.')),
            ('項の書き方', 'how arguments are written', bi('接尾 =f、前置詞 ḫft と r。', 'Suffix =f, prepositions ḫft and r.'), bi('主語は pꜣ sḫnt、n と名詞句。', 'The subject is pꜣ sḫnt, with n and a noun phrase.'), bi('対格 τὰ νομιζόμενα、与格、属格。', 'Accusative τὰ νομιζόμενα, a dative, a genitive.')),
            ('現れている順', 'order attested', bi('前置詞 ḫft、動詞、接尾、名詞。', 'Preposition ḫft, verb, suffix, noun.'), bi('mtw、名詞句、動詞。', 'mtw, noun phrase, verb.'), bi('ὅπως、動詞、対格の名詞句。', 'ὅπως, verb, accusative noun phrase.')),
        ])
        gloss = _pre('ḫft    šsp.n    =f\\nwhen   receive  3SG.M\\nV.n')
        return phrase, clause, table, gloss
    return None


def word_layers(bi, sec, wid):
    """Phrase and clause cells for one word. None if this section is not analysed."""
    if sec not in ANALYSED:
        return None
    g = _GLOSS.get(wid)
    if not g:
        return (bi('上の句の記述の外である。', 'Outside the phrase described above.'),
                bi('上の clause の記述を見よ。', 'See the clause note above.'))
    return (bi(g[1], g[2]),
            bi('上の clause の記述に含まれる。', 'Included in the clause note above.'))


def word_gloss(wid):
    g = _GLOSS.get(wid)
    if not g:
        return ''
    return '<pre class="mono">' + html.escape(g[0]).replace('\\n', '\n') + '</pre>'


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
