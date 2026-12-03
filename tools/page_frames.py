"""Predicate frames of the decree: spelling, word order, and a plain event type.

Argument roles and CAUSE/BECOME or Larson readings stay in the Parallel box.
"""
from __future__ import annotations

import html
from collections import Counter

# script, section, forms that must occur in that section's data, event, ja, en
# forms are quoted on the page. ja/en describe order and do not add further forms.

EVENTS = {
    'transfer': ('移動である。', 'It is a transfer.'),
    'cause': ('使役である。動詞の次に別の動詞が書いてある。', 'It is causation. Another verb is written after this one.'),
    'change': ('状態の変化である。', 'It is a change of state.'),
    'activity': ('続く行いである。', 'It is a continuing activity.'),
    'resolve': ('決める、である。', 'It is a resolution.'),
    'open': ('目的の名詞が欠けるので、種類は決めない。', 'The object noun is missing, so the kind is not decided.'),
}

# Each row: (script, section, forms, event, how_ja, how_en)
# how_* may be empty. The forms are the quoted spellings.
RESOLVE = [
    ('G', 'section-37', ['ἔδοξεν', 'τοῖς', 'ἱερεύσι', 'ἐπαύξειν'], 'resolve',
     'ἔδοξεν が与格 τοῖς ἱερεύσι より前にあり、不定詞 ἐπαύξειν がそのあとに書いてある。',
     'ἔδοξεν is written before the dative τοῖς ἱερεύσι, and the infinitive ἐπαύξειν is written after it.'),
]

HONOUR = [
    ('G', 'section-39', ['θεραπεύειν', 'τοὺς', 'ἱερεῖς', 'τὰς', 'εἰκόνας'], 'activity',
     '対格 τοὺς ἱερεῖς が不定詞 θεραπεύειν より前にあり、対格 τὰς εἰκόνας があとにある。',
     'The accusative τοὺς ἱερεῖς is written before the infinitive θεραπεύειν, and the accusative τὰς εἰκόνας after it.'),
    ('H', 'section-39', ['šms', 'm'], 'activity',
     'šms の前に名詞があり、うしろに前置詞 m がある。',
     'A noun is written before šms, and the preposition m after it.'),
    ('G', 'section-57', ['τιμῶσι', 'τὸν', 'θεὸν', 'βασιλέα'], 'activity',
     'τιμῶσι は現在直説法で、対格 τὸν θεὸν と βασιλέα があとにある。',
     'τιμῶσι is a present indicative, and the accusatives τὸν θεὸν and βασιλέα are written after it.'),
]

