"""Reader's guide at /guide, and links from study pages back to its entries."""
import html
import re

import page_reader as PR

SIMPSON = PR.SIMPSON

# (id, needle, lang or 'any', hover ja, hover en)
# Longer needles are tried first at each position.
TERMS = [
    ('clause', 'clause の層', 'ja', 'clause の層', 'The clause level'),
    ('phrase', '句の層', 'ja', '句の層', 'The phrase level'),
    ('word', '語の層', 'ja', '語の層', 'The word level'),
    ('writing', '書く層', 'ja', '書く層', 'The writing layer'),
    ('layer-a', '層 A', 'ja', '層 A。配置の木', 'Layer A, the layout tree'),
    ('layer-b', '層 B', 'ja', '層 B。記号のはたらき', 'Layer B, the function tree'),
    ('quadrat', '方形', 'ja', '方形。記号を収めるまとまり', 'A quadrat, the group that holds signs'),
    ('suffix', '接尾代名詞', 'ja', '接尾代名詞', 'A suffix pronoun'),
    ('suffix', '接尾', 'ja', '接尾代名詞', 'A suffix pronoun'),
    ('verb-initial', '動詞が先の clause', 'ja', '動詞が先の clause', 'A verb-initial clause'),
    ('verb-initial', '動詞が先', 'ja', '動詞が先の clause', 'A verb-initial clause'),
    ('recipient', '受け手', 'ja', '受け手。与格', 'The recipient, the dative'),
    ('theme', '題目', 'ja', '題目。与えられる名詞', 'The theme, the noun given'),
    ('enclitic', '後倚', 'ja', '後倚の語', 'An enclitic'),
    ('mtw', '接続法の mtw', 'ja', '接続法 mtw', 'The conjunctive mtw'),
    ('mtw', '接続法', 'ja', '接続法 mtw', 'The conjunctive mtw'),
    ('mtw', '接続の標識', 'ja', '接続法 mtw', 'The conjunctive mtw'),
    ('jr', '助動詞の jr', 'ja', '助動詞 jr', 'The auxiliary jr'),
    ('jr', '助動詞', 'ja', '助動詞 jr', 'The auxiliary jr'),
    ('genitive', '間接属格', 'ja', '間接属格 n(j)', 'The indirect genitive n(j)'),
    ('infinitive', '不定詞の形', 'ja', 'エジプト語の不定詞', 'The Egyptian infinitive'),
    ('greek-inf', 'アオリスト不定詞', 'ja', 'ギリシア語の不定詞', 'The Greek infinitive'),
    ('greek-inf', '現在不定詞', 'ja', 'ギリシア語の不定詞', 'The Greek infinitive'),
    ('greek-inf', '決議の不定詞', 'ja', 'ギリシア語の不定詞', 'The Greek infinitive'),
    ('hopos', 'ὅπως と接続法', 'ja', 'ὅπως とアオリストの接続法', 'ὅπως with the aorist subjunctive'),
    ('hopos', 'アオリスト受動接続法', 'ja', 'ὅπως とアオリストの接続法', 'ὅπως with the aorist subjunctive'),
    ('hopos', 'アオリスト・受動・接続法', 'ja', 'ὅπως とアオリストの接続法', 'ὅπως with the aorist subjunctive'),
    ('h-ptcp', '分詞の綴り', 'ja', '分詞の綴り', 'A participle spelling'),
    ('participle', '分詞', 'ja', 'ギリシア語の分詞', 'The Greek participle'),
    ('tense', '時制', 'ja', '時制と相', 'Tense and aspect'),
    ('transliteration', '転写', 'ja', '転写', 'Transliteration'),
    ('scripts', 'デモティック', 'ja', '三つの文字', 'The three scripts'),
    ('scripts', 'ギリシア語', 'ja', '三つの文字', 'The three scripts'),
    ('scripts', 'ヒエログリフ', 'ja', '三つの文字', 'The three scripts'),
    ('parallel', '並行（グラントの承認待ち）', 'ja', '並行の枠', 'The Parallel box'),
    ('parallel', '並行', 'ja', '並行の枠', 'The Parallel box'),
    ('leipzig', 'ライプツィヒ', 'ja', 'ライプツィヒのグロス', 'A Leipzig gloss'),
    ('stative', '状態形', 'ja', '状態形', 'The stative'),
    ('sdmnf', 'sdm.n.f', 'any', 'sḏm.n.f', 'The sḏm.n.f'),
    ('sdmf', 'sḏm.f', 'any', 'sḏm.f', 'The sḏm.f'),
    ('hypothesis', 'HYPOTHESIS', 'any', 'まだ確定していない読み', 'A reading that is not settled'),
    ('form-matched', 'form-matched', 'any', '見出しの形を揃えた組', 'A pair matched by citation form'),
    ('name-matched', 'name-matched', 'any', '名前で揃えた組', 'A pair matched by name'),
    ('mdc', 'MdC', 'any', '記号の番号', 'Sign codes'),
    ('hopos', 'ὅπως', 'any', 'ὅπως とアオリストの接続法', 'ὅπως with the aorist subjunctive'),
    ('clause', 'Clause level', 'en', 'clause の層', 'The clause level'),
    ('phrase', 'Phrase level', 'en', '句の層', 'The phrase level'),
    ('word', 'Word level', 'en', '語の層', 'The word level'),
    ('writing', 'Writing layer', 'en', '書く層', 'The writing layer'),
    ('layer-a', 'Layer A', 'en', '層 A。配置の木', 'Layer A, the layout tree'),
    ('layer-b', 'Layer B', 'en', '層 B。記号のはたらき', 'Layer B, the function tree'),
    ('quadrat', 'quadrat', 'en', '方形', 'A quadrat'),
    ('quadrat', 'block', 'en', '方形', 'A quadrat'),
    ('suffix', 'suffix pronoun', 'en', '接尾代名詞', 'A suffix pronoun'),
    ('suffix', 'Suffix pronoun', 'en', '接尾代名詞', 'A suffix pronoun'),
    ('verb-initial', 'verb-initial', 'en', '動詞が先の clause', 'A verb-initial clause'),
    ('recipient', 'recipient', 'en', '受け手。与格', 'The recipient, the dative'),
    ('theme', 'theme', 'en', '題目。与えられる名詞', 'The theme, the noun given'),
    ('enclitic', 'enclitic', 'en', '後倚の語', 'An enclitic'),
    ('mtw', 'conjunctive', 'en', '接続法 mtw', 'The conjunctive mtw'),
    ('jr', 'auxiliary jr', 'en', '助動詞 jr', 'The auxiliary jr'),
    ('jr', 'auxiliary', 'en', '助動詞 jr', 'The auxiliary jr'),
    ('genitive', 'indirect genitive', 'en', '間接属格 n(j)', 'The indirect genitive n(j)'),
    ('greek-inf', 'aorist infinitive', 'en', 'ギリシア語の不定詞', 'The Greek infinitive'),
    ('greek-inf', 'present infinitive', 'en', 'ギリシア語の不定詞', 'The Greek infinitive'),
    ('infinitive', 'infinitive shape', 'en', 'エジプト語の不定詞', 'The Egyptian infinitive'),
    ('h-ptcp', 'participle spelling', 'en', '分詞の綴り', 'A participle spelling'),
    ('participle', 'participle', 'en', 'ギリシア語の分詞', 'The Greek participle'),
    ('tense', 'tense', 'en', '時制と相', 'Tense and aspect'),
    ('participle', 'Participle', 'en', 'ギリシア語の分詞', 'The Greek participle'),
    ('transliteration', 'transliteration', 'en', '転写', 'Transliteration'),
    ('transliteration', 'Transliteration', 'en', '転写', 'Transliteration'),
    ('scripts', 'Demotic', 'en', '三つの文字', 'The three scripts'),
    ('scripts', 'Greek', 'en', '三つの文字', 'The three scripts'),
    ('scripts', 'hieroglyph', 'en', '三つの文字', 'The three scripts'),
    ('parallel', 'Parallel (for Grant to approve)', 'en', '並行の枠', 'The Parallel box'),
    ('parallel', 'Parallel', 'en', '並行の枠', 'The Parallel box'),
    ('leipzig', 'Leipzig', 'en', 'ライプツィヒのグロス', 'A Leipzig gloss'),
    ('stative', 'stative', 'en', '状態形', 'The stative'),
]


