"""Causatives in the readable sections, by the strategy written on the stone.

The eighteen causative 'give' rows from /frames are the two-word strategy.
Allen on the Ptolemaic hieroglyphs is HYPOTHESIS. Simpson on Demotic is not.
CAUSE/BECOME and Larson stay in the Parallel box.
"""
from __future__ import annotations

import html
from collections import Counter

# strategy, script, section, forms, weight, how_ja, how_en
# weight is the number of tokens when one line stands for a repeated order.

A = [
    ('a', 'H', 'section-44', ['rd(.t)', 'sjꜣ'], 1,
     '内側の動詞は sjꜣ「知る」である。rd(.t) の次に書いてある。同じ節にデモティックの文はない。ギリシア語に、与える＋動詞の迂言はない。',
     'The inner verb is sjꜣ, “know”, written after rd(.t). The section has no Demotic sentence. The Greek has no periphrasis of give plus a verb.'),
    ('a', 'H', 'section-49', ['my', 'jr=tw'], 1,
     '内側の動詞は jr「する」である。my は与えるの命令で、次が jr=tw である。この節のヒエログリフの clause は、補いが多いので止めてある。ギリシア語に、与える＋動詞の迂言はない。',
     'The inner verb is jr, “do”. my is the imperative of give, and jr=tw is written next. The hieroglyphic clause of this section was stopped because restorations interrupt it. The Greek has no periphrasis of give plus a verb.'),
    ('a', 'H', 'section-56', ['rd(.t)', 'wnn'], 1,
     '内側の動詞は wnn「ある」である。同じ節には s:ꜥḥꜥ と、デモティックの dy.t ḫpr、dy.t ḫꜥ と、ギリシア語の ἱδρύεσθαι もある。内側の動詞は同じではない。',
     'The inner verb is wnn, “exist”. The same section also writes s:ꜥḥꜥ, Demotic dy.t ḫpr and dy.t ḫꜥ, and Greek ἱδρύεσθαι. The inner verbs are not the same.'),
    ('a', 'H', 'section-57', ['rd(.t)', 'sjꜣ.w'], 1,
     '内側の動詞は sjꜣ「知る」である。ギリシア語は γνώριμον ἦι と書き、与える＋動詞ではない。αὔξουσι は別の他動詞である。',
     'The inner verb is sjꜣ, “know”. The Greek writes γνώριμον ἦι, which is not give plus a verb. αὔξουσι is a different transitive verb.'),
    ('a', 'H', 'section-58', ['rd(.t)', 'ꜥḥꜥ'], 1,
     '内側の動詞は ꜥḥꜥ「立つ」である。同じ節のデモティックは dy.t-ꜥḥꜥ、ギリシア語は στῆσαι である。この節のヒエログリフの clause は、最初の語が欠けているので止めてある。',
     'The inner verb is ꜥḥꜥ, “stand”. The Demotic of the section is dy.t-ꜥḥꜥ, and the Greek is στῆσαι. The hieroglyphic clause was stopped because the first word is lost.'),
    ('a', 'D', 'section-25', ['dy', 'smꜣ'], 1,
     '内側の動詞は smꜣ「殺す」である。順は dy、接尾、smꜣ である。同じ節のギリシア語は ἐκόλασεν で、与える＋動詞ではない。',
     'The inner verb is smꜣ, “slay”. The order is dy, a suffix, smꜣ. The Greek of the section is ἐκόλασεν, which is not give plus a verb.'),
    ('a', 'D', 'section-33', ['dy', 'mnq'], 1,
     '内側の動詞は mnq「仕上げる」である。同じ節のヒエログリフには sḫꜥ.n があり、内側は「現れる」である。分かれたギリシア語の節はない。',
     'The inner verb is mnq, “complete”. The hieroglyphs of the section also write sḫꜥ.n, whose inner verb is “appear”. There is no Greek clause of its own.'),
    ('a', 'D', 'section-34', ['dy', 'mnq'], 1,
     '内側の動詞は mnq「仕上げる」である。ギリシア語の ἱδρύσατο は別の語幹である。',
     'The inner verb is mnq, “complete”. Greek ἱδρύσατο is a different stem.'),
    ('a', 'D', 'section-37', ['dy.t', 'ḫpr'], 5,
     '内側の動詞は ḫpr「生じる」である。dy.t ḫpr が五つある。',
     'The inner verb is ḫpr, “come into being”. dy.t ḫpr occurs five times.'),
    ('a', 'D', 'section-37', ['dy.t', 'ꜥy'], 1,
     '内側の動詞は ꜥy「大きい」である。',
     'The inner verb is ꜥy, “be great”.'),
    ('a', 'D', 'section-43', ['dy.t', 'ḫꜥ'], 2,
     '内側の動詞は ḫꜥ「現れる」である。二度ある。同じ節のヒエログリフは sḫꜥ である。ギリシア語に、この内側の動詞にあたる使役はない。',
     'The inner verb is ḫꜥ, “appear”. It occurs twice. The hieroglyphs of the section write sḫꜥ. The Greek has no causative of this inner verb.'),
    ('a', 'D', 'section-56', ['dy.t', 'ḫꜥ'], 1,
     '内側の動詞は ḫꜥ「現れる」である。',
     'The inner verb is ḫꜥ, “appear”.'),
    ('a', 'D', 'section-56', ['dy.t', 'ḫpr'], 1,
     '内側の動詞は ḫpr「生じる」である。',
     'The inner verb is ḫpr, “come into being”.'),
    ('a1', 'D', 'section-38', ['dy.t-ꜥḥꜥ'], 1,
     '一語に書いてある。内側は ꜥḥꜥ「立つ」である。同じ節のヒエログリフは s:ꜥḥꜥ、ギリシア語は στῆσαι である。',
     'It is written as one word. The inner verb is ꜥḥꜥ, “stand”. The hieroglyphs of the section write s:ꜥḥꜥ, and the Greek writes στῆσαι.'),
    ('a1', 'D', 'section-58', ['dy.t-ꜥḥꜥ'], 1,
     '一語に書いてある。内側は ꜥḥꜥ「立つ」である。同じ節のヒエログリフは rd(.t) ꜥḥꜥ、ギリシア語は στῆσαι である。',
     'It is written as one word. The inner verb is ꜥḥꜥ, “stand”. The hieroglyphs of the section write rd(.t) ꜥḥꜥ, and the Greek writes στῆσαι.'),
]