SETUP = [
    ('G', 'section-34', ['ἱερὰ', 'ναοὺς', 'βωμοὺς', 'ἱδρύσατο'], 'change',
     '対格 ἱερὰ、ναοὺς、βωμοὺς が ἱδρύσατο より前にある。ἱδρύσατο はアオリスト直説法である。',
     'The accusatives ἱερὰ, ναοὺς and βωμοὺς are written before ἱδρύσατο. ἱδρύσατο is an aorist indicative.'),
    ('G', 'section-38', ['στῆσαι', 'εἰκόνα', 'ἐν'], 'change',
     'στῆσαι が節の最初の語である。対格 εἰκόνα と、前置詞 ἐν があとにある。アオリスト不定詞である。',
     'στῆσαι is the first word of the clause. The accusative εἰκόνα and the preposition ἐν are written after it. It is an aorist infinitive.'),
    ('H', 'section-38', ['mtw', '=tw', 's:ꜥḥꜥ', 'ẖn.tï', 'n(ï)'], 'change',
     '順は mtw、=tw、s:ꜥḥꜥ、名詞 ẖn.tï、n(ï) である。接頭辞 s: が語幹の上に書いてある。',
     'The order is mtw, =tw, s:ꜥḥꜥ, the noun ẖn.tï, n(ï). The prefix s: is written on the stem.'),
    ('D', 'section-38', ['dy.t-ꜥḥꜥ', 'twtw', '(n)', 'pr-ꜥꜣ'], 'change',
     'dy.t-ꜥḥꜥ のあとが名詞 twtw、(n)、pr-ꜥꜣ である。',
     'The noun twtw, (n) and pr-ꜥꜣ are written after dy.t-ꜥḥꜥ.'),
    ('G', 'section-41', ['ἱδρύσασθαι', 'βασιλεῖ'], 'change',
     'ἱδρύσασθαι が最初で、与格 βασιλεῖ が直後にある。アオリスト不定詞である。',
     'ἱδρύσασθαι comes first, and the dative βασιλεῖ is written straight after it. It is an aorist infinitive.'),
    ('G', 'section-42', ['καθιδρῦσαι', 'ἐν', 'τοῖς', 'ἀδύτοις'], 'change',
     'καθιδρῦσαι のあとが前置詞 ἐν と与格 τοῖς ἀδύτοις である。',
     'The preposition ἐν and the dative τοῖς ἀδύτοις are written after καθιδρῦσαι.'),
    ('G', 'section-56', ['ναὸν', 'ἱδρύεσθαι'], 'change',
     '対格 ναὸν が ἱδρύεσθαι より前にある。現在不定詞である。',
     'The accusative ναὸν is written before ἱδρύεσθαι. It is a present infinitive.'),
    ('H', 'section-56', ['s:ꜥḥꜥ'], 'change',
     's:ꜥḥꜥ が書いてある。接頭辞 s: が語幹の上にある。',
     's:ꜥḥꜥ is written. The prefix s: is on the stem.'),
    ('G', 'section-58', ['στῆσαι', 'ἐν', 'ἑκάστωι'], 'change',
     'στῆσαι のあとが前置詞 ἐν と与格 ἑκάστωι である。',
     'The preposition ἐν and the dative ἑκάστωι are written after στῆσαι.'),
    ('H', 'section-58', ['rd(.t)', 'ꜥḥꜥ', '=f', 'm'], 'change',
     'rd(.t) の次が ꜥḥꜥ、接尾 =f、前置詞 m である。',
     'ꜥḥꜥ, the suffix =f and the preposition m are written after rd(.t).'),
    ('D', 'section-58', ['dy.t-ꜥḥꜥ', '=f', 'n', 'nꜣ'], 'change',
     'dy.t-ꜥḥꜥ のあとが接尾 =f、前置詞 n、冠詞 nꜣ である。',
     'The suffix =f, the preposition n and the article nꜣ are written after dy.t-ꜥḥꜥ.'),
]