def _term_link(needle, id_, lang):
    title = next((ja if lang == 'ja' else en) for i, n, lg, ja, en in TERMS if i == id_ and n == needle)
    if lang not in ('ja', 'en'):
        ja = next(j for i, n, lg, j, e in TERMS if i == id_ and n == needle)
        en = next(e for i, n, lg, j, e in TERMS if i == id_ and n == needle)
        title = ja + ' / ' + en
    return ('<a class="term" href="/guide#' + id_ + '" title="'
            + html.escape(title, quote=True) + '">' + html.escape(needle) + '</a>')


def _boundary_ok(text, i, n):
    if not re.search(r'[A-Za-z0-9]', n):
        return True
    before = text[i - 1] if i else ''
    after = text[i + len(n)] if i + len(n) < len(text) else ''
    if before and re.match(r'[A-Za-z0-9]', before):
        return False
    if after and re.match(r'[A-Za-z0-9]', after):
        return False
    return True


def _link_piece(text, lang, used):
    i = 0
    out = []
    while i < len(text):
        best = None
        for id_, needle, lg, ja, en in TERMS:
            if lg not in ('any', lang):
                continue
            key = (lang, id_)
            if key in used:
                continue
            if not text.startswith(needle, i):
                continue
            if not _boundary_ok(text, i, needle):
                continue
            if best is None or len(needle) > len(best[0]):
                best = (needle, id_)
        if best is None:
            out.append(text[i])
            i += 1
            continue
        needle, id_ = best
        out.append(_term_link(needle, id_, lang if lang in ('ja', 'en') else 'any'))
        used.add((lang, id_))
        i += len(needle)
    return ''.join(out)


