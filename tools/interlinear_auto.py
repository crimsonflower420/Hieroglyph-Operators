"""Greek glosses for the sections that are not in the hand list.

The grammatical tag is read off the alignment gloss and rewritten in the same
order as the five hand-glossed sections. A word the alignment does not reach
is labelled from the form. The letters of a morpheme cut are the letters of
the form.
"""
from __future__ import annotations

import re
import unicodedata

import interlinear as IL

CASES = ('NOM', 'GEN', 'DAT', 'ACC', 'VOC')
NUMS = ('SG', 'PL', 'DU')
GENDERS = ('M', 'F', 'N')
TENSES = ('PRS', 'IPRF', 'IMPF', 'FUT', 'AOR', 'PF', 'PRF', 'PLUP')
VOICES = ('MID.PASS', 'ACT', 'MID', 'PASS')
MOODS = ('IND', 'SBJV', 'OPT', 'IMP', 'INF', 'PTCP')
PREP_NAMES = {
    'ALL', 'INESS', 'ELAT', 'INFR', 'DIR.INFR', 'PERL', 'SUBST', 'PREP',
}

# Endings, accent-stripped, longest first. A cut is made only when two letters remain.
_ENDS = tuple(e.replace('ς', 'σ') for e in (
    'ομενων', 'ομενοις', 'ομεναις', 'ομενος', 'ομενη', 'ομενον', 'ομενοι', 'ομεναι', 'ομενα',
    'σαντος', 'σαντι', 'σαντα', 'σαντες', 'σαντων',
    'μενος', 'μενη', 'μενον', 'μενοι', 'μεναι', 'μενα', 'μενων',
    'θηναι', 'σθαι', 'ειν', 'σαι', 'ναι',
    'οις', 'αις', 'ους', 'ας', 'ων', 'ου', 'ης', 'ηι', 'ος', 'ον', 'ην', 'αν',
    'αι', 'οι',     'ει', 'α', 'η', 'ι',
))

# Forms the alignment word list does not reach, keyed by accent-stripped letters.
TAIL = {
    'απελυσεν': 'AOR.IND.ACT.3SG',
    'ιερα': 'N.ACC.PL.N',
    'αποτεταγμενης': 'PTCP.PF.PASS.GEN.SG.F',
    'αρταβης': 'N.GEN.SG.F',
    'αρουραι': 'N.DAT.SG.F',
    'ιερας': 'ADJ.GEN.SG.F',
    'γης': 'N.GEN.SG.F',
    'αμπελιτιδος': 'ADJ.GEN.SG.F',
    'ομοιως': 'ADV',
    'κεραμιον': 'N.ACC.SG.N',
    'τιμια': 'ADJ.ACC.PL.N',
    'ιερων': 'N.GEN.PL.N',
    'αιγυπτου': 'NAME.GEN.SG.F',
    'διατετηρηκεν': 'PF.IND.ACT.3SG',
    'χωρας': 'N.GEN.SG.F',
    'ακολουθως': 'ADV',
    'νομοις': 'N.DAT.PL.M',
    'προσπυνθανομενος': 'PTCP.PRS.MID.NOM.SG.M',
    'τιμιωτατα': 'ADJ.SUP.ACC.PL.N',
    'ανανεουτο': 'IMPF.IND.MID.3SG',
    'εαυτου': 'PRON.GEN.SG.M',
    'βασιλειας': 'N.GEN.SG.F',
    'ως': 'CONJ',
    'καθηκει': 'PRS.IND.ACT.3SG',
    'εγ': 'PREP',
    'εωσ': 'PREP',
    'τρισ': 'ADV',
    'εσται': 'FUT.IND.MID.3SG',
    'καλουμενη': 'PTCP.PRS.MID.PASS.NOM.SG.F',
    'ην': 'REL.ACC.SG.F',
    'πασιν': 'ADJ.DAT.PL',
    'εισιν': 'PRS.IND.ACT.3PL',
    'αυτοισ': 'PRON.DAT.PL',
    'αυτου': 'PRON.GEN.SG',
    'εφ': 'PREP',
    'παρ': 'PREP',
    'ιερεισ': 'N.NOM.PL.M',
    'εστιν': 'PRS.IND.ACT.3SG',
    'τουτο': 'PRON.NOM.ACC.SG.N',
    'κρεισσον': 'ADJ.ACC.SG.N',
    'ταυτασ': 'PRON.ACC.PL.F',
}


def bare(text):
    text = unicodedata.normalize('NFD', text or '')
    text = ''.join(ch for ch in text if unicodedata.category(ch) != 'Mn')
    text = IL.letters(text).casefold().replace('ς', 'σ')
    return text


