"""Tense and aspect across the three scripts of one RSO section.

Allen’s names on these Ptolemaic hieroglyphs are HYPOTHESIS. Simpson’s names
on the Demotic are not. A Vendler class or an event-structure reading stays
in the Parallel box.
"""
from __future__ import annotations

import html

import page_reader as PR
import tense as T

SIMPSON = PR.SIMPSON

_NOTE = {
    'gloss-unsure': ('グロスが形を決めていない。', 'The gloss does not decide the form.'),
    'pfv-no-n': ('グロスは PFV で、綴りに n がない。sḏm.n.f には数えない。', 'The gloss says PFV, and the spelling has no n. It is not counted as sḏm.n.f.'),
    'relative': ('関係の綴りである。sḏm.f に数える。', 'It is a relative spelling. It is counted as sḏm.f.'),
    'stem-lost': ('語幹が欠けている。', 'The stem is lost.'),
    'pass-gloss': ('グロスは受動で、綴りに tw がない。sḏm.w に数える。', 'The gloss is passive, and the spelling has no tw. It is counted as sḏm.w.'),
    'after-inf': ('直前が不定詞である。', 'An infinitive is written immediately before it.'),
    'periphrastic': ('dy か jr と接尾のうしろの動詞である。不定詞に数える。', 'It is the verb after dy or jr and a suffix. It is counted as an infinitive.'),
    'sdmf': ('接尾が動詞の直後にあり、その接尾のうしろは動詞ではない。dy や jr に動詞が続く完了とは別である。', 'The suffix is written straight after the verb, and the word after the suffix is not a verb. This is not the perfect in which a verb follows dy or jr.'),
    'after-jjr': ('j.jr が直前にあり、あいだに名詞がない。第二時制には数えない。', 'j.jr is written immediately before, with no noun between. It is not counted as a second tense.'),
    'form-open': ('接尾の主語も、前置詞も、nty も、jw も、綴りに見えない。', 'The spelling shows no suffix subject, no preposition, no nty, and no jw.'),
    'second-possible': ('j.jr と不定詞のあいだに名詞がある。第二時制には数えない。', 'A noun stands between j.jr and an infinitive. It is not counted as a second tense.'),
    'no-stem': ('グロスに語幹がない。', 'The gloss names no stem.'),
    'stem-from-voice': ('グロスに語幹がない。態のページがアオリストと書いている。', 'The gloss names no stem. The voice page calls it an aorist.'),
    'imperfect': ('未完了で、語幹は現在である。', 'It is imperfect, and the stem is present.'),
}


def _label(sec):
    body = sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')
    return '§' + body


def _link(sec):
    return f'<a href="/read/{sec}#interlinear">{_label(sec)}</a>'


def _n(key, value):
    return f'<span data-k="{key}">{value}</span>'


def _forms(verbs):
    bits = []
    for verb in verbs:
        mark = ''.join('<sup>' + html.escape(n) + '</sup>' for n in verb['notes'])
        bits.append('<span class="mono">' + html.escape(verb['form']) + '</span>' + mark)
    return ' '.join(bits)


def _side(bi, verbs, order, labels, key):
    if not verbs:
        return '—'
    chunks = []
    for label in order:
        mine = [verb for verb in verbs if verb.get(key) == label]
        if not mine:
            continue
        chunks.append(bi(*labels[label]) + ' ' + _forms(mine))
    loose = [verb for verb in verbs if verb.get(key) not in order]
    if loose:
        chunks.append(bi('語幹なし', 'no stem') + ' ' + _forms(loose))
    return '<br>'.join(chunks)


def _rows(bi, sections):
    rows = ''
    for row in sections:
        rows += (
            '<tr><td>' + _link(row['section']) + '</td>'
            + '<td>' + _side(bi, row['H'], T.H_FORMS, T.H_LABEL, 'label') + '</td>'
            + '<td>' + _side(bi, row['D'], T.D_FORMS, T.D_LABEL, 'label') + '</td>'
            + '<td>' + _greek(bi, row['G']) + '</td></tr>'
        )
    return rows


