"""Order of the finite verb, the subject and the object, from the interlinear."""
from __future__ import annotations

import html

import order_counts as OC
import page_frames as PF

SCRIPTS = (('H', 'ヒエログリフ', 'hieroglyphic'), ('D', 'デモティック', 'Demotic'), ('G', 'ギリシア語', 'Greek'))
NAMES = {
    'V': ('動詞だけ', 'verb only'),
    'VS': ('動詞の次の主語', 'verb then subject'),
    'SV': ('主格・動詞', 'subject then verb'),
    'VO': ('動詞・目的の名詞', 'verb then object'),
    'OV': ('目的の名詞・動詞', 'object then verb'),
    'VSO': ('動詞・主語・目的語', 'verb, subject, object'),
    'SVO': ('主語・動詞・目的語', 'subject, verb, object'),
    'VOS': ('動詞・目的語・主語', 'verb, object, subject'),
    'OVS': ('目的語・動詞・主語', 'object, verb, subject'),
    'SOV': ('主語・目的語・動詞', 'subject, object, verb'),
    'OSV': ('目的語・主語・動詞', 'object, subject, verb'),
    'none': ('動詞がない', 'no verb'),
    'fp': ('第一現在', 'First Present'),
    'pseudo': ('名詞＋前置詞＋不定詞', 'noun, preposition, infinitive'),
    'stat': ('名詞＋状態形', 'noun + stative'),
    'jw': ('jw＋名詞＋状態形', 'jw + noun + stative'),
    'cnj': ('接続法', 'conjunctive'),
}
GIVE_ORDER = {
    'RT': ('受け手が先、題目があと', 'recipient, then theme'),
    'TR': ('題目が先、受け手があと', 'theme, then recipient'),
    'T': ('題目だけ', 'theme only'),
    'R': ('受け手だけ', 'recipient only'),
    'N': ('題目も受け手もない', 'neither'),
}


def _lab(sec):
    body = sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')
    return '§' + body


def _n(key, value):
    return f'<span data-k="{html.escape(key)}">{value}</span>'


def _link(sec):
    return f'<a href="/read/{sec}#interlinear">{_lab(sec)}</a>'


