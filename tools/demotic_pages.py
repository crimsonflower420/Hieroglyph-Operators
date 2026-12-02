"""Demotic word line, phrase note, clause note, and the three-script summary."""
from __future__ import annotations

import html

import demotic_count as C
import demotic_read as D

ART_JA = {'pꜣ': '男性の冠詞', 'tꜣ': '女性の冠詞', 'nꜣ': '複数の冠詞'}
ART_EN = {'pꜣ': 'the masculine article', 'tꜣ': 'the feminine article', 'nꜣ': 'the plural article'}
VERB_GLOSS = {'give', 'slay', 'reach', 'do', 'complete', 'put', 'write', 'happen'}


def _simpson():
    import page_reader as PR
    return PR.SIMPSON


def _format_line(tokens):
    glosses = [D.GLOSS[t] for t in tokens]
    widths = [max(len(t), len(g)) for t, g in zip(tokens, glosses)]
    top = '  '.join(t.ljust(w) for t, w in zip(tokens, widths)).rstrip()
    bot = '  '.join(g.ljust(w) for g, w in zip(glosses, widths)).rstrip()
    return top + '\n' + bot


def _arts_of(rows):
    found = []
    for s in rows:
        for tok in s['transliteration'].split():
            core = C.art_core(tok)
            if core and core not in found:
                found.append(core)
    return found


def _has_n(rows):
    for s in rows:
        for tok in s['transliteration'].split():
            if tok in ('n', '(n)') or tok.startswith('(n)') or tok.startswith('n-') or tok.startswith('n.'):
                return True
    return False


def _phrase(bi, rows):
    simpson = _simpson()
    arts = _arts_of(rows)
    ja = '句は、この節に置いた文の綴りだけを書く。'
    en = 'The phrase note uses only the spelling of the sentence placed on this section.'
    if arts:
        ja += ''.join(a + ' は' + ART_JA[a] + 'である。' for a in arts)
        en += ' ' + ' '.join(a + ' is ' + ART_EN[a] + '.' for a in arts)
        ja += simpson + ' は、デモティックのこれらの形を冠詞として扱う。この文はデモティックであり、その記述をここに当てる。'
        en += ' ' + simpson + ' treats these Demotic forms as articles. This sentence is Demotic, and that description is applied here.'
    if _has_n(rows):
        ja += ' n が書かれている。' + simpson + ' は、デモティックの n を前置詞としても属格としても扱う。'
        en += ' n is written. ' + simpson + ' treats Demotic n both as the preposition and as the genitive.'
    if any(C.conjunctive_at(s['transliteration'].split()) for s in rows):
        ja += ' mtw の次は接尾であるか、文頭で冠詞で始まる名詞句である。' + simpson + ' は、その綴りを接続法とし、接続法を動詞の形として扱う。'
        en += ' What follows mtw is a suffix, or, at the start of the sentence, a noun phrase that begins with an article. ' + simpson + ' treats that spelling as the conjunctive, and treats the conjunctive as a verb form.'
    return bi(ja, en)


def _clause(bi, sec, rows):
    simpson = _simpson()
    bits_ja, bits_en = [], []
    for i, opening in enumerate(D.OPENINGS[sec]):
        seq = '、'.join(opening)
        seq_en = ', '.join(opening)
        if len(rows) > 1:
            which = '一つ目の' if i == 0 else '二つ目の'
            which_en = 'The first' if i == 0 else 'The second'
        else:
            which = ''
            which_en = 'The'
        bits_ja.append(which + '語の行の順は ' + seq + ' である。')
        bits_en.append(which_en + ' word line is in the order ' + seq_en + '.')
        gloss0 = D.GLOSS.get(opening[0], '')
        if opening[0] == 'mtw':
            bits_ja.append('接続の標識が、うしろの語より前にある。')
            bits_en.append('The conjunctive marker is written before the word that follows.')
        elif gloss0 in VERB_GLOSS and len(opening) > 1 and opening[1] in C.SUFFIXES:
            bits_ja.append('動詞の語幹の直後が接尾である。' + simpson + ' は、動詞に付いた接尾を、その動詞の形の一部として扱う。')
            bits_en.append('The suffix is written straight after the verb stem. ' + simpson + ' treats a suffix written on the verb as part of that verb form.')
        elif C.art_core(opening[0]):
            bits_ja.append('冠詞が、うしろの名詞より前にある。')
            bits_en.append('The article is written before the noun that follows.')
        elif gloss0 == 'since.3SG.M':
            bits_ja.append('最初の語は接続の複合であり、接尾 =f はその中にある。')
            bits_en.append('The first word is the conjunction compound, and the suffix =f is inside it.')
    return bi(''.join(bits_ja), ' '.join(bits_en))