GIVE = [
    ('H', 'section-26', ['rd', 'r'], 'transfer',
     'rd の前に名詞があり、うしろに前置詞 r がある。',
     'A noun is written before rd, and the preposition r after it.'),
    ('G', 'sections-28-30', ['τῶι', 'Ἄπει', 'ἐδωρήσατο', 'πολλὰ'], 'transfer',
     '与格 τῶι Ἄπει が ἐδωρήσατο より前にあり、対格 πολλὰ があとにある。',
     'The dative τῶι Ἄπει is written before ἐδωρήσατο, and the accusative πολλὰ after it.'),
    ('G', 'sections-28-30', ['διδοὺς'], 'transfer',
     'διδοὺς は現在分詞である。',
     'διδοὺς is a present participle.'),
    ('H', 'sections-28-30', ['rd.t.n', '=f'], 'transfer',
     'rd.t.n の直後が接尾 =f である。',
     'The suffix =f is written straight after rd.t.n.'),
    ('H', 'section-36', ['rd', 'n', '=f', 'nṯr.w'], 'transfer',
     '順は rd、前置詞 n、接尾 =f、名詞 nṯr.w である。',
     'The order is rd, the preposition n, the suffix =f, the noun nṯr.w.'),
    ('D', 'section-36', ['dy', 'n', '=f', 'nꜣ', 'nṯr.w'], 'transfer',
     '順は dy、前置詞 n、接尾 =f、冠詞 nꜣ、名詞 nṯr.w である。',
     'The order is dy, the preposition n, the suffix =f, the article nꜣ, the noun nṯr.w.'),
    ('G', 'section-36', ['δεδώκασιν', 'αὐτῶι', 'οἱ', 'θεοὶ'], 'transfer',
     '順は δεδώκασιν、与格 αὐτῶι、主格 οἱ θεοὶ である。対格がそのあとに書いてある。',
     'The order is δεδώκασιν, the dative αὐτῶι, the nominative οἱ θεοὶ. Accusatives are written after that.'),
    ('H', 'section-40', ['rd', 'dbḥ.(w)', 'm-bꜣḥ', '=sn'], 'transfer',
     '順は rd、名詞 dbḥ.(w)、前置詞 m-bꜣḥ、接尾 =sn である。',
     'The order is rd, the noun dbḥ.(w), the preposition m-bꜣḥ, the suffix =sn.'),
    ('D', 'section-32', ['dy', '=f', 'nb', 'ḥḏ'], 'transfer',
     '順は dy、接尾 =f、名詞 nb、ḥḏ である。',
     'The order is dy, the suffix =f, the nouns nb and ḥḏ.'),
    ('D', 'section-38', ['dy.t', 'n', '=f'], 'transfer',
     'dy.t のあとが前置詞 n と接尾 =f である。',
     'The preposition n and the suffix =f are written after dy.t.'),
    ('G', 'section-38', ['διδοὺς', 'αὐτῶι', 'ὅπλον'], 'transfer',
     '順は διδοὺς、与格 αὐτῶι、対格 ὅπλον である。',
     'The order is διδοὺς, the dative αὐτῶι, the accusative ὅπλον.'),
    ('D', 'section-57', ['dy.t'], 'transfer',
     'dy.t の次が名詞である。',
     'A noun is written after dy.t.'),
    ('H', 'section-44', ['rd(.t)', 'sjꜣ', '=tw'], 'cause',
     'rd(.t) の次が sjꜣ、接尾 =tw である。',
     'sjꜣ and the suffix =tw are written after rd(.t).'),
    ('H', 'section-49', ['my', 'jr=tw'], 'cause',
     'my の次が jr=tw である。my は命令の形である。',
     'jr=tw is written after my. my is an imperative.'),
    ('H', 'section-56', ['rd(.t)', 'wnn', '=s'], 'cause',
     'rd(.t) の次が wnn、接尾 =s である。',
     'wnn and the suffix =s are written after rd(.t).'),
    ('H', 'section-57', ['rd(.t)', 'sjꜣ.w'], 'cause',
     'rd(.t) の次が sjꜣ.w である。',
     'sjꜣ.w is written after rd(.t).'),
    ('H', 'section-58', ['rd(.t)', 'ꜥḥꜥ'], 'cause',
     'rd(.t) の次が ꜥḥꜥ である。',
     'ꜥḥꜥ is written after rd(.t).'),
    ('D', 'section-25', ['dy', '=f', 'smꜣ'], 'cause',
     '順は dy、接尾 =f、動詞 smꜣ である。',
     'The order is dy, the suffix =f, the verb smꜣ.'),
    ('D', 'section-33', ['dy', '=f', 'mnq'], 'cause',
     '順は dy、接尾 =f、動詞 mnq である。',
     'The order is dy, the suffix =f, the verb mnq.'),
    ('D', 'section-34', ['dy', '=f', 'mnq'], 'cause',
     '順は dy、接尾 =f、動詞 mnq である。',
     'The order is dy, the suffix =f, the verb mnq.'),
    ('D', 'section-37', ['dy.t', 'ḫpr'], 'cause',
     'dy.t の次が ḫpr である。この文に同じ並びが六つある。',
     'ḫpr is written after dy.t. The same order occurs six times in this sentence.'),
    ('D', 'section-43', ['dy.t', 'ḫꜥ'], 'cause',
     'dy.t の次が ḫꜥ である。この文に二度ある。',
     'ḫꜥ is written after dy.t. It occurs twice in this sentence.'),
    ('D', 'section-56', ['dy.t', 'ḫꜥ', 'ḫpr'], 'cause',
     'dy.t の次が ḫꜥ と、もう一度 ḫpr である。',
     'ḫꜥ is written after one dy.t, and ḫpr after the other.'),
    ('H', 'section-46', ['rd(.t)', 'm'], 'open',
     'rd(.t) の次が前置詞 m である。n(j) の名詞は欠ける。',
     'The preposition m is written after rd(.t). The noun of n(j) is missing.'),
]