def pages(bi):
    data = OC.compute()
    counts, rest, extra = data['counts'], data['rest'], data['extra']
    body = (
        '<p class="tag">' + bi('語順・2026年12月3日', 'Word order · 3 Dec 2026') + '</p>'
        + '<h1>' + bi('定動詞と、書かれた主語と目的語', 'The finite verb and the written subject and object') + '</h1>'
        + '<p class="lede">' + bi(
            '数は、二十八節の逐語から取る。一つの clause は、定動詞一つと、次の定動詞の前までの語である。語の層はグロス、句の層は前置詞のまとまり、clause の層は三つの語の順である。',
            'The counts are taken from the interlinear of the twenty-eight sections. One clause is one finite verb and the words up to the next finite verb. Word level is the gloss, phrase level is the prepositional group, and clause level is the order of the three words.')
        + '</p>'
        + '<p>' + bi(
            'ギリシア語の主語は、主格の名詞・名・代名詞である。目的語は、前置詞のうしろにない対格の名詞である。ヒエログリフとデモティックでは、定動詞の直後の接尾か、冠詞を飛ばして直後にある名詞または名前が主語である。前置詞が先に来たら、名詞の主語にはしない。所有の mtw のうしろの名詞は主語にしない。接続の mtw のうしろの名詞は接続法の主語であり、定動詞の主語には数えない。目的語は、主語のあと、前置詞より前の名詞である。',
            'In Greek the subject is a nominative noun, name, or pronoun. The object is an accusative noun that does not stand after a preposition. In hieroglyphic and Demotic the subject is the suffix straight after the finite verb, or the noun or name straight after it once an article is passed. A preposition before that noun keeps it from being the subject. A noun after possessive mtw is not a subject. A noun after the conjunctive mtw is the subject of the conjunctive, and it is not counted as the subject of a finite verb. The object is the noun after the subject and before a preposition.')
        + '</p>'
        + '<p>' + bi(
            '主語が述語より前でも、動詞・主語の順ではないものがある。デモティックで、名詞の直後が不定詞であるものは、Simpson の第一現在である。名詞のあとが前置詞と不定詞であるものも、それに続ける。ヒエログリフで、名詞の直後が状態形であるもの、および jw のあとに名詞と状態形があるものは、Allen の疑似動詞の形である。この書をこのヒエログリフに当てることは HYPOTHESIS である。Simpson の名をデモティックに当てることは、HYPOTHESIS とは書かない。',
            'Some clauses have the subject before the predicate and are not a verb–subject order. In Demotic, a noun with an infinitive straight after it is Simpson’s First Present. A noun followed by a preposition and an infinitive is counted with it. In hieroglyphic, a noun with a stative straight after it, and jw followed by a noun and a stative, are Allen’s pseudoverbal construction. Applying that book to these hieroglyphs is HYPOTHESIS. Simpson’s name on the Demotic is not marked HYPOTHESIS.')
        + '</p>'
    )
    body += _order_table(
        bi, counts, rest, OC.FINITE,
        '動詞が先の clause', 'Verb-initial clauses',
        'この表は、動詞が先の clause だけである。行を足すと、その数になる。一つの clause は、この表か次の表の、一行にだけ入る。',
        'This table is only the verb-initial clauses. Its rows add up to that count. One clause stands in one row, in this table or in the next.')
    body += _order_table(
        bi, counts, rest, OC.NONFINITE,
        'ほかの clause', 'Other clauses',
        'この表は、ほかの clause である。動詞がないもの、接続法、名詞と状態形が入り、第一現在と、名詞と前置詞と不定詞と、jw と状態形の行もある。名詞と状態形は、状態形を述語とする clause である。行を足すと、ほかの clause の数になる。§52 の rnp.t は名詞と状態形の行だけに入る。§45 の ḫpr と sḫnt は接続法の行だけに入る。',
        'This table is the other clauses. It holds a clause with no verb, the conjunctive, and noun + stative, and it also has the rows for the First Present, a noun with a preposition and an infinitive, and jw with a stative. Noun + stative is a clause with a stative predicate. Its rows add up to the count of the other clauses. §52 rnp.t stands only in the noun + stative row. §45 ḫpr with sḫnt stands only in the conjunctive row.')
    body += '<p>' + bi(
        '接続法は Simpson では完全な clause の形であり、順が mtw、主語、不定詞なので、動詞が先の clause には足さず、ほかの clause に数える。',
        'The conjunctive is a full clause form in Simpson, with the order mtw, then the subject, then the infinitive, and it is counted with the other clauses.') + '</p>'
    body += _reconcile(bi, data['recon'])
    body += _moved(bi, data['rows'], data['before'], counts)
    body += '<p>' + bi(
        '補いの列は、定動詞か、数えた主語か、数えた目的語が、版の角括弧か隅付き括弧の中にある clause の数である。',
        'The restored column is the number of clauses whose finite verb, or the subject or object that was counted, stands inside the edition’s square brackets or damaged brackets.') + '</p>'
    body += '<h2>' + bi('与格と、動詞のうしろの句', 'The dative, and phrases after the verb') + '</h2>'
    body += '<p>' + bi(
        '与格は、ギリシア語では前置詞のない与格、ヒエログリフとデモティックでは前置詞 n の直後の接尾である。副詞の句は、前置詞で始まるまとまりと、ギリシア語の副詞である。数は、定動詞のある clause の中の句である。',
        'The dative is a Greek dative with no preposition, and, in hieroglyphic and Demotic, the suffix written straight after the preposition n. An adverbial phrase is a group that begins with a preposition, and a Greek adverb. The count is the phrases inside a clause that has a finite verb.') + '</p>'
    dhead = ''.join('<th class="num">' + bi(ja, en) + '</th>' for _s, ja, en in SCRIPTS)
    drows = ''
    for key, ja, en in (
        ('dat_after', '動詞のうしろの与格', 'dative after the verb'),
        ('dat_before', '動詞の前の与格', 'dative before the verb'),
        ('adv_after', '動詞のうしろの副詞句', 'adverbial phrase after the verb'),
        ('adv_before', '動詞の前の副詞句', 'adverbial phrase before the verb'),
    ):
        cells = ''.join('<td class="num">' + _n(f'{key}-{script}', extra[script][key]) + '</td>' for script, _a, _b in SCRIPTS)
        drows += '<tr><td>' + bi(ja, en) + '</td>' + cells + '</tr>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('句', 'phrase') + '</th>' + dhead + '</tr>' + drows + '</table></div>'
    body += _pronouns(bi, OC.pronoun_places())
    body += _giving(bi, OC.give_clauses(), OC.pronoun_places())

    body += '<p>' + bi(
        '三つの文字で結ばれた語の順は、<a href="/calque">なぞり</a>にある。',
        'The order of the words linked across the three scripts is on <a href="/calque">Calque</a>.') + '</p>'
    body += '<h2>' + bi('三つの文字を並べる', 'The three scripts side by side') + '</h2>'
    body += '<p>' + bi(
        '動詞だけの clause、与える、立てる、を節ごとに並べる。節の名は、その節の逐語へ行く。与えると立てるの形は、<a href="/frames">述語の枠</a>にすでに書いた形で、逐語に現れる順である。',
        'Verb-only clauses, giving, and setting up are set out section by section. The section name goes to that section’s interlinear. The forms of giving and setting up are the forms already written on <a href="/frames">Predicate frames</a>, in the order they have in the interlinear.') + '</p>'
    body += _verb_only(bi, data['rows'])
    body += _frame_table(bi, data['frames']['give'], '与える', 'Giving')
    body += _frame_table(bi, data['frames']['setup'], '立てる', 'Setting up')
    body += (
        '<div class="flag spec"><h3>' + bi('並行（グラントの承認待ち）', 'Parallel (for Grant to approve)') + '</h3><p>'
        + bi(
            '上の数は、書かれた語の順である。ラーソンの殻、θ 役割、CAUSE への分解は、この数の外である。承認されるまで、層の定義には入れない。',
            'The counts above are the order of the written words. A Larson shell, θ-roles, and a split into CAUSE stand outside this count. They are not part of the definition of the layers until approved.')
        + '</p></div>'
    )
    return body