def section_html(bi, sec, rows):
    if sec not in D.OPENINGS or sec not in D.COVER:
        return ''
    if len(D.OPENINGS[sec]) != len(rows):
        return ''
    blocks = ''
    for i, opening in enumerate(D.OPENINGS[sec]):
        sent = rows[i]['transliteration'].split()
        if sent[:len(opening)] != opening:
            return ''
        blocks += '<pre class="mono dem-gloss">' + html.escape(_format_line(opening)) + '</pre>'
    ja, en = D.COVER[sec]
    return (
        '<div class="demotic-study">'
        + '<h3>' + bi('語の層', 'Word level') + '</h3>'
        + '<p>' + bi(
            '語の行は、置いた文の始まりである。下の行はライプツィヒのグロスである。文全体の訳ではない。',
            'The word line is the opening of the placed sentence. The line under it is a Leipzig gloss. It is not a translation of the whole sentence.')
        + '</p>'
        + blocks
        + '<p class="dem-part">' + bi(ja, en) + '</p>'
        + '<h3>' + bi('句の層', 'Phrase level') + '</h3>'
        + '<p>' + _phrase(bi, rows) + '</p>'
        + '<h3>' + bi('clause の層', 'Clause level') + '</h3>'
        + '<p>' + _clause(bi, sec, rows) + '</p>'
        + '</div>'
    )


def _demotic_cell(bi, sec, rows):
    opening = ' '.join(D.OPENINGS[sec][0])
    arts = '、'.join(_arts_of(rows))
    arts_en = ', '.join(_arts_of(rows))
    ja = '語の行は ' + opening + ' である。'
    en = 'The word line is ' + opening + '.'
    if any(C.conjunctive_at(s['transliteration'].split()) for s in rows):
        ja += ' mtw がある。'
        en += ' mtw is written.'
    if arts:
        ja += ' 冠詞 ' + arts + ' がある。'
        en += ' Articles written: ' + arts_en + '.'
    ja += ' 語の行に受動の印はない。'
    en += ' The word line has no passive mark.'
    return bi(ja, en)


def _greek_cell(bi, text):
    if not text:
        return bi('分かれた節はない。', 'There is no clause of its own.')
    scan = C.greek_scan(text)
    first = scan['words'][0] if scan['words'] else ''
    ja = '最初の語は ' + first + ' である。'
    en = 'The first word is ' + first + '.'
    if scan['arts']:
        ja += ' 冠詞 ' + scan['arts'][0] + ' がある。'
        en += ' The article ' + scan['arts'][0] + ' is written.'
    if scan['infs']:
        ja += ' 不定詞 ' + scan['infs'][0] + ' がある。'
        en += ' The infinitive ' + scan['infs'][0] + ' is written.'
    if scan['ptcs']:
        ja += ' 分詞 ' + scan['ptcs'][0] + ' がある。'
        en += ' The participle ' + scan['ptcs'][0] + ' is written.'
    return bi(ja, en)


def comparison_table(bi, sec):
    if sec not in D.OPENINGS:
        return None
    by, _units, greek = C.load()
    rows = by.get(sec) or []
    if not rows:
        return None
    text = (greek.get(sec) or {}).get('text') or ''
    if sec == 'section-33':
        stopped = bi('分かれたギリシア語の節がないので、ヒエログリフの clause は入れない。',
                     'There is no Greek clause of its own, so no hieroglyphic clause is entered.')
    else:
        stopped = bi('欠けた箇所で止めている。形は入れない。',
                     'The reading stops at the damage. No form is entered.')
    import page_study as PS
    return PS._cmp(bi, [
        ('動詞の形', 'verb form', stopped, _demotic_cell(bi, sec, rows), _greek_cell(bi, text)),
        ('態', 'voice', stopped, bi('語の行に受動の印はない。', 'The word line has no passive mark.'), _greek_cell(bi, text)),
        ('項の書き方', 'how arguments are written', stopped, _demotic_cell(bi, sec, rows), _greek_cell(bi, text)),
        ('現れている順', 'order attested', stopped, bi('語の行の順である。', 'The order of the word line.'), _greek_cell(bi, text)),
    ])