B = [
    ('b', 'H', 'section-38', ['s:ꜥḥꜥ'], 1,
     '接頭辞 s: と語幹 ꜥḥꜥ「立つ」である。同じ節のデモティックは dy.t-ꜥḥꜥ、ギリシア語は στῆσαι である。',
     'The prefix s: is on the stem ꜥḥꜥ, “stand”. The Demotic of the section is dy.t-ꜥḥꜥ, and the Greek is στῆσαι.'),
    ('b', 'H', 'section-56', ['s:ꜥḥꜥ'], 1,
     '接頭辞 s: と語幹 ꜥḥꜥ「立つ」である。',
     'The prefix s: is on the stem ꜥḥꜥ, “stand”.'),
    ('b', 'H', 'section-43', ['sḫꜥ'], 1,
     '語幹は ḫꜥ「現れる」である。同じ節のデモティックは dy.t ḫꜥ である。ギリシア語に、この内側の動詞にあたる使役はない。',
     'The stem is ḫꜥ, “appear”. The Demotic of the section is dy.t ḫꜥ. The Greek has no causative of this inner verb.'),
    ('b', 'H', 'section-33', ['sḫꜥ.n'], 1,
     '語幹は ḫꜥ「現れる」である。n が語幹のあとにある。この節のヒエログリフの clause は止めてある。デモティックのその節は dy mnq で、内側が違う。',
     'The stem is ḫꜥ, “appear”, and n is written after the stem. The hieroglyphic clause of this section was stopped. The Demotic of the section is dy mnq, and the inner verb is different.'),
    ('b', 'H', 'section-47', ['s:ḥḏ'], 1,
     '接頭辞 s: と語幹 ḥḏ「明るい」である。同じ節のデモティックは sḥḏ、ギリシア語は ποιήσαντος と ἐπιφανῆ である。',
     'The prefix s: is on the stem ḥḏ, “be bright”. The Demotic of the section is sḥḏ, and the Greek is ποιήσαντος and ἐπιφανῆ.'),
    ('b', 'H', 'section-51', ['s:šm'], 1,
     '接頭辞 s: と語幹 šm「行く」である。同じ節にデモティックの文はなく、ギリシア語に使役はない。',
     'The prefix s: is on the stem šm, “go”. The section has no Demotic sentence, and the Greek has no causative.'),
    ('b', 'D', 'section-47', ['sḥḏ'], 1,
     '接頭辞 s と語幹 ḥḏ「明るい」である。与える＋動詞としては書いていない。',
     'The prefix s is on the stem ḥḏ, “be bright”. It is not written as give plus a verb.'),
]

