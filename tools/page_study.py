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

SIMPSON = PR.SIMPSON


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
    body = f'''
<p class="tag">{bi("五つの節・2026年12月2日", "Five sections · 2 Dec 2026")}</p>
<h1>{bi("形態と clause", "Morphology and the clause")}</h1>
<p class="lede">{bi(
 "範囲は §37、§38、§43、§45、§47 である。書く層は各語の節のページにあり、ここで取り上げる語だけ再掲する。句の層と clause の層は、綴りに現れている形についてだけ書く。記号の並びは clause の順ではない。",
 "The range is §37, §38, §43, §45 and §47. The writing layer of every word is on that section’s page. Only the words discussed here are repeated. Phrase level and clause level are written only for forms visible in the spelling. The order of the signs is not the order of a clause.")}</p>
<p>{bi(
 "文法書は言い換える。頁の中は、この作業では開いて確かめていない。James P. Allen, Middle Egyptian。Antonio Loprieno, Ancient Egyptian。" + SIMPSON + "。Herbert Weir Smyth, Greek Grammar。" + SIMPSON + " はデモティックの文法である。ヒエログリフに当てることは HYPOTHESIS である。",
 "The grammars are paraphrased. Pages inside the books were not checked in this pass. James P. Allen, Middle Egyptian. Antonio Loprieno, Ancient Egyptian. " + SIMPSON + ". Herbert Weir Smyth, Greek Grammar. " + SIMPSON + " is a grammar of Demotic. Applying it to the hieroglyphs is HYPOTHESIS.")}</p>

<h2><a href="/read/section-37">§37</a></h2>
<p>{bi(
 "ギリシア語は ἔδοξεν で始まる決議の形である。ἔδοξεν は δοκέω のアオリスト・直説法・三人称単数である。τοῖς ἱερεύσι は与格の複数で、決議をした人々を指す。τῶν … ἱερῶν は属格で、「国中の神殿の」である。ἐπαύξειν は現在不定詞で、決議の中身を受ける。Smyth は、決定を表す動詞の補いとして不定詞を説明する。ここはその形である。",
 "The Greek opens in the shape of a resolution, ἔδοξεν. ἔδοξεν is the aorist indicative, third person singular, of δοκέω. τοῖς ἱερεύσι is a dative plural, the people who resolved. τῶν … ἱερῶν is a genitive, “of the temples throughout the country”. ἐπαύξειν is a present infinitive and carries what was resolved. Smyth describes the infinitive as the complement of verbs of deciding. This is that shape.")}</p>
<p>{bi(
 "ヒエログリフの転写は ꜥq =s m jb と続く。ꜥq のあとに接尾代名詞 =s があり、そのあとに前置詞 m と jb がある。m jb は前置詞句、n wꜥb.w は n に名詞が続く属格の書き方である。語幹の直後に接尾がある綴りを sḏm.f と呼ぶ。Allen は、中エジプト語の動詞の clause を、動詞、その次に主語、として記述する。この並びは動詞の語幹、接尾代名詞、前置詞の順である。プトレマイオス時代のこの箇所にその記述を当てることは HYPOTHESIS である。方形の中の記号の順から読んだものではない。",
 "The hieroglyphic transliteration continues ꜥq =s m jb. The suffix pronoun =s is written after ꜥq, and the preposition m and jb follow. m jb is a prepositional phrase. n wꜥb.w is the genitive writing, n followed by a noun. A spelling with the suffix straight after the stem is called the sḏm.f. Allen describes a Middle Egyptian verbal clause as the verb and then the subject. This stretch is stem, then suffix pronoun, then preposition. Applying that description to this Ptolemaic passage is HYPOTHESIS. It is not read from the order of signs inside a quadrat.")}</p>
{_word(bi, 'section-37', 'ꜥq')}

<h2><a href="/read/section-38">§38</a></h2>
<p>{bi(
 "ギリシア語 στῆσαι は ἵστημι のアオリスト不定詞である。§37 の ἔδοξεν から続く決議の不定詞である。ἐν ἑκάστωι ἱερῶι は前置詞句である。διδοὺς は δίδωμι の現在分詞である。",
 "Greek στῆσαι is the aorist infinitive of ἵστημι. It continues the resolution’s infinitive after ἔδοξεν in §37. ἐν ἑκάστωι ἱερῶι is a prepositional phrase. διδοὺς is the present participle of δίδωμι.")}</p>
<p>{bi(
 "ヒエログリフの転写は mtw =tw s:ꜥḥꜥ で始まる。s: は語幹 ꜥḥꜥ の上の使役の接頭辞である。mtw は、" + SIMPSON + " がデモティックで接続法として扱う形と同形である。この書はデモティックの文法である。この節のヒエログリフにその呼び方を当てることは HYPOTHESIS である。",
 "The hieroglyphic transliteration begins mtw =tw s:ꜥḥꜥ. s: is the causative prefix on the stem ꜥḥꜥ. mtw has the same shape as the form " + SIMPSON + " treats as the conjunctive in Demotic. The book is a grammar of Demotic. Applying that name to the hieroglyphs of this section is HYPOTHESIS.")}</p>
{_word(bi, 'section-38', 's:ꜥḥꜥ')}

<h2><a href="/read/section-45">§45</a></h2>
<p>{bi(
 "ギリシア語は ὅπως に続き、συντελεσθῆι で受ける。συντελεσθῆι はアオリスト・受動・接続法である。ὅπως と接続法は、目的を表す clause の書き方として Smyth が扱う形である。",
 "The Greek continues with ὅπως and συντελεσθῆι. συντελεσθῆι is the aorist passive subjunctive. ὅπως with the subjunctive is a shape Smyth treats as a purpose clause.")}</p>
<p>{bi(
 "ヒエログリフの転写に šsp.n =f がある。語幹、n、接尾代名詞の順である。Allen はこの形を sdm.n.f と呼ぶ。ここではその呼び方を、綴りの形に対して使う。clause の中での働きは決めていない。",
 "The hieroglyphic transliteration has šsp.n =f. The order is stem, n, suffix pronoun. Allen calls that shape the sdm.n.f. The name is used here for the shape of the spelling. Its role inside the clause is not decided.")}</p>
{_word(bi, 'section-45', 'šsp.n')}

<h2><a href="/read/section-43">§43</a></h2>
<p>{bi(
 "ヒエログリフに現れている順は jr、jrf、ḫpr、ḥꜣb.w、wr.w である。動詞 ḫpr が名詞 ḥꜣb.w より前にある。ḥꜣb.w wr.w は名詞と直後の形容詞である。うしろで m qb.t =f は前置詞句と接尾代名詞、mtw =tw sḫꜥ は接続の標識が動詞より前にある。デモティックでは nꜣ ḥb.w ꜥy.w が ḫpr より前に書かれる。同じ節でも、名詞と動詞の順は二つの文字で揃わない。ギリシア語は ἐν ταῖς μεγάλαις πανηγύρεσιν で始まる。前置詞と与格の名詞句が最初で、γίνονται は関係節の中の現在三人称複数、συνεξοδεύειν は不定詞である。",
 "The hieroglyphic order attested is jr, jrf, ḫpr, ḥꜣb.w, wr.w. The verb ḫpr is written before the noun ḥꜣb.w. ḥꜣb.w wr.w is a noun and the adjective straight after it. Later, m qb.t =f is a prepositional phrase and a suffix pronoun, and mtw =tw sḫꜥ has the conjunctive marker before the verb. In the Demotic, nꜣ ḥb.w ꜥy.w is written before ḫpr. In the same section, the order of noun and verb is not the same in the two scripts. The Greek begins with ἐν ταῖς μεγάλαις πανηγύρεσιν. A preposition and a dative noun phrase come first. γίνονται is a present third-person plural inside the relative clause, and συνεξοδεύειν is an infinitive.")}</p>
{_cmp(bi, [
    ('動詞の形', 'verb form', 'ḫpr、のちに sḫꜥ', 'ḫpr、のちに dy ḫꜥ', 'γίνονται（現在）、συνεξοδεύειν（不定詞）'),
    ('態', 'voice', bi('受動の印は綴りにない。', 'No passive mark is written.'), bi('受動の印は綴りにない。', 'No passive mark is written.'), bi('γίνονται は中・受動の形。不定詞は能動の形。', 'γίνονται is middle or passive in form. The infinitive is active in form.')),
    ('項の書き方', 'how arguments are written', bi('名詞句 ḥꜣb.w wr.w、前置詞 m、接尾 =f。', 'Noun phrase ḥꜣb.w wr.w, preposition m, suffix =f.'), bi('冠詞 nꜣ の名詞句、mtw =w。', 'A noun phrase with nꜣ, and mtw =w.'), bi('与格の ἐν 句、属格 τῶν ναῶν、対格 τὸν ναὸν。', 'An ἐν phrase in the dative, genitive τῶν ναῶν, accusative τὸν ναὸν.')),
    ('現れている順', 'order attested', bi('小辞、動詞、名詞。のちに接続標識、動詞。', 'Particles, verb, noun. Later, conjunctive marker, verb.'), bi('名詞句、動詞。のちに接続標識、動詞。', 'Noun phrase, verb. Later, conjunctive marker, verb.'), bi('前置詞句、関係節、不定詞。', 'Prepositional phrase, relative clause, infinitive.')),
])}
{_word(bi, 'section-43', 'ḫp(r)')}

<h2><a href="/read/section-47">§47</a></h2>
<p>{bi(
 "ギリシア語は ὅτι ἐστὶν で、ἐστὶν は εἰμί の現在直説法三人称単数である。τοῦ βασιλέως は属格で、ποιήσαντος はアオリストの分詞で、その属格の名詞に続く。ヒエログリフは wḥꜥ =f pw と書く。名詞、接尾代名詞、pw の順である。Allen は、名詞句のあとに pw が続く clause を述べる。ここはその形である。動詞が最初の語ではない。デモティックは mtw =w ḫꜣꜥ で始まり、接続の標識が動詞より前にある。うしろに j.jr sḥḏ と書く。",
 "The Greek is ὅτι ἐστὶν. ἐστὶν is the present indicative, third person singular, of εἰμί. τοῦ βασιλέως is a genitive, and ποιήσαντος is an aorist participle written after that genitive noun. The hieroglyphs write wḥꜥ =f pw. The order is noun, suffix pronoun, pw. Allen describes a clause in which pw follows a noun phrase. This is that shape. The verb is not the first word. The Demotic begins mtw =w ḫꜣꜥ, with the conjunctive marker before the verb. Later it writes j.jr sḥḏ.")}</p>
{_cmp(bi, [
    ('動詞の形', 'verb form', 'pw の前は名詞。のちに s:ḥḏ（使役）', 'ḫꜣꜥ、のちに sḥḏ', 'ἐστὶν（現在直説法）、ποιήσαντος（アオリスト分詞）'),
    ('態', 'voice', bi('s:ḥḏ は使役の接頭辞。pw に受動の印はない。', 's:ḥḏ has the causative prefix. pw has no passive mark.'), bi('受動の印は ḫꜣꜥ にない。', 'ḫꜣꜥ has no passive mark.'), bi('ἐστὶν は中動の形。ποιήσαντος は能動の分詞。', 'ἐστὶν is middle in form. ποιήσαντος is an active participle.')),
    ('項の書き方', 'how arguments are written', bi('接尾 =f、名詞 šmꜥ.w mḥ.w。', 'Suffix =f, the nouns šmꜥ.w mḥ.w.'), bi('mtw =w、名詞句。', 'mtw =w, a noun phrase.'), bi('属格 τοῦ βασιλέως、対格 τὴν χώραν。', 'Genitive τοῦ βασιλέως, accusative τὴν χώραν.')),
    ('現れている順', 'order attested', bi('名詞、接尾、pw。', 'Noun, suffix, pw.'), bi('接続標識、接尾、動詞。', 'Conjunctive marker, suffix, verb.'), bi('ὅτι、動詞、属格の名詞句、分詞。', 'ὅτι, verb, genitive noun phrase, participle.')),
])}
{_word(bi, 'section-47', 's:ḥḏ')}

<h2>{bi("節をまたいだ数", "Counts across the sections")}</h2>
<p>{bi(
 "数は前と同じ十九節である。§28–30、§36、§37、§38、§39、§40、§41、§42、§43、§44、§45、§46、§47、§48、§50、§51、§53、§56、§57。デモティックの文がない節は、デモティックの分母に入れない。先頭の καί と、後置の δέ は、どちらの数え方でも最初の語にしない。",
 "The count is the same nineteen sections as before: §28–30, §36, §37, §38, §39, §40, §41, §42, §43, §44, §45, §46, §47, §48, §50, §51, §53, §56 and §57. A section with no Demotic sentence is left out of the Demotic denominator. A leading καί, and a postpositive δέ, are not the first word in either count.")}</p>
<p>{bi(
 "狭い数え方。最初の語が動詞の語幹、不定詞、または定動詞であるときだけ「動詞が先」とする。接続法の mtw と助動詞の jr は、この数え方では数えない。",
 "Narrow count. “Verb first” means the first word is a verb stem, an infinitive, or a finite verb. The conjunctive mtw and the auxiliary jr are not counted here.")}</p>
<p>{bi(
 "広い数え方。狭い数え方に加えて、最初の語が接続法の mtw であるとき、または助動詞の jr であるときも「動詞が先」とする。デモティックの mtw も同じである。デモティックの j.jr は助動詞の jr として数える。" + SIMPSON + " はデモティックの文法であり、接続法を動詞の形として扱う。デモティックの広い数え方はその分類に従う。同じ分類をヒエログリフの mtw に当てることは HYPOTHESIS である。前置詞と接続詞は広い数え方でも外す。r、ḫft、jm、ḏr-ntï、(n-)ḏr.t、ὅπως、ὅτι、ἐπεὶ である。Allen は、中エジプト語の動詞の clause を、動詞、その次に主語、として記述する。語幹だけを見る狭い数え方は、その記述より少ない。書物の頁は開いて確かめていないので、頁番号は書かない。",
 "Wide count. Besides the narrow count, a clause is also verb-first when its first word is the conjunctive mtw, or the auxiliary jr. Demotic mtw is treated the same way. Demotic j.jr is counted as the auxiliary jr. " + SIMPSON + " is a grammar of Demotic, and it treats the conjunctive as a verb form. The wide Demotic count follows that classification. Applying the same classification to hieroglyphic mtw is HYPOTHESIS. Prepositions and conjunctions stay out of the wide count too: r, ḫft, jm, ḏr-ntï, (n-)ḏr.t, ὅπως, ὅτι and ἐπεὶ. Allen describes a Middle Egyptian verbal clause as the verb and then the subject. The narrow count, which looks only for a bare stem, is smaller than that description. Pages inside the book were not checked, so no page number is given.")}</p>
<div class="table-scroll"><table>
<tr><th>{bi("文字", "script")}</th><th class="num">{bi("狭い", "narrow")}</th><th class="num">{bi("広い", "wide")}</th><th class="num">{bi("節の数", "sections")}</th></tr>
<tr><td>{bi("ヒエログリフ", "hieroglyphic")}</td><td class="num">1</td><td class="num">6</td><td class="num">19</td></tr>
<tr><td>{bi("デモティック", "Demotic")}</td><td class="num">3</td><td class="num">9</td><td class="num">11</td></tr>
<tr><td>{bi("ギリシア語", "Greek")}</td><td class="num">8</td><td class="num">8</td><td class="num">19</td></tr>
</table></div>
<p>{bi(
 "狭い数え方。ヒエログリフは §42 だけである。デモティックは §28–30、§36、§37 である。ギリシア語は §38、§40、§41、§42、§46、§50、§53、§56 である。広い数え方。ヒエログリフは §38、§41、§42、§43、§46、§50 である。デモティックは狭い三節に、§38、§43、§45、§47、§56、§57 を加えた九節である。ギリシア語は狭い数え方と変わらない。この十九節のギリシア語で、最初の語が mtw や jr に当たる形はない。§53 の不定詞は、版が語の中を補っている。これは数であり、規則ではない。",
 "Narrow count. Hieroglyphic: §42 only. Demotic: §28–30, §36 and §37. Greek: §38, §40, §41, §42, §46, §50, §53 and §56. Wide count. Hieroglyphic: §38, §41, §42, §43, §46 and §50. Demotic: the same three, plus §38, §43, §45, §47, §56 and §57, nine sections. The Greek count does not change. No Greek clause in these nineteen begins with a form that answers to mtw or jr. In §53 the edition restores letters inside the infinitive. These are counts, not a rule.")}</p>
<h3>{bi("各節の最初の語", "What stands first in each section")}</h3>
<ul>
<li>§28–30. {bi("ヒエログリフ ꜥw.j（名詞）。デモティック jr（動詞の語幹）。ギリシア語 τῶι（冠詞）。", "Hieroglyphic ꜥw.j (noun). Demotic jr (verb stem). Greek τῶι (article).")}</li>
<li>§36. {bi("ヒエログリフ jsw（前置詞）。デモティック dy（動詞の語幹）。ギリシア語 ἀνθ’（前置詞）。", "Hieroglyphic jsw (preposition). Demotic dy (verb stem). Greek ἀνθ’ (preposition).")}</li>
<li>§37. {bi("ヒエログリフ sḫn（名詞）。デモティック pḥ（動詞の語幹）。ギリシア語 ἀγαθῆι（形容詞）。", "Hieroglyphic sḫn (noun). Demotic pḥ (verb stem). Greek ἀγαθῆι (adjective).")}</li>
<li>§38. {bi("ヒエログリフ mtw（接続法）。デモティック mtw（接続法）。ギリシア語 στῆσαι（アオリスト不定詞）。", "Hieroglyphic mtw (conjunctive). Demotic mtw (conjunctive). Greek στῆσαι (aorist infinitive).")}</li>
<li>§39. {bi("ヒエログリフ rꜥ-pr（名詞）。デモティックの文はない。ギリシア語 τοὺς（冠詞）。", "Hieroglyphic rꜥ-pr (noun). No Demotic sentence. Greek τοὺς (article).")}</li>
<li>§40. {bi("ヒエログリフ ḥl(ꜥ)（接続の語）。次の語は jr で、最初ではない。デモティックの文はない。ギリシア語 παρατιθέναι（現在不定詞）。", "Hieroglyphic ḥl(ꜥ) (a connecting word). The next word is jr, so jr is not first. No Demotic sentence. Greek παρατιθέναι (present infinitive).")}</li>
<li>§41. {bi("ヒエログリフ mtw（接続法）。デモティックの文はない。ギリシア語 ἱδρύσασθαι（アオリスト不定詞）。", "Hieroglyphic mtw (conjunctive). No Demotic sentence. Greek ἱδρύσασθαι (aorist infinitive).")}</li>
<li>§42. {bi("ヒエログリフ ḥtp（動詞の語幹）。デモティックの文はない。ギリシア語 καθιδρῦσαι（アオリスト不定詞）。", "Hieroglyphic ḥtp (verb stem). No Demotic sentence. Greek καθιδρῦσαι (aorist infinitive).")}</li>
<li>§43. {bi("ヒエログリフ jr（助動詞。次の語は jrf）。デモティック j.jr（助動詞の jr）。ギリシア語 ἐν（前置詞）。", "Hieroglyphic jr (auxiliary; the next word is jrf). Demotic j.jr (the auxiliary jr). Greek ἐν (preposition).")}</li>
<li>§44. {bi("ヒエログリフ r（前置詞）。デモティックの文はない。ギリシア語 ὅπως（接続詞）。", "Hieroglyphic r (preposition). No Demotic sentence. Greek ὅπως (conjunction).")}</li>
<li>§45. {bi("ヒエログリフ jm（前置詞）。デモティック mtw（接続法）。ギリシア語 ὅπως（接続詞）。", "Hieroglyphic jm (preposition). Demotic mtw (conjunctive). Greek ὅπως (conjunction).")}</li>
<li>§46. {bi("ヒエログリフ mtw（接続法）。デモティックの文はない。ギリシア語 ἐπιθεῖναι（アオリスト不定詞）。", "Hieroglyphic mtw (conjunctive). No Demotic sentence. Greek ἐπιθεῖναι (aorist infinitive).")}</li>
<li>§47. {bi("ヒエログリフの最初の語は欠けた jdḥ である。数に入れた clause は wḥꜥ（名詞）から読んでいる。デモティック mtw（接続法）。ギリシア語 ὅτι（接続詞）。", "The first hieroglyphic word is the damaged jdḥ. The clause included in the count is read from wḥꜥ (a noun). Demotic mtw (conjunctive). Greek ὅτι (conjunction).")}</li>
<li>§48. {bi("ヒエログリフ ḏr-ntï（接続詞）。デモティック (n-)ḏr.t（接続詞）。ギリシア語 ἐπεὶ（接続詞）。", "Hieroglyphic ḏr-ntï (conjunction). Demotic (n-)ḏr.t (conjunction). Greek ἐπεὶ (conjunction).")}</li>
<li>§50. {bi("ヒエログリフ mtw（接続法）。デモティックの文はない。ギリシア語 συντελεῖν（現在不定詞）。", "Hieroglyphic mtw (conjunctive). No Demotic sentence. Greek συντελεῖν (present infinitive).")}</li>
<li>§51. {bi("ヒエログリフ ḫ.t（名詞）。デモティックの文はない。ギリシア語 τάς（冠詞）。", "Hieroglyphic ḫ.t (noun). No Demotic sentence. Greek τάς (article).")}</li>
<li>§53. {bi("ヒエログリフ wꜥb.w（名詞）。デモティック nꜣ（冠詞）。ギリシア語 προσαγορεύεσθαι（不定詞。版が語の中を補う）。", "Hieroglyphic wꜥb.w (noun). Demotic nꜣ (article). Greek προσαγορεύεσθαι (infinitive; the edition restores letters inside the word).")}</li>
<li>§56. {bi("ヒエログリフ js（小辞）。次の語は jr=f で、最初ではない。デモティック mtw（接続法）。ギリシア語 ἐξεῖναι（現在不定詞）。", "Hieroglyphic js (particle). The next word is jr=f, so the auxiliary is not first. Demotic mtw (conjunctive). Greek ἐξεῖναι (present infinitive).")}</li>
<li>§57. {bi("ヒエログリフ r（前置詞）。デモティック mtw（接続法）。ギリシア語 ὅπως（接続詞）。", "Hieroglyphic r (preposition). Demotic mtw (conjunctive). Greek ὅπως (conjunction).")}</li>
</ul>
'''
    import demotic_pages as DP
    return body + DP.summary_html(bi) + '<p>' + bi(
        '受動、非人称、中動は<a href="/voice">受動と中動</a>に、書き方ごとに数えてある。',
        'Passive, impersonal and middle are counted by how they are written on <a href="/voice">Passive and middle</a>.') + '</p>'