_SKIP = {'pre', 'code', 'a', 'svg', 'script', 'style'}
_TAG = re.compile(r'<(/?)([A-Za-z0-9]+)')


def link_terms(body):
    """Link the first use of each guide term in the page body. Not inside pre, code, or an existing link."""
    parts = re.split(r'(<[^>]+>)', body)
    skip = 0
    spans = []
    used = set()
    out = []
    for part in parts:
        if not part.startswith('<'):
            lang = spans[-1] if spans else None
            out.append(part if skip else _link_piece(part, lang, used))
            continue
        out.append(part)
        m = _TAG.match(part)
        if not m:
            continue
        closing, name = m.group(1), m.group(2).lower()
        if name in _SKIP:
            if closing:
                skip = max(0, skip - 1)
            elif not part.rstrip().endswith('/>'):
                skip += 1
        if name == 'span':
            if closing:
                if spans:
                    spans.pop()
            else:
                cls = re.search(r'class="([^"]*)"', part)
                bits = (cls.group(1).split() if cls else [])
                if 'ja' in bits:
                    spans.append('ja')
                elif 'en' in bits:
                    spans.append('en')
                else:
                    spans.append(spans[-1] if spans else None)
    return ''.join(out)


def pages(bi):
    return f'''
<p class="tag">{bi("手引き・2026年12月2日", "Guide · 2 Dec 2026")}</p>
<h1>{bi("読み方の手引き", "A reader's guide")}</h1>
<p class="lede">{bi(
 "あとのページで使う言葉を、石の短い例で説明する。文法書は言い換える。書物の頁は、この作業では開いて確かめていない。",
 "The words used on the later pages, each with one short example from the stone. The grammars are paraphrased. Pages inside the books were not checked in this pass.")}</p>
<ul>
<li><a href="#scripts">{bi("三つの文字", "The three scripts")}</a></li>
<li><a href="#transliteration">{bi("転写と MdC", "Transliteration and MdC")}</a></li>
<li><a href="#leipzig">{bi("ライプツィヒのグロス", "A Leipzig gloss")}</a></li>
<li><a href="#word">{bi("語・句・clause", "Word, phrase, clause")}</a></li>
<li><a href="#verb-initial">{bi("動詞が先、接続法、状態形", "Verb-initial, conjunctive, stative")}</a></li>
<li><a href="#recipient">{bi("受け手と題目", "Recipient and theme")}</a></li>
<li><a href="#enclitic">{bi("後倚", "Enclitic")}</a></li>
<li><a href="#sdmf">{bi("エジプト語の形", "Egyptian forms")}</a></li>
<li><a href="#tense">{bi("時制と相", "Tense and aspect")}</a></li>
<li><a href="#greek-inf">{bi("ギリシア語の形", "Greek forms")}</a></li>
<li><a href="#quadrat">{bi("方形、層 A、層 B", "Quadrat, layer A, layer B")}</a></li>
<li><a href="#frames">{bi("述語の枠", "Predicate frames")}</a></li>
<li><a href="#hypothesis">{bi("ラベル", "Labels")}</a></li>
</ul>

<h2 id="scripts">{bi("三つの文字", "The three scripts")}</h2>
<p>{bi(
 "石には同じ布告が三度刻まれている。ヒエログリフ、デモティック、ギリシア語である。石の末尾は、神の文字と、この国の文字と、ギリシアの文字で布告を書くよう求めている。読む人の文字に合わせて、同じ決定を三度書いた、と石自身が言う。ヒエログリフは石の上が欠け、残るのは28節である。",
 "The same decree is cut on the stone three times: hieroglyphic, Demotic, and Greek. The end of the stone asks that the decree be written in the script of the gods, the script of the country, and the script of the Greeks. The stone itself says the same decision was written three times, for the script of the reader. The upper hieroglyphs are lost. 28 sections remain.")}</p>
<p>{bi(
 "例。§58 のギリシア語は、三つの文字を ἱεροῖς、ἐγχωρίοις、Ἑλληνικοῖς γράμμασιν と並べる。パブリックドメインの OGIS 90 である。",
 "Example. The Greek of §58 names the three scripts as ἱεροῖς, ἐγχωρίοις, Ἑλληνικοῖς γράμμασιν. That is OGIS 90, which is in the public domain.")}</p>

<h2 id="transliteration">{bi("転写", "Transliteration")}</h2>
<p>{bi(
 "転写は、ヒエログリフをラテン文字で書いた読みである。語の区切りは、サイトの節が使う RSO の区切りである。音の文字の上の点や括弧は、語尾の書き方を示す。",
 "A transliteration is the reading of the hieroglyphs in Latin letters. The word cuts are the RSO cuts used on the section pages. A dot or a parenthesis in the transliteration marks how an ending is written.")}</p>
<p>{bi(
 "例。§37 は ꜥq =s と書く。ꜥq は「入る」、=s は「彼女」である。",
 "Example. §37 writes ꜥq =s. ꜥq is “enter”, and =s is “she”.")}</p>
<h3 id="mdc">{bi("MdC の記号", "MdC signs")}</h3>
<p>{bi(
 "MdC は、記号を Gardiner の番号で書く方法である。歩く足は D54 である。サイトは、方形の中の上下を ⿱、左右を ⿰ と書く。これは古い MdC のコロンとアステリスクにあたる。番号に Unicode の符号点がないときは、字形を作らず、番号だけを書く。",
 "MdC writes a sign by its Gardiner number. The walking legs are D54. On this site a vertical group inside a quadrat is ⿱ and a horizontal group is ⿰. Those answer to the older MdC colon and asterisk. When a number has no Unicode code point, no glyph is drawn. Only the number is written.")}</p>
<p>{bi(
 "例。§37 の ꜥq =s の記号は W10、N29、D54、O34 で、一つの方形は [⿳ [⿰ W10 N29] D54 O34] である。これは石の TEI の配置である。",
 "Example. The signs of ꜥq =s in §37 are W10, N29, D54 and O34, and one block is [⿳ [⿰ W10 N29] D54 O34]. That is the layout in the stone’s TEI.")}</p>

<h2 id="leipzig">{bi("ライプツィヒのグロス", "A Leipzig gloss")}</h2>
<p>{bi(
 "語の下に置く短い行は、その語のラベルである。節全体の訳ではない。数字と略号は、ライプツィヒの書き方に従う。3 は三人、SG は単数、F は女性、PL は複数である。",
 "The short line under a word is a label for that word. It is not a translation of the whole section. The numbers and abbreviations follow the Leipzig conventions. 3 is the third person, SG is singular, F is feminine, and PL is plural.")}</p>
<pre class="mono">ꜥq   =s
enter 3SG.F</pre>
<p>{bi(
 "例は §37 である。上の行が転写、下の行がグロスである。=s を三人称・単数・女性と読む、という意味である。",
 "The example is §37. The upper line is the transliteration and the lower line is the gloss. It means that =s is read as third person, singular, feminine.")}</p>

<h2 id="word">{bi("語の層", "Word level")}</h2>
<p>{bi(
 "語の層は、一つの語の形とグロスである。§37 では ꜥq が語幹、=s が接尾である。",
 "The word level is the form of one word, and its gloss. In §37, ꜥq is the stem and =s is the suffix.")}</p>
<h3 id="phrase">{bi("句の層", "Phrase level")}</h3>
<p>{bi(
 "句の層は、名詞句、前置詞句、属格のまとまりである。§37 の m jb は前置詞句である。n(j) wꜥb.w は間接属格である。",
 "The phrase level is a noun phrase, a prepositional phrase, or a genitive group. In §37, m jb is a prepositional phrase. n(j) wꜥb.w is an indirect genitive.")}</p>
<h3 id="clause">{bi("clause の層", "Clause level")}</h3>
<p>{bi(
 "clause の層は、clause の種類と、そこに書かれている順である。§37 では語幹、接尾、前置詞の順である。二十八節の順は<a href=\"/order\">順</a>に数えてある。三つの文字で結ばれた語の順は<a href=\"/calque\">なぞり</a>にある。逐語は各節のページにあり、<a href=\"/read/section-37#interlinear\">§37 の逐語</a>から入る。記号の並びは clause の順ではない。このサイトに sentence という層はない。",
 "The clause level is the kind of clause, and the order written in it. In §37 the order is stem, suffix, preposition. The order across the twenty-eight sections is counted on <a href=\"/order\">Order</a>. The order of the words linked across the three scripts is on <a href=\"/calque\">Calque</a>. The interlinear is on each section page, and the way in is the <a href=\"/read/section-37#interlinear\">§37 interlinear</a>. The order of the signs is not the order of a clause. This site has no layer called a sentence.")}</p>
<h3 id="verb-initial">{bi("動詞が先の clause", "A verb-initial clause")}</h3>
<p>{bi(
 "動詞が先の clause は、定動詞が主語と目的語より前に書いてある clause である。ヒエログリフとデモティックの定動詞のある clause は、この順である。数は<a href=\"/order\">順</a>にある。",
 "A verb-initial clause is a clause whose finite verb is written before the subject and the object. The hieroglyphic and Demotic clauses that have a finite verb have this order. The counts are on <a href=\"/order\">Order</a>.")}</p>
<p>{bi(
 "例。§37 の ꜥq =s。動詞が先にあり、接尾が次にある。",
 "Example. ꜥq =s in §37. The verb is written first, and the suffix next.")}</p>

<h2 id="sdmf">{bi("sḏm.f", "The sḏm.f")}</h2>
<p>{bi(
 "sḏm.f は、語幹の直後に接尾代名詞が付き、間に n がない綴りにつける名前である。Allen は、中エジプト語の動詞の clause を、動詞、その次に主語、と記述する。",
 "sḏm.f is the name for a spelling in which a suffix pronoun is written straight after the stem, with no n between them. Allen describes a Middle Egyptian verbal clause as the verb and then the subject.")}</p>
<p>{bi(
 "例。§37 の ꜥq =s。プトレマイオス時代のこの箇所にその記述を当てることは HYPOTHESIS である。",
 "Example. ꜥq =s in §37. Applying that description to this Ptolemaic passage is HYPOTHESIS.")}</p>
<h3 id="sdmnf">{bi("sḏm.n.f", "The sḏm.n.f")}</h3>
<p>{bi(
 "sḏm.n.f は、語幹、n、接尾の順の綴りである。サイトでは sdm.n.f とも書く。Allen はこの形を sdm.n.f と呼ぶ。名前は綴りに対して使う。clause の中の働きは、ここでは決めない。",
 "The sḏm.n.f is the spelling stem, n, suffix. The site also writes sdm.n.f. Allen calls that shape the sdm.n.f. The name is used for the spelling. Its role inside the clause is not decided here.")}</p>
<p>{bi(
 "例。§45 の šsp.n =f。",
 "Example. šsp.n =f in §45.")}</p>
<h3 id="mtw">{bi("接続法 mtw", "The conjunctive mtw")}</h3>
<p>{bi(
 "mtw のあとに主語、そのあとに動詞が続く。" + SIMPSON + " はデモティックの文法であり、接続法を完全な clause の形として扱う。主語は接尾でも名詞でもよい。順のページでは、動詞が先の数には足さず、ほかの clause に数える。ヒエログリフにその呼び方を当てることは HYPOTHESIS である。",
 "The subject follows mtw, and the verb follows the subject. " + SIMPSON + " is a grammar of Demotic, and it treats the conjunctive as a full clause form. The subject may be a suffix or a noun. On the order page it is not added to the verb-initial count, and it is counted with the other clauses. Applying that name to the hieroglyphs is HYPOTHESIS.")}</p>
<p>{bi(
 "例。§38 の mtw =tw s:ꜥḥꜥ。デモティックの名詞の主語は、§45 の mtw pꜣ sḫnt ḫpr である。",
 "Example. mtw =tw s:ꜥḥꜥ in §38. A Demotic noun subject is mtw pꜣ sḫnt ḫpr in §45.")}</p>
<h3 id="jr">{bi("助動詞 jr", "The auxiliary jr")}</h3>
<p>{bi(
 "jr が別の動詞の前に書かれることがある。広い数え方では、この jr を動詞の最初の語として数える。狭い数え方では数えない。",
 "jr is sometimes written before another verb. The wide count treats that jr as the first word of the verb. The narrow count does not.")}</p>
<p>{bi(
 "例。§43 は jr、jrf、ḫpr と始まる。",
 "Example. §43 begins jr, jrf, ḫpr.")}</p>
<h3 id="suffix">{bi("接尾代名詞", "Suffix pronouns")}</h3>
<p>{bi(
 "接尾代名詞は、語幹や名詞のうしろに付く短い語である。=f、=s、=tw、=sn がある。方形の中で前の語と同じまとまりになることがある。それは書く事実であり、句の境目ではない。",
 "A suffix pronoun is a short word written after a stem or a noun. The forms met here are =f, =s, =tw and =sn. It can sit in the same block as the word before it. That is a fact of the writing, not a phrase boundary.")}</p>
<p>{bi(
 "例。§37 の =s は、ꜥq と同じ方形の最後の記号 O34 である。",
 "Example. In §37, =s is the last sign of the same block as ꜥq, O34.")}</p>
<h3 id="stative">{bi("状態形", "The stative")}</h3>
<p>{bi(
 "状態形は、語尾 .tj などの綴りにつける Allen の名前である。名詞のうしろに状態形があるときは、状態形を述語とする clause として<a href=\"/order\">順</a>でほかの clause に数える。このプトレマイオスのヒエログリフに Allen を当てることは HYPOTHESIS である。",
 "The stative is Allen’s name for a spelling with an ending such as .tj. When a stative is written after a noun, the order page counts it with the other clauses, as a clause with a stative predicate. Applying Allen to these Ptolemaic hieroglyphs is HYPOTHESIS.")}</p>
<p>{bi(
 "例。§36 の転写は ḏd.ṱ である。語尾は状態形の形である。名詞と状態形の clause は、§52 の rnp.t と šꜣꜥ である。",
 "Example. The transliteration in §36 is ḏd.ṱ. The ending has the shape of the stative. The noun + stative clause is rnp.t and šꜣꜥ in §52.")}</p>
<h3 id="tense">{bi("時制と相", "Tense and aspect")}</h3>
<p id="h-ptcp">{bi(
 "時制と相のページは、すでに結んである動詞を、ヒエログリフかデモティックの形と、ギリシア語の語幹と法で組にする。節の中に両方ある、という共起は、その下に置く。ヒエログリフは sḏm.f、sḏm.n.f、sḏm.w、sḏm.tw、状態形、不定詞、分詞の綴りである。デモティックの完了は、dy か jr のうしろに接尾と動詞がある綴りだけである。グロスが時制を書いていない動詞は、綴りが接尾の完了、前置詞のうしろの不定詞、関係、状況のどれかを示すときだけ、そこから移す。示さないものは時制なしのままである。j.jr は分詞の綴りに数える。ギリシア語は現在、アオリスト、完了、未来の語幹と、法である。数は<a href=\"/tense\">時制</a>にある。",
 "The tense page pairs verbs that are already linked, a hieroglyphic or Demotic form with a Greek stem and mood. Co-occurrence, that both occur in a section, is placed below that. Hieroglyphic forms are the sḏm.f, the sḏm.n.f, the sḏm.w, the sḏm.tw, the stative, the infinitive, and the participle spelling. The Demotic perfect is only dy or jr, a suffix, and a verb after them. A verb whose gloss names no tense is moved only when the spelling shows the suffix perfect, an infinitive after a preposition, a relative, or a circumstantial. Otherwise it stays with no tense in the gloss. j.jr is counted as a participle spelling. Greek is the present, aorist, perfect, or future stem, and the mood. The counts are on <a href=\"/tense\">Tense</a>.")}</p>
<p>{bi(
 "例。§39 の šms は不定詞、θεραπεύειν は現在の不定詞である。Allen をこのプトレマイオスのヒエログリフに当てることは HYPOTHESIS である。",
 "Example. In §39, šms is an infinitive and θεραπεύειν is a present infinitive. Applying Allen to these Ptolemaic hieroglyphs is HYPOTHESIS.")}</p>
<h3 id="infinitive">{bi("不定詞", "The infinitive")}</h3>
<p>{bi(
 "エジプト語の不定詞は、語尾 .t のことが多い。前置詞 r のあと、または mtw のあとに出る。ギリシア語の不定詞とは別である。",
 "The Egyptian infinitive often has the ending .t. It appears after the preposition r, or after mtw. It is not the Greek infinitive.")}</p>
<p>{bi(
 "例。§44 の r rd.t。r は前置詞、rd.t は不定詞の形である。",
 "Example. r rd.t in §44. r is the preposition, and rd.t is the infinitive shape.")}</p>
<h3 id="genitive">{bi("間接属格 n(j)", "The indirect genitive n(j)")}</h3>
<p>{bi(
 "n(j) のあとに名詞が続く属格である。Allen が n(j) による属格として述べる形である。n(j) を挟まない並びは、名詞の並置である。",
 "The indirect genitive is n(j) followed by a noun. It is the genitive with n(j), as Allen describes it. A sequence with no n(j) is nouns in juxtaposition.")}</p>
<p>{bi(
 "例。§37 の n(j) wꜥb.w。",
 "Example. n(j) wꜥb.w in §37.")}</p>

<h2 id="greek-inf">{bi("ギリシア語の不定詞", "The Greek infinitive")}</h2>
<p>{bi(
 "ギリシア語の不定詞は、-ειν、-σαι、-σθαι などで終わる。Smyth は、決定を表す動詞の補いとして不定詞を説明する。決議の中では、ἔδοξεν のあと不定詞が続く。",
 "A Greek infinitive ends in -ειν, -σαι, -σθαι, and similar shapes. Smyth describes the infinitive as the complement of a verb of deciding. In a resolution, the infinitive follows ἔδοξεν.")}</p>
<p>{bi(
 "例。§38 の στῆσαι は、§37 の ἔδοξεν から続くアオリスト不定詞である。",
 "Example. στῆσαι in §38 is an aorist infinitive continuing ἔδοξεν in §37.")}</p>
<h3 id="participle">{bi("分詞", "The participle")}</h3>
<p>{bi(
 "分詞は、動詞から作った形容の形である。名詞のうしろ、または名詞の代わりに書かれる。",
 "A participle is an adjectival form made from a verb. It is written after a noun, or in place of a noun.")}</p>
<p>{bi(
 "例。§38 の διδοὺς は δίδωμι の現在分詞である。§47 の ποιήσαντος はアオリストの分詞で、属格 τοῦ βασιλέως のあとにある。",
 "Example. διδοὺς in §38 is the present participle of δίδωμι. ποιήσαντος in §47 is an aorist participle, written after the genitive τοῦ βασιλέως.")}</p>
<h3 id="hopos">{bi("ὅπως とアオリストの接続法", "ὅπως with the aorist subjunctive")}</h3>
<p>{bi(
 "ὅπως のあとに接続法が続く。Smyth は、ὅπως と接続法を目的の clause の形として述べる。動詞は ὅπως より前にはない。",
 "The subjunctive follows ὅπως. Smyth describes ὅπως with the subjunctive as the shape of a purpose clause. The verb is not written before ὅπως.")}</p>
<p>{bi(
 "例。§45 の συντελεσθῆι。アオリスト受動の接続法である。",
 "Example. συντελεσθῆι in §45. It is the aorist passive subjunctive.")}</p>
<h3 id="enclitic">{bi("後倚", "An enclitic")}</h3>
<p>{bi(
 "後倚の語は、自分では強勢を持たず、前の語に寄りかかる語である。Wackernagel の法則は、無強勢の語を節の二番目に置く。この本文に後倚の人称代名詞はない。τε は後倚の小辞である。αὐτ- の形にその法則を当てることは HYPOTHESIS である。",
 "An enclitic has no accent of its own and leans on the preceding word. Wackernagel’s law puts an unstressed word in second position in the clause. This text has no enclitic personal pronoun. τε is an enclitic particle. Applying that law to the αὐτ- forms is HYPOTHESIS.")}</p>
<p>{bi(
 "例。§26 の τε。",
 "Example. τε in §26.")}</p>

<h2 id="writing">{bi("書く層", "The writing layer")}</h2>
<p>{bi(
 "書く層は、記号を描いたままの層である。方形の配置、層 A、層 B がここに入る。節のページに置き、clause の順とは混ぜない。",
 "The writing layer is the signs as drawn. Quadrat layout, layer A and layer B belong here. It is placed on the section page, and it is kept apart from the order of a clause.")}</p>
<h2 id="quadrat">{bi("方形", "The quadrat")}</h2>
<p>{bi(
 "方形は、記号を収める見えない四角である。一つの方形が一つの語とは限らない。一つの語が二つの方形にまたがることもある。境目は書く事実であり、句の境目ではない。",
 "A quadrat is the invisible square that holds signs. One quadrat is not always one word. One word can also run across two quadrats. The boundary is a fact of the writing, not a phrase boundary.")}</p>
<p>{bi(
 "例。§38 では mtw と =tw が一つの方形 [⿳ Aa15 [⿰ Z7 Z7] [⿰ X1 X1]] に入る。数は<a href=\"/layers\">方形と語</a>にある。",
 "Example. In §38, mtw and =tw sit in one block, [⿳ Aa15 [⿰ Z7 Z7] [⿰ X1 X1]]. The counts are on <a href=\"/layers\">Blocks and words</a>.")}</p>
<h3 id="layer-a">{bi("層 A", "Layer A")}</h3>
<p>{bi(
 "層 A は配置の木である。主要部を持たない。演算子は ⿱、⿰、⿳、⿲ と、TEI が書く差し込みである。<a href=\"/layers\">方形と語</a>の木は、石の TEI から取る。節のページの木は、版の配置が一つに取れるときだけ描き、石そのものではない。",
 "Layer A is the layout tree. It has no head. The operators are ⿱, ⿰, ⿳, ⿲, and an insertion where the TEI writes one. The trees on <a href=\"/layers\">Blocks and words</a> are taken from the stone’s TEI. A tree on a section page is drawn only when one edition layout can be taken, and it is not the stone itself.")}</p>
<h3 id="layer-b">{bi("層 B", "Layer B")}</h3>
<p>{bi(
 "層 B は、同じ記号のはたらきの木である。音、補音、限定符、複数の印などを葉に書く。限定符を主要部にする。すべての木は HYPOTHESIS である。方形の中の記号の順から読んだものではない。",
 "Layer B is a tree of what the same signs do. A leaf is marked as a phonogram, a complement, a determinative, a plural mark, and so on. The determinative is the head. Every tree is HYPOTHESIS. It is not read from the order of signs inside a quadrat.")}</p>

<h2 id="frames">{bi("述語の枠", "Predicate frames")}</h2>
<p>{bi(
 "述語の枠は、布告に繰り返す動詞の書き方である。決める、敬う、立てる、与える、王と神への人、の五つを<a href=\"/frames\">述語の枠</a>にまとめる。各例は、格、前置詞、接尾、順、平たい種類だけを書く。",
 "A predicate frame is a way a verb is written again in the decree. Resolving, honouring, setting up, giving, and the person for the king and the gods are gathered on <a href=\"/frames\">Predicate frames</a>. Each instance writes only case, preposition, suffix, order, and a plain kind.")}</p>
<p>{bi(
 "例。§36 は、ギリシア語の与格 αὐτῶι と、ヒエログリフとデモティックの前置詞 n と接尾 =f を並べる。",
 "Example. §36 sets the Greek dative αὐτῶι beside the hieroglyphic and Demotic preposition n and the suffix =f.")}</p>
<h3 id="recipient">{bi("受け手", "The recipient")}</h3>
<p>{bi(
 "受け手は、与えるの与格である。ヒエログリフとデモティックでは n と接尾、ギリシア語では与格である。順は<a href=\"/order\">順</a>に、題目との前後として数えてある。",
 "The recipient is the dative of giving. In hieroglyphic and Demotic it is n plus a suffix, and in Greek it is a dative. Its order against the theme is counted on <a href=\"/order\">Order</a>.")}</p>
<p>{bi(
 "例。§36 の n =f と αὐτῶι。",
 "Example. n =f and αὐτῶι in §36.")}</p>
<h3 id="theme">{bi("題目", "The theme")}</h3>
<p>{bi(
 "題目は、動詞のうしろで、前置詞より前にある最初の名詞である。与えるでは、与えられるものを指す。二重目的語としての読みは、順のページの並行の枠にだけ置く。",
 "The theme is the first noun after the verb and before a preposition. In giving, it names the thing given. A reading of it as one of two objects is kept only in the Parallel box on the order page.")}</p>
<p>{bi(
 "例。§38 の διδοὺς αὐτῶι ὅπλον では、ὅπλον が題目である。",
 "Example. In διδοὺς αὐτῶι ὅπλον in §38, ὅπλον is the theme.")}</p>
<p>{bi(
 "与える＋動詞と、s の接頭辞と、ギリシア語の他動詞は、<a href=\"/causatives\">使役</a>に分けてある。受動と中動は<a href=\"/voice\">受動と中動</a>にある。",
 "Give plus a verb, the s- prefix, and the Greek transitive stems are divided on <a href=\"/causatives\">Causatives</a>. Passive and middle are on <a href=\"/voice\">Passive and middle</a>.")}</p>

<h2 id="hypothesis">{bi("HYPOTHESIS", "HYPOTHESIS")}</h2>
<p>{bi(
 "HYPOTHESIS は、まだ確定していない読みである。層 B、二つの文字を一つの述語と結ぶこと、デモティックの文法をヒエログリフに当てることが、ここに入る。",
 "HYPOTHESIS marks a reading that is not settled. Layer B, joining two scripts into one predicate, and applying a Demotic grammar to the hieroglyphs are marked this way.")}</p>
<h3 id="form-matched">{bi("form-matched", "form-matched")}</h3>
<p>{bi(
 "form-matched は、一つの節の中で、見出しの転写を揃えた形が同じであり、その形がヒエログリフ側に一つ、デモティック側に一つだけある組である。状態は HYPOTHESIS である。語順の主張ではない。接尾の組は、付く語の役割が両側で同じときだけ、線と一覧に残す。",
 "A form-matched pair is, inside one section, a hieroglyphic lemma and a Demotic lemma whose normalised citation forms are the same, and that form is unique on each side. The status is HYPOTHESIS. It is not a claim about word order. A suffix pair stays on a line and in a list only when the host gives it the same role on both sides.")}</p>
<h3 id="name-matched">{bi("name-matched", "name-matched")}</h3>
<p>{bi(
 "name-matched は、閉じた名前の表にある名前が、その節のギリシア語と、その節のヒエログリフの見出しの両方にある組である。名前はプトレマイオス、アルシノエ、アピス、ムネウィス、プタハ、メンフィスである。状態は HYPOTHESIS である。",
 "A name-matched pair is a name from a closed list that appears both in the section’s Greek and in a hieroglyphic lemma of that section. The names are Ptolemy, Arsinoe, Apis, Mnevis, Ptah and Memphis. The status is HYPOTHESIS.")}</p>
<h3 id="parallel">{bi("並行（グラントの承認待ち）", "Parallel (for Grant to approve)")}</h3>
<p>{bi(
 "並行の枠は、グラントの承認を待つ読みだけを置く。項の役割の言い方がここに入る。枠の外の数と綴りとは分ける。承認されるまで、層の定義には入れない。",
 "The Parallel box holds only a reading that is waiting for Grant to approve. Talk of argument roles goes here. It is kept apart from the counts and the spellings outside the box. It is not part of the definition of the layers until it is approved.")}</p>
<p class="meta">{bi(
 "文法書。James P. Allen, Middle Egyptian。Antonio Loprieno, Ancient Egyptian。" + SIMPSON + "。Herbert Weir Smyth, Greek Grammar。頁番号は、開いて確かめたときだけ書く。",
 "Grammars. James P. Allen, Middle Egyptian. Antonio Loprieno, Ancient Egyptian. " + SIMPSON + ". Herbert Weir Smyth, Greek Grammar. A page number is given only when the printed page was checked.")}</p>
'''
