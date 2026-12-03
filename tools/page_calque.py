"""Whose order the hieroglyphic text follows, read off the alignments."""
from __future__ import annotations

import html

import calque as CQ

SCRIPTS = (('D', 'デモティック', 'Demotic'), ('G', 'ギリシア語', 'Greek'))
VERDICT = {
    'both': ('両方と同じ', 'the same as both'),
    'demotic': ('デモティックと同じ', 'the same as the Demotic'),
    'greek': ('ギリシア語と同じ', 'the same as the Greek'),
    'own': ('ヒエログリフだけの順', 'its own order'),
    None: ('比べる順がない', 'no order to compare'),
}
ROLE = {
    'V': ('動詞', 'verb'),
    'S': ('主語', 'subject'),
    'O': ('目的語', 'object'),
    'Dat': ('与格', 'dative'),
    'Adv': ('副詞句', 'adverbial phrase'),
}
WHY = {
    'honorific': (
        '接尾が王の称号に付き、その称号に当たるデモティックの語が同じ場所にない。',
        'A suffix stands on a royal title, and no Demotic word answers to that title in the same place.',
    ),
    'pronoun': (
        '接尾の位置が、デモティックと違う。',
        'A suffix stands in a different place from the Demotic.',
    ),
    'nomatch': (
        'ヒエログリフの構文に、一語のデモティックの対応がない。',
        'The hieroglyphic construction has no one-word Demotic match.',
    ),
}


def _n(key, value):
    return f'<span data-k="{html.escape(key)}">{value}</span>'


def _lab(sec):
    body = sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')
    return '§' + body


def _link(sec):
    return f'<a href="/read/{sec}#interlinear">{_lab(sec)}</a>'


def _seq(bi, roles):
    if not roles:
        return bi('なし', 'none')
    return '、'.join(bi(ROLE[role][0], ROLE[role][1]) for role in roles)