def lexical(bi):
    """One main predicate per readable section, in each script that has one."""
    # sec, href, event ja/en, then H, D, G as (ja, en). Argument shape is the spelling, not a role.
    rows = [
        ('§28–30', '/read/sections-28-30', '与える。デモティックは「する」。', 'Giving. The Demotic writes “doing”.',
         'rd.t.n、与える。接尾 =f。前置詞 m と r はそのあとにある。', 'rd.t.n, give. Suffix =f. The prepositions m and r come after it.',
         'jr、する。接尾 =f。名詞 md.t-nfr.t。', 'jr, do. Suffix =f. Noun md.t-nfr.t.',
         'ἐδωρήσατο（δωρέομαι）、贈る。与格と、対格 πολλὰ。', 'ἐδωρήσατο (δωρέομαι), present. A dative, and accusative πολλὰ.'),
        ('§36', '/read/section-36', '与える。', 'Giving.',
         'rd、与える。前置詞 n、接尾 =f、名詞 nṯr.w。', 'rd, give. Preposition n, suffix =f, noun nṯr.w.',
         'dy、与える。前置詞 n、接尾 =f、名詞 nꜣ nṯr.w。', 'dy, give. Preposition n, suffix =f, noun nꜣ nṯr.w.',
         'δεδώκασιν（δίδωμι）、与えた。与格 αὐτῶι、主格 οἱ θεοὶ、対格。', 'δεδώκασιν (δίδωμι), have given. Dative αὐτῶι, nominative οἱ θεοὶ, accusatives.'),
        ('§37', '/read/section-37', '入る、達する、決める、栄誉を増やす。一つの述語にはしない。', 'Entering, reaching, deciding, increasing honours. Not one predicate.',
         'ꜥq、入る。接尾 =s。前置詞 m、名詞 jb。', 'ꜥq, enter. Suffix =s. Preposition m, noun jb.',
         'pḥ、達する。接尾 =s。前置詞 n、名詞 ḥꜣty。', 'pḥ, reach. Suffix =s. Preposition n, noun ḥꜣty.',
         'ἔδοξεν（δοκέω）、よいと決まる。与格 τοῖς ἱερεύσι。ἐπαύξειν（αὐξάνω）、増やす。対格 τὰ ὑπάρχοντα τίμια。', 'ἔδοξεν (δοκέω), it is resolved. Dative τοῖς ἱερεύσι. ἐπαύξειν (αὐξάνω), increase. Accusative τὰ ὑπάρχοντα τίμια.'),
        ('§38', '/read/section-38', '立てる。三つの文字を一つの出来事と読むことは HYPOTHESIS である。', 'Setting up. Reading the three scripts as one event is HYPOTHESIS.',
         's:ꜥḥꜥ、立たせる。うしろの名詞 ẖn.tj。間接属格 n(j)。', 's:ꜥḥꜥ, cause to stand. Noun ẖn.tj after it. Indirect genitive n(j).',
         'dy.t-ꜥḥꜥ、立たせる。mtw =w のあと。名詞 twtw。', 'dy.t-ꜥḥꜥ, cause to stand. After mtw =w. Noun twtw.',
         'στῆσαι（ἵστημι）、立てる。対格 εἰκόνα。前置詞 ἐν。διδοὺς（δίδωμι）、与える、は分詞である。', 'στῆσαι (ἵστημι), set up. Accusative εἰκόνα. Preposition ἐν. διδοὺς (δίδωμι), give, is a participle.'),
        ('§39', '/read/section-39', '仕える、敬う。デモティックの文はない。', 'Serving, honouring. No Demotic sentence.',
         'šms、仕える。前に名詞 rꜥ-pr。前置詞 m。', 'šms, serve. Noun rꜥ-pr before it. Preposition m.',
         '—', '—',
         'θεραπεύειν（θεραπεύω）、敬う。対格 τοὺς ἱερεῖς と τὰς εἰκόνας。', 'θεραπεύειν (θεραπεύω), honour. Accusatives τοὺς ἱερεῖς and τὰς εἰκόνας.'),
        ('§40', '/read/section-40', '供える。デモティックの文はない。', 'Offering. No Demotic sentence.',
         'rd、与える。名詞 dbḥ.w。前置詞 m-bꜣḥ、接尾 =sn。', 'rd, give. Noun dbḥ.w. Preposition m-bꜣḥ, suffix =sn.',
         '—', '—',
         'παρατιθέναι（παρατίθημι）、前に置く。与格 αὐτοῖς、対格 ἱερὸν κόσμον。', 'παρατιθέναι (παρατίθημι), set before. Dative αὐτοῖς, accusative ἱερὸν κόσμον.'),
        ('§41', '/read/section-41', '形作る、立てる。デモティックの文はない。', 'Forming, setting up. No Demotic sentence.',
         'ms.t、形作る。mtw =tw のあと。名詞 sḫm。間接属格 n(j)。前置詞 m。', 'ms.t, form. After mtw =tw. Noun sḫm. Indirect genitive n(j). Preposition m.',
         '—', '—',
         'ἱδρύσασθαι（ἱδρύω）、立てる。与格 βασιλεῖ。対格 ξόανον と ναὸν。', 'ἱδρύσασθαι (ἱδρύω), set up. Dative βασιλεῖ. Accusatives ξόανον and ναὸν.'),
        ('§42', '/read/section-42', '休む、立てる。同じ出来事ではない。デモティックの文はない。', 'Resting, setting up. Not the same event. No Demotic sentence.',
         'ḥtp、休む。前置詞 m、名詞 bw-ḏsr。', 'ḥtp, rest. Preposition m, noun bw-ḏsr.',
         '—', '—',
         'καθιδρῦσαι（καθιδρύω）、立てる。前置詞 ἐν、与格。', 'καθιδρῦσαι (καθιδρύω), set up. Preposition ἐν, a dative.'),
        ('§43', '/read/section-43', '起こる、現す。sḫꜥ と συνεξοδεύειν を一つの出来事と読むことは HYPOTHESIS である。', 'Happening, causing to appear. Reading sḫꜥ and συνεξοδεύειν as one event is HYPOTHESIS.',
         'ḫpr、起こる。のちに sḫꜥ、現す。sḫꜥ は mtw =tw のあとにある。', 'ḫpr, happen. Later sḫꜥ, cause to appear. sḫꜥ stands after mtw =tw.',
         'ḫpr、起こる。のちに dy.t ḫꜥ、現す。', 'ḫpr, happen. Later dy.t ḫꜥ, cause to appear.',
         'γίνονται（γίγνομαι）、起こる。συνεξοδεύειν、共に出る。対格 τὸν ναὸν。', 'γίνονται (γίγνομαι), happen. συνεξοδεύειν, go out together. Accusative τὸν ναὸν.'),
        ('§44', '/read/section-44', '知らせる、目立つ。デモティックの文はない。', 'Making known, being conspicuous. No Demotic sentence.',
         'rd.t、与える、のちに sjꜣ、知る。接尾 =tw。前置詞 r。', 'rd.t, give, then sjꜣ, know. Suffix =tw. Preposition r.',
         '—', '—',
         'ἦι（εἰμί）、である、形容詞 εὔσημος。ἐπικεῖσθαι、上に置かれる。与格 τῶι ναῶι、対格 βασιλείας。', 'ἦι (εἰμί), be, with the adjective εὔσημος. ἐπικεῖσθαι, lie upon. Dative τῶι ναῶι, accusative βασιλείας.'),
        ('§45', '/read/section-45', '受け取る、起こる、完了する。一つの述語にはしない。', 'Receiving, happening, being completed. Not one predicate.',
         'šsp.n、受け取る。接尾 =f。名詞 jꜣw.t。前置詞 ḫft がその前にある。', 'šsp.n, receive. Suffix =f. Noun jꜣw.t. The preposition ḫft is written before it.',
         'ḫpr、起こる。mtw と名詞 pꜣ sḫnt のあと。', 'ḫpr, happen. After mtw and the noun pꜣ sḫnt.',
         'συντελεσθῆι（συντελέω）、完了する。対格 τὰ νομιζόμενα。', 'συντελεσθῆι (συντελέω), be completed. Accusative τὰ νομιζόμενα.'),
        ('§46', '/read/section-46', '置く。ヒエログリフの目的の名詞は読めない。デモティックの文はない。', 'Placing. The hieroglyphic object noun cannot be read. No Demotic sentence.',
         'rd.t、置く。mtw =tw のあと。前置詞 m、名詞 gs。n(j) の名詞は欠ける。', 'rd.t, place. After mtw =tw. Preposition m, noun gs. The noun of n(j) is missing.',
         '—', '—',
         'ἐπιθεῖναι（ἐπιτίθημι）、上に置く。ἐπὶ のあと属格。対格 φυλακτήρια。', 'ἐπιθεῖναι (ἐπιτίθημι), put upon. A genitive after ἐπὶ. Accusative φυλακτήρια.'),
        ('§47', '/read/section-47', '解釈する、置く、である。一つの述語にはしない。', 'Interpreting, putting, being. Not one predicate.',
         'wḥꜥ、解釈する。接尾 =f。pw。', 'wḥꜥ, interpret. Suffix =f. pw.',
         'ḫꜣꜥ、置く。mtw =w のあと。', 'ḫꜣꜥ, put. After mtw =w.',
         'ἐστὶν（εἰμί）、である。属格 τοῦ βασιλέως。', 'ἐστὶν (εἰμί), be. Genitive τοῦ βασιλέως.'),
        ('§48', '/read/section-48', 'ある、起こる、祝われる。', 'Existing, happening, being celebrated.',
         'wn、ある。ḏr-ntï のあと。名詞 ꜣbd。', 'wn, exist. After ḏr-ntï. Noun ꜣbd.',
         'ḫpr、起こる。(n-)ḏr.t-ḫpr=f の中。接尾 =f。', 'ḫpr, happen, inside (n-)ḏr.t-ḫpr=f. Suffix =f.',
         'ἄγεται（ἄγω）、祝われる。対格 τὰ γενέθλια。', 'ἄγεται (ἄγω), be celebrated. Accusative τὰ γενέθλια.'),
        ('§50', '/read/section-50', '置く、行う。デモティックの文はない。', 'Placing, performing. No Demotic sentence.',
         'wꜣḥ、置く。mtw のあと。名詞 ꜥḫ。前置詞 m。', 'wꜣḥ, place. After mtw. Noun ꜥḫ. Preposition m.',
         '—', '—',
         'συντελεῖν（συντελέω）、行う。対格 θυσίας と σπονδὰς。前置詞 ἐν。', 'συντελεῖν (συντελέω), perform. Accusatives θυσίας and σπονδὰς. Preposition ἐν.'),
        ('§51', '/read/section-51', 'する、起こる。デモティックの文はない。', 'Doing, occurring. No Demotic sentence.',
         'jr、する。接尾 =tw。名詞 ḫ.t nb が動詞より前にある。', 'jr, do. Suffix =tw. The noun ḫ.t nb is written before the verb.',
         '—', '—',
         'γινομένας（γίγνομαι）、起こる。対格 προθέσεις。与格 τοῖς παρεχομένοις。', 'γινομένας (γίγνομαι), occurring. Accusative προθέσεις. Dative τοῖς παρεχομένοις.'),
        ('§53', '/read/section-53', '呼ぶ。', 'Naming.',
         'kꜣ.tw、呼ばれる。接尾 =tw。名詞 wꜥb.w が先に立つ。', 'kꜣ.tw, be called. Suffix =tw. The noun wꜥb.w stands first.',
         'ḏd、言う。mtw =w のあと。', 'ḏd, say. After mtw =w.',
         'προσαγορεύεσθαι（προσαγορεύω）、呼びかけられる。対格 τοὺς ἱερεῖς。不定詞の中の文字は版が補う。', 'προσαγορεύεσθαι (προσαγορεύω), be addressed. Accusative τοὺς ἱερεῖς. The edition restores letters inside the infinitive.'),
        ('§56', '/read/section-56', 'ある、許される。', 'Existing, being permitted.',
         'wn、ある。接尾 =s。小辞 js が先に立つ。', 'wn, exist. Suffix =s. The particle js stands first.',
         'ḫpr、起こる。mtw =s のあと。', 'ḫpr, happen. After mtw =s.',
         'ἐξεῖναι（ἔξεστι）、許される。与格 τοῖς ἰδιώταις。不定詞 ἄγειν、行う。', 'ἐξεῖναι (ἔξεστι), be permitted. Dative τοῖς ἰδιώταις. Infinitive ἄγειν, celebrate.'),
        ('§57', '/read/section-57', '知らせる、敬う。', 'Making known, honouring.',
         'rd.t、させる、sjꜣ.w、知る。接尾 .tw。前置詞 r。', 'rd.t, cause, sjꜣ.w, know. Suffix .tw. Preposition r.',
         'jr、する。mtw =w のあと。のちに swn、知る。', 'jr, do. After mtw =w. Later swn, know.',
         'ἦι（εἰμί）、である、形容詞 γνώριμον。αὔξουσι、増やす、τιμῶσι、敬う。対格 τὸν θεὸν と βασιλέα。', 'ἦι (εἰμί), be, with the adjective γνώριμον. αὔξουσι, increase, and τιμῶσι, honour. Accusatives τὸν θεὸν and βασιλέα.'),
    ]
    items = []
    for sec, href, ev_ja, ev_en, h_ja, h_en, d_ja, d_en, g_ja, g_en in rows:
        items.append(
            '<li><a href="%s">%s</a>. %s %s %s %s</li>' % (
                href, sec,
                bi(ev_ja, ev_en),
                bi('ヒエログリフ。' + h_ja, 'Hieroglyphic. ' + h_en),
                bi('デモティック。' + d_ja, 'Demotic. ' + d_en),
                bi('ギリシア語。' + g_ja, 'Greek. ' + g_en)))
    return (
        '<p class="tag">' + bi('読める十九節・2026年12月2日', 'Nineteen readable sections · 2 Dec 2026') + '</p>'
        + '<h1>' + bi('語の意味', 'Lexical semantics') + '</h1>'
        + '<p class="lede">' + bi(
            '数に入れた十九節について、各文字の主な述語を書く。見出し、グロス、出来事の種類、項が綴りにどう現れるか、である。二つの文字を一つの述語に結ぶことは、そう書いたところだけ HYPOTHESIS である。項の役割は、下の並行の枠だけに置く。',
            'For the nineteen sections in the count, the main predicate of each script: lemma, gloss, the kind of event in plain words, and how the arguments are written. Joining two scripts into one predicate is HYPOTHESIS, and only where it is marked. Argument roles stay in the parallel box below.') + '</p>'
        + '<ul>' + ''.join(items) + '</ul>'
        + '<div class="flag spec"><h3>' + bi('並行（グラントの承認待ち）', 'Parallel (for Grant to approve)') + '</h3><p>'
        + bi(
            '上の一覧は役割を付けない。役割で言うなら、στῆσαι は立てられるもの（像）と場所（神殿）を項に取り、διδοὺς は与えるもの、与えられるもの、受け取る者を項に取る。これは項の役割の言い方であり、方形の中の記号の順の記述ではない。承認されるまで、層の定義には入れない。',
            'The list above assigns no roles. In terms of roles, στῆσαι takes the thing set up (the image) and the place (the temple), and διδοὺς takes the thing given, the person it is given to, and the giver. That is a description of argument roles. It is not a description of the order of signs inside a quadrat. It is not part of the definition of the layers until it is approved.')
        + '</p></div>'
        + '<p>' + bi(
            '書く層の記号と木は、各節のページにある。五つの枠は<a href="/frames">述語の枠</a>、使役の書き分けは<a href="/causatives">使役</a>にある。',
            'The signs and trees of the writing layer are on each section’s page. The five frames are on <a href="/frames">Predicate frames</a>, and the causatives are divided on <a href="/causatives">Causatives</a>.') + '</p>'
    )


