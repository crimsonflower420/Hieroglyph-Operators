"""Passive, impersonal and middle in the nineteen readable sections.

Allen on the Ptolemaic hieroglyphs is HYPOTHESIS. Simpson on Demotic is not.
Argument structure and a Voice head stay in the Parallel box.
"""
from __future__ import annotations

import html
from collections import Counter

# strategy, script, section, forms, weight, how_ja, how_en

TW = [
    ('tw', 'H', 'section-38', ['mtw', '=tw', 's:ꜥḥꜥ'], 1,
     'mtw の次が =tw で、その次が s:ꜥḥꜥ である。名詞の動作主は書いていない。同じ節のデモティックは mtw =w、ギリシア語は能動の不定詞 στῆσαι である。',
     'mtw is followed by =tw, and then by s:ꜥḥꜥ. No noun agent is written. The Demotic of the section is mtw =w, and the Greek is the active infinitive στῆσαι.'),
    ('tw', 'H', 'section-41', ['mtw', '=tw', 'ms(.t)'], 1,
     'mtw の次が =tw、その次が ms(.t) である。名詞の動作主は書いていない。ギリシア語は中動の ἱδρύσασθαι である。',
     'mtw is followed by =tw, and then by ms(.t). No noun agent is written. The Greek is the middle ἱδρύσασθαι.'),
    ('tw', 'H', 'section-43', ['mtw', '=tw', 'sḫꜥ'], 1,
     'mtw の次が =tw、その次が sḫꜥ である。同じ節のデモティックは mtw =w である。',
     'mtw is followed by =tw, and then by sḫꜥ. The Demotic of the section is mtw =w.'),
    ('tw', 'H', 'section-44', ['=tw', 'sjꜣ'], 1,
     'sjꜣ の次が =tw である。mtw は前にない。',
     '=tw is written after sjꜣ. mtw is not written before it.'),
    ('tw', 'H', 'section-46', ['mtw', '=tw', 'rd(.t)'], 1,
     'mtw の次が =tw、その次が rd(.t) である。',
     'mtw is followed by =tw, and then by rd(.t).'),
    ('tw', 'H', 'section-50', ['mtw', '=tw', 'wꜣḥ'], 1,
     'mtw の次が =tw、その次が wꜣḥ である。',
     'mtw is followed by =tw, and then by wꜣḥ.'),
    ('tw', 'H', 'section-51', ['jr', '=tw'], 1,
     'jr の次が =tw である。mtw は前にない。',
     '=tw is written after jr. mtw is not written before it.'),
    ('tw', 'H', 'section-57', ['.tw', 'sjꜣ.w'], 1,
     'sjꜣ.w の次が .tw である。接尾は .tw と書いてある。',
     '.tw is written after sjꜣ.w. The suffix is written .tw.'),
]

SDMTW = [
    ('sdmtw', 'H', 'section-38', ['kꜣ.tw'], 1,
     'kꜣ.tw は一語で、語幹のあとに tw がある。うしろの名詞は rn である。',
     'kꜣ.tw is one word, with tw after the stem. The noun rn is written after it.'),
    ('sdmtw', 'H', 'section-53', ['kꜣ.tw', '=sn'], 1,
     'kꜣ.tw の次が接尾 =sn である。同じ節のデモティックは mtw =w ḏd、ギリシア語は προσαγορε[ύεσθαι である。',
     'The suffix =sn is written after kꜣ.tw. The Demotic of the section is mtw =w ḏd, and the Greek is προσαγορε[ύεσθαι.'),
]