C = [
    ('c', 'G', 'section-25', ['ἐκόλασεν'], 1,
     '他動詞のアオリストである。与える＋動詞でも、ποιεῖν＋不定詞でもない。同じ節のデモティックの内側は smꜣ である。',
     'It is a transitive aorist. It is not give plus a verb, and not ποιεῖν plus an infinitive. The Demotic inner verb in the section is smꜣ.'),
    ('c', 'G', 'section-34', ['ἱδρύσατο'], 1,
     'アオリスト直説法である。同じ節のデモティックの内側は mnq で、語幹が違う。',
     'It is an aorist indicative. The Demotic inner verb in the section is mnq, a different stem.'),
    ('c', 'G', 'section-37', ['ἐπαύξειν'], 1,
     '現在不定詞で、他動詞である。同じ節のデモティックは dy.t ḫpr と dy.t ꜥy で、内側の動詞が違う。',
     'It is a present infinitive, and it is transitive. The Demotic of the section is dy.t ḫpr and dy.t ꜥy, and the inner verbs are different.'),
    ('c', 'G', 'section-38', ['στῆσαι'], 1,
     'ἵστημι の他動詞のアオリスト不定詞である。Smyth は、στῆσαι を立てるのアオリストとして扱う。同じ節に s:ꜥḥꜥ と dy.t-ꜥḥꜥ がある。',
     'It is the transitive aorist infinitive of ἵστημι. Smyth treats στῆσαι as the aorist for setting up. The same section has s:ꜥḥꜥ and dy.t-ꜥḥꜥ.'),
    ('c', 'G', 'section-41', ['ἱδρύσασθαι'], 1,
     'アオリスト不定詞である。同じ節のヒエログリフに、s の使役も与える＋動詞もない。',
     'It is an aorist infinitive. The hieroglyphs of the section have neither an s- causative nor give plus a verb.'),
    ('c', 'G', 'section-42', ['καθιδρῦσαι'], 1,
     'アオリスト不定詞である。同じ節に、エジプト語の使役は書いていない。',
     'It is an aorist infinitive. No Egyptian causative is written in the section.'),
    ('c', 'G', 'section-56', ['ἱδρύεσθαι'], 1,
     '現在不定詞である。同じ節のエジプト語の使役は、内側が wnn、ꜥḥꜥ、ḫpr、ḫꜥ である。',
     'It is a present infinitive. The Egyptian causatives in the section have the inner verbs wnn, ꜥḥꜥ, ḫpr and ḫꜥ.'),
    ('c', 'G', 'section-57', ['αὔξουσι'], 1,
     '現在直説法で、他動詞である。知る、の使役ではない。',
     'It is a present indicative, and it is transitive. It is not the causative of “know”.'),
    ('c', 'G', 'section-58', ['στῆσαι'], 1,
     'ἵστημι の他動詞のアオリスト不定詞である。同じ節に rd(.t) ꜥḥꜥ と dy.t-ꜥḥꜥ がある。',
     'It is the transitive aorist infinitive of ἵστημι. The same section has rd(.t) ꜥḥꜥ and dy.t-ꜥḥꜥ.'),
    ('cadj', 'G', 'section-47', ['ποιήσαντος', 'ἐπιφανῆ'], 1,
     'ποιήσαντος はアオリスト分詞で、ἐπιφανῆ が前にある。不定詞は書いていない。Smyth は、make の動詞と形容詞を、その状態にする書き方として扱う。同じ節に s:ḥḏ と sḥḏ がある。',
     'ποιήσαντος is an aorist participle, and ἐπιφανῆ is written before it. No infinitive is written. Smyth treats the verb “make” plus an adjective as the writing for putting something into that state. The same section has s:ḥḏ and sḥḏ.'),
]