ANALYSED = {
    'sections-28-30', 'section-36', 'section-37', 'section-38', 'section-39',
    'section-40', 'section-41', 'section-42', 'section-43', 'section-44',
    'section-45', 'section-46', 'section-47', 'section-48', 'section-50',
    'section-51', 'section-53', 'section-56', 'section-57',
}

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
    absent = bi('この節に置いた文はない。', 'No sentence is placed on this section.')
    for ja, en, h, d, g in rows:
        if d == '—':
            d = absent
        body += '<tr><th>' + bi(ja, en) + '</th><td>' + h + '</td><td>' + d + '</td><td>' + g + '</td></tr>'
    return head + body + '</table></div>'


def reader_block(bi, sec):
    """Phrase, clause and the comparison table for three sections. None elsewhere."""
    if sec == 'section-37':
        phrase = bi(
            'ヒエログリフ。sḫn nfr は名詞と直後の形容詞である。m jb は前置詞句である。n(j) wꜥb.w と n(j) jtr.tj は間接属格で、Allen が n(j) による属格として述べる形である。jtr.tj と Šmꜥ.w のあいだに n(j) はなく、名詞の並置である。デモティック。n ḥꜣty は前置詞句、(n) nꜣ wꜥb.w は冠詞 nꜣ のある名詞句に n が付く。' + SIMPSON + ' は、デモティックで n が前置詞にも属格にも書かれる、と扱う。ギリシア語。ἀγαθῆι τύχηι は与格の名詞句、τοῖς ἱερεύσι も与格、τῶν ἱερῶν は属格、τὰ ὑπάρχοντα τίμια は対格である。',
            'Hieroglyphic. sḫn nfr is a noun and the adjective written straight after it. m jb is a prepositional phrase. n(j) wꜥb.w and n(j) jtr.tj are indirect genitives, the genitive with n(j) as Allen describes it. There is no n(j) between jtr.tj and Šmꜥ.w: the nouns are juxtaposed. Demotic. n ḥꜣty is a prepositional phrase, and (n) nꜣ wꜥb.w is n on a noun phrase with the article nꜣ. ' + SIMPSON + ' treats n in the Demotic of the decrees as both the preposition and the genitive. Greek. ἀγαθῆι τύχηι is a dative noun phrase, τοῖς ἱερεύσι is dative too, τῶν ἱερῶν is genitive, and τὰ ὑπάρχοντα τίμια is accusative.')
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
            'ヒエログリフ。ẖn.tj n(j) nsw-bjtj は名詞と間接属格である。デモティック。wꜥ twtw (n) pr-ꜥꜣ は名詞句と n である。ギリシア語。εἰκόνα は対格の名詞、ἐν ἑκάστωι ἱερῶι は前置詞と与格、τοῦ βασιλέως は属格である。',
            'Hieroglyphic. ẖn.tj n(j) nsw-bjtj is a noun and an indirect genitive. Demotic. wꜥ twtw (n) pr-ꜥꜣ is a noun phrase and n. Greek. εἰκόνα is an accusative noun, ἐν ἑκάστωι ἱερῶι is a preposition and a dative, and τοῦ βασιλέως is a genitive.')
        clause = bi(
            'ヒエログリフに現れている順は mtw、=tw、s:ꜥḥꜥ、ẖn.tj、n(j) である。接続の標識が動詞より前にある。動詞が最初の語ではない。デモティックも mtw =w のあとに dy.t-ꜥḥꜥ と書く。ギリシア語のこの節は στῆσαι で始まる。アオリスト不定詞が最初の語で、§37 の ἔδοξεν から続く。Smyth の、決議の不定詞にあたる形である。',
            'The hieroglyphic order attested is mtw, =tw, s:ꜥḥꜥ, ẖn.tj, n(j). The conjunctive marker is written before the verb. The verb is not the first word. The Demotic also writes dy.t-ꜥḥꜥ after mtw =w. This Greek clause begins with στῆσαι. An aorist infinitive is the first word, continuing ἔδοξεν in §37. That is the infinitive of a resolution, as Smyth describes it.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 's:ꜥḥꜥ（使役の s: + 語幹）', 'dy.t-ꜥḥꜥ（mtw =w のあと）', 'στῆσαι（アオリスト不定詞）、διδοὺς（現在分詞）'),
            ('態', 'voice', bi('使役の接頭辞がある。受動の印はない。', 'A causative prefix is written. No passive mark.'), bi('受動の印は綴りにない。', 'No passive mark is written.'), bi('στῆσαι は能動の不定詞。', 'στῆσαι is an active infinitive.')),
            ('項の書き方', 'how arguments are written', bi('名詞 ẖn.tj、間接属格 n(j)。', 'The noun ẖn.tj, indirect genitive n(j).'), bi('名詞 twtw、n と pr-ꜥꜣ。', 'The noun twtw, n and pr-ꜥꜣ.'), bi('対格 εἰκόνα、与格の ἐν 句、属格。', 'Accusative εἰκόνα, an ἐν phrase in the dative, a genitive.')),
            ('現れている順', 'order attested', bi('接続標識、接尾、動詞、名詞。', 'Conjunctive marker, suffix, verb, noun.'), bi('接続標識、接尾、動詞。', 'Conjunctive marker, suffix, verb.'), bi('不定詞、属格、対格、前置詞句。', 'Infinitive, genitive, accusative, prepositional phrase.')),
        ])
        gloss = _pre('mtw   =tw    s:ꜥḥꜥ       ẖn.tj   n(j)\\nCNJ   IMPRS  CAUS-stand  statue  of')
        return phrase, clause, table, gloss
    if sec == 'section-45':
        phrase = bi(
            'ヒエログリフ。r ḥw.t-nṯr は前置詞と名詞で、ḥw.t-nṯr は二つの名詞の並置（直接の属格の形）である。jꜣw.t wr.t は名詞と直後の形容詞である。ギリシア語。τὰ νομιζόμενα は対格の名詞句、τῆι παραλήψει は与格、τῆς βασιλείας は属格である。',
            'Hieroglyphic. r ḥw.t-nṯr is a preposition and a noun, and ḥw.t-nṯr is two nouns juxtaposed, the shape of a direct genitive. jꜣw.t wr.t is a noun and the adjective straight after it. Greek. τὰ νομιζόμενα is an accusative noun phrase, τῆι παραλήψει is dative, and τῆς βασιλείας is genitive.')
        clause = bi(
            'ヒエログリフに šsp.n =f がある。語幹、n、接尾代名詞の順で、Allen が sdm.n.f と呼ぶ形である。ḫft がその前に書かれる。この形の時制は、ここでは決めない。ギリシア語は ὅπως のあとに συντελεσθῆι と書く。アオリスト受動の接続法である。Smyth は ὅπως と接続法を、目的の clause の形として述べる。動詞が ὅπως より前にはない。',
            'The hieroglyphs write šsp.n =f. The order is stem, n, suffix pronoun, the shape Allen calls the sdm.n.f. ḫft is written before it. The tense of this shape is not decided here. The Greek writes συντελεσθῆι after ὅπως. It is the aorist passive subjunctive. Smyth describes ὅπως with the subjunctive as the shape of a purpose clause. The verb is not written before ὅπως.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'šsp.n（sdm.n.f の形）+ =f', 'ḫpr（mtw pꜣ sḫnt のあと）', 'συντελεσθῆι（アオリスト受動接続法）'),
            ('態', 'voice', bi('受動の印は šsp.n にない。', 'šsp.n has no passive mark.'), bi('受動の印は ḫpr にない。', 'ḫpr has no passive mark.'), bi('συντελεσθῆι は受動の形。', 'συντελεσθῆι is passive in form.')),
            ('項の書き方', 'how arguments are written', bi('接尾 =f、前置詞 ḫft と r。', 'Suffix =f, prepositions ḫft and r.'), bi('主語は pꜣ sḫnt、n と名詞句。', 'The subject is pꜣ sḫnt, with n and a noun phrase.'), bi('対格 τὰ νομιζόμενα、与格、属格。', 'Accusative τὰ νομιζόμενα, a dative, a genitive.')),
            ('現れている順', 'order attested', bi('前置詞 ḫft、動詞、接尾、名詞。', 'Preposition ḫft, verb, suffix, noun.'), bi('mtw、名詞句、動詞。', 'mtw, noun phrase, verb.'), bi('ὅπως、動詞、対格の名詞句。', 'ὅπως, verb, accusative noun phrase.')),
        ])
        gloss = _pre('ḫft    šsp.n    =f\\nwhen   receive  3SG.M\\nV.n')
        return phrase, clause, table, gloss
    return _more(bi, sec)