SDMW = [
    ('sdmw', 'H', 'sections-28-30', ['ḫw'], 1,
     'ḫw は受動の分詞として書いてある。tw は付いていない。',
     'ḫw is written as a passive participle. tw is not on it.'),
    ('sdmw', 'H', 'sections-28-30', ['jr'], 1,
     'jr は受動の完了として書いてある。次は接尾 =sn である。ギリシア語の同じ節は中動の ἐδωρήσατο で、動詞の中に動作主がある。',
     'jr is written as a passive perfect. The suffix =sn follows. The Greek of the section is the middle ἐδωρήσατο, and the agent is inside the verb.'),
    ('sdmw', 'H', 'section-40', ['jr'], 1,
     'jr は受動として書いてある。前は mj、うしろは前置詞 n である。',
     'jr is written as a passive. mj is before it, and the preposition n after it.'),
    ('sdmw', 'H', 'section-41', ['mḥ'], 1,
     'mḥ は受動の分詞である。前は ḏꜥm、うしろは前置詞 m である。',
     'mḥ is a passive participle. ḏꜥm is before it, and the preposition m after it.'),
    ('sdmw', 'H', 'section-45', ['jr'], 1,
     'jr は受動として書いてある。同じ節には能動の šsp.n =f もあり、接尾 =f が書いてある。ギリシア語は受動の συντελεσθῆι で、名詞の動作主はない。デモティックは ḫpr で、名詞 pꜣ sḫnt が前にある。',
     'jr is written as a passive. The same section also has the active šsp.n =f, with the suffix =f written. The Greek is the passive συντελεσθῆι, with no noun agent. The Demotic is ḫpr, with the noun pꜣ sḫnt before it.'),
]

STAT = [
    ('stat', 'H', 'section-36', ['ḏd.ṱ'], 1,
     'ḏd.ṱ は状態形で、接尾が女性単数である。語幹は他動詞である。形容詞の状態形 wr.ṱ、ḏsr.ṱ と、入るの ꜥq は、受動には数えない。',
     'ḏd.ṱ is a stative, with a feminine singular ending. The stem is transitive. The adjective statives wr.ṱ and ḏsr.ṱ, and ꜥq “enter”, are not counted as passive.'),
    ('stat', 'H', 'section-51', ['s:šm'], 1,
     's:šm は状態形である。語幹は他動詞の使役である。',
     's:šm is a stative. The stem is a transitive causative.'),
]

DEMW = [
    ('dw', 'D', 'section-38', ['mtw', '=w', 'dy.t-ꜥḥꜥ'], 1,
     'mtw の次が =w で、名詞の主語はない。ヒエログリフの同じ節は mtw =tw である。',
     'mtw is followed by =w, and no noun subject is written. The hieroglyphs of the section write mtw =tw.'),
    ('dw', 'D', 'section-38', ['mtw', '=w', 'ḏd'], 1,
     'もう一つの mtw =w で、次は ḏd である。',
     'A second mtw =w, and ḏd is written next.'),
    ('dw', 'D', 'section-43', ['mtw', '=w', 'dy.t'], 1,
     'mtw =w の次が dy.t である。ヒエログリフは mtw =tw である。',
     'dy.t is written after mtw =w. The hieroglyphs write mtw =tw.'),
    ('dw', 'D', 'section-47', ['mtw', '=w', 'ḫꜣꜥ'], 1,
     'mtw =w の次が ḫꜣꜥ である。',
     'ḫꜣꜥ is written after mtw =w.'),
    ('dw', 'D', 'section-53', ['mtw', '=w', 'ḏd'], 1,
     'mtw =w の次が ḏd である。ヒエログリフは受動の kꜣ.tw、ギリシア語は προσαγορε[ύεσθαι である。デモティックは接尾 =w と能動の ḏd を書く。',
     'ḏd is written after mtw =w. The hieroglyphs write the passive kꜣ.tw, and the Greek writes προσαγορε[ύεσθαι. The Demotic writes the suffix =w and the active verb ḏd.'),
    ('dw', 'D', 'section-57', ['mtw', '=w', 'ꞽr'], 1,
     'mtw =w の次が動詞である。',
     'A verb is written after mtw =w.'),
]