def _order_table(bi, counts, rest, names, title_ja, title_en, note_ja, note_en):
    head = ''.join('<th class="num">' + bi(ja, en) + '</th><th class="num">' + bi('補い', 'restored') + '</th>' for _s, ja, en in SCRIPTS)
    rows = ''
    for name in names:
        ja, en = NAMES[name]
        cells = ''
        for script, _ja, _en in SCRIPTS:
            cells += '<td class="num">' + _n(f'ord-{script}-{name}', counts[script][name]) + '</td>'
            cells += '<td class="num">' + _n(f'ord-{script}-{name}-rest', rest[script][name]) + '</td>'
        rows += '<tr><td>' + bi(ja, en) + '</td>' + cells + '</tr>'
    return (
        '<h2>' + bi(title_ja, title_en) + '</h2>'
        + '<p>' + bi(note_ja, note_en) + '</p>'
        + '<div class="table-scroll"><table><tr><th>' + bi('順', 'order') + '</th>' + head + '</tr>' + rows + '</table></div>'
    )


def _moved(bi, rows, before, counts):
    changed = []
    for row in rows:
        old = row.get('old') or 'none'
        if old != row['pattern']:
            changed.append(row)
    body = '<h2>' + bi('名詞の主語を入れる前とあと', 'Before and after the noun subject') + '</h2>'
    body += '<p>' + bi(
        '左の数は、主語を接尾だけにしたときである。右の数は、直後の名詞も主語にしたときである。ギリシア語は同じ規則のままである。動詞が先の行と、ほかの行は、上と同じく別の表である。それぞれの行を足すと、その列の、動詞が先の数、またはほかの clause の数になる。',
        'The left-hand number counts a subject only when it is a suffix. The right-hand number also counts the noun straight after the verb. The Greek rule is unchanged. The verb-initial rows and the other rows are separate tables, as above. Each set of rows adds up to that column’s verb-initial count, or to its count of other clauses.') + '</p>'
    body += '<p>' + bi(
        '前の列は、前に出した表と同じ切れ目ではない。ヒエログリフの §46 の nt.ï と §56 の ntï は、グロスが REL であるために定動詞として切られていたので、clause の境界が動いた。デモティックの §26 の jr は、同じ境界のまま、(n-)rn を目的語から前置詞へ読み直したので、動詞・主語・目的語から動詞の次の主語へ移った。',
        'The before column is not cut where the earlier table was cut. The hieroglyphic nt.ï in §46 and ntï in §56 were cut as finite verbs because the gloss is REL, so those clause boundaries moved. The Demotic jr in §26 kept the same boundary and was reclassified, because (n-)rn is a preposition and not an object, from verb, subject, object to verb then subject.') + '</p>'
    body += '<p>' + bi(
        '主語の次に動詞へ移したデモティックは三つあった。§37 の ḫpr と nṯr.w-mnḫ.w、および §37 の ḫpr と nṯr.w-sn.w は、nty と所有の mtw の関係節の名詞であり、分詞 j.jr と不定詞 dy.t のあとの ḫpr の主語ではない。読み違えなので、主語から外した。§45 の ḫpr と sḫnt は、Simpson の接続法である。mtw のあとに名詞の主語があり、そのあとに動詞がある。第一現在でも、名詞と前置詞と不定詞でもない。',
        'Three Demotic clauses had moved to subject then verb. §37 ḫpr with nṯr.w-mnḫ.w, and §37 ḫpr with nṯr.w-sn.w, are the noun of a relative with nty and possessive mtw, not the subject of the ḫpr that follows the participle j.jr and the infinitive dy.t. That was a mis-parse, and the noun is no longer the subject. In §45, ḫpr with sḫnt is Simpson’s conjunctive: mtw, a noun subject, and the verb. It is not the First Present, and it is not a noun with a preposition and an infinitive.') + '</p>'
    body += _shift_table(bi, before, counts, OC.FINITE, '動詞が先', 'Verb-initial')
    body += _shift_table(bi, before, counts, OC.NONFINITE, 'ほかの clause', 'Other clauses')
    body += '<h3>' + bi('移した clause', 'Clauses that moved') + '</h3>'
    if not changed:
        body += '<p>' + bi('移した clause はない。', 'No clause moved.') + '</p>'
        return body
    body += '<ul>'
    for row in changed:
        script = {'H': bi('ヒエログリフ', 'hieroglyphic'), 'D': bi('デモティック', 'Demotic'), 'G': bi('ギリシア語', 'Greek')}[row['script']]
        body += '<li>' + _link(row['section']) + ' ' + script + ' <span class="mono">' + html.escape(row['verb']) + ' ' + html.escape(row['subj']) + '</span> '
        body += bi(NAMES[row.get('old') or 'none'][0], NAMES[row.get('old') or 'none'][1]) + ' → '
        body += bi(NAMES[row['pattern']][0], NAMES[row['pattern']][1]) + '</li>'
    body += '</ul>'
    return body


