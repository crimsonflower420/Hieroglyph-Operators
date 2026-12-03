"""Order of the finite verb, the subject and the object, from the interlinear."""
from __future__ import annotations

import html

import order_counts as OC

SCRIPTS = (('H', 'ヒエログリフ', 'hieroglyphic'), ('D', 'デモティック', 'Demotic'), ('G', 'ギリシア語', 'Greek'))
SHOW = ('V', 'VS', 'SV', 'VO', 'OV', 'VSO', 'SVO', 'VOS', 'OVS', 'SOV', 'OSV', 'none')
NAMES = {
    'V': ('動詞だけ', 'verb only'),
    'VS': ('動詞・接尾または主格', 'verb then subject'),
    'SV': ('主格・動詞', 'subject then verb'),
    'VO': ('動詞・目的の名詞', 'verb then object'),
    'OV': ('目的の名詞・動詞', 'object then verb'),
    'VSO': ('動詞・主語・目的語', 'verb, subject, object'),
    'SVO': ('主語・動詞・目的語', 'subject, verb, object'),
    'VOS': ('動詞・目的語・主語', 'verb, object, subject'),
    'OVS': ('目的語・動詞・主語', 'object, verb, subject'),
    'SOV': ('主語・目的語・動詞', 'subject, object, verb'),
    'OSV': ('目的語・主語・動詞', 'object, subject, verb'),
    'none': ('定動詞がない', 'no finite verb'),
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
            'ギリシア語の主語は、主格の名詞・名・代名詞である。目的語は、前置詞のうしろにない対格の名詞である。ヒエログリフとデモティックの主語は、定動詞の直後に、自分の語として書いてある接尾である。目的語は、そのあとに前置詞より前で書いてある名詞である。接尾も名詞もなければ、動詞だけ、である。',
            'In Greek the subject is a nominative noun, name, or pronoun. The object is an accusative noun that does not stand after a preposition. In hieroglyphic and Demotic the subject is the suffix written as its own word straight after the finite verb. The object is the noun written after that and before a preposition. Where neither is written, the clause is verb only.')
        + '</p>'
    )
    head = ''.join('<th class="num">' + bi(ja, en) + '</th><th class="num">' + bi('補い', 'restored') + '</th>' for _s, ja, en in SCRIPTS)
    rows = ''
    for name in SHOW:
        ja, en = NAMES[name]
        cells = ''
        for script, _ja, _en in SCRIPTS:
            cells += '<td class="num">' + _n(f'ord-{script}-{name}', counts[script][name]) + '</td>'
            cells += '<td class="num">' + _n(f'ord-{script}-{name}-rest', rest[script][name]) + '</td>'
        rows += '<tr><td>' + bi(ja, en) + '</td>' + cells + '</tr>'
    body += '<h2>' + bi('順', 'Order') + '</h2>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('順', 'order') + '</th>' + head + '</tr>' + rows + '</table></div>'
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