GMID = [
    ('mid', 'G', 'sections-28-30', ['ἐδωρήσατο'], 1,
     'アオリストの中動である。動詞の形の中に動作主がある。',
     'It is an aorist middle. The agent is inside the verb form.'),
    ('mid', 'G', 'section-38', ['παρεστήξεται'], 1,
     '未来完了の中動である。',
     'It is a future perfect middle.'),
    ('mid', 'G', 'section-41', ['ἱδρύσασθαι'], 1,
     'アオリストの中動不定詞である。同じ節のヒエログリフは mtw =tw である。',
     'It is an aorist middle infinitive. The hieroglyphs of the section write mtw =tw.'),
    ('mid', 'G', 'section-43', ['γίνονται'], 1,
     '現在の中動である。γίγνομαι は能動の形を持たない。',
     'It is a present middle. γίγνομαι has no active form.'),
    ('mid', 'G', 'section-44', ['ἐπικεῖσθαι'], 1,
     '現在中動の不定詞である。',
     'It is a present middle infinitive.'),
    ('mid', 'G', 'section-44', ['προσκείσεται'], 1,
     '未来の中動である。',
     'It is a future middle.'),
    ('mid', 'G', 'section-44', ['περιθέμενος'], 1,
     'アオリスト中動の分詞である。',
     'It is an aorist middle participle.'),
    ('mid', 'G', 'section-51', ['γινομένας'], 1,
     'γίγνομαι の現在分詞である。',
     'It is the present participle of γίγνομαι.'),
    ('mid', 'G', 'section-56', ['ἱδρύεσθαι'], 1,
     '現在の中動不定詞である。',
     'It is a present middle infinitive.'),
]

GPASS = [
    ('pass', 'G', 'section-38', ['προσονομασθήσεται'], 1,
     '未来の受動である。θη が書いてある。',
     'It is a future passive. θη is written.'),
    ('pass', 'G', 'section-45', ['συντελεσθῆι'], 1,
     'アオリスト受動の接続法である。名詞の動作主は書いていない。同じ節のヒエログリフの jr は受動、デモティックは名詞 pꜣ sḫnt と ḫpr である。',
     'It is the aorist passive subjunctive. No noun agent is written. The hieroglyphic jr of the section is passive, and the Demotic writes the noun pꜣ sḫnt and ḫpr.'),
    ('pass', 'G', 'section-46', ['ἐγγραφήσεται'], 1,
     '未来の受動である。',
     'It is a future passive.'),
]

GBOTH = [
    ('both', 'G', 'sections-28-30', ['τελισκόμενα'], 1,
     '語尾は中動と受動で同じである。',
     'The ending is the same for middle and passive.'),
    ('both', 'G', 'sections-28-30', ['νομι[ζομένων]'], 1,
     '語尾は中動と受動で同じである。角括弧の中は版の補いである。',
     'The ending is the same for middle and passive. Letters inside the square brackets are restored by the edition.'),
    ('both', 'G', 'section-37', ['ἠγαπημένωι'], 1,
     '完了分詞で、語尾は中動と受動で同じである。',
     'It is a perfect participle, and the ending is the same for middle and passive.'),
    ('both', 'G', 'section-38', ['κατεσκευασμέν[α'], 1,
     '完了分詞である。角括弧は閉じていない。',
     'It is a perfect participle. The square bracket is not closed.'),
    ('both', 'G', 'section-40', ['νομιζόμενα'], 1,
     '現在分詞で、語尾は中動と受動で同じである。',
     'It is a present participle, and the ending is the same for middle and passive.'),
    ('both', 'G', 'section-44', ['καλουμένη'], 1,
     '現在分詞である。',
     'It is a present participle.'),
    ('both', 'G', 'section-45', ['νομιζόμενα'], 1,
     'συντελεσθῆι の対格である。',
     'It is the accusative of συντελεσθῆι.'),
    ('both', 'G', 'section-46', ['προειρημένον'], 1,
     '完了分詞である。',
     'It is a perfect participle.'),
    ('both', 'G', 'section-48', ['ἄγεται'], 1,
     '現在で、中動と受動の形が同じである。',
     'It is present, and the middle and passive forms are the same.'),
    ('both', 'G', 'section-50', ['νομιζόμενα'], 1,
     '現在分詞である。',
     'It is a present participle.'),
    ('both', 'G', 'section-51', ['παρεχομένοις'], 1,
     '現在分詞の与格である。',
     'It is the dative of a present participle.'),
    ('both', 'G', 'section-53', ['προσαγορε[ύεσθαι'], 1,
     '不定詞で、中動と受動の語尾である。角括弧は閉じていない。同じ節のヒエログリフは kꜣ.tw、デモティックは mtw =w ḏd である。',
     'It is an infinitive, with the middle and passive ending. The square bracket is not closed. The hieroglyphs of the section write kꜣ.tw, and the Demotic writes mtw =w ḏd.'),
    ('both', 'G', 'section-56', ['προειρημένον'], 1,
     '完了分詞である。',
     'It is a perfect participle.'),
]