def _shift_table(bi, before, counts, names, title_ja, title_en):
    body = '<h3>' + bi(title_ja, title_en) + '</h3>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('順', 'order') + '</th>'
    for _s, ja, en in SCRIPTS:
        body += '<th class="num">' + bi(ja + '・前', en + ', before') + '</th><th class="num">' + bi(ja + '・後', en + ', after') + '</th>'
    body += '</tr>'
    for name in names:
        ja, en = NAMES[name]
        cells = ''
        for script, _a, _b in SCRIPTS:
            cells += '<td class="num">' + _n(f'was-{script}-{name}', before[script][name]) + '</td>'
            cells += '<td class="num">' + _n(f'ord-{script}-{name}', counts[script][name]) + '</td>'
        body += '<tr><td>' + bi(ja, en) + '</td>' + cells + '</tr>'
    body += '</table></div>'
    return body


def _reconcile(bi, recon):
    body = '<h2>' + bi('照合', 'Reconciliation') + '</h2>'
    body += '<p>' + bi(
        '動詞が先の clause と、ほかの clause を足すと、clause の総数になる。ほかの clause には、動詞がないもの、第一現在、名詞と前置詞と不定詞、名詞と状態形、jw と状態形、接続法を入れる。',
        'Verb-initial clauses plus the other clauses equal the clause total. The other clauses are those with no verb, the First Present, a noun with a preposition and an infinitive, a noun with a stative, jw with a stative, and the conjunctive.') + '</p>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('clause', 'clause') + '</th>'
    body += ''.join('<th class="num">' + bi(ja, en) + '</th>' for _s, ja, en in SCRIPTS) + '</tr>'
    for key, ja, en in (
        ('fin', '動詞が先の clause', 'verb-initial clauses'),
        ('nonfin', 'ほかの clause', 'other clauses'),
        ('all', 'clause の総数', 'clause total'),
    ):
        cells = ''.join('<td class="num">' + _n(f'{key}-{script}', recon[script][key]) + '</td>' for script, _a, _b in SCRIPTS)
        body += '<tr><td>' + bi(ja, en) + '</td>' + cells + '</tr>'
    body += '</table></div>'
    return body