def _label(sec):
    if sec == 'sections-28-30':
        return '§28–30'
    if sec == 'sections-54-55':
        return '§54–55'
    return '§' + sec.removeprefix('section-')


def _secs(names):
    labels = [_label(s) for s in names]
    return '、'.join(labels), ', '.join(labels)


def summary_html(bi):
    c = C.counts()
    conj_ja, conj_en = _secs(c['conj_list'])
    mtw_ja, mtw_en = _secs(c['hiero_mtw_list'])
    no_ja, no_en = _secs(c['no_greek'])
    n = c['sections']
    return (
        '<h2>' + bi('十八節の三つの文字', 'The three scripts across the eighteen sections') + '</h2>'
        + '<p>' + bi(
            f'数は、デモティックの文を置いた {n} 節である。訳は数えない。冠詞のトークンは、括弧を外した転写が pꜣ、tꜣ、nꜣ のどれかである語である。ヒエログリフの名詞は、グロスに [SG]、[PL]、[DU]、[COLL]、(M)、(F) のいずれかを含む語である。その直前の語が、同じ三つの転写で、かつ名詞のグロスではないときだけ、冠詞が前にあると数える。ギリシア語の冠詞は、アクセントを外した形が閉じた表にある語である。不定詞は、アクセントを外した形が ειν、σαι、σθαι、ναι のいずれかで終わり、五字以上の語である。分詞は、μενος 系または σας 系の語尾で、六字以上の語である。ων で終わる現在分詞は、属格複数と同じ語尾なので、この数に入れない。',
            f'The count is the {n} sections on which a Demotic sentence is placed. Translations are not counted. A Demotic article token is a transliteration word which, with the parentheses removed, is pꜣ, tꜣ or nꜣ. A hieroglyphic noun is a word whose gloss contains [SG], [PL], [DU], [COLL], (M) or (F). It has an article before it only when the preceding word has one of those three transliterations and is not itself a noun gloss. A Greek article is a word whose accent-stripped form is in a closed list. An infinitive ends, once the accent is removed, in ειν, σαι, σθαι or ναι, and has at least five letters. A participle has a μενος ending or a σας ending, and at least six letters. A present participle in ων is left out of this count, because that ending is also the genitive plural.')
        + '</p>'
        + '<div class="table-scroll"><table><tr><th>' + bi('形', 'form') + '</th><th class="num">' + bi('節', 'sections')
        + '</th><th class="num">' + bi('語', 'tokens') + '</th></tr>'
        + f'<tr><td>pꜣ</td><td class="num" data-k="p3-sec">{c["art_sec"]["pꜣ"]}</td><td class="num" data-k="p3-tok">{c["art_tok"]["pꜣ"]}</td></tr>'
        + f'<tr><td>tꜣ</td><td class="num" data-k="t3-sec">{c["art_sec"]["tꜣ"]}</td><td class="num" data-k="t3-tok">{c["art_tok"]["tꜣ"]}</td></tr>'
        + f'<tr><td>nꜣ</td><td class="num" data-k="n3-sec">{c["art_sec"]["nꜣ"]}</td><td class="num" data-k="n3-tok">{c["art_tok"]["nꜣ"]}</td></tr>'
        + f'<tr><td>' + bi('ヒエログリフの名詞', 'hieroglyphic nouns') + f'</td><td class="num" data-k="noun-sec">{c["noun_sec"]}</td><td class="num" data-k="noun-tok">{c["nouns"]}</td></tr>'
        + f'<tr><td>' + bi('冠詞が前にある名詞', 'nouns with an article before them') + f'</td><td class="num" data-k="prec-sec">{c["preceded"]}</td><td class="num" data-k="prec-tok">{c["preceded"]}</td></tr>'
        + f'<tr><td>' + bi('ギリシア語の冠詞', 'Greek article') + f'</td><td class="num" data-k="gart-sec">{c["g_art_sec"]}</td><td class="num" data-k="gart-tok">{c["g_art_tok"]}</td></tr>'
        + f'<tr><td>' + bi('デモティックの接続法', 'Demotic conjunctive') + f'</td><td class="num" data-k="conj-sec">{c["conj_sec"]}</td><td class="num" data-k="conj-tok">{c["conj_tok"]}</td></tr>'
        + f'<tr><td>' + bi('ヒエログリフの mtw', 'hieroglyphic mtw') + f'</td><td class="num" data-k="hmtw-sec">{c["hiero_mtw_sec"]}</td><td class="num" data-k="hmtw-tok">{c["hiero_mtw_tok"]}</td></tr>'
        + f'<tr><td>' + bi('ギリシア語の不定詞', 'Greek infinitive') + f'</td><td class="num" data-k="ginf-sec">{c["g_inf_sec"]}</td><td class="num" data-k="ginf-tok">{c["g_inf_tok"]}</td></tr>'
        + f'<tr><td>' + bi('ギリシア語の分詞', 'Greek participle') + f'</td><td class="num" data-k="gptc-sec">{c["g_ptc_sec"]}</td><td class="num" data-k="gptc-tok">{c["g_ptc_tok"]}</td></tr>'
        + '</table></div>'
        + '<p>' + bi(
            f'冠詞を一つでも書くデモティックの節は {c["any_art"]} である。ヒエログリフの名詞 {c["nouns"]} は {c["noun_sec"]} 節にあり、冠詞が前にあるものは {c["preceded"]} である。ギリシア語の冠詞は {c["g_art_sec"]} 節、{c["g_art_tok"]} 語である。分かれたギリシア語の節がないのは {no_ja} である。',
            f'Demotic sections with at least one article: {c["any_art"]}. The {c["nouns"]} hieroglyphic nouns are in {c["noun_sec"]} sections, and {c["preceded"]} of them have an article before them. The Greek article is in {c["g_art_sec"]} sections, {c["g_art_tok"]} tokens. The section with no Greek clause of its own is {no_en}.')
        + '</p>'
        + '<p>' + bi(
            f'接続法として数える mtw は、次の語が接尾であるもの、または文頭で次の語が冠詞であり、そのうしろ四語以内に動詞の語幹があるものである。nty のあとの mtw は数に入れない。その mtw は {c["conj_sec"]} 節、{c["conj_tok"]} 語で、節は {conj_ja} である。ヒエログリフの転写が mtw である語は {c["hiero_mtw_sec"]} 節、{c["hiero_mtw_tok"]} 語で、節は {mtw_ja} である。ギリシア語の不定詞は {c["g_inf_sec"]} 節、{c["g_inf_tok"]} 語である。この数え方の分詞は {c["g_ptc_sec"]} 節、{c["g_ptc_tok"]} 語である。不定詞か分詞のどちらかがある節は {c["g_either"]} である。これは数であり、三つの文字を一つの構文とする読みではない。',
            f'An mtw is counted as the conjunctive when the next word is a suffix, or when the sentence begins with mtw, the next word is an article, and a verb stem stands within the four words after that. An mtw after nty is not in the count. That mtw is in {c["conj_sec"]} sections, {c["conj_tok"]} tokens: {conj_en}. A hieroglyphic word whose transliteration is mtw is in {c["hiero_mtw_sec"]} sections, {c["hiero_mtw_tok"]} tokens: {mtw_en}. The Greek infinitive is in {c["g_inf_sec"]} sections, {c["g_inf_tok"]} tokens. The participle, under this count, is in {c["g_ptc_sec"]} sections, {c["g_ptc_tok"]} tokens. Sections with either an infinitive or a participle: {c["g_either"]}. These are counts. They are not a reading of the three scripts as one construction.')
        + '</p>'
        + '<div class="flag spec"><h3>' + bi('並行（グラントの承認待ち）', 'Parallel (for Grant to approve)') + '</h3><p>'
        + bi(
            '上の数は、三つの文字を一つの冠詞の体系、または一つの接続の構文として読んでいない。デモティックの pꜣ、tꜣ、nꜣ と、冠詞を前に置かないヒエログリフの名詞と、ギリシア語の冠詞を、同じ決定詞として読むことは、この数の外である。デモティックの接続法と、ヒエログリフの mtw と、ギリシア語の不定詞または分詞を、一つの構文として読むことも、この数の外である。ヒエログリフの mtw に、デモティックの文法の接続法という名を当てることは HYPOTHESIS である。承認されるまで、層の定義には入れない。',
            'The counts above do not read the three scripts as one article system, or as one construction of connection. Reading Demotic pꜣ, tꜣ and nꜣ, the hieroglyphic noun with no article before it, and the Greek article as the same determiner stands outside this count. Reading the Demotic conjunctive, hieroglyphic mtw, and the Greek infinitive or participle as one construction also stands outside this count. Applying the name conjunctive, from the Demotic grammar, to hieroglyphic mtw is HYPOTHESIS. It is not part of the definition of the layers until it is approved.')
        + '</p></div>'
    )
