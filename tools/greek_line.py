"""Greek word line, phrase note and clause note for every section with an OGIS clause.

The word line is the opening of that section's OGIS 90 text. The gloss under
each word names case, number, tense, voice and mood where the spelling has
them. Smyth is paraphrased for the Greek spelling. That citation is not
marked HYPOTHESIS.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SMYTH = 'Herbert Weir Smyth, <cite>Greek Grammar</cite>'

# How many opening tokens to gloss, and the gloss of each, in order.
TAKE = {
    'section-25': ['ART.ACC.PL.M', 'PTCL', 'PTCP.AOR.MID.ACC.PL.M', 'ART.GEN.PL', 'PTCP.AOR.ACT.GEN.PL'],
    'section-26': ['AOR.IND.ACT.3SG', 'PTCL', 'CONJ', 'ART.NOM.ACC.PL.N', 'REST'],
    'sections-28-30': ['ART.DAT.SG.M', 'PTCL', 'N.DAT.SG', 'CONJ', 'ART.DAT.SG.M', 'N.DAT.SG'],
    'section-32': ['CONJ', 'ART.NOM.ACC.SG.N', 'N.NOM.ACC.SG.N', 'N.DAT.PL.N', 'ADJ.DAT.PL', 'AOR.IND.ACT.3SG'],
    'section-34': ['CONJ', 'N.NOM.ACC.PL.N', 'CONJ', 'N.ACC.PL.M', 'CONJ', 'N.ACC.PL.M', 'AOR.IND.MID.3SG'],
    'section-36': ['PREP', 'REL.GEN.PL', 'PF.IND.ACT.3PL', 'PRON.DAT.SG', 'ART.NOM.PL.M', 'N.NOM.PL.M'],
    'section-37': ['ADJ.DAT.SG.F', 'N.DAT.SG.F', 'AOR.IND.ACT.3SG', 'ART.DAT.PL.M', 'N.DAT.PL.M'],
    'section-38': ['AOR.INF.ACT', 'PTCL', 'ART.GEN.SG.M', 'ADJ.GEN.SG.M', 'N.GEN.SG.M'],
    'section-39': ['CONJ', 'ART.ACC.PL.M', 'N.ACC.PL.M', 'PRS.INF.ACT', 'ART.ACC.PL.F', 'N.ACC.PL.F'],
    'section-40': ['CONJ', 'PRS.INF.ACT', 'PRON.DAT.PL', 'ADJ.ACC.SG.M', 'N.ACC.SG.M'],
    'section-41': ['AOR.INF.MID', 'PTCL', 'N.DAT.SG.M', 'N.DAT.SG.M', 'N.DAT.SG.M'],
    'section-42': ['CONJ', 'AOR.INF.ACT', 'PREP', 'ART.DAT.PL.N', 'N.DAT.PL.N'],
    'section-43': ['CONJ', 'PREP', 'ART.DAT.PL.F', 'ADJ.DAT.PL.F', 'N.DAT.PL.F'],
    'section-44': ['CONJ', 'PTCL', 'ADJ.NOM.SG', 'PRS.SBJV.MID.3SG'],
    'section-45': ['CONJ', 'PREP', 'PRON.DAT.SG', 'AOR.SBJV.PASS.3SG', 'ART.NOM.ACC.PL.N', 'PTCP.PRS.MID.PASS.NOM.ACC.PL.N'],
    'section-46': ['AOR.INF.ACT', 'PTCL', 'CONJ', 'PREP', 'ART.GEN.SG'],
    'section-47': ['CONJ', 'PRS.IND.MID.3SG', 'ART.GEN.SG.M', 'N.GEN.SG.M', 'ART.GEN.SG.M', 'ADJ.ACC.SG'],
    'section-48': ['CONJ', 'CONJ', 'ART.ACC.SG.F', 'N.ACC.SG.F', 'ART.GEN.SG'],
    'section-49': ['ADV', 'PTCL', 'CONJ', 'ART.ACC.SG.F', 'ADJ.ACC.SG.F'],
    'section-50': ['CONJ', 'PRS.INF.ACT', 'PREP', 'PRON.DAT.PL', 'N.ACC.PL.F'],
    'section-51': ['ART.ACC.PL.F', 'PTCL', 'PTCP.PRS.MID.PASS.ACC.PL.F', 'N.ACC.PL.F', 'ART.DAT.PL'],
    'section-52': ['PRS.INF.ACT', 'PTCL', 'N.ACC.SG.F', 'CONJ', 'N.ACC.SG.F'],
    'section-53': ['PRS.INF.MID.PASS', 'PTCL', 'ART.ACC.PL.M', 'N.ACC.PL.M', 'ART.GEN.PL'],
    'sections-54-55': ['CONJ', 'AOR.INF.ACT', 'PREP', 'ADJ.ACC.PL.M', 'ART.ACC.PL.M', 'N.ACC.PL.M'],
    'section-56': ['PRS.INF.ACT', 'PTCL', 'CONJ', 'ART.DAT.PL.M', 'ADJ.DAT.PL', 'N.DAT.PL.M'],
    'section-57': ['CONJ', 'ADJ.NOM.ACC.SG.N', 'PRS.SBJV.MID.3SG', 'CONJ', 'ART.NOM.PL.M'],
    'section-58': ['ART.NOM.ACC.SG.N', 'PTCL', 'N.NOM.ACC.SG.N', 'PRON.NOM.ACC.SG.N', 'AOR.INF.ACT'],
}

# Spans in OGIS lines 1–26: start index, glosses.
OPENING_SPANS = [
    (0, ['PTCP.PRS.ACT.GEN.SG.M', 'ART.GEN.SG.M', 'ADJ.GEN.SG.M', 'CONJ', 'PTCP.AOR.ACT.GEN.SG.M', 'ART.ACC.SG.F', 'N.ACC.SG.F']),
    (71, ['N.GEN.SG.M', 'ADJ.GEN.SG.M', 'PTCP.PF.MID.PASS.GEN.SG.M']),
    (77, ['N.GEN.SG.N', 'ADJ.GEN.SG.N']),
    (119, ['N.GEN.SG.M', 'ADJ.GEN.SG.M', 'N.DAT.SG.F']),
    (122, ['N.GEN.PL.M', 'PTCL', 'NAME', 'ADJ.DAT.SG.F']),
    (126, ['N.NOM.SG.N', 'ART.NOM.PL.M', 'N.NOM.PL.M']),
    (195, ['AOR.IND.ACT.3PL', 'CONJ', 'N.NOM.SG.M', 'N.NOM.SG.M']),
]

CASES = ('NOM.ACC', 'NOM', 'GEN', 'DAT', 'ACC', 'VOC')
TENSES = ('PRS', 'AOR', 'PF', 'FUT')
VOICES = ('MID.PASS', 'ACT', 'MID', 'PASS')
MOODS = ('IND', 'SBJV', 'OPT', 'IMP', 'INF', 'PTCP')
CASE_JA = {'NOM': '主格', 'GEN': '属格', 'DAT': '与格', 'ACC': '対格', 'VOC': '呼格', 'NOM.ACC': '主格と対格が同じ綴り'}
CASE_EN = {'NOM': 'nominative', 'GEN': 'genitive', 'DAT': 'dative', 'ACC': 'accusative', 'VOC': 'vocative', 'NOM.ACC': 'nominative and accusative in the same spelling'}
TENSE_JA = {'PRS': '現在', 'AOR': 'アオリスト', 'PF': '完了', 'FUT': '未来'}
TENSE_EN = {'PRS': 'present', 'AOR': 'aorist', 'PF': 'perfect', 'FUT': 'future'}
VOICE_JA = {'ACT': '能動', 'MID': '中動', 'PASS': '受動', 'MID.PASS': '中動と受動が同じ綴り'}
VOICE_EN = {'ACT': 'active', 'MID': 'middle', 'PASS': 'passive', 'MID.PASS': 'middle and passive in the same spelling'}
MOOD_JA = {'IND': '直説法', 'SBJV': '接続法', 'OPT': '希求法', 'IMP': '命令法', 'INF': '不定詞', 'PTCP': '分詞'}
MOOD_EN = {'IND': 'indicative', 'SBJV': 'subjunctive', 'OPT': 'optative', 'IMP': 'imperative', 'INF': 'infinitive', 'PTCP': 'participle'}


def tokenize(text):
    text = (text or '').replace('·', ' ').replace('·', ' ')
    out = []
    for part in text.split():
        part = part.strip('.,;:')
        if part:
            out.append(part)
    return out


def load():
    return json.loads((ROOT / 'data/rosetta/greek-map.json').read_text(encoding='utf8'))


def section_map(data=None):
    data = data or load()
    return {s['section']: s for s in data['sections']}


def opening_tokens(data=None):
    """Lines 1–26, in order."""
    data = data or load()
    out = []
    for ln in data['lines']:
        if 1 <= ln['n'] <= 26:
            out.extend(tokenize(ln['text']))
    return out


def _bits(gloss):
    parts = gloss.split('.')
    case = None
    if 'NOM' in parts and 'ACC' in parts:
        case = 'NOM.ACC'
    else:
        for name in ('NOM', 'GEN', 'DAT', 'ACC', 'VOC'):
            if name in parts:
                case = name
                break
    number = 'SG' if 'SG' in parts else ('PL' if 'PL' in parts else None)
    tense = next((t for t in TENSES if t in parts), None)
    voice = None
    if 'MID' in parts and 'PASS' in parts:
        voice = 'MID.PASS'
    else:
        for name in ('ACT', 'MID', 'PASS'):
            if name in parts:
                voice = name
                break
    mood = next((m for m in MOODS if m in parts), None)
    return case, number, tense, voice, mood


def pairs_for(sec, data=None):
    data = data or load()
    sec_row = section_map(data)[sec]
    toks = tokenize(sec_row.get('text') or '')
    glosses = TAKE[sec]
    if len(toks) < len(glosses):
        raise RuntimeError(f'{sec}: clause shorter than the gloss line')
    return list(zip(toks[:len(glosses)], glosses)), sec_row.get('text') or ''


def opening_pairs(data=None):
    toks = opening_tokens(data)
    rows = []
    for start, glosses in OPENING_SPANS:
        chunk = toks[start:start + len(glosses)]
        if len(chunk) != len(glosses):
            raise RuntimeError(f'opening span {start} is short')
        rows.append(list(zip(chunk, glosses)))
    return rows


def _format(pairs):
    tokens = [t for t, _g in pairs]
    glosses = [g for _t, g in pairs]
    widths = [max(len(t), len(g)) for t, g in zip(tokens, glosses)]
    top = '  '.join(t.ljust(w) for t, w in zip(tokens, widths)).rstrip()
    bot = '  '.join(g.ljust(w) for g, w in zip(glosses, widths)).rstrip()
    return top + '\n' + bot


def _restore(text):
    ja, en = [], []
    if '[' in text:
        ja.append('角括弧の中の文字は、版が補った文字である。')
        en.append('Letters inside square brackets are restored by the edition.')
    if '<' in text:
        ja.append('山括弧の中の文字は、版が補った文字である。')
        en.append('Letters inside angle brackets are supplied by the edition.')
    if '{' in text:
        ja.append('波括弧の中の文字は、版が除く印を付けた文字である。')
        en.append('Letters inside curly brackets are marked by the edition as not read.')
    return ''.join(ja), ' '.join(en)


def _notes(bi, pairs, full_text):
    cases, numbers = [], []
    tenses, voices, moods = [], [], []
    has_art = False
    has_nom = False
    for _tok, gloss in pairs:
        case, number, tense, voice, mood = _bits(gloss)
        if case and case not in cases:
            cases.append(case)
        if number and number not in numbers:
            numbers.append(number)
        if tense and tense not in tenses:
            tenses.append(tense)
        if voice and voice not in voices:
            voices.append(voice)
        if mood and mood not in moods:
            moods.append(mood)
        if gloss.startswith('ART'):
            has_art = True
        if gloss.startswith('N.') or gloss.startswith('ADJ.') or 'PTCP' in gloss.split('.'):
            has_nom = True
    tokens = [html.escape(t) for t, _g in pairs]
    arts, noms = [], []
    for _tok, gloss in pairs:
        case, number, _t, _v, mood = _bits(gloss)
        if gloss.startswith('ART') and case and number:
            arts.append((case, number))
        if (gloss.startswith('N.') or gloss.startswith('ADJ.') or mood == 'PTCP') and case and number:
            noms.append((case, number))
    shared = sorted(set(arts) & set(noms))
    rja, ren = _restore(full_text)
    pja = '句は、語の行の格と数だけを書く。'
    pen = 'The phrase note writes only the case and the number on the word line.'
    if cases:
        pja += '格は' + '、'.join(CASE_JA[c] for c in cases) + 'である。'
        pen += ' Case: ' + ', '.join(CASE_EN[c] for c in cases) + '.'
    if numbers:
        pja += '数は' + ('単数' if numbers == ['SG'] else '複数' if numbers == ['PL'] else '単数と複数') + 'である。'
        pen += ' Number: ' + ('singular' if numbers == ['SG'] else 'plural' if numbers == ['PL'] else 'singular and plural') + '.'
    if shared:
        pja += '冠詞と、同じ格・数の語が行にある。' + SMYTH + ' は、冠詞が名詞と性・数・格で揃う、と扱う。この行はギリシア語であり、その記述をこの綴りに当てる。'
        pen += ' An article and a word of the same case and number are on the line. ' + SMYTH + ' treats the article as agreeing with its noun in gender, number and case. This line is Greek, and that description is applied to this spelling.'
    pja += rja
    pen += (' ' + ren) if ren else ''
    cja = 'clause は、語の行の順と、動詞の形だけを書く。順は ' + '、'.join(tokens) + ' である。'
    cen = 'The clause note writes only the order of the word line and the shape of the verb. The order is ' + ', '.join(tokens) + '.'
    verb_ja, verb_en = [], []
    for tok, gloss in pairs:
        _case, _number, tense, voice, mood = _bits(gloss)
        if not mood:
            continue
        names_ja = [table[x] for table, x in ((TENSE_JA, tense), (VOICE_JA, voice), (MOOD_JA, mood)) if x]
        names_en = [table[x] for table, x in ((TENSE_EN, tense), (VOICE_EN, voice), (MOOD_EN, mood)) if x]
        verb_ja.append(html.escape(tok) + ' は' + '・'.join(names_ja))
        verb_en.append(html.escape(tok) + ' is ' + ', '.join(names_en))
    if verb_ja:
        cja += '。'.join(verb_ja) + 'である。'
        cen += ' ' + '. '.join(verb_en) + '.'
        cja += SMYTH + ' は、これらの名を時制・態・法に使う。この行はギリシア語であり、その名をこの綴りに当てる。'
        cen += ' ' + SMYTH + ' uses these names for tense, voice and mood. This line is Greek, and those names are applied to this spelling.'
    if 'INF' in moods:
        cja += '不定詞がある。' + SMYTH + ' は不定詞を法として扱う。'
        cen += ' There is an infinitive. ' + SMYTH + ' treats the infinitive as a mood.'
    if 'PTCP' in moods:
        cja += '分詞がある。' + SMYTH + ' は、分詞が名詞と性・数・格で揃う、と扱う。'
        cen += ' There is a participle. ' + SMYTH + ' treats the participle as agreeing with a noun in gender, number and case.'
    if 'SBJV' in moods and 'ὅπως' in tokens:
        cja += 'ὅπως と接続法が同じ行にある。' + SMYTH + ' は、ὅπως と接続法を目的の clause の形として扱う。'
        cen += ' ὅπως and a subjunctive are on the same line. ' + SMYTH + ' treats ὅπως with the subjunctive as the shape of a purpose clause.'
    return bi(pja, pen), bi(cja, cen)


def _pre(pairs):
    return '<pre class="mono greek-gloss">' + html.escape(_format(pairs)) + '</pre>'


def section_html(bi, sec, data=None):
    data = data or load()
    row = section_map(data).get(sec) or {}
    if not row.get('text') or sec not in TAKE:
        return ''
    pairs, text = pairs_for(sec, data)
    phrase, clause = _notes(bi, pairs, text)
    return (
        '<div class="greek-study">'
        + '<h3>' + bi('語の層', 'Word level') + '</h3>'
        + '<p>' + bi(
            '語の行は、この節の OGIS 90 の始まりである。下の行はライプツィヒのグロスで、格・数・時制・態・法を、綴りが分けているところだけ書く。節全体の訳ではない。',
            'The word line is the opening of this section’s OGIS 90 text. The line under it is a Leipzig gloss. It writes case, number, tense, voice and mood only where the spelling separates them. It is not a translation of the whole clause.')
        + '</p>'
        + _pre(pairs)
        + '<h3>' + bi('句の層', 'Phrase level') + '</h3>'
        + '<p>' + phrase + '</p>'
        + '<h3>' + bi('clause の層', 'Clause level') + '</h3>'
        + '<p>' + clause + '</p>'
        + '</div>'
    )


def opening_html(bi, data=None):
    data = data or load()
    rows = opening_pairs(data)
    lines = ' '.join(ln['text'] for ln in data['lines'] if 1 <= ln['n'] <= 26)
    blocks = ''
    titles = [
        ('称号の始まり', 'The start of the titulary'),
        ('称号の名', 'The name in the titulary'),
        ('年', 'The year'),
        ('月と日', 'The month and the day'),
        ('エジプトの日', 'The Egyptian day'),
        ('布告と主語', 'The decree and its subject'),
        ('定動詞', 'The finite verb'),
    ]
    for (ja, en), pairs in zip(titles, rows):
        phrase, clause = _notes(bi, pairs, lines)
        blocks += ('<h3>' + bi(ja, en) + '</h3>' + _pre(pairs)
                   + '<h3>' + bi('句の層', 'Phrase level') + '</h3><p>' + phrase + '</p>'
                   + '<h3>' + bi('clause の層', 'Clause level') + '</h3><p>' + clause + '</p>')
    # The genitive absolute is the clause name for the titulary, from the two genitive participles and the genitive name.
    blocks += '<p>' + bi(
        '称号の分詞 βασιλεύοντος と παραλαβόντος は属格で、名 Πτολεμαίου も属格である。' + SMYTH + ' は、属格の分詞が属格の名詞を主語に取る形を、属格独立と呼ぶ。ここはその格の並びである。日付は ἔτους と μηνὸς が属格、τετράδι と ὀκτωκαιδεκάτηι が与格である。そのあと ψήφισμα は主格、οἱ ἀρχιερεῖς は主格の複数、εἶπαν はアオリスト直説法能動の三人称複数である。ἐπειδὴ のあと βασιλεὺς Πτολεμαῖος は主格である。',
        'The titulary participles βασιλεύοντος and παραλαβόντος are genitive, and the name Πτολεμαίου is genitive too. ' + SMYTH + ' calls a genitive participle with a genitive noun as its subject a genitive absolute. This is that run of cases. In the date, ἔτους and μηνὸς are genitive, and τετράδι and ὀκτωκαιδεκάτηι are dative. After that, ψήφισμα is nominative, οἱ ἀρχιερεῖς is a nominative plural, and εἶπαν is the aorist indicative active, third person plural. After ἐπειδὴ, βασιλεὺς Πτολεμαῖος is nominative.') + '</p>'
    return f'''
<p class="meta"><a href="/read/section-25">§25</a></p>
<h1>{bi("冒頭、1–26行", "The opening, lines 1–26")}</h1>
<p>{bi(
 "ヒエログリフは、この範囲では石の上が欠けている。ここに書くのは OGIS 90 の1–26行である。パブリックドメイン。語の行は、その本文の始まり、称号の名、日付、布告の定動詞である。括弧の中は版の補いである。記号の並びは clause の順ではない。",
 "The hieroglyphs of this stretch are lost from the top of the stone. What is written here is OGIS 90, lines 1–26. Public domain. The word lines are the opening of that text, the name in the titulary, the date, and the finite verb of the decree. Letters inside brackets are the edition’s. The order of the signs is not the order of a clause.")}</p>
<div class="greek-study">
<h2>{bi("語の層", "Word level")}</h2>
{blocks}
</div>
<div class="flag spec"><h3>{bi("並行（グラントの承認待ち）", "Parallel (for Grant to approve)")}</h3><p>{bi(
 "上の記述は、ギリシア語の格の並びである。欠けたヒエログリフの日付や称号と、この属格独立を一つの clause として読むことは、このページの外である。承認されるまで、層の定義には入れない。",
 "The description above is the run of Greek cases. Reading the lost hieroglyphic date or titulary and this genitive absolute as one clause stands outside this page. It is not part of the definition of the layers until it is approved.")}</p></div>
'''