def _pronouns(bi, rows):
    from collections import Counter
    body = '<h2>' + bi('代名詞は名詞より前か', 'Pronouns before nouns?') + '</h2>'
    body += '<p>' + bi(
        '数は、動詞のうしろの代名詞である。役割は主語、目的語、与格の三つである。ヒエログリフとデモティックでは、定動詞の直後の接尾を主語とし、不定詞の直後の接尾を目的語とし、依存代名詞を目的語とする。与格は、n または受け手とグロスされた語の直後の接尾である。名詞についた接尾と、与格以外の前置詞のうしろの接尾は、この三つに入れない。ギリシア語では、前置詞のうしろにない αὐτ- の形を、格で主語、目的語、与格に分ける。後倚の人称代名詞は、この本文にはない。τε は後倚の小辞であり、代名詞には数えない。',
        'The count is the pronouns written after a verb. The roles are subject, object, and dative. In hieroglyphic and Demotic the suffix straight after a finite verb is the subject, the suffix straight after an infinitive is the object, and a dependent pronoun is the object. The dative is the suffix straight after n, or after a word glossed as the recipient. A suffix on a noun, and a suffix after a preposition other than that dative, are not in these three roles. In Greek an αὐτ- form that does not stand after a preposition is subject, object, or dative by its case. No enclitic personal pronoun is written in this text. τε is an enclitic particle and is not counted as a pronoun.') + '</p>'
    body += '<p>' + bi(
        '各代名詞を、同じ動詞のうしろにある名詞と前置詞句と比べる。それらがすべて代名詞よりうしろなら前、一つでも前にあればうしろ、名詞も句もなければ比べる相手がない。Allen では、語尾活用の接尾は動詞に付き主語となり、依存代名詞は動詞のうしろの目的語となり、与格は n と接尾である。Loprieno も、接尾と依存代名詞を、より長い名詞の前に置く。このプトレマイオスのヒエログリフとデモティックへの適用は HYPOTHESIS である。ギリシア語では、Wackernagel の法則は無強勢の語を節の二番目に置く。短い語が長い名詞より前に立つ、という読みもある。この本文の αὐτ- への適用は HYPOTHESIS である。',
        'Each pronoun is set against the nouns and prepositional phrases after the same verb. It counts as before when those all stand after it, as after when even one stands before it, and as having nothing to compare when there is no noun and no phrase. In Allen the suffix of the suffix conjugation stands on the verb and is the subject, a dependent pronoun is the object after the verb, and the dative is n plus a suffix. Loprieno also places the suffix and the dependent pronoun before a fuller noun. Applying that to these Ptolemaic hieroglyphs and to this Demotic is HYPOTHESIS. In Greek, Wackernagel’s law puts an unstressed word in second position in the clause. Another reading puts the short word before the longer noun. Applying either to the αὐτ- forms in this text is HYPOTHESIS.') + '</p>'
    counts = {script: Counter() for script, _a, _b in SCRIPTS}
    for row in rows:
        counts[row['script']][(row['role'], row['place'])] += 1
    roles = (
        ('subj', '主語', 'subject'),
        ('obj', '目的語', 'object'),
        ('dat', '与格', 'dative'),
    )
    places = (
        ('before', '名詞と句より前', 'before the noun and the phrase'),
        ('after', '名詞か句のうしろ', 'after a noun or a phrase'),
        ('alone', '比べる名詞も句もない', 'no noun or phrase to compare'),
    )
    body += '<div class="table-scroll"><table><tr><th>' + bi('役割', 'role') + '</th><th>' + bi('位置', 'place') + '</th>'
    body += ''.join('<th class="num">' + bi(ja, en) + '</th>' for _s, ja, en in SCRIPTS) + '</tr>'
    for role, role_ja, role_en in roles:
        for place, place_ja, place_en in places:
            cells = ''.join(
                '<td class="num">' + _n(f'prn-{script}-{role}-{place}', counts[script][(role, place)]) + '</td>'
                for script, _a, _b in SCRIPTS)
            body += '<tr><td>' + bi(role_ja, role_en) + '</td><td>' + bi(place_ja, place_en) + '</td>' + cells + '</tr>'
    body += '</table></div>'
    body += '<ul>'
    labels = {key: (ja, en) for key, ja, en in roles}
    places_l = {key: (ja, en) for key, ja, en in places}
    for row in rows:
        script = {'H': bi('ヒエログリフ', 'hieroglyphic'), 'D': bi('デモティック', 'Demotic'), 'G': bi('ギリシア語', 'Greek')}[row['script']]
        body += '<li>' + _link(row['section']) + ' ' + script + ' <span class="mono">' + html.escape(row['verb']) + ' ' + html.escape(row['pron']) + '</span> '
        body += bi(labels[row['role']][0], labels[row['role']][1]) + ' '
        body += bi(places_l[row['place']][0], places_l[row['place']][1]) + '</li>'
    body += '</ul>'
    return body