STRATS = [
    ('tw', '=tw', 'The suffix =tw', TW),
    ('sdmtw', 'sḏm.tw', 'sḏm.tw on the stem', SDMTW),
    ('sdmw', 'sḏm.w', 'The passive sḏm.w', SDMW),
    ('stat', '状態形', 'The stative', STAT),
    ('dw', 'デモティックの =w', 'Demotic =w', DEMW),
    ('mid', 'ギリシア語の中動', 'Greek middle', GMID),
    ('pass', 'ギリシア語の受動', 'Greek passive', GPASS),
    ('both', '中動と受動が同じ語尾', 'Middle and passive, same ending', GBOTH),
]


def _label(sec):
    return '§' + sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')


def _q(form):
    return '<span class="q">' + html.escape(form) + '</span>'


def counts():
    out = {}
    for key, _ja, _en, rows in STRATS:
        c = Counter()
        for _st, script, _sec, _forms, weight, _ja2, _en2 in rows:
            c[script] += weight
        out[key] = {'G': c['G'], 'H': c['H'], 'D': c['D']}
        out[key]['all'] = out[key]['G'] + out[key]['H'] + out[key]['D']
    return out


def _li(bi, row):
    _st, script, sec, forms, weight, how_ja, how_en = row
    name = {'G': ('ギリシア語', 'Greek'), 'H': ('ヒエログリフ', 'hieroglyphic'), 'D': ('デモティック', 'Demotic')}[script]
    quoted = '、'.join(_q(f) for f in forms)
    body = bi(name[0] + '。' + quoted + '。' + how_ja, name[1] + '. ' + quoted + '. ' + how_en)
    return '<li data-sec="%s" data-script="%s" data-n="%d">%s %s</li>' % (
        sec, script, weight, '<a href="/read/%s">%s</a>' % (sec, _label(sec)), body)