# One row per writing of the person, not per verb.
BENEFIT = [
    ('G', 'sections-28-30', ['τῶι', 'Ἄπει', 'Μνεύει', 'τοῖς'], 'transfer',
     '与格 τῶι Ἄπει と τῶι Μνεύει と τοῖς が、ἐδωρήσατο より前に書いてある。',
     'The datives τῶι Ἄπει, τῶι Μνεύει and τοῖς are written before ἐδωρήσατο.'),
    ('G', 'section-36', ['αὐτῶι', 'δεδώκασιν'], 'transfer',
     '与格 αὐτῶι が δεδώκασιν の直後にある。同じ与格が、この節にもう一度ある。',
     'The dative αὐτῶι is written straight after δεδώκασιν. The same dative occurs once more in this section.'),
    ('G', 'section-38', ['αὐτῶι', 'διδοὺς'], 'transfer',
     '与格 αὐτῶι が διδοὺς の直後にある。',
     'The dative αὐτῶι is written straight after διδοὺς.'),
    ('G', 'section-40', ['θεοῖς'], 'transfer',
     '与格 θεοῖς が書いてある。',
     'The dative θεοῖς is written.'),
    ('G', 'section-41', ['βασιλεῖ', 'ἱδρύσασθαι'], 'change',
     '与格 βασιλεῖ が ἱδρύσασθαι の直後にある。',
     'The dative βασιλεῖ is written straight after ἱδρύσασθαι.'),
    ('G', 'section-52', ['βασιλεῖ', 'ἄγειν'], 'activity',
     '不定詞 ἄγειν があり、与格 βασιλεῖ があとにある。',
     'The infinitive ἄγειν is written, and the dative βασιλεῖ after it.'),
    ('H', 'section-36', ['n', '=f'], 'transfer',
     '前置詞 n の次が接尾 =f である。ギリシア語の与格にあたる場所に、n と接尾が書いてある。',
     'The suffix =f is written after the preposition n. Where the Greek writes a dative, this section writes n and a suffix.'),
    ('D', 'section-36', ['n', '=f'], 'transfer',
     '前置詞 n の次が接尾 =f である。',
     'The suffix =f is written after the preposition n.'),
    ('D', 'section-38', ['n', '=f'], 'transfer',
     '前置詞 n の次が接尾 =f である。',
     'The suffix =f is written after the preposition n.'),
]

FRAMES = [
    ('resolve', '決める', 'Resolving', RESOLVE),
    ('honour', '敬う', 'Honouring', HONOUR),
    ('setup', '立てる', 'Setting up', SETUP),
    ('give', '与える', 'Giving', GIVE),
    ('benefit', '王と神への人', 'For the king and the gods', BENEFIT),
]


def _label(sec):
    body = sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')
    return '§' + body


def _q(form):
    return '<span class="q">' + html.escape(form) + '</span>'


def rows_of(key):
    for k, _ja, _en, rows in FRAMES:
        if k == key:
            return rows
    return []


def _give_weight(row):
    script, section, forms = row[0], row[1], row[2]
    if section == 'section-37' and 'dy.t' in forms:
        return 6
    if section == 'section-43' and 'dy.t' in forms:
        return 2
    if section == 'section-56' and script == 'D':
        return 2
    return 1


def give_uses():
    """One entry per giving use on /frames. §37 is six, §43 and §56 are two."""
    out = []
    for row in GIVE:
        out.extend([row] * _give_weight(row))
    return out


def counts():
    out = {}
    for key, _ja, _en, rows in FRAMES:
        c = Counter(r[0] for r in rows)
        # §37 dy.t is six tokens, §43 two, §56 two, §36 dative twice.
        extra = {'G': 0, 'H': 0, 'D': 0}
        if key == 'give':
            extra['D'] += 5 + 1 + 1  # five more dy.t in §37, one more in §43, one more in §56
        if key == 'benefit':
            extra['G'] += 1  # the second αὐτῶι in §36
        out[key] = {
            'G': c['G'] + extra['G'],
            'H': c['H'] + extra['H'],
            'D': c['D'] + extra['D'],
        }
        out[key]['all'] = out[key]['G'] + out[key]['H'] + out[key]['D']
    kind = Counter(row[3] for row in give_uses())
    out['give_kind'] = dict(kind)
    return out