def _giving(bi, clauses, prons):
    from collections import Counter
    body = '<h2>' + bi('与える、と題目と受け手', 'Giving, and the theme and the recipient') + '</h2>'
    body += '<p>' + bi(
        '与えるは、ヒエログリフの rd、rd.t、my、デモティックの dy、dy.t、ギリシア語では διδοὺς と δεδώκασιν である。受け手は、ヒエログリフとデモティックでは与格の n、ギリシア語では与格である。冠詞 τῶι は、その与格の前に書く。題目は、動詞のうしろで、前置詞より前にある最初の名詞である。ギリシア語では対格の名詞、または対格の分詞である。動詞の直後に別の動詞が書いてあるときは、題目も受け手も取らない。順は、動詞よりうしろに書いた語の順である。',
        'Giving here is hieroglyphic rd, rd.t and my, Demotic dy and dy.t, and, in Greek, διδοὺς and δεδώκασιν. The recipient is the dative n in hieroglyphic and Demotic, and a dative in Greek. The article τῶι is written before that dative. The theme is the first noun after the verb and before a preposition. In Greek it is an accusative noun, or an accusative participle. When another verb is written next, neither a theme nor a recipient is taken. The order is the order of the words written after the verb.') + '</p>'
    counts = {script: Counter() for script, _a, _b in SCRIPTS}
    for row in clauses:
        counts[row['script']][row['order']] += 1
    body += '<div class="table-scroll"><table><tr><th>' + bi('動詞のうしろ', 'after the verb') + '</th>'
    body += ''.join('<th class="num">' + bi(ja, en) + '</th>' for _s, ja, en in SCRIPTS) + '</tr>'
    for order in OC.GIVE_ORDERS:
        ja, en = GIVE_ORDER[order]
        cells = ''.join(
            '<td class="num">' + _n(f'gv-{script}-{order}', counts[script][order]) + '</td>'
            for script, _a, _b in SCRIPTS)
        body += '<tr><td>' + bi(ja, en) + '</td>' + cells + '</tr>'
    body += '</table></div>'
    after = [row for row in prons if row['role'] == 'dat' and row['place'] == 'after']
    rt = [row for row in clauses if row['order'] == 'RT']
    rt_key = {(row['section'], row['script'], row['verb']) for row in rt}
    outside = [row for row in after if (row['section'], row['script'], row['verb']) not in rt_key]
    if len(rt) and len(outside) == len(after) and all(row['recip'] in ('n',) or 'αὐτ' in row['recip'] or 'αὑτ' in row['recip'] for row in rt) and all(row['theme'] for row in rt):
        body += '<p>' + bi(
            '受け手が先の clause では、受け手は代名詞であり、題目は名詞である。与格の代名詞が名詞か前置詞句のうしろに立つのは %s であり、その clause は受け手が先の clause には入らない。受け手が先の順は、代名詞の位置と揃う。' % _n('gv-dat-after', len(after)),
            'In the clauses with the recipient written first, the recipient is a pronoun and the theme is a noun. The dative pronouns that stand after a noun or a prepositional phrase are %s, and that clause is outside those clauses. The order with the recipient written first follows the place of the pronoun.' % _n('gv-dat-after', len(after)),
        ) + '</p>'
    body += '<ul>'
    for row in clauses:
        script = {'H': bi('ヒエログリフ', 'hieroglyphic'), 'D': bi('デモティック', 'Demotic'), 'G': bi('ギリシア語', 'Greek')}[row['script']]
        body += '<li>' + _link(row['section']) + ' ' + script + ' <span class="mono">' + html.escape(row['verb']) + '</span> '
        body += bi(GIVE_ORDER[row['order']][0], GIVE_ORDER[row['order']][1])
        if row['recip'] or row['theme']:
            body += ' <span class="mono">' + html.escape(row['recip']) + ' ' + html.escape(row['theme']) + '</span>'
        body += '</li>'
    body += '</ul>'
    body += '<h3>' + bi('枠の移動と使役', 'Transfer and causation on the frames page') + '</h3>'
    body += '<p>' + bi(
        '次の数は、<a href="/frames">述語の枠</a>にすでに書いた与えるの用法である。題目と受け手の順とは別の表である。',
        'The next counts are the giving uses already written on <a href="/frames">Predicate frames</a>. They are a separate table from the order of the theme and the recipient.') + '</p>'
    uses = PF.give_uses()
    kind_count = Counter(row[3] for row in uses)
    body += '<div class="table-scroll"><table><tr><th>' + bi('種類', 'kind') + '</th><th class="num">' + bi('数', 'count') + '</th></tr>'
    for key, ja, en in (
        ('transfer', '移動', 'transfer'),
        ('cause', '使役', 'causation'),
        ('open', '種類を決めない', 'kind not decided'),
    ):
        body += '<tr><td>' + bi(ja, en) + '</td><td class="num">' + _n(f'gkind-{key}', kind_count[key]) + '</td></tr>'
    body += '</table></div>'
    for key, ja, en in (
        ('transfer', '移動', 'Transfer'),
        ('cause', '使役', 'Causation'),
        ('open', '種類を決めない', 'Kind not decided'),
    ):
        body += '<h3>' + bi(ja, en) + '</h3><ul>'
        for row in uses:
            if row[3] != key:
                continue
            script = {'H': bi('ヒエログリフ', 'hieroglyphic'), 'D': bi('デモティック', 'Demotic'), 'G': bi('ギリシア語', 'Greek')}[row[0]]
            forms = ' '.join(html.escape(form) for form in row[2])
            body += '<li>' + _link(row[1]) + ' ' + script + ' <span class="mono">' + forms + '</span></li>'
        body += '</ul>'
    body += (
        '<div class="flag spec"><h3>' + bi('並行（グラントの承認待ち）', 'Parallel (for Grant to approve)') + '</h3><p>'
        + bi(
            '題目と受け手を二重目的語として読むこと、与格をラーソンの殻の指定部に置くことは、上の順の外である。承認されるまで、この表の定義には入れない。',
            'A double-object reading of the theme and the recipient, and a Larson shell with the dative in its specifier, stand outside the order above. They are not part of the definition of this table until approved.')
        + '</p></div>'
    )
    return body