def _greek(bi, verbs):
    if not verbs:
        return '—'
    chunks = []
    for stem in T.G_STEMS:
        mine = [verb for verb in verbs if verb['stem'] == stem]
        if not mine:
            continue
        by_mood = []
        for mood in T.G_MOODS:
            group = [verb for verb in mine if verb['mood'] == mood]
            if group:
                by_mood.append(bi(*T.MOOD_LABEL[mood]) + ' ' + _forms(group))
        chunks.append(bi(*T.G_LABEL[stem]) + ' ' + '、'.join(by_mood))
    loose = [verb for verb in verbs if not verb['stem']]
    if loose:
        chunks.append(bi('語幹なし', 'no stem') + ' ' + _forms(loose))
    return '<br>'.join(chunks)


def _cross(bi, forms, labels, grid, prefix):
    head = ''.join('<th>' + bi(*T.G_LABEL[stem]) + '</th>' for stem in T.G_STEMS)
    rows = ''
    for label in forms:
        cells = ''
        for stem in T.G_STEMS:
            secs = grid[label][stem]
            links = ' '.join(_link(sec) for sec in secs)
            cells += '<td>' + _n(f'{prefix}-{label}-{stem}', len(secs)) + ' ' + links + '</td>'
        rows += '<tr><td>' + bi(*labels[label]) + '</td>' + cells + '</tr>'
    return (
        '<div class="table-scroll"><table><tr><th>' + bi('形', 'form') + '</th>' + head + '</tr>'
        + rows + '</table></div>'
    )


_SRC = {
    'lexical': ('語彙', 'lexical'),
    'frame': ('枠', 'frame'),
    'form': ('form-matched', 'form-matched'),
    'name': ('name-matched', 'name-matched'),
}


def _pair_cell(pair):
    return (
        _link(pair['section']) + ' <span class="mono">'
        + html.escape(pair['egy']['form']) + ' · ' + html.escape(pair['greek']['form']) + '</span>'
    )


def _pair_table(bi, pairs):
    rows = ''
    for pair in pairs:
        rows += (
            '<tr><td>' + _link(pair['section']) + '</td><td>' + bi(*({'H': ('ヒエログリフ', 'hieroglyphic'), 'D': ('デモティック', 'Demotic')}[pair['side']]))
            + '</td><td><span class="mono">' + html.escape(pair['egy']['form']) + '</span> '
            + bi(*T.D_LABEL[pair['egy']['label']] if pair['side'] == 'D' else T.H_LABEL[pair['egy']['label']])
            + '</td><td><span class="mono">' + html.escape(pair['greek']['form']) + '</span> '
            + bi(*T.G_LABEL[pair['greek']['stem']]) + ' ' + bi(*T.MOOD_LABEL[pair['greek']['mood']])
            + '</td><td>' + bi(*_SRC[pair['src']]) + '</td></tr>'
        )
    return (
        '<div class="table-scroll"><table><tr><th>' + bi('節', 'section') + '</th><th>' + bi('文字', 'script')
        + '</th><th>' + bi('動詞', 'verb') + '</th><th>' + bi('ギリシア語', 'Greek')
        + '</th><th>' + bi('結び', 'link') + '</th></tr>' + rows + '</table></div>'
    )


def _vp_columns(grid):
    found = []
    for stem in T.G_STEMS:
        for mood in T.G_MOODS:
            if any(mood in stems.get(stem, {}) for stems in grid.values()):
                found.append((stem, mood))
    return found


def _vp_table(bi, grid, forms, labels, prefix):
    cols = _vp_columns(grid)
    head = ''.join('<th>' + bi(*T.G_LABEL[stem]) + ' · ' + bi(*T.MOOD_LABEL[mood]) + '</th>' for stem, mood in cols)
    rows = ''
    for label in forms:
        if label not in grid:
            continue
        cells = ''
        for stem, mood in cols:
            items = grid.get(label, {}).get(stem, {}).get(mood, [])
            if not items:
                cells += '<td>—</td>'
                continue
            links = ' '.join(_pair_cell(pair) for pair in items)
            cells += '<td>' + _n(f'{prefix}-{label}-{stem}-{mood}', len(items)) + ' ' + links + '</td>'
        rows += '<tr><td>' + bi(*labels[label]) + '</td>' + cells + '</tr>'
    return '<div class="table-scroll"><table><tr><th>' + bi('形', 'form') + '</th>' + head + '</tr>' + rows + '</table></div>'