def _more(bi, sec):
    """Phrase and clause notes for the other well-preserved sections."""
    if sec == 'sections-28-30':
        phrase = bi(
            'ヒエログリフ。nṯr nb は名詞と形容詞である。m ꜣ.t nb は前置詞句である。rd.t.n =f は sdm.n.f の形に接尾代名詞が付く。ギリシア語。τῶι Ἄπει と τῶι Μνεύει は与格、πολλὰ は対格、τοῖς ἄλλοις ἱεροῖς ζώιοις は与格である。',
            'Hieroglyphic. nṯr nb is a noun and an adjective. m ꜣ.t nb is a prepositional phrase. rd.t.n =f is the sdm.n.f shape with a suffix pronoun. Greek. τῶι Ἄπει and τῶι Μνεύει are dative, πολλὰ is accusative, and τοῖς ἄλλοις ἱεροῖς ζώιοις is dative.')
        clause = bi(
            'ヒエログリフの最初の語は ꜥw.j で、動詞ではない。動詞 rd.t.n はそのあとに書かれる。デモティックは jr =f で始まる。jr は動詞の語幹で、接尾 =f が直後にある。ギリシア語は τῶι τε Ἄπει で始まり、ἐδωρήσατο はアオリスト直説法で、与格のあとにある。',
            'The first hieroglyphic word is ꜥw.j, which is not a verb. The verb rd.t.n is written later. The Demotic begins jr =f. jr is a verb stem, and the suffix =f is written next. The Greek begins τῶι τε Ἄπει. ἐδωρήσατο is an aorist indicative and stands after the dative.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'rd.t.n（sdm.n.f の形）', 'jr（語幹）+ =f', 'ἐδωρήσατο（アオリスト直説法）、διδοὺς（分詞）'),
            ('態', 'voice', bi('受動の印は rd.t.n にない。', 'rd.t.n has no passive mark.'), bi('受動の印は jr にない。', 'jr has no passive mark.'), bi('ἐδωρήσατο は中動の形。', 'ἐδωρήσατο is middle in form.')),
            ('項の書き方', 'how arguments are written', bi('接尾 =f、前置詞 m と r。', 'Suffix =f, prepositions m and r.'), bi('接尾 =f、n と名詞。', 'Suffix =f, n and a noun.'), bi('与格、対格 πολλὰ。', 'Dative, accusative πολλὰ.')),
            ('現れている順', 'order attested', bi('名詞が先、動詞はあと。', 'A noun comes first. The verb is later.'), bi('動詞、接尾。', 'Verb, then suffix.'), bi('与格、動詞。', 'Dative, then verb.')),
        ])
        return phrase, clause, table, _pre('rd.t.n   =f\\ngive.n    3SG.M')
    if sec == 'section-36':
        phrase = bi(
            'ヒエログリフ。n =f は前置詞と接尾代名詞である。nṯr.w は名詞句である。ギリシア語。αὐτῶι は与格、οἱ θεοὶ は主格、ὑγίειαν νίκην κράτος は対格の並びである。',
            'Hieroglyphic. n =f is a preposition and a suffix pronoun. nṯr.w is a noun phrase. Greek. αὐτῶι is dative, οἱ θεοὶ is nominative, and ὑγίειαν νίκην κράτος is a sequence of accusatives.')
        clause = bi(
            'ヒエログリフの最初の語は jsw で、前置詞である。動詞 rd はそのあと、名詞 nṯr.w はさらにあとにある。デモティックは dy で始まる。動詞の語幹が接尾と名詞より前にある。ギリシア語は ἀνθ’ ὧν で始まり、δεδώκασιν は完了直説法でそのあとにある。',
            'The first hieroglyphic word is jsw, a preposition. The verb rd comes after it, and the noun nṯr.w later still. The Demotic begins with dy. The verb stem is written before the suffix and the noun. The Greek begins ἀνθ’ ὧν. δεδώκασιν is a perfect indicative and stands after that.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'rd（語幹）', 'dy（語幹）', 'δεδώκασιν（完了直説法）'),
            ('態', 'voice', bi('受動の印はない。', 'No passive mark.'), bi('受動の印はない。', 'No passive mark.'), bi('能動の形。', 'Active in form.')),
            ('項の書き方', 'how arguments are written', bi('前置詞 n、接尾 =f、名詞 nṯr.w。', 'Preposition n, suffix =f, noun nṯr.w.'), bi('前置詞 n、接尾 =f、名詞 nꜣ nṯr.w。', 'Preposition n, suffix =f, noun nꜣ nṯr.w.'), bi('与格 αὐτῶι、主格 οἱ θεοὶ、対格。', 'Dative αὐτῶι, nominative οἱ θεοὶ, accusatives.')),
            ('現れている順', 'order attested', bi('前置詞、動詞、名詞。', 'Preposition, verb, noun.'), bi('動詞が先。', 'The verb comes first.'), bi('前置詞句、動詞。', 'Prepositional phrase, then verb.')),
        ])
        return phrase, clause, table, _pre('jsw   rd    n    =f    nṯr.w\\nfor   give  to   3SG.M god.PL')
    if sec == 'section-39':
        phrase = bi(
            'ヒエログリフ。rꜥ-pr nb は名詞と形容詞である。m sp 3 は前置詞句で、数は 3 と書かれる。m ẖr.t-hrw はもう一つの前置詞句である。ギリシア語。τοὺς ἱερεῖς は対格、τὰς εἰκόνας は対格、τρὶς τῆς ἡμέρας は数と属格である。デモティックの文は、この節には置いていない。',
            'Hieroglyphic. rꜥ-pr nb is a noun and an adjective. m sp 3 is a prepositional phrase, and the number is written 3. m ẖr.t-hrw is a second prepositional phrase. Greek. τοὺς ἱερεῖς is accusative, τὰς εἰκόνας is accusative, and τρὶς τῆς ἡμέρας is a numeral and a genitive. No Demotic sentence is placed on this section.')
        clause = bi(
            'ヒエログリフの最初の語は rꜥ-pr で、名詞である。動詞 šms はそのあとにある。ギリシア語は καί のあと τοὺς ἱερεῖς で、不定詞 θεραπεύειν は名詞句のあとにある。動詞が最初の語ではない。',
            'The first hieroglyphic word is rꜥ-pr, a noun. The verb šms is written after it. The Greek, after καί, has τοὺς ἱερεῖς, and the infinitive θεραπεύειν stands after that noun phrase. The verb is not the first word.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'šms（語幹）', '—', 'θεραπεύειν（現在不定詞）'),
            ('態', 'voice', bi('受動の印はない。', 'No passive mark.'), '—', bi('不定詞は能動の形。', 'The infinitive is active in form.')),
            ('項の書き方', 'how arguments are written', bi('名詞句、前置詞 m。', 'A noun phrase, preposition m.'), '—', bi('対格が二つ、属格 τῆς ἡμέρας。', 'Two accusatives, genitive τῆς ἡμέρας.')),
            ('現れている順', 'order attested', bi('名詞、動詞、前置詞句。', 'Noun, verb, prepositional phrase.'), '—', bi('対格、不定詞、対格。', 'Accusative, infinitive, accusative.')),
        ])
        return phrase, clause, table, _pre('šms    m    sp  3\\nserve  in   time 3')
    if sec == 'section-40':
        phrase = bi(
            'ヒエログリフ。m-bꜣḥ =sn は前置詞と接尾代名詞である。n kꜣ =sn は間接属格 n と名詞と接尾である。ギリシア語。αὐτοῖς は与格、ἱερὸν κόσμον は対格の名詞句、τοῖς ἄλλοις θεοῖς は与格、ἐν … πανηγύρεσιν は前置詞と与格である。',
            'Hieroglyphic. m-bꜣḥ =sn is a preposition and a suffix pronoun. n kꜣ =sn is the indirect genitive n, a noun, and a suffix. Greek. αὐτοῖς is dative, ἱερὸν κόσμον is an accusative noun phrase, τοῖς ἄλλοις θεοῖς is dative, and ἐν … πανηγύρεσιν is a preposition and a dative.')
        clause = bi(
            'ヒエログリフの最初の語は ḥnꜥ で、動詞ではない。動詞 rd はそのあとにある。ギリシア語はこの節では παρατιθέναι で始まる。δέ は後置の接続で、最初の語は現在不定詞である。Smyth の決議の不定詞にあたる。',
            'The first hieroglyphic word is ḥnꜥ, which is not a verb. The verb rd is written after it. This Greek clause begins with παρατιθέναι. δέ is a postpositive connector, and the first word is a present infinitive. That is the infinitive of a resolution, as Smyth describes it.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'rd（語幹）', '—', 'παρατιθέναι（現在不定詞）、συντελεῖν（現在不定詞）'),
            ('態', 'voice', bi('受動の印はない。', 'No passive mark.'), '—', bi('不定詞は能動の形。', 'The infinitives are active in form.')),
            ('項の書き方', 'how arguments are written', bi('前置詞 m-bꜣḥ、接尾 =sn、間接属格 n。', 'Preposition m-bꜣḥ, suffix =sn, indirect genitive n.'), '—', bi('与格、対格。', 'Dative and accusative.')),
            ('現れている順', 'order attested', bi('接続の語、動詞。', 'A connecting word, then the verb.'), '—', bi('不定詞が先。', 'The infinitive comes first.')),
        ])
        return phrase, clause, table, _pre('rd      dbḥ.w    m-bꜣḥ  =sn\\ngive    offering  before  3PL')
    if sec == 'section-41':
        phrase = bi(
            'ヒエログリフ。sḫm n(j) nsw-bjtj は名詞と間接属格である。m ḏꜥm と m ꜥꜣ.t nb n(j) mꜣꜥ は前置詞句で、n(j) は間接属格である。ギリシア語。βασιλεῖ は与格、ξόανον と ναὸν は対格、ἐν ἑκάστωι τῶν ἱερῶν は前置詞、与格、属格である。',
            'Hieroglyphic. sḫm n(j) nsw-bjtj is a noun and an indirect genitive. m ḏꜥm and m ꜥꜣ.t nb n(j) mꜣꜥ are prepositional phrases, and n(j) is an indirect genitive. Greek. βασιλεῖ is dative, ξόανον and ναὸν are accusative, and ἐν ἑκάστωι τῶν ἱερῶν is a preposition, a dative, and a genitive.')
        clause = bi(
            'ヒエログリフは mtw =tw ms.t で始まる。接続の標識が動詞より前にある。ギリシア語は ἱδρύσασθαι で始まる。アオリスト不定詞が最初の語で、δέ は後置である。',
            'The hieroglyphs begin mtw =tw ms.t. The conjunctive marker is written before the verb. The Greek begins ἱδρύσασθαι. An aorist infinitive is the first word, and δέ is postpositive.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'ms.t（mtw =tw のあと）', '—', 'ἱδρύσασθαι（アオリスト不定詞）'),
            ('態', 'voice', bi('受動の印は ms.t にない。', 'ms.t has no passive mark.'), '—', bi('中動の不定詞。', 'A middle infinitive.')),
            ('項の書き方', 'how arguments are written', bi('名詞 sḫm、間接属格、前置詞 m。', 'Noun sḫm, indirect genitive, preposition m.'), '—', bi('与格 βασιλεῖ、対格 ξόανον と ναὸν。', 'Dative βασιλεῖ, accusatives ξόανον and ναὸν.')),
            ('現れている順', 'order attested', bi('接続標識、接尾、動詞、名詞。', 'Conjunctive marker, suffix, verb, noun.'), '—', bi('不定詞、与格、対格。', 'Infinitive, dative, accusative.')),
        ])
        return phrase, clause, table, _pre('mtw  =tw   ms.t\\nCNJ  IMPRS form')
    if sec == 'section-42':
        phrase = bi(
            'ヒエログリフ。m bw-ḏsr は前置詞句である。kꜣr.w n(j) nṯr.w は名詞と間接属格である。ギリシア語。ἐν τοῖς ἀδύτοις は前置詞と与格、μετὰ τῶν ἄλλων ναῶν は前置詞と属格である。',
            'Hieroglyphic. m bw-ḏsr is a prepositional phrase. kꜣr.w n(j) nṯr.w is a noun and an indirect genitive. Greek. ἐν τοῖς ἀδύτοις is a preposition and a dative, and μετὰ τῶν ἄλλων ναῶν is a preposition and a genitive.')
        clause = bi(
            'ヒエログリフの最初の語は ḥtp で、動詞の語幹である。前置詞 m がそのあとに続く。ギリシア語は καθιδρῦσαι で始まる。アオリスト不定詞が最初の語である。',
            'The first hieroglyphic word is ḥtp, a verb stem. The preposition m follows it. The Greek begins καθιδρῦσαι. An aorist infinitive is the first word.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'ḥtp（語幹）', '—', 'καθιδρῦσαι（アオリスト不定詞）'),
            ('態', 'voice', bi('受動の印はない。', 'No passive mark.'), '—', bi('能動の不定詞。', 'An active infinitive.')),
            ('項の書き方', 'how arguments are written', bi('前置詞 m、間接属格 n(j)。', 'Preposition m, indirect genitive n(j).'), '—', bi('与格の ἐν 句、属格の μετὰ 句。', 'An ἐν phrase in the dative, a μετὰ phrase in the genitive.')),
            ('現れている順', 'order attested', bi('動詞、前置詞句。', 'Verb, then prepositional phrase.'), '—', bi('不定詞、前置詞句。', 'Infinitive, then prepositional phrase.')),
        ])
        return phrase, clause, table, _pre('ḥtp   m    bw-ḏsr\\nrest  in   sanctuary')
    if sec == 'section-44':
        phrase = bi(
            'ヒエログリフ。r rd.t は前置詞と不定詞の形である。m jsw n(j) wr.t は前置詞句と間接属格である。ギリシア語。τῶι ναῶι は与格、τὰς … βασιλείας δέκα は対格と数、τῶν ἄλλων ναῶν は属格である。',
            'Hieroglyphic. r rd.t is a preposition and an infinitive shape. m jsw n(j) wr.t is a prepositional phrase and an indirect genitive. Greek. τῶι ναῶι is dative, τὰς … βασιλείας δέκα is an accusative and a numeral, and τῶν ἄλλων ναῶν is genitive.')
        clause = bi(
            'ヒエログリフは r で始まる。動詞 rd.t は前置詞のあとにある。ギリシア語は ὅπως で始まり、εὔσημος ἦι は形容詞と接続法、ἐπικεῖσθαι は不定詞でそのあとにある。動詞が最初の語ではない。',
            'The hieroglyphs begin with r. The verb rd.t stands after the preposition. The Greek begins with ὅπως. εὔσημος ἦι is an adjective and a subjunctive, and the infinitive ἐπικεῖσθαι comes after that. The verb is not the first word.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'rd.t（不定詞の形）、sjꜣ', '—', 'ἦι（接続法）、ἐπικεῖσθαι（不定詞）'),
            ('態', 'voice', bi('=tw が rd.t のうしろにある。受動の接尾として書かれる。', '=tw is written after rd.t, as a passive suffix.'), '—', bi('ἦι は中動の接続法。', 'ἦι is a middle subjunctive.')),
            ('項の書き方', 'how arguments are written', bi('接尾 =tw、前置詞 m、間接属格 n(j)。', 'Suffix =tw, preposition m, indirect genitive n(j).'), '—', bi('与格、対格、属格。', 'Dative, accusative, genitive.')),
            ('現れている順', 'order attested', bi('前置詞、動詞。', 'Preposition, then verb.'), '—', bi('ὅπως、形容詞、動詞。', 'ὅπως, adjective, verb.')),
        ])
        return phrase, clause, table, _pre('r    rd.t   =tw\\nto   give   PASS')
    if sec == 'section-46':
        phrase = bi(
            'ヒエログリフ。m gs ḥr.j は前置詞句である。n(j) のあとの名詞は xxxp.t と写されていて、読めない。ここで止める。読める範囲の属格と、うしろの m-ꜥqꜣ n(j) までは書かない。ギリシア語。ἐπὶ τοῦ … τετραγώνου は前置詞と属格、φυλακτήρια χρυσᾶ δύο は対格と数である。',
            'Hieroglyphic. m gs ḥr.j is a prepositional phrase. The noun after n(j) is written xxxp.t and cannot be read. The analysis stops there. The genitive in the readable stretch is not carried past that gap, nor is the later m-ꜥqꜣ n(j). Greek. ἐπὶ τοῦ … τετραγώνου is a preposition and a genitive, and φυλακτήρια χρυσᾶ δύο is an accusative and a numeral.')
        clause = bi(
            '読める範囲では、ヒエログリフは mtw =tw rd.t で始まる。接続の標識が動詞より前にある。目的の名詞は欠けているので、項の全体は決めない。ギリシア語は ἐπιθεῖναι で始まる。アオリスト不定詞が最初の語である。',
            'In the readable stretch the hieroglyphs begin mtw =tw rd.t. The conjunctive marker is written before the verb. The object noun is missing, so the full set of arguments is not decided. The Greek begins ἐπιθεῖναι. An aorist infinitive is the first word.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'rd.t（接続のあと）', '—', 'ἐπιθεῖναι（アオリスト不定詞）'),
            ('態', 'voice', bi('受動の印は rd.t にない。', 'rd.t has no passive mark.'), '—', bi('能動の不定詞。', 'An active infinitive.')),
            ('項の書き方', 'how arguments are written', bi('前置詞 m。n(j) の名詞は欠ける。', 'Preposition m. The noun of n(j) is missing.'), '—', bi('属格の ἐπὶ 句、対格。', 'An ἐπὶ phrase in the genitive, an accusative.')),
            ('現れている順', 'order attested', bi('接続標識、接尾、動詞、前置詞。ここで止める。', 'Conjunctive marker, suffix, verb, preposition. The reading stops here.'), '—', bi('不定詞、前置詞句。', 'Infinitive, then prepositional phrase.')),
        ])
        return phrase, clause, table, _pre('mtw  =tw   rd.t   m   gs\\nCNJ  IMPRS give   on  side')
    if sec == 'section-48':
        phrase = bi(
            'ヒエログリフ。ꜣbd šmw ꜥrq.y は日付の名詞句である。hrw-ms は名詞の並置である。ギリシア語。τὴν τριακάδα は対格、τοῦ Μεσορῆ は属格、ἐν ᾗ は前置詞と関係代名詞、τὰ γενέθλια は対格である。',
            'Hieroglyphic. ꜣbd šmw ꜥrq.y is a noun phrase of the date. hrw-ms is nouns in juxtaposition. Greek. τὴν τριακάδα is accusative, τοῦ Μεσορῆ is genitive, ἐν ᾗ is a preposition and a relative pronoun, and τὰ γενέθλια is accusative.')
        clause = bi(
            'ヒエログリフは ḏr-ntï で始まる。接続の語であり、動詞 wn はそのあとにある。デモティックは (n-)ḏr.t-ḫpr=f で始まり、動詞 ḫpr は接尾 =f より前に、その複合の中にある。節の最初の語は接続の語である。ギリシア語は ἐπεὶ で始まり、ἄγεται は現在直説法で関係節 ἐν ᾗ の中にある。',
            'The hieroglyphs begin with ḏr-ntï. That is a conjunction, and the verb wn is written after it. The Demotic begins (n-)ḏr.t-ḫpr=f. The verb ḫpr stands before the suffix =f inside that compound. The first word of the section is the conjunction. The Greek begins with ἐπεὶ. ἄγεται is a present indicative inside the relative clause ἐν ᾗ.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'wn（語幹）', 'ḫpr（複合の中）', 'ἄγεται（現在直説法）'),
            ('態', 'voice', bi('受動の印は wn にない。', 'wn has no passive mark.'), bi('受動の印は ḫpr にない。', 'ḫpr has no passive mark.'), bi('ἄγεται は中・受動の形。', 'ἄγεται is middle or passive in form.')),
            ('項の書き方', 'how arguments are written', bi('日付の名詞句。', 'A noun phrase of the date.'), bi('接尾 =f、名詞句。', 'Suffix =f, a noun phrase.'), bi('対格、属格、関係節。', 'Accusative, genitive, relative clause.')),
            ('現れている順', 'order attested', bi('接続の語、動詞、名詞句。', 'Conjunction, verb, noun phrase.'), bi('接続の複合が先。', 'The conjunctive compound comes first.'), bi('ἐπεὶ、名詞句、関係節。', 'ἐπεὶ, noun phrase, relative clause.')),
        ])
        return phrase, clause, table, _pre('ḏr-ntï  wn    ꜣbd\\nbecause exist month')
    if sec == 'section-50':
        phrase = bi(
            'ヒエログリフ。m ḥꜣb.w は前置詞句で、二度書かれる。n(j) jr.w は間接属格である。ギリシア語。ἐν αὐτοῖς は前置詞と与格、θυσίας καὶ σπονδὰς は対格、ἐν ταῖς ἄλλαις πανηγύρεσιν は前置詞と与格である。',
            'Hieroglyphic. m ḥꜣb.w is a prepositional phrase, and it is written twice. n(j) jr.w is an indirect genitive. Greek. ἐν αὐτοῖς is a preposition and a dative, θυσίας καὶ σπονδὰς is accusative, and ἐν ταῖς ἄλλαις πανηγύρεσιν is a preposition and a dative.')
        clause = bi(
            'ヒエログリフは mtw で始まる。動詞 wꜣḥ はそのあとにある。ギリシア語は συντελεῖν で始まる。現在不定詞が最初の語である。',
            'The hieroglyphs begin with mtw. The verb wꜣḥ is written after it. The Greek begins with συντελεῖν. A present infinitive is the first word.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'wꜣḥ（語幹）', '—', 'συντελεῖν（現在不定詞）'),
            ('態', 'voice', bi('受動の印はない。', 'No passive mark.'), '—', bi('能動の不定詞。', 'An active infinitive.')),
            ('項の書き方', 'how arguments are written', bi('名詞 ꜥḫ、前置詞 m、間接属格 n(j)。', 'Noun ꜥḫ, preposition m, indirect genitive n(j).'), '—', bi('与格、対格。', 'Dative and accusative.')),
            ('現れている順', 'order attested', bi('接続標識、動詞、名詞。', 'Conjunctive marker, verb, noun.'), '—', bi('不定詞、前置詞句、対格。', 'Infinitive, prepositional phrase, accusative.')),
        ])
        return phrase, clause, table, _pre('mtw  wꜣḥ    ꜥḫ\\nCNJ  offer  brazier')
    if sec == 'section-51':
        phrase = bi(
            'ヒエログリフ。ḫ.t nb は名詞と形容詞である。m ḥꜣb.w は前置詞句である。m ḥw.t-nṯr も前置詞句で、ḥw.t-nṯr は名詞の並置である。ギリシア語。τάς … προθέσεις は対格、τοῖς παρεχομένοις は与格、ἐν τοῖς ἱεροῖς は前置詞と与格である。',
            'Hieroglyphic. ḫ.t nb is a noun and an adjective. m ḥꜣb.w is a prepositional phrase. m ḥw.t-nṯr is a prepositional phrase too, and ḥw.t-nṯr is nouns in juxtaposition. Greek. τάς … προθέσεις is accusative, τοῖς παρεχομένοις is dative, and ἐν τοῖς ἱεροῖς is a preposition and a dative.')
        clause = bi(
            'ヒエログリフの最初の語は ḫ.t で、名詞である。動詞 jr はそのあと、接尾 =tw は動詞の直後にある。ギリシア語の最初の語は τάς で、分詞 γινομένας は冠詞のあとにある。動詞が最初の語ではない。',
            'The first hieroglyphic word is ḫ.t, a noun. The verb jr comes after it, and the suffix =tw is written straight after the verb. The first Greek word is τάς, and the participle γινομένας stands after the article. The verb is not the first word.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'jr（語幹）+ =tw', '—', 'γινομένας（現在分詞）'),
            ('態', 'voice', bi('=tw は受動の接尾として動詞の直後にある。', '=tw is written straight after the verb, as a passive suffix.'), '—', bi('分詞は中・受動の形。', 'The participle is middle or passive in form.')),
            ('項の書き方', 'how arguments are written', bi('名詞句 ḫ.t nb、前置詞 m。', 'Noun phrase ḫ.t nb, preposition m.'), '—', bi('対格、与格、前置詞句。', 'Accusative, dative, prepositional phrase.')),
            ('現れている順', 'order attested', bi('名詞、動詞、接尾。', 'Noun, verb, suffix.'), '—', bi('冠詞、分詞、与格。', 'Article, participle, dative.')),
        ])
        return phrase, clause, table, _pre('ḫ.t  nb   jr   =tw\\nthing any do  PASS')
    if sec == 'section-53':
        phrase = bi(
            'ヒエログリフ。wꜥb.w n(j).w gs.w-pr.w は名詞と間接属格である。m rꜥ-pr nb は前置詞句である。ギリシア語。τοὺς ἱερεῖς は対格、τῶν ἄλλων θεῶν と τοῦ θεοῦ は属格、πρὸς τοῖς ἄλλοις ὀνόμασιν は前置詞と与格である。版は προσαγορεύεσθαι の中の文字を補っている。',
            'Hieroglyphic. wꜥb.w n(j).w gs.w-pr.w is a noun and an indirect genitive. m rꜥ-pr nb is a prepositional phrase. Greek. τοὺς ἱερεῖς is accusative, τῶν ἄλλων θεῶν and τοῦ θεοῦ are genitive, and πρὸς τοῖς ἄλλοις ὀνόμασιν is a preposition and a dative. The edition restores letters inside προσαγορεύεσθαι.')
        clause = bi(
            'ヒエログリフの最初の語は wꜥb.w で、名詞である。kꜣ.tw はうしろに書かれる。ギリシア語の最初の語は不定詞 προσαγορεύεσθαι である。中の文字は版の補いである。補いを含めて、最初の語は動詞である。',
            'The first hieroglyphic word is wꜥb.w, a noun. kꜣ.tw is written later. The first Greek word is the infinitive προσαγορεύεσθαι. Letters inside it are restored by the edition. With that restoration, the first word is a verb.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'kꜣ.tw（受動の接尾）', 'mtw =w ḏd（文の途中）', 'προσαγορεύεσθαι（不定詞。中を補う）'),
            ('態', 'voice', bi('=tw は受動の接尾。', '=tw is a passive suffix.'), bi('ḏd に受動の印はない。', 'ḏd has no passive mark.'), bi('不定詞は中・受動の形。', 'The infinitive is middle or passive in form.')),
            ('項の書き方', 'how arguments are written', bi('間接属格 n(j)、前置詞 m。', 'Indirect genitive n(j), preposition m.'), bi('冠詞 nꜣ の名詞句。', 'A noun phrase with nꜣ.'), bi('対格、属格、与格。', 'Accusative, genitive, dative.')),
            ('現れている順', 'order attested', bi('名詞が先。', 'A noun comes first.'), bi('冠詞と名詞が先。', 'Article and noun come first.'), bi('不定詞が先。', 'The infinitive comes first.')),
        ])
        return phrase, clause, table, _pre('wꜥb.w   n(j)   gs-pr\\npriest  of     temple')
    if sec == 'section-56':
        phrase = bi(
            'ヒエログリフ。m ꜥ.wj は前置詞句である。ntj =sn は関係の標識と接尾代名詞である。m pr =sn は前置詞と名詞と接尾である。ギリシア語。τοῖς ἄλλοις ἰδιώταις は与格、τὴν ἑορτὴν と τὸν ναὸν は対格、παρ’ αὑτοῖς は前置詞と与格である。',
            'Hieroglyphic. m ꜥ.wj is a prepositional phrase. ntj =sn is a relative marker and a suffix pronoun. m pr =sn is a preposition, a noun, and a suffix. Greek. τοῖς ἄλλοις ἰδιώταις is dative, τὴν ἑορτὴν and τὸν ναὸν are accusative, and παρ’ αὑτοῖς is a preposition and a dative.')
        clause = bi(
            'ヒエログリフは js で始まる。小辞であり、動詞 wn はそのあとにある。ギリシア語は ἐξεῖναι で始まる。現在不定詞が最初の語で、δέ は後置である。',
            'The hieroglyphs begin with js. That is a particle, and the verb wn is written after it. The Greek begins ἐξεῖναι. A present infinitive is the first word, and δέ is postpositive.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'wn（語幹）', 'ḫpr（mtw =s のあと）', 'ἐξεῖναι（現在不定詞）、ἄγειν（現在不定詞）'),
            ('態', 'voice', bi('受動の印は wn にない。', 'wn has no passive mark.'), bi('受動の印は ḫpr にない。', 'ḫpr has no passive mark.'), bi('不定詞は能動の形。', 'The infinitives are active in form.')),
            ('項の書き方', 'how arguments are written', bi('接尾 =s、前置詞 m。', 'Suffix =s, preposition m.'), bi('接尾 =s、前置詞句。', 'Suffix =s, a prepositional phrase.'), bi('与格、対格。', 'Dative and accusative.')),
            ('現れている順', 'order attested', bi('小辞、動詞。', 'Particle, then verb.'), bi('接続標識、接尾、動詞。', 'Conjunctive marker, suffix, verb.'), bi('不定詞、与格、不定詞。', 'Infinitive, dative, infinitive.')),
        ])
        return phrase, clause, table, _pre('js   wn    =s\\nPTCL exist 3SG.F')
    if sec == 'section-57':
        phrase = bi(
            'ヒエログリフ。r rd.t は前置詞と不定詞の形である。jmj.w Tꜣ-mrj は名詞と、並置された地名である。ギリシア語。οἱ ἐν Αἰγύπτωι は主格と前置詞句、τὸν θεὸν と βασιλέα は対格である。',
            'Hieroglyphic. r rd.t is a preposition and an infinitive shape. jmj.w Tꜣ-mrj is a noun and a place name in juxtaposition. Greek. οἱ ἐν Αἰγύπτωι is a nominative and a prepositional phrase, and τὸν θεὸν and βασιλέα are accusative.')
        clause = bi(
            'ヒエログリフは r で始まる。動詞 rd.t は前置詞のあとにある。接尾 .tw は sjꜣ.w のあとにある。デモティックは mtw =w で始まり、動詞 jr はそのあとにある。ギリシア語は ὅπως で始まり、ἦι は接続法、αὔξουσι と τιμῶσι は現在直説法で、ὅτι のあとにある。',
            'The hieroglyphs begin with r. The verb rd.t stands after the preposition. The suffix .tw is written after sjꜣ.w. The Demotic begins mtw =w, and the verb jr is written after that. The Greek begins ὅπως. ἦι is a subjunctive, and αὔξουσι and τιμῶσι are present indicatives after ὅτι.')
        table = _cmp(bi, [
            ('動詞の形', 'verb form', 'rd.t、sjꜣ.w', 'jr（mtw =w のあと）', 'ἦι（接続法）、αὔξουσι と τιμῶσι（現在直説法）'),
            ('態', 'voice', bi('.tw は sjꜣ のうしろの受動の接尾。', '.tw is a passive suffix after sjꜣ.'), bi('jr に受動の印はない。', 'jr has no passive mark.'), bi('αὔξουσι と τιμῶσι は能動。', 'αὔξουσι and τιμῶσι are active.')),
            ('項の書き方', 'how arguments are written', bi('前置詞 r、名詞句。', 'Preposition r, a noun phrase.'), bi('接尾 =w、名詞句。', 'Suffix =w, a noun phrase.'), bi('主格 οἱ、対格 τὸν θεὸν と βασιλέα。', 'Nominative οἱ, accusatives τὸν θεὸν and βασιλέα.')),
            ('現れている順', 'order attested', bi('前置詞、動詞。', 'Preposition, then verb.'), bi('接続標識、接尾、動詞。', 'Conjunctive marker, suffix, verb.'), bi('ὅπως、動詞、ὅτι、動詞。', 'ὅπως, verb, ὅτι, verb.')),
        ])
        return phrase, clause, table, _pre('r   rd.t    sjꜣ.w  .tw\\nto  cause   know   PASS')
    # Openings too damaged to continue, or no Greek clause.
    stopped = {
        'section-25': ('最初の語が欠け、括弧の補いが続く。ヒエログリフの clause はここで止める。',
                       'The first word is lost, and restorations continue. The hieroglyphic clause stops here.'),
        'section-26': ('最初の語が欠けている。ヒエログリフの clause はここで止める。',
                       'The first word is lost. The hieroglyphic clause stops here.'),
        'section-32': ('最初の語が欠けている。ヒエログリフの clause はここで止める。',
                       'The first word is lost. The hieroglyphic clause stops here.'),
        'section-33': ('この節にはギリシア語の節がない。ヒエログリフの clause は書かない。',
                       'This section has no Greek clause. The hieroglyphic clause is not written.'),
        'section-34': ('末尾が欠けて、語が六つしか残らない。ヒエログリフの clause はここで止める。',
                       'The end is lost, and only six words remain. The hieroglyphic clause stops here.'),
        'section-49': ('補いが節の途中に何度もある。ヒエログリフの clause はここで止める。',
                       'Restorations interrupt the section several times. The hieroglyphic clause stops here.'),
        'section-52': ('最初の語が補いで、王名も欠けている。ヒエログリフの clause はここで止める。',
                       'The first word is restored, and the royal name is also lost. The hieroglyphic clause stops here.'),
        'sections-54-55': ('最初の語が欠けている。ヒエログリフの clause はここで止める。',
                           'The first word is lost. The hieroglyphic clause stops here.'),
        'section-58': ('最初の語が欠け、括弧が続く。ヒエログリフの clause はここで止める。',
                       'The first word is lost, and brackets continue. The hieroglyphic clause stops here.'),
    }
    if sec in stopped:
        ja, en = stopped[sec]
        phrase = bi(ja, en)
        clause = phrase
        import demotic_pages as DP
        table = DP.comparison_table(bi, sec)
        if not table:
            table = '<p class="meta">' + bi('表は作らない。', 'No table is made.') + '</p>'
        return phrase, clause, table, ''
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
 "Allen、Loprieno、Smyth、および " + SIMPSON + " は著作権のある文法書である。ページでは言い換える。頁番号は、開いて確かめたときだけ書く。" + SIMPSON + " の題と年は、Griffith Institute 自身の目録（1996年、ISBN 0 900416 65 3）に合わせた。出版地 Oxford と出版社 Griffith Institute は、図書館の書誌（BYU、MARC 260）に合わせた。その目録の題には sacerdoral という綴りがある。出版社の頁は Sacerdotal と書く。こちらは出版社の綴りを使う。この書はデモティックの文法である。ヒエログリフに当てることは HYPOTHESIS である。",
 "Allen, Loprieno, Smyth, and " + SIMPSON + " are copyrighted grammars. The pages paraphrase them. A page number is given only when the printed page was checked. The title and year of " + SIMPSON + " follow the Griffith Institute’s own list (1996, ISBN 0 900416 65 3). The place Oxford and the publisher Griffith Institute follow a library record (BYU, MARC 260). That record’s title line spells sacerdoral. The publisher’s page spells Sacerdotal. This site uses the publisher’s spelling. The book is a grammar of Demotic. Applying it to the hieroglyphs is HYPOTHESIS.")}</p>
<h2>{bi("監査", "Audit")}</h2>
<p>{bi(
 "2026年12月2日に tools/audit_rosetta.py を /read/、/morphosyntax、/lexical、/frames、/causatives、/voice、/findings、/layers、/guide に対して走らせた。転写、見出し、ギリシア語、ギリシア語のグロス、デモティック、デモティックのグロス、枠の引用、使役の引用、態の引用、所見の数、逐語の語、数、日英の数字、sentence level、並行の枠を見た。不一致はなかった。",
 "On 2026-12-02, tools/audit_rosetta.py was run on /read/, /morphosyntax, /lexical, /frames, /causatives, /voice, /findings, /layers and /guide. It checked transliterations, lemmas, Greek, the Greek glosses, Demotic, the Demotic glosses, the forms quoted on the frames page, the forms quoted on the causatives page, the forms quoted on the voice page, the numbers on the findings page, the interlinear tokens, counts, the digits in Japanese and English, the phrase sentence level, and the Parallel boxes. There was no mismatch.")}</p>
'''