def pages(bi):
    data = CQ.compute()
    totals = data['totals']
    body = (
        '<p class="tag">' + bi('なぞり・2026年12月3日', 'Calque · 3 Dec 2026') + '</p>'
        + '<h1>' + bi('ヒエログリフの順は、どの文字に沿うか', 'Whose order the hieroglyphic text follows') + '</h1>'
        + '<p class="lede">' + bi(
            '比べる語は、すでに結んである語だけである。form-matched、name-matched、枠の行の最初の形である。結びは順の主張ではない。順は、その語が各文字で書かれている位置から読む。',
            'The words compared are only the words already linked: a form-matched pair, a name-matched pair, or the first form of a frame row. The link is not an order claim. The order is read from the position of those words in each script.')
        + '</p>'
        + '<p>' + bi(
            'Quirke と Andrews は、三つの文字を一つの布告として並べ、その文の切り方を残した。ここでの節は、その切り方に従う。Simpson は、神官布告のデモティックをデモティックとして記述する。どの文字が先に書かれたかは、この数からは読まない。先に書かれた、と読むことは HYPOTHESIS である。',
            'Quirke and Andrews set the three scripts out as one decree, and their sentence cuts remain. The sections here follow those cuts. Simpson describes the Demotic of the priestly decrees as Demotic. Which script was written first is not read from these counts. A reading that one script was written first is HYPOTHESIS.')
        + '</p>'
    )
    body += '<h2>' + bi('合計', 'Totals') + '</h2>'
    body += '<p>' + bi(
        '語の層は、ヒエログリフの順で隣り合う二つの結ばれた語である。相手の文字でも同じ左右の順なら、一致である。句の層は、結ばれた語のうち動詞、主語、目的語、与格、副詞句である。その役割が二つ以上あるとき、順を比べる。',
        'Word level is two linked words that are neighbours in the hieroglyphic order. They agree when the other script writes them in the same left-to-right order. Phrase level is the verb, the subject, the object, the dative, and the adverbial phrase among the linked words. The order is compared when each side has two or more of those roles.') + '</p>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('層', 'level') + '</th><th>' + bi('相手', 'other script') + '</th><th class="num">' + bi('同じ順', 'same order') + '</th><th class="num">' + bi('違う順', 'different order') + '</th></tr>'
    for script, ja, en, same, depart in (
        ('D', 'デモティック', 'Demotic', 'word_same_D', 'word_depart_D'),
        ('G', 'ギリシア語', 'Greek', 'word_same_G', 'word_depart_G'),
    ):
        body += '<tr><td>' + bi('語', 'word') + '</td><td>' + bi(ja, en) + '</td>'
        body += '<td class="num">' + _n(f'cal-{same}', totals[same]) + '</td>'
        body += '<td class="num">' + _n(f'cal-{depart}', totals[depart]) + '</td></tr>'
    body += '</table></div>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('判定', 'verdict') + '</th><th class="num">' + bi('語の層の節', 'sections, word level') + '</th><th class="num">' + bi('句の層の節', 'sections, phrase level') + '</th><th class="num">' + bi('隣り合う語', 'adjacent words') + '</th></tr>'
    for kind in CQ.KINDS:
        ja, en = VERDICT[kind]
        body += '<tr><td>' + bi(ja, en) + '</td>'
        body += '<td class="num">' + _n(f'cal-sec_word_{kind}', totals[f'sec_word_{kind}']) + '</td>'
        body += '<td class="num">' + _n(f'cal-sec_phrase_{kind}', totals[f'sec_phrase_{kind}']) + '</td>'
        body += '<td class="num">' + _n(f'cal-pair_{kind}', totals[f'pair_{kind}']) + '</td></tr>'
    body += '</table></div>'

    body += '<h2>' + bi('節ごと', 'By section') + '</h2>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('節', 'section') + '</th>'
    body += '<th class="num">' + bi('デモティックと同じ語', 'words agreeing with Demotic') + '</th>'
    body += '<th class="num">' + bi('デモティックと違う語', 'words differing from Demotic') + '</th>'
    body += '<th class="num">' + bi('ギリシア語と同じ語', 'words agreeing with Greek') + '</th>'
    body += '<th class="num">' + bi('ギリシア語と違う語', 'words differing from Greek') + '</th>'
    body += '<th>' + bi('語の判定', 'word verdict') + '</th><th>' + bi('句の判定', 'phrase verdict') + '</th></tr>'
    for row in data['sections']:
        if row['word_kind'] is None and row['phrase_kind'] is None:
            continue
        sec = row['section']
        body += '<tr><td>' + _link(sec) + '</td>'
        body += '<td class="num">' + _n(f'cal-{sec}-ds', row['word']['D']['same']) + '</td>'
        body += '<td class="num">' + _n(f'cal-{sec}-dd', row['word']['D']['depart']) + '</td>'
        body += '<td class="num">' + _n(f'cal-{sec}-gs', row['word']['G']['same']) + '</td>'
        body += '<td class="num">' + _n(f'cal-{sec}-gd', row['word']['G']['depart']) + '</td>'
        body += '<td>' + bi(*VERDICT[row['word_kind']]) + '</td>'
        body += '<td>' + bi(*VERDICT[row['phrase_kind']]) + '</td></tr>'
    body += '</table></div>'

    body += '<h2>' + bi('デモティックと違う箇所', 'Where the hieroglyphic order departs from the Demotic') + '</h2>'
    body += '<ul>'
    for row in data['departures']:
        h1, h2 = row['h']
        d1, d2 = row['d']
        body += '<li>' + _link(row['section']) + ' '
        body += bi(
            f'ヒエログリフは {h1} の次に {h2} と書く。デモティックでは {d2} が {d1} より前にある。' + WHY[row['why']][0],
            f'The hieroglyphic text writes {h2} after {h1}. In Demotic, {d2} stands before {d1}. ' + WHY[row['why']][1],
        ) + '</li>'
    for row in data['sections']:
        if row['phrase_kind'] != 'own':
            continue
        why = _phrase_why(row['phrase']['H'], row['phrase']['D'])
        body += '<li>' + _link(row['section']) + ' '
        body += bi('句の順。ヒエログリフは ', 'Phrase order. Hieroglyphic: ') + _seq(bi, row['phrase']['H'])
        body += bi('。デモティックは ', '. Demotic: ') + _seq(bi, row['phrase']['D'])
        body += bi('。' + WHY[why][0], '. ' + WHY[why][1]) + '</li>'
    body += '</ul>'
    return body


def _phrase_why(hieroglyphic, demotic):
    if 'S' in hieroglyphic and 'O' in demotic and 'S' not in demotic:
        return 'nomatch'
    if hieroglyphic.count('S') > demotic.count('S'):
        return 'pronoun'
    return 'nomatch'