def _verb_only(bi, rows):
    bag = {}
    for row in rows:
        if row['pattern'] != 'V':
            continue
        cell = bag.setdefault(row['section'], {'H': 0, 'D': 0, 'G': 0})
        cell[row['script']] += 1
    if not bag:
        return ''
    body = '<h3>' + bi('動詞だけ', 'Verb only') + '</h3>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('節', 'section') + '</th>'
    body += ''.join('<th class="num">' + bi(ja, en) + '</th>' for _s, ja, en in SCRIPTS) + '</tr>'
    for sec in _order(bag):
        body += '<tr><td>' + _link(sec) + '</td>'
        for script, _ja, _en in SCRIPTS:
            body += '<td class="num">' + _n(f'only-{sec}-{script}', bag[sec][script]) + '</td>'
        body += '</tr>'
    body += '</table></div>'
    return body


def _frame_table(bi, bag, ja, en):
    body = '<h3>' + bi(ja, en) + '</h3>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('節', 'section') + '</th>'
    body += ''.join('<th>' + bi(a, b) + '</th>' for _s, a, b in SCRIPTS) + '</tr>'
    for sec in _order(bag):
        body += '<tr><td>' + _link(sec) + '</td>'
        for script, _a, _b in SCRIPTS:
            seqs = bag[sec][script]
            if not seqs:
                body += '<td>—</td>'
            else:
                text = ' ; '.join(' '.join(html.escape(form) for form in seq) for seq in seqs)
                body += '<td class="mono">' + text + '</td>'
        body += '</tr>'
    body += '</table></div>'
    return body


def _order(bag):
    def key(sec):
        return sec.replace('sections-', 'section-')
    return sorted(bag, key=key)