def _closed(form):
    b = bare(form)
    table = {
        'ο': 'ART.NOM.SG.M', 'η': 'ART.NOM.SG.F', 'το': 'ART.NOM.ACC.SG.N',
        'του': 'ART.GEN.SG', 'της': 'ART.GEN.SG.F', 'των': 'ART.GEN.PL',
        'τω': 'ART.DAT.SG', 'τωι': 'ART.DAT.SG', 'τη': 'ART.DAT.SG.F', 'τηι': 'ART.DAT.SG.F',
        'τοις': 'ART.DAT.PL.M', 'ταις': 'ART.DAT.PL.F', 'τον': 'ART.ACC.SG.M',
        'την': 'ART.ACC.SG.F', 'τους': 'ART.ACC.PL.M', 'τας': 'ART.ACC.PL.F',
        'οι': 'ART.NOM.PL.M', 'αι': 'ART.NOM.PL.F', 'τα': 'ART.NOM.ACC.PL.N',
        'και': 'CONJ', 'δε': 'PTCL', 'τε': 'PTCL', 'μεν': 'PTCL', 'γαρ': 'PTCL',
        'αλλα': 'CONJ',
        'εν': 'PREP', 'εις': 'PREP', 'εκ': 'PREP', 'εγ': 'PREP', 'προς': 'PREP',
        'δια': 'PREP', 'μετα': 'PREP', 'κατα': 'PREP', 'παρα': 'PREP', 'περι': 'PREP',
        'υπερ': 'PREP', 'υπο': 'PREP', 'απο': 'PREP', 'επι': 'PREP', 'προ': 'PREP',
        'αντι': 'PREP', 'συν': 'PREP', 'ως': 'CONJ', 'οπως': 'CONJ', 'οτι': 'CONJ',
        'ουκ': 'NEG', 'ου': 'NEG', 'μη': 'NEG', 'δεκα': 'NUM', 'δυο': 'NUM', 'πεντε': 'NUM',
        'διοτι': 'CONJ', 'καθα': 'CONJ', 'καθαπερ': 'CONJ', 'νυν': 'ADV',
    }
    # η is both article and conjunction. The article is ἡ, the conjunction ἤ.
    raw = bare(form)
    if form.startswith('ἤ') or 'ἤ' in form:
        return 'CONJ'
    if form.startswith('ἡ') or form.startswith('ἥ'):
        return 'ART.NOM.SG.F' if not form.startswith('ἥ') else 'REL.NOM.SG.F'
    table = {k.replace('ς', 'σ'): v for k, v in table.items()}
    return table.get(b)


def _bits(gloss):
    return [p for p in re.split(r'[.\-=]', gloss) if p]


def _pick(bits, choices):
    for choice in choices:
        if choice in bits:
            return choice
    return ''


def _art(gloss):
    bits = _bits(gloss)
    gender = _pick(bits, GENDERS)
    case = 'NOM.ACC' if 'NOM' in bits and 'ACC' in bits else _pick(bits, CASES)
    num = _pick(bits, NUMS)
    out = ['ART']
    if case:
        out.append(case)
    if num:
        out.append(num)
    if gender:
        out.append(gender)
    return '.'.join(out)


def _pron(gloss):
    bits = _bits(gloss)
    person = '3'
    num = 'SG' if 'SG' in bits else ('PL' if 'PL' in bits else '')
    case = _pick(bits, CASES)
    # 3SG.DAT has no separate SG bit if written 3SG
    if '3SG' in bits or '3SG' in gloss:
        num = 'SG'
    if '3PL' in bits or '3PL' in gloss:
        num = 'PL'
    out = ['PRON']
    if case:
        out.append(case)
    if num:
        out.append(num)
    return '.'.join(out)


def _verb(gloss):
    bits = _bits(gloss.replace('PRF', 'PF').replace('M/P', 'MID'))
    tense = _pick(bits, ('PF', 'AOR', 'FUT', 'PRS', 'IMPF', 'IPRF', 'PLUP'))
    if tense == 'IPRF':
        tense = 'IMPF'
    mood = _pick(bits, MOODS)
    voice = 'MID.PASS' if 'MID' in bits and 'PASS' in bits else _pick(bits, ('ACT', 'MID', 'PASS'))
    person = ''
    for bit in bits:
        if re.fullmatch(r'[123](SG|PL|DU)', bit):
            person = bit
    case = 'NOM.ACC' if 'NOM' in bits and 'ACC' in bits else _pick(bits, CASES)
    num = _pick(bits, NUMS)
    gender = _pick(bits, GENDERS)
    if mood == 'INF':
        return '.'.join(p for p in (tense, 'INF', voice) if p)
    if mood == 'PTCP' or 'PTCP' in bits:
        return '.'.join(p for p in ('PTCP', tense, voice, case, num, gender) if p)
    return '.'.join(p for p in (tense, mood or 'IND', voice, person) if p)