def _li(bi, row):
    script, sec, forms, event, how_ja, how_en = row
    name = {'G': ('ギリシア語', 'Greek'), 'H': ('ヒエログリフ', 'hieroglyphic'), 'D': ('デモティック', 'Demotic')}[script]
    ev_ja, ev_en = EVENTS[event]
    quoted = '、'.join(_q(f) for f in forms)
    body = bi(
        name[0] + '。' + quoted + '。' + how_ja + ev_ja,
        name[1] + '. ' + quoted + '. ' + how_en + ' ' + ev_en,
    )
    return '<li data-sec="%s" data-script="%s">%s %s</li>' % (
        sec, script, '<a href="/read/%s">%s</a>' % (sec, _label(sec)), body)


def pages(bi):
    c = counts()
    blocks = ''
    for key, ja, en, rows in FRAMES:
        items = ''.join(_li(bi, r) for r in rows)
        n = c[key]
        blocks += '<h2>' + bi(ja, en) + '</h2>'
        blocks += '<p>' + bi(
            '数は、ギリシア語 %d、ヒエログリフ %d、デモティック %d、合わせて %d である。' % (n['G'], n['H'], n['D'], n['all']),
            'The count is Greek %d, hieroglyphic %d, Demotic %d, %d in all.' % (n['G'], n['H'], n['D'], n['all']),
        ) + '</p><ul>' + items + '</ul>'
    gk = c['give_kind']
    blocks += '<h2>' + bi('与える、の中の種類', 'Kinds inside giving') + '</h2>'
    blocks += '<p>' + bi(
        '与える %d のうち、移動は %d、使役は %d、種類を決めないものは %d である。' % (c['give']['all'], gk['transfer'], gk['cause'], gk['open']),
        'Of the %d giving instances, %d are transfers, %d are causation, and %d is not assigned a kind.' % (c['give']['all'], gk['transfer'], gk['cause'], gk['open']),
    ) + '</p>'
    blocks += '<h2>' + bi('文字のあいだで違うところ', 'Where the scripts differ') + '</h2>'
    blocks += '<p>' + bi(
        '§36 では、ギリシア語が与格 αὐτῶι を書き、そのあと主格 οἱ θεοὶ を書く。ヒエログリフとデモティックは、前置詞 n と接尾 =f を書き、名詞 nṯr.w をそのあとに書く。与格の場所に、n と接尾が書いてある。',
        'In §36 the Greek writes the dative αὐτῶι and then the nominative οἱ θεοὶ. The hieroglyphs and the Demotic write the preposition n and the suffix =f, and the noun nṯr.w after that. Where the Greek has a dative, these two write n and a suffix.') + '</p>'
    blocks += '<p>' + bi(
        '§41 では、ギリシア語が与格 βασιλεῖ を ἱδρύσασθαι の直後に書く。ヒエログリフは名詞 sḫm のあと n(ï) と王名を書く。これは §36 の前置詞 n ではなく、属格の綴りである。',
        'In §41 the Greek writes the dative βασιλεῖ straight after ἱδρύσασθαι. The hieroglyphs write n(ï) and the royal name after the noun sḫm. That is the genitive spelling, not the preposition n of §36.') + '</p>'
    blocks += '<p>' + bi(
        '決める、はギリシア語の §37 に ἔδοξεν が一つある。同じ節のヒエログリフは ꜥq、デモティックは pḥ で、与格と不定詞の並びは書いていない。立てる、ではギリシア語が στῆσαι や ἱδρύσασθαι を書き、ヒエログリフが s:ꜥḥꜥ、デモティックが dy.t-ꜥḥꜥ を書く。§43 の sḫꜥ と dy.t ḫꜥ は別の語幹なので、この数に入れていない。',
        'Resolving is one ἔδοξεν, in the Greek of §37. The hieroglyphs of that section write ꜥq, and the Demotic writes pḥ. The dative-and-infinitive order is not written there. For setting up, the Greek writes στῆσαι and ἱδρύσασθαι, the hieroglyphs write s:ꜥḥꜥ, and the Demotic writes dy.t-ꜥḥꜥ. sḫꜥ and dy.t ḫꜥ in §43 are a different stem, so they are not in this count.') + '</p>'
    blocks += '<div class="flag spec"><h3>' + bi('並行（グラントの承認待ち）', 'Parallel (for Grant to approve)') + '</h3><p>' + bi(
        '上の一覧は、格と前置詞と接尾と順と、平たい種類だけである。役割で言うなら、与えるは与える者、受け取る者、与えられる物を項に取り、立てるは立てる者、立てられる物、場所を項に取る。s:ꜥḥꜥ と dy.t-ꜥḥꜥ は、CAUSE のあとに BECOME で立つ、と分解できる。dy の次が別の動詞である並びも、CAUSE として分解できる。ラーソンの殻で言うなら、与格と n =f は、低い殻の指定部に置く。これは役割と分解の言い方であり、綴りの記述ではない。承認されるまで、層の定義には入れない。',
        'The list above keeps to case, preposition, suffix, order, and the plain kind. In terms of roles, giving takes a giver, a recipient and a thing given, and setting up takes someone who sets up, a thing set up and a place. s:ꜥḥꜥ and dy.t-ꜥḥꜥ can be decomposed as CAUSE and then BECOME standing. A dy followed by another verb can also be decomposed as CAUSE. In a Larson shell, the dative and n =f sit in the specifier of a low shell. That is talk of roles and of decomposition. It is not a description of the spelling. It is not part of the definition of the layers until it is approved.') + '</p></div>'
    return (
        '<p class="tag">' + bi('五つの枠・2026年12月2日', 'Five frames · 2 Dec 2026') + '</p>'
        + '<h1>' + bi('布告の述語の枠', 'Predicate frames of the decree') + '</h1>'
        + '<p class="lede">' + bi(
            '布告に繰り返す五つの枠を、節にある綴りから書く。決める、敬う、立てる、与える、王と神への人、である。各例について、参加するものが格か前置詞か接尾のどれで書いてあるか、順、平たい出来事の種類を書く。種類は、移動、使役、状態の変化、続く行い、決める、である。役割と、CAUSE や BECOME への分解と、ラーソンの殻は、下の並行の枠だけに置く。',
            'Five frames that recur in the decree, written from the spelling in the sections: resolving, honouring, setting up, giving, and the person for the king and the gods. For each instance: whether the participant is written by a case, a preposition or a suffix, the order, and the event in plain words. The kinds are transfer, causation, change of state, a continuing activity, and a resolution. Roles, a split into CAUSE or BECOME, and a Larson shell stay in the Parallel box below.')
        + '</p>'
        + '<p>' + bi(
            '数の単位は、一つの文字の、一つの節にある一つの動詞である。王と神への人だけは、その人を書く与格か、前置詞 n と接尾である。§37 の dy.t ḫpr は六つ、§43 の dy.t ḫꜥ は二つ、§56 のデモティックの dy.t は二つ、§36 の与格 αὐτῶι は二つとして数える。デモティックの文がない節は、デモティックの数に入れない。',
            'The unit is one verb, in one script, in one section. The person for the king and the gods is counted instead as a dative, or as the preposition n plus a suffix. dy.t ḫpr in §37 counts as six, dy.t ḫꜥ in §43 as two, the Demotic dy.t in §56 as two, and the dative αὐτῶι in §36 as two. A section with no Demotic sentence is left out of the Demotic count.')
        + '</p>'
        + blocks
        + '<p>' + bi(
            '使役の書き分けは<a href="/causatives">使役</a>にある。各節のページは <a href="/lexical">語の意味</a> から入る。',
            'The causatives are divided on <a href="/causatives">Causatives</a>. The section pages are reached from <a href="/lexical">Lexical semantics</a>.')
        + '</p>'
    )
