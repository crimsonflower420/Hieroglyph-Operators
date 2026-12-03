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


def _tier_row(bi, label_ja, label_en, prefix, totals):
    body = '<tr><td>' + bi(label_ja, label_en) + '</td>'
    for key in ('word_same_D', 'word_depart_D', 'word_same_G', 'word_depart_G'):
        body += '<td class="num">' + _n(f'{prefix}-{key}', totals[key]) + '</td>'
    return body + '</tr>'


def pages(bi):
    data = CQ.compute()
    wide = data['wide']
    totals = wide['totals']
    body = (
        '<p class="tag">' + bi('なぞり・2026年12月3日', 'Calque · 3 Dec 2026') + '</p>'
        + '<h1>' + bi('ヒエログリフの順は、どの文字に沿うか', 'Whose order the hieroglyphic text follows') + '</h1>'
        + '<p class="lede">' + bi(
            '比べる語は、すでに結んである語だけである。form-matched、name-matched、枠の行の最初の形である。結びは順の主張ではない。順は、その語が各文字で書かれている位置から読む。',
            'The words compared are only the words already linked: a form-matched pair, a name-matched pair, or the first form of a frame row. The link is not an order claim. The order is read from the position of those words in each script.')
        + '</p>'
        + '<p>' + bi(
            'Quirke と Andrews は、三つの文字を一つの布告として並べ、その文の切り方を残した。ここでの節は、その切り方に従う。どの文字が先に書かれたかは、この数からは読まない。先に書かれた、と読むことは HYPOTHESIS である。',
            'Quirke and Andrews set the three scripts out as one decree, and their sentence cuts remain. The sections here follow those cuts. Which script was written first is not read from these counts. A reading that one script was written first is HYPOTHESIS.')
        + '</p>'
    )
    body += '<h2>' + bi('合計', 'Totals') + '</h2>'
    body += '<p>' + bi(
        '語の層は、ヒエログリフの順で隣り合う二つの結ばれた語である。相手の文字でも同じ左右の順なら、一致である。句の層は、結ばれた語のうち動詞、主語、目的語、与格、副詞句である。その役割が二つ以上あるとき、順を比べる。',
        'Word level is two linked words that are neighbours in the hieroglyphic order. They agree when the other script writes them in the same left-to-right order. Phrase level is the verb, the subject, the object, the dative, and the adverbial phrase among the linked words. The order is compared when each side has two or more of those roles.') + '</p>'
    body += '<p>' + bi(
        '接尾は、付く語のうしろにしか立たない。form-matched の接尾は、両側でその役割が同じときだけ残す。§47 の =s は、ヒエログリフでは名詞の接尾、デモティックでは前置詞 ẖr.r の接尾である。§26 の =f は、ヒエログリフでは称号 ḥm の接尾、デモティックでは (n-)rn の接尾である。どちらも別の語を結んでいたので、違いの数から外す。',
        'A suffix stands only after its host. A form-matched suffix is kept only when that role is the same on both sides. The =s of §47 is a suffix on a noun in hieroglyphic and a suffix on the preposition ẖr.r in Demotic. The =f of §26 is a suffix on the title ḥm in hieroglyphic and a suffix on (n-)rn in Demotic. Each link joined different words, so both are left out of the count of differences.') + '</p>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('数え方', 'count') + '</th><th class="num">' + bi('デモティックと同じ', 'same as Demotic') + '</th><th class="num">' + bi('デモティックと違う', 'different from Demotic') + '</th><th class="num">' + bi('ギリシア語と同じ', 'same as Greek') + '</th><th class="num">' + bi('ギリシア語と違う', 'different from Greek') + '</th></tr>'
    body += _tier_row(bi, '狭い、接尾を外す前', 'narrow, before the suffix check', 'cal-raw', data['raw']['totals'])
    body += _tier_row(bi, '狭い、役割の違う接尾を外したあと', 'narrow, after dropping unlike suffixes', 'cal-narrow', data['narrow']['totals'])
    body += _tier_row(bi, '広い、語彙の対応を足す', 'wide, with lexical equivalents', 'cal-wide', data['wide']['totals'])
    body += '</table></div>'
    body += '<h2>' + bi('結びの種類', 'Kind of link') + '</h2>'
    body += '<p>' + bi(
        '語彙の対応は、<a href="/lexical">語の意味</a>が一つの出来事として並べた述語である。一つの述語ではない、とそこに書いた節は入れない。枠の結びとは別に数える。',
        'A lexical equivalent is a predicate that <a href="/lexical">Lexical semantics</a> sets side by side as one event. A section that page calls not one predicate is left out. Lexical equivalents are counted apart from the frame links.') + '</p>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('種類', 'kind') + '</th><th class="num">' + bi('結び', 'links') + '</th><th class="num">' + bi('デモティックと同じ対', 'pairs same as Demotic') + '</th><th class="num">' + bi('デモティックと違う対', 'pairs different from Demotic') + '</th><th class="num">' + bi('ギリシア語と同じ対', 'pairs same as Greek') + '</th><th class="num">' + bi('ギリシア語と違う対', 'pairs different from Greek') + '</th></tr>'
    for kind, ja, en in (
        ('form', 'form-matched', 'form-matched'),
        ('name', 'name-matched', 'name-matched'),
        ('frame', '枠', 'frame'),
        ('lexical', '語彙の対応', 'lexical equivalent'),
        ('mixed', '種類の違う隣', 'neighbours of different kinds'),
    ):
        kind_totals = totals['by_kind'][kind]
        links = totals['links'].get(kind, 0)
        body += '<tr><td>' + bi(ja, en) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-links-{kind}', links) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-kind-{kind}-ds', kind_totals['same_D']) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-kind-{kind}-dd', kind_totals['depart_D']) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-kind-{kind}-gs', kind_totals['same_G']) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-kind-{kind}-gd', kind_totals['depart_G']) + '</td></tr>'
    body += '</table></div>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('判定', 'verdict') + '</th><th class="num">' + bi('広い、語の節', 'wide, sections at word level') + '</th><th class="num">' + bi('広い、句の節', 'wide, sections at phrase level') + '</th></tr>'
    for kind in CQ.KINDS:
        ja, en = VERDICT[kind]
        body += '<tr><td>' + bi(ja, en) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-sec_word_{kind}', totals[f'sec_word_{kind}']) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-sec_phrase_{kind}', totals[f'sec_phrase_{kind}']) + '</td></tr>'
    body += '</table></div>'

    body += '<h2>' + bi('節ごと', 'By section') + '</h2>'
    body += '<div class="table-scroll"><table><tr><th>' + bi('節', 'section') + '</th>'
    body += '<th class="num">' + bi('デモティックと同じ語', 'words agreeing with Demotic') + '</th>'
    body += '<th class="num">' + bi('デモティックと違う語', 'words differing from Demotic') + '</th>'
    body += '<th class="num">' + bi('ギリシア語と同じ語', 'words agreeing with Greek') + '</th>'
    body += '<th class="num">' + bi('ギリシア語と違う語', 'words differing from Greek') + '</th>'
    body += '<th>' + bi('語の判定', 'word verdict') + '</th><th>' + bi('句の判定', 'phrase verdict') + '</th></tr>'
    for row in wide['sections']:
        if row['word_kind'] is None and row['phrase_kind'] is None:
            continue
        sec = row['section']
        body += '<tr><td>' + _link(sec) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-{sec}-ds', row['word']['D']['same']) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-{sec}-dd', row['word']['D']['depart']) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-{sec}-gs', row['word']['G']['same']) + '</td>'
        body += '<td class="num">' + _n(f'cal-wide-{sec}-gd', row['word']['G']['depart']) + '</td>'
        body += '<td>' + bi(*VERDICT[row['word_kind']]) + '</td>'
        body += '<td>' + bi(*VERDICT[row['phrase_kind']]) + '</td></tr>'
    body += '</table></div>'

    body += '<h2>' + bi('デモティックと違う箇所', 'Where the hieroglyphic order departs from the Demotic') + '</h2>'
    body += '<ul>'
    for row in wide['departures']:
        h1, h2 = row['h']
        d1, d2 = row['d']
        body += '<li>' + _link(row['section']) + ' '
        body += bi(
            f'ヒエログリフは {h1} の次に {h2} と書く。デモティックでは {d2} が {d1} より前にある。' + WHY[row['why']][0],
            f'The hieroglyphic text writes {h2} after {h1}. In Demotic, {d2} stands before {d1}. ' + WHY[row['why']][1],
        ) + '</li>'
    for row in wide['sections']:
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