def pages(bi):
    import page_reader as PR
    c = counts()
    blocks = ''
    for key, ja, en, rows in STRATS:
        n = c[key]
        blocks += '<h2>' + bi(ja, en) + '</h2>'
        blocks += '<p>' + bi(
            '数は、ギリシア語 %d、ヒエログリフ %d、デモティック %d、合わせて %d である。' % (n['G'], n['H'], n['D'], n['all']),
            'The count is Greek %d, hieroglyphic %d, Demotic %d, %d in all.' % (n['G'], n['H'], n['D'], n['all']),
        ) + '</p><ul>' + ''.join(_li(bi, r) for r in rows) + '</ul>'
    return (
        '<p class="tag">' + bi('態・2026年12月2日', 'Voice · 2 Dec 2026') + '</p>'
        + '<h1>' + bi('受動と中動', 'Passive and middle') + '</h1>'
        + '<p class="lede">' + bi(
            '読める十九節で、受動、非人称、中動を、書いてある形で分ける。ヒエログリフは =tw（mtw =tw を含む）、語幹に付いた tw、受動の sḏm.w、受動に使う状態形である。デモティックは、名詞の主語がない mtw =w である。受動の接尾は、この十九節のデモティックにはない。ギリシア語は、中動、θη の受動、中動と受動で同じ語尾、である。',
            'In the nineteen readable sections, passive, impersonal and middle are divided by the form that is written. Hieroglyphic: =tw, including mtw =tw; tw written on the stem; the passive sḏm.w; and the stative used passively. Demotic: mtw =w with no noun subject. No passive suffix is written in the Demotic of these nineteen sections. Greek: middle, the passive in θη, and endings shared by middle and passive.')
        + '</p>'
        + '<p>' + bi(
            '=tw は %d、語幹の tw は %d、受動の sḏm.w は %d、受動の状態形は %d、デモティックの =w は %d、ギリシア語の中動は %d、θη の受動は %d、同じ語尾は %d である。' % (
                c['tw']['all'], c['sdmtw']['all'], c['sdmw']['all'], c['stat']['all'],
                c['dw']['all'], c['mid']['all'], c['pass']['all'], c['both']['all']),
            'The suffix =tw is %d, tw on the stem is %d, the passive sḏm.w is %d, the passive stative is %d, Demotic =w is %d, Greek middle is %d, the passive in θη is %d, and the shared ending is %d.' % (
                c['tw']['all'], c['sdmtw']['all'], c['sdmw']['all'], c['stat']['all'],
                c['dw']['all'], c['mid']['all'], c['pass']['all'], c['both']['all']),
        ) + '</p>'
        + '<p>' + bi(
            'James P. Allen, Middle Egyptian は、語幹のあとの tw と、他動詞の状態形を、受動として述べる。この書をプトレマイオス時代のヒエログリフに当てることは HYPOTHESIS である。' + PR.SIMPSON + ' はデモティックの文法であり、mtw のあとの =w を三人称複数の接尾として扱う。名詞が書いていないとき、それは非人称の複数である。デモティックの綴りに当てることは、HYPOTHESIS とは書かない。Herbert Weir Smyth, Greek Grammar は、θη をアオリスト受動、σατο と σασθαι をアオリスト中動、ται と μενος を中動または受動として扱う。書物の頁は開いて確かめていない。',
            'James P. Allen, Middle Egyptian, describes tw after the stem, and the stative of a transitive verb, as passive. Applying that book to the Ptolemaic hieroglyphs is HYPOTHESIS. ' + PR.SIMPSON + ' is a grammar of Demotic, and it treats =w after mtw as the third-person plural suffix. When no noun is written, that is the impersonal plural. Applied to the Demotic spelling, that is not marked HYPOTHESIS. Herbert Weir Smyth, Greek Grammar, treats θη as the aorist passive, σατο and σασθαι as the aorist middle, and ται and μενος as middle or passive. Pages inside the books were not checked.')
        + '</p>'
        + blocks
        + '<p>' + bi(
            '動作主の有無。§38 では、ヒエログリフが mtw =tw と書き、名詞の動作主がない。デモティックは mtw =w で、やはり名詞がない。ギリシア語は能動の στῆσαι で、この節の中に名詞の動作主はない。§53 では、ヒエログリフが kꜣ.tw、ギリシア語が προσαγορε[ύεσθαι と受動で書き、デモティックは能動の ḏd と接尾 =w を書く。§45 では、ギリシア語が συντελεσθῆι と受動で書き、名詞の動作主がない。デモティックは名詞 pꜣ sḫnt を ḫpr の前に書く。',
            'Whether an agent is written. In §38 the hieroglyphs write mtw =tw, with no noun agent. The Demotic is mtw =w, also with no noun. The Greek is the active στῆσαι, and this section writes no noun agent. In §53 the hieroglyphs write kꜣ.tw and the Greek writes προσαγορε[ύεσθαι, both passive, while the Demotic writes the active ḏd and the suffix =w. In §45 the Greek writes the passive συντελεσθῆι, with no noun agent. The Demotic writes the noun pꜣ sḫnt before ḫpr.')
        + '</p>'
        + '<p>' + bi(
            '使役のページは <a href="/causatives">使役</a>、形態は <a href="/morphosyntax">形態と clause</a> である。',
            'The causatives are on <a href="/causatives">Causatives</a>, and the morphology is on <a href="/morphosyntax">Morphology and the clause</a>.')
        + '</p>'
        + '<div class="flag spec"><h3>' + bi('並行（グラントの承認待ち）', 'Parallel (for Grant to approve)') + '</h3><p>' + bi(
            '上の一覧は綴りである。項の構造で言うなら、受動と非人称は動作主を外に書かない。Voice の主要部で言うなら、=tw と θη と、名詞のない =w は、その主要部の綴りである。能動の στῆσαι と受動の συντελεσθῆι を一つの項構造の二つの声として読むことも、この分析である。承認されるまで、層の定義には入れない。',
            'The list above is the spelling. In terms of argument structure, the passive and the impersonal do not write an agent outside the verb. In terms of a Voice head, =tw, θη, and =w with no noun are the spelling of that head. Reading the active στῆσαι and the passive συντελεσθῆι as two voices of one argument structure is that analysis too. It is not part of the definition of the layers until it is approved.')
        + '</p></div>'
    )