ADJECTIVES = {
    'other', 'all', 'each', 'royal', 'small', 'many', 'sacred', 'good', 'similar',
    'great', 'golden', 'same', 'fine', 'abundant', 'whole', 'conspicuous', 'own',
    'beneficent', 'divine', 'every', 'customary', 'eternal=life', 'held_in_esteem',
}


def _nominal(gloss, form):
    bits = _bits(gloss)
    gender = ''
    m = re.search(r'\(([MFN])\)', gloss)
    if m:
        gender = m.group(1)
    else:
        gender = _pick(bits, GENDERS)
    case = 'NOM.ACC' if 'NOM' in bits and 'ACC' in bits else _pick(bits, CASES)
    num = _pick(bits, NUMS)
    stem = re.split(r'[-=]', gloss)[0].strip().lower()
    if m:
        kind = 'N'
    elif form and form[:1].isupper():
        kind = 'NAME'
    elif stem in ADJECTIVES or 'SUP' in bits:
        kind = 'ADJ'
    else:
        kind = 'N'
    if kind == 'ADJ' and ('SUP' in bits or 'ωτατ' in bare(form)):
        kind = 'ADJ.SUP'
    if case == 'DAT' and num == 'SG' and bare(form).endswith(('οισ', 'αισ')):
        num = 'PL'
    return '.'.join(p for p in (kind, case, num, gender) if p)


def normalize(gloss, form):
    g = (gloss or '').strip()
    g = re.sub(r'\]\(http.*', '', g)
    g = g.replace(':CONJ', '')
    if not g or g in PREP_NAMES or g.startswith('instead'):
        return _closed(form) or ('PREP' if g else '')
    if ':' in g:
        right = g.split(':')[-1]
        if any(mark in right for mark in ('IND', 'INF', 'PTCP', 'SBJV', 'IMP')):
            g = right
    g = g.replace('PRF', 'PF')
    if g in ('CONJ', 'PTCL', 'ADV'):
        return g
    if g.startswith('REL'):
        return g.replace('-', '.')
    if g.startswith('DEF'):
        return _art(g)
    if g.startswith('3'):
        return _pron(g)
    if any(mark in g for mark in ('IND', 'INF', 'PTCP', 'SBJV', 'IMP', 'PRF', 'PF')):
        return _verb(g)
    if '-' in g or '(' in g:
        return _nominal(g, form)
    return _closed(form) or ''


def glosses_for(section, tokens, align_words):
    """One house tag per OGIS token. Empty only when nothing attested remains."""
    usable = [w for w in align_words if bare(w.get('translit') or '')]
    i = 0
    out = []
    for n, tok in enumerate(tokens):
        want = bare(tok['form'])
        if not want:
            out.append('LACUNA')
            continue
        acc = ''
        chosen = []
        j = i
        while j < len(usable) and len(acc) < len(want):
            acc += bare(usable[j].get('translit') or '')
            chosen.append((usable[j].get('gloss') or '').strip())
            j += 1
        gloss = ''
        if acc == want and chosen:
            gloss = normalize(next((g for g in chosen if g), ''), tok['form'])
            i = j
        elif i < len(usable) and n + 1 < len(tokens) and i + 1 < len(usable) and bare(tokens[n + 1]['form']) == bare(usable[i + 1].get('translit') or ''):
            # One recorded word differs by a single letter, and the next word agrees.
            gloss = normalize((usable[i].get('gloss') or '').strip(), tok['form'])
            i += 1
        if not gloss:
            tail = {k.replace('ς', 'σ'): v for k, v in TAIL.items()}
            gloss = tail.get(want) or _closed(tok['form']) or ''
        out.append(gloss)
    return out


def segment(form, gloss):
    if gloss.startswith(('ART', 'PREP', 'CONJ', 'PTCL', 'REL', 'PRON')):
        return form
    bare_letters = []
    index = []
    for i, ch in enumerate(form):
        name = unicodedata.name(ch, '')
        if name.startswith('GREEK') and unicodedata.category(ch).startswith('L'):
            base = unicodedata.normalize('NFD', ch)
            base = ''.join(c for c in base if unicodedata.category(c) != 'Mn')
            bare_letters.append(base.casefold().replace('ς', 'σ'))
            index.append(i)
    b = ''.join(bare_letters)
    for end in _ENDS:
        if b.endswith(end) and len(b) - len(end) >= 2:
            cut = index[len(b) - len(end)]
            return form[:cut] + '-' + form[cut:]
    return form