STRATS = [
    ('a', '与える＋動詞（二語）', 'Give plus a verb, two words', [r for r in A if r[0] == 'a']),
    ('a1', '与える＋動詞（一語）', 'Give plus a verb, one word', [r for r in A if r[0] == 'a1']),
    ('b', 's の接頭辞', 'The s- prefix', B),
    ('c', 'ギリシア語の他動詞', 'Greek transitive stems', [r for r in C if r[0] == 'c']),
    ('cadj', 'ποιεῖν と形容詞', 'ποιεῖν plus an adjective', [r for r in C if r[0] == 'cadj']),
]


def _label(sec):
    return '§' + sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')


def _q(form):
    return '<span class="q">' + html.escape(form) + '</span>'


def counts():
    out = {}
    for key, _ja, _en, rows in STRATS:
        c = Counter()
        for strat, script, sec, forms, weight, how_ja, how_en in rows:
            c[script] += weight
        out[key] = {'G': c['G'], 'H': c['H'], 'D': c['D']}
        out[key]['all'] = out[key]['G'] + out[key]['H'] + out[key]['D']
    out['a_two'] = out['a']['all']
    out['inf'] = 0
    return out


def _li(bi, row):
    strat, script, sec, forms, weight, how_ja, how_en = row
    name = {'G': ('ギリシア語', 'Greek'), 'H': ('ヒエログリフ', 'hieroglyphic'), 'D': ('デモティック', 'Demotic')}[script]
    quoted = '、'.join(_q(f) for f in forms)
    times = ''
    if weight > 1:
        times = bi(' %d 回。' % weight, ' %d times.' % weight)
    body = bi(name[0] + '。' + quoted + '。' + how_ja, name[1] + '. ' + quoted + '. ' + how_en)
    return '<li data-sec="%s" data-script="%s" data-n="%d">%s %s%s</li>' % (
        sec, script, weight, '<a href="/read/%s">%s</a>' % (sec, _label(sec)), body, times)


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
        '<p class="tag">' + bi('使役・2026年12月2日', 'Causatives · 2 Dec 2026') + '</p>'
        + '<h1>' + bi('使役の書き方', 'How causation is written') + '</h1>'
        + '<p class="lede">' + bi(
            '読める十九節と、/frames で使役の与えるに数えた五つの節（§25、§33、§34、§49、§58）について、使役を書き方で分ける。与える＋動詞、s の接頭辞、ギリシア語の他動詞か迂言か、である。内側の動詞は、引き起こされる方である。',
            'In the nineteen readable sections, and in the five sections counted on /frames as causative give (§25, §33, §34, §49 and §58), causatives are divided by how they are written: give plus a verb, the s- prefix, and, in Greek, a transitive stem or a periphrasis. The inner verb is what is caused.')
        + '</p>'
        + '<p>' + bi(
            '二語の与える＋動詞は %d である。ヒエログリフ %d、デモティック %d、ギリシア語 %d。これが /frames の使役の与える %d である。一語の dy.t-ꜥḥꜥ は別に %d で、デモティックだけである。s の接頭辞は %d。ギリシア語の他動詞の語幹は %d。ποιεῖν ＋不定詞は %d。ποιεῖν ＋形容詞は %d。' % (
                c['a']['all'], c['a']['H'], c['a']['D'], c['a']['G'], c['a']['all'],
                c['a1']['all'], c['b']['all'], c['c']['all'], c['inf'], c['cadj']['all']),
            'Give plus a verb, in two words, is %d: hieroglyphic %d, Demotic %d, Greek %d. That is the %d causative give of /frames. The one-word dy.t-ꜥḥꜥ is %d more, and it is Demotic only. The s- prefix is %d. Greek transitive stems are %d. ποιεῖν plus an infinitive is %d. ποιεῖν plus an adjective is %d.' % (
                c['a']['all'], c['a']['H'], c['a']['D'], c['a']['G'], c['a']['all'],
                c['a1']['all'], c['b']['all'], c['c']['all'], c['inf'], c['cadj']['all']),
        ) + '</p>'
        + '<p>' + bi(
            'James P. Allen, Middle Egyptian は、中エジプト語で、与えるのあとに不定詞か sḏm.f を書く形と、語幹の上の s を、使役として述べる。この書をプトレマイオス時代のヒエログリフに当てることは HYPOTHESIS である。' + PR.SIMPSON + ' はデモティックの文法であり、与えるのあとの動詞と、語幹の上の s を使役として扱う。デモティックの綴りに当てることは、HYPOTHESIS とは書かない。ヒエログリフに当てることは HYPOTHESIS である。Herbert Weir Smyth, Greek Grammar は、στῆσαι を ἵστημι の他動詞のアオリストとして扱い、make の動詞と不定詞、および make の動詞と形容詞を、別の書き方として扱う。書物の頁は開いて確かめていない。',
            'James P. Allen, Middle Egyptian, describes, for Middle Egyptian, give followed by an infinitive or a sḏm.f, and s on a stem, as causatives. Applying that book to the Ptolemaic hieroglyphs is HYPOTHESIS. ' + PR.SIMPSON + ' is a grammar of Demotic, and it treats a verb after give, and s on a stem, as causatives. Applied to the Demotic spelling, that is not marked HYPOTHESIS. Applied to the hieroglyphs, it is HYPOTHESIS. Herbert Weir Smyth, Greek Grammar, treats στῆσαι as the transitive aorist of ἵστημι, and treats the verb “make” plus an infinitive, and the verb “make” plus an adjective, as different writings. Pages inside the books were not checked.')
        + '</p>'
        + blocks
        + '<p>' + bi(
            '受動と中動は<a href="/voice">受動と中動</a>にある。一覧は <a href="/frames">述語の枠</a> と <a href="/lexical">語の意味</a> から続く。',
            'Passive and middle are on <a href="/voice">Passive and middle</a>. The list continues <a href="/frames">Predicate frames</a> and <a href="/lexical">Lexical semantics</a>.')
        + '</p>'
        + '<div class="flag spec"><h3>' + bi('並行（グラントの承認待ち）', 'Parallel (for Grant to approve)') + '</h3><p>' + bi(
            '上の一覧は綴りと内側の動詞である。分解で言うなら、与える＋動詞と s の接頭辞は CAUSE であり、内側の ḫpr は BECOME で生じ、ꜥḥꜥ は BECOME で立ち、ḫꜥ は BECOME で現れる。ラーソンの殻で言うなら、CAUSE は上の殻、内側の動詞は下の殻である。同じ節の三つの文字を一つの CAUSE と読むことも、この分解である。承認されるまで、層の定義には入れない。',
            'The list above is the spelling and the inner verb. In a decomposition, give plus a verb and the s- prefix are CAUSE, the inner ḫpr is BECOME into being, ꜥḥꜥ is BECOME standing, and ḫꜥ is BECOME appearing. In a Larson shell, CAUSE is the upper shell and the inner verb is the lower shell. Reading the three scripts of one section as one CAUSE is that decomposition too. It is not part of the definition of the layers until it is approved.')
        + '</p></div>'
    )