def _footnotes(bi, notes):
    seen = []
    for _sec, _script, _form, _label, note in notes:
        if note not in seen:
            seen.append(note)
    items = ''
    for note in seen:
        ja, en = _NOTE[note]
        items += '<li><span class="mono">' + html.escape(note) + '</span> ' + bi(ja, en) + '</li>'
    return '<ul>' + items + '</ul>'


def pages(bi):
    data = T.compute()
    c = T.counts(data)
    n = _n
    body = (
        '<p class="tag">' + bi('時制・2026年12月3日', 'Tense · 3 Dec 2026') + '</p>'
        + '<h1>' + bi('三つの文字の時制と相', 'Tense and aspect across the three scripts') + '</h1>'
        + '<p class="lede">' + bi(
            '一つの節は、RSO が切った一つの clause である。その節の動詞の形を、三つの文字で並べる。ヒエログリフの名前は綴りにつける Allen の名前で、このプトレマイオスの文に当てることは HYPOTHESIS である。デモティックの名前は ' + SIMPSON + ' の呼び方で、この書はデモティックの文法である。書物の頁は開いて確かめていない。ギリシア語は、逐語のグロスにある語幹と法である。',
            'One section is one clause as RSO cuts it. The verb forms of that section are set side by side in the three scripts. The hieroglyphic names are Allen’s names for the spelling, and applying them to this Ptolemaic text is HYPOTHESIS. The Demotic names are those of ' + SIMPSON + ', and the book is a grammar of Demotic. Pages inside the book were not checked. The Greek is the stem and the mood in the interlinear gloss.')         + '</p>'
    )
    body += '<h2>' + bi('動詞と動詞', 'Verb by verb') + '</h2>'
    body += '<p>' + bi(
        '組にするのは、すでに結んである動詞だけである。枠の行、語彙のページが一つの出来事として並べた述語、および逐語の form-matched と name-matched のうち、ヒエログリフかデモティックの動詞と、同じ節の一つのギリシア語の動詞を名指すものである。form-matched はギリシア語の端を持たない。name-matched は名前であり、動詞ではない。その二つからは組ができない。枠は、その枠のその節で、その文字の動詞が一つ、ギリシア語の動詞が一つのときだけ組にする。ギリシア語の動詞が二つ以上ある枠は、どれと結ぶか決まらないので、組にしない。',
        'A pair is made only from verbs that are already linked: a frame row, a predicate the lexical page sets side by side as one event, or a form-matched or name-matched neighbour on the interlinear, and only when that link names a hieroglyphic or Demotic verb and one Greek verb in the same section. A form-matched link has no Greek end. A name-matched link is a name, not a verb. Those two therefore make no pair. A frame is paired only when that frame, in that section, has one verb in that script and one Greek verb. A frame with two or more Greek verbs does not say which verb is which, so it is not paired.') + '</p>'
    body += '<p>' + bi(
        '組は ' + n('vp', c['vp']) + ' である。ヒエログリフ側は ' + n('vp-h', c['vp-h']) + '、デモティック側は ' + n('vp-d', c['vp-d']) + ' である。sḏm.n.f とアオリスト直説法は ' + n('vp-sdmnf-aor', c['vp-sdmnf-aor']) + ' である。いちばん多いマスは、ヒエログリフの不定詞と現在の不定詞で、' + n('vp-h-inf-prs', c['vp-h-inf-prs']) + ' である。どちらも、その形がギリシア語のその語幹と揃う、と言うには少ない。',
        'The pairs are ' + n('vp', c['vp']) + '. The hieroglyphic side is ' + n('vp-h', c['vp-h']) + ', and the Demotic side is ' + n('vp-d', c['vp-d']) + '. sḏm.n.f with the aorist indicative is ' + n('vp-sdmnf-aor', c['vp-sdmnf-aor']) + '. The fullest cell is the hieroglyphic infinitive with the Greek present infinitive, ' + n('vp-h-inf-prs', c['vp-h-inf-prs']) + '. Neither number is large enough to say that the form lines up with that Greek stem.') + '</p>'
    body += _pair_table(bi, data['pairs'])
    body += '<h3>' + bi('ヒエログリフの形、ギリシア語の語幹と法', 'Hieroglyphic form by Greek stem and mood') + '</h3>'
    body += _vp_table(bi, data['vp']['H'], T.H_FORMS, T.H_LABEL, 'vh')
    body += '<h3>' + bi('デモティックの形、ギリシア語の語幹と法', 'Demotic form by Greek stem and mood') + '</h3>'
    body += _vp_table(bi, data['vp']['D'], T.D_FORMS, T.D_LABEL, 'vd')
    body += '<h2>' + bi('節ごとの形', 'Forms by section') + '</h2>'
    body += '<p>' + bi(
        'ヒエログリフは、sḏm.f が ' + n('h-sdmf', c['h-sdmf']) + '、sḏm.n.f が ' + n('h-sdmnf', c['h-sdmnf']) + '、受動の sḏm.w が ' + n('h-sdmw', c['h-sdmw']) + '、sḏm.tw が ' + n('h-sdmtw', c['h-sdmtw']) + '、状態形が ' + n('h-stative', c['h-stative']) + '、不定詞が ' + n('h-inf', c['h-inf']) + '、分詞の綴りが ' + n('h-ptcp', c['h-ptcp']) + '、命令が ' + n('h-imp', c['h-imp']) + ' である。sḏm.tw は綴りに tw があるので、sḏm.w とは分けて数える。形容詞の状態形 wr.ṱ と ḏsr.ṱ は入れない。',
        'Hieroglyphic: sḏm.f ' + n('h-sdmf', c['h-sdmf']) + ', sḏm.n.f ' + n('h-sdmnf', c['h-sdmnf']) + ', passive sḏm.w ' + n('h-sdmw', c['h-sdmw']) + ', sḏm.tw ' + n('h-sdmtw', c['h-sdmtw']) + ', stative ' + n('h-stative', c['h-stative']) + ', infinitive ' + n('h-inf', c['h-inf']) + ', participle spelling ' + n('h-ptcp', c['h-ptcp']) + ', imperative ' + n('h-imp', c['h-imp']) + '. sḏm.tw is counted apart from sḏm.w because the spelling writes tw. The adjective statives wr.ṱ and ḏsr.ṱ are left out.') + '</p>'
    body += '<p>' + bi(
        'デモティックは、完了が ' + n('d-perfect', c['d-perfect']) + '、接尾の完了が ' + n('d-sdmf', c['d-sdmf']) + '、時制なしが ' + n('d-unmarked', c['d-unmarked']) + '、接続法が ' + n('d-conjunctive', c['d-conjunctive']) + '、不定詞が ' + n('d-inf', c['d-inf']) + '、前置詞の不定詞が ' + n('d-infprep', c['d-infprep']) + '、分詞の綴りが ' + n('d-ptcp', c['d-ptcp']) + '、第一現在が ' + n('d-fp', c['d-fp']) + '、関係が ' + n('d-rel', c['d-rel']) + '、状況が ' + n('d-circ', c['d-circ']) + ' である。完了は、dy か jr のうしろに接尾と動詞がある綴りだけである。時制なしは、確かめる前は ' + n('d-bare', c['d-bare']) + '、確かめたあとは ' + n('d-unmarked', c['d-unmarked']) + ' である。前に完了とした ' + n('d-was', c['d-was']) + ' は、その完了 ' + n('d-perfect', c['d-perfect']) + '、そのうしろの動詞 ' + n('peri', c['peri']) + '、接尾の完了 ' + n('d-sdmf', c['d-sdmf']) + '、前置詞の不定詞 ' + n('d-infprep', c['d-infprep']) + '、関係 ' + n('d-rel', c['d-rel']) + '、状況 ' + n('d-circ', c['d-circ']) + '、時制なし ' + n('d-unmarked', c['d-unmarked']) + '、名詞なので外したもの ' + n('d-noun', c['d-noun']) + ' に分かれる。j.jr はグロスが PTCP なので、第二時制には数えない。名詞が j.jr と不定詞のあいだにあるものは ' + n('second', c['second']) + ' で、注に置く。',
        'Demotic: perfect ' + n('d-perfect', c['d-perfect']) + ', suffix perfect ' + n('d-sdmf', c['d-sdmf']) + ', no tense in the gloss ' + n('d-unmarked', c['d-unmarked']) + ', conjunctive ' + n('d-conjunctive', c['d-conjunctive']) + ', infinitive ' + n('d-inf', c['d-inf']) + ', infinitive after a preposition ' + n('d-infprep', c['d-infprep']) + ', participle spelling ' + n('d-ptcp', c['d-ptcp']) + ', First Present ' + n('d-fp', c['d-fp']) + ', relative ' + n('d-rel', c['d-rel']) + ', circumstantial ' + n('d-circ', c['d-circ']) + '. The perfect is only dy or jr, a suffix, and a verb after it. Before the spelling was checked, verbs with no tense in the gloss were ' + n('d-bare', c['d-bare']) + ', and after, ' + n('d-unmarked', c['d-unmarked']) + '. The ' + n('d-was', c['d-was']) + ' formerly called perfect split into that perfect ' + n('d-perfect', c['d-perfect']) + ', the verb written after it ' + n('peri', c['peri']) + ', the suffix perfect ' + n('d-sdmf', c['d-sdmf']) + ', an infinitive after a preposition ' + n('d-infprep', c['d-infprep']) + ', a relative ' + n('d-rel', c['d-rel']) + ', a circumstantial ' + n('d-circ', c['d-circ']) + ', no tense in the gloss ' + n('d-unmarked', c['d-unmarked']) + ', and ' + n('d-noun', c['d-noun']) + ' removed because it is a noun. j.jr is glossed PTCP, so it is not counted as a second tense. A noun stands between j.jr and an infinitive in ' + n('second', c['second']) + ' spelling, and that spelling is footnoted.') + '</p>'
    body += '<p>' + bi(
        '第二時制と、第一現在と、命令は、この綴りでは確かなものがなかった。確かなものだけを時制なしから移し、確かでないものは時制なしのまま、注に置く。',
        'No second tense, First Present, or imperative was certain in this spelling. Only the certain forms are moved out of “no tense in the gloss”. The uncertain ones stay there, and are footnoted.') + '</p>'
    body += '<p>' + bi(
        'ギリシア語の語幹は、現在 ' + n('g-prs', c['g-prs']) + '、アオリスト ' + n('g-aor', c['g-aor']) + '、完了 ' + n('g-pf', c['g-pf']) + '、未来 ' + n('g-fut', c['g-fut']) + ' である。現在のうち未完了は ' + n('g-impf', c['g-impf']) + ' である。グロスに語幹がないものは ' + n('g-nostem', c['g-nostem']) + ' である。法は、直説法、SBJV、命令、不定詞、分詞の綴りで、グロスの通りである。',
        'Greek stems: present ' + n('g-prs', c['g-prs']) + ', aorist ' + n('g-aor', c['g-aor']) + ', perfect ' + n('g-pf', c['g-pf']) + ', future ' + n('g-fut', c['g-fut']) + '. Of the present stem, the imperfect is ' + n('g-impf', c['g-impf']) + '. Glosses with no stem are ' + n('g-nostem', c['g-nostem']) + '. The mood is indicative, subjunctive, imperative, infinitive, or participle spelling, as the gloss writes it.') + '</p>'
    body += (
        '<div class="table-scroll wide"><table><tr><th>' + bi('節', 'section') + '</th><th>'
        + bi('ヒエログリフ', 'hieroglyphic') + '</th><th>' + bi('デモティック', 'Demotic') + '</th><th>'
        + bi('ギリシア語', 'Greek') + '</th></tr>' + _rows(bi, data['sections']) + '</table></div>'
    )
    body += '<h2>' + bi('節の共起', 'Co-occurrence in a section') + '</h2>'
    body += '<p>' + bi(
        'ここから下は共起である。マスの数は、その形とその語幹が同じ節にある節の数である。ギリシア語の現在とアオリストは、ほとんどどの節にもどこかにある。一つの節が二つの形を持てば、二つのマスに入る。マスを足しても、節の数にはならない。これは、上の動詞と動詞の結びではない。ヒエログリフとギリシア語が両方ある節は ' + n('aligned', c['aligned']) + ' である。節の名は、その節の逐語へ行く。',
        'From here down is co-occurrence. A cell counts the sections in which that form and that stem both occur. A Greek present and an aorist stand somewhere in almost every section. A section with two forms is in two cells. The cells do not add up to the number of sections. This is not the verb-to-verb pairing above. Sections with both hieroglyphic and Greek are ' + n('aligned', c['aligned']) + '. The section name goes to that section’s interlinear.') + '</p>'
    body += _cross(bi, T.H_FORMS, T.H_LABEL, data['cross']['H'], 'xh')
    body += '<h2>' + bi('デモティックの形とギリシア語の語幹', 'Demotic form by Greek stem') + '</h2>'
    body += '<p>' + bi(
        '数え方は上と同じである。デモティックとギリシア語が両方ある節は ' + n('aligned-d', c['aligned-d']) + ' である。',
        'The count is the same as above. Sections with both Demotic and Greek are ' + n('aligned-d', c['aligned-d']) + '.') + '</p>'
    body += _cross(bi, T.D_FORMS, T.D_LABEL, data['cross']['D'], 'xd')
    body += '<h2>' + bi('一つずつしかない節', 'Sections with one form and one stem') + '</h2>'
    body += '<p>' + bi(
        '共起のうち、形が一つ、ギリシア語の語幹が一つだけの節は、ヒエログリフ側 ' + n('one-h', c['one-h']) + '、デモティック側 ' + n('one-d', c['one-d']) + ' である。ヒエログリフの不定詞と現在は ' + n('one-h-inf-prs', c['one-h-inf-prs']) + '、sḏm.f とアオリストは ' + n('one-h-sdmf-aor', c['one-h-sdmf-aor']) + ' である。デモティックの完了とアオリストは ' + n('one-d-pf-aor', c['one-d-pf-aor']) + '、接尾の完了とアオリストは ' + n('one-d-sdmf-aor', c['one-d-sdmf-aor']) + '、時制なしとアオリストは ' + n('one-d-un-aor', c['one-d-un-aor']) + '、接続法と現在は ' + n('one-d-cnj-prs', c['one-d-cnj-prs']) + '、接続法とアオリストは ' + n('one-d-cnj-aor', c['one-d-cnj-aor']) + ' である。これは共起であり、上の動詞と動詞の結びではない。',
        'Among the co-occurrence counts, sections with one form and one Greek stem are ' + n('one-h', c['one-h']) + ' on the hieroglyphic side and ' + n('one-d', c['one-d']) + ' on the Demotic side. Hieroglyphic infinitive with present is ' + n('one-h-inf-prs', c['one-h-inf-prs']) + ', and sḏm.f with aorist is ' + n('one-h-sdmf-aor', c['one-h-sdmf-aor']) + '. Demotic perfect with aorist is ' + n('one-d-pf-aor', c['one-d-pf-aor']) + ', suffix perfect with aorist is ' + n('one-d-sdmf-aor', c['one-d-sdmf-aor']) + ', no tense in the gloss with aorist is ' + n('one-d-un-aor', c['one-d-un-aor']) + ', conjunctive with present is ' + n('one-d-cnj-prs', c['one-d-cnj-prs']) + ', and conjunctive with aorist is ' + n('one-d-cnj-aor', c['one-d-cnj-aor']) + '. This is co-occurrence, not the verb-to-verb pairing above.') + '</p>'
    body += '<h2>' + bi('注', 'Notes') + '</h2>'
    body += '<p>' + bi(
        'グロスが形を決めていない動詞は ' + n('unsure', c['unsure']) + ' である。注の名は、上の表の形のうしろに付く。',
        'Verbs whose gloss does not decide the form are ' + n('unsure', c['unsure']) + '. The note name is written after the form in the table above.') + '</p>'
    body += _footnotes(bi, data['notes'])
    body += (
        '<div class="flag spec"><h3>' + bi('並行（グラントの承認待ち）', 'Parallel (for Grant to approve)') + '</h3><p>'
        + bi(
            '上の数は、グロスと綴りから読んだ形である。ヴェンドラーの類や、事象構造や、相の意味論への読みは、この数の外である。sḏm.n.f を完了的な成就とし、アオリストを同じ事象の類と読むことは、承認されるまで層の定義に入れない。HYPOTHESIS である。',
            'The counts above are forms read from the gloss and the spelling. A Vendler class, event structure, and aspectual semantics stand outside this count. Reading the sḏm.n.f as a perfective accomplishment, and the aorist as the same event class, is not part of the definition of the layers until approved. It is HYPOTHESIS.')
        + '</p></div>'
    )
    return body
