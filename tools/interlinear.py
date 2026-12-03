"""Full word-by-word interlinear for the five core sections.

Each token is a word of that script's clause, in order. Hieroglyphic words are
the RSO words. Demotic words are the placed TLA sentence. Greek words are the
OGIS 90 clause, with the edition's line-break hyphens joined and its brackets
kept. A line is drawn only where form-matched, name-matched, or a frame row
pairs two words. The paraphrase is written here. It is not the German
translation and not the alignment paraphrase.
"""
from __future__ import annotations

import functools
import html
import json
import re
import unicodedata
from pathlib import Path

import demotic_count as DC
import page_frames as PF
import quadrat_word_align as QW
import rosetta_layers as LY

ROOT = Path(__file__).resolve().parent.parent
CORE = ('section-37', 'section-38', 'section-43', 'section-45', 'section-47')
# Readable sections, and the damaged sections that still have a clause in one or more scripts.
DAMAGED = (
    'section-25', 'section-26', 'section-32', 'section-33', 'section-34',
    'section-49', 'section-52', 'sections-54-55', 'section-58',
)
ACTIVE = tuple(sorted(set(LY.READABLE) | set(DAMAGED), key=lambda s: s.replace('sections-', 'section-')))
Y = '\ua7bd'
_PUNCT = '.,;:··'


def letters(text):
    out = []
    for ch in text or '':
        name = unicodedata.name(ch, '')
        if name.startswith('GREEK') and unicodedata.category(ch).startswith('L'):
            out.append(ch)
    return ''.join(out)


def stem(text):
    text = (text or '').replace(Y, 'j').replace('ï', 'i').replace('j', 'i')
    text = re.sub(r'[⌈⌉\[\]{}()<>.:={}\-]', '', text)
    return text.lower()


def _load():
    align = json.loads((ROOT / 'data/rosetta/alignment.json').read_text(encoding='utf8'))
    pilot = json.loads((ROOT / 'data/rosetta/pilot-mdc.json').read_text(encoding='utf8'))
    dem = json.loads((ROOT / 'data/rosetta/demotic-map.json').read_text(encoding='utf8'))
    grk = json.loads((ROOT / 'data/rosetta/greek-map.json').read_text(encoding='utf8'))
    ogis = {}
    for line in (ROOT / 'data/rosetta/ogis90.txt').read_text(encoding='utf8').splitlines():
        if '\t' not in line:
            continue
        num, text = line.split('\t', 1)
        if num.strip().isdigit():
            ogis[int(num)] = text
    return align, pilot, dem, grk, ogis


def _walk(text):
    """Edition words. A hyphen at a line break stays inside one word."""
    depth = angle = curly = 0
    buf = []
    tokens = []

    def flush():
        chars = list(buf)
        buf.clear()
        while chars and chars[0][0] in _PUNCT:
            chars.pop(0)
        while chars and chars[-1][0] in _PUNCT:
            chars.pop()
        if chars:
            tokens.append(chars)

    i = 0
    while i < len(text):
        ch = text[i]
        if ch.isspace():
            flush()
            i += 1
            continue
        if ch == '-':
            rest = text[i + 1:]
            if rest == '' or rest[0].isspace():
                i += 1
                while i < len(text) and text[i].isspace():
                    i += 1
                continue
        if ch in '[⌈':
            depth += 1
            buf.append((ch, 'rest'))
        elif ch in ']⌉':
            buf.append((ch, 'rest'))
            depth = max(0, depth - 1)
        elif ch == '<':
            angle += 1
            buf.append((ch, 'add'))
        elif ch == '>':
            buf.append((ch, 'add'))
            angle = max(0, angle - 1)
        elif ch == '{':
            curly += 1
            buf.append((ch, 'omit'))
        elif ch == '}':
            buf.append((ch, 'omit'))
            curly = max(0, curly - 1)
        else:
            flag = 'rest' if depth else ('add' if angle else ('omit' if curly else ''))
            buf.append((ch, flag))
        i += 1
    flush()
    return tokens


def greek_tokens(section, grk, ogis):
    src = next(s for s in grk['sections'] if s['section'] == section)
    start = src['lineFrom']
    text = ' '.join(ogis[n] for n in range(start, start + 5) if n in ogis)
    words = _walk(text)
    forms = [''.join(ch for ch, _flag in w) for w in words]
    lets = [letters(w) for w in forms]
    target = letters(src['text'])
    for i in range(len(words)):
        acc = ''
        for j in range(i, len(words)):
            acc += lets[j]
            if acc == target:
                out = []
                for w in words[i:j + 1]:
                    form = ''.join(ch for ch, _flag in w)
                    flags = ''.join(flag[:1] for _ch, flag in w)  # r, a, o or empty
                    # flags as a string of codes: r restored, a added, o omitted, . plain
                    code = ''.join({'rest': 'r', 'add': 'a', 'omit': 'o', '': '.'}[flag] for _ch, flag in w)
                    out.append({'form': form, 'mark': code})
                return out
            if len(acc) > len(target) or not target.startswith(acc):
                break
    raise RuntimeError(f'Greek clause of {section} is not a span of OGIS 90')


# Leipzig gloss, one per Greek token, in clause order.
G_GLOSS = {
    'section-37': [
        'ADJ.DAT.SG.F', 'N.DAT.SG.F', 'AOR.IND.ACT.3SG', 'ART.DAT.PL.M', 'N.DAT.PL.M',
        'ART.GEN.PL', 'PREP', 'ART.ACC.SG.F', 'N.ACC.SG.F', 'N.GEN.PL.N',
        'ADJ.GEN.PL', 'ART.ACC.PL.N', 'PTCP.PRS.ACT.ACC.PL.N', 'ADJ.ACC.PL.N', 'ADJ.ACC.PL.N',
        'ART.DAT.SG.M', 'ADJ.DAT.SG.M', 'N.DAT.SG.M', 'NAME.DAT.SG.M', 'PTCP.PF.PASS.DAT.SG.M',
        'PREP', 'ART.GEN.SG.M', 'NAME.GEN', 'N.DAT.SG.M', 'NAME.DAT.SG.M',
        'NAME.DAT.SG.M', 'ADV', 'PTCL', 'CONJ', 'ART.ACC.PL.N',
        'ART.GEN.PL', 'N.GEN.PL.M', 'PRON.GEN.SG.M', 'N.GEN.PL.M', 'NAME.GEN.PL.M',
        'CONJ', 'ART.ACC.PL.N', 'ART.GEN.PL', 'N.GEN.PL.M', 'N.GEN.PL.M',
        'NAME.GEN.PL.M', 'CONJ', 'ART.ACC.PL.N', 'ART.GEN.PL', 'N.GEN.PL.M',
        'NAME.GEN.PL.M', 'CONJ', 'ART.ACC.PL.N', 'ART.GEN.PL', 'N.GEN.PL.M',
        'NAME.GEN.PL.M', 'PRS.INF.ACT', 'ADV',
    ],
    'section-38': [
        'AOR.INF.ACT', 'PTCL', 'ART.GEN.SG.M', 'ADJ.GEN.SG.M', 'N.GEN.SG.M',
        'NAME.GEN.SG.M', 'N.GEN.SG.M', 'NAME.GEN.SG.M', 'NAME.GEN.SG.M', 'N.ACC.SG.F',
        'PREP', 'ADJ.DAT.SG.M', 'N.DAT.SG.N', 'PREP', 'ART.DAT.SG.M',
        'ADJ.SUP.DAT.SG.M', 'N.DAT.SG.M', 'REL.DAT.SG.F', 'FUT.IND.PASS.3SG', 'NAME.GEN.SG.M',
        'ART.GEN.SG.M', 'PTCP.AOR.ACT.GEN.SG.M', 'ART.DAT.SG.F', 'NAME.DAT.SG.F', 'REL.DAT.SG.F',
        'FUT.IND.MID.3SG', 'ART.NOM.SG.M', 'ADJ.SUP.NOM.SG.M', 'N.NOM.SG.M', 'ART.GEN.SG.N',
        'N.GEN.SG.N', 'PTCP.PRS.ACT.NOM.SG.M', 'PRON.DAT.SG.M', 'N.ACC.SG.N', 'ADJ.ACC.SG.N',
        'REL.NOM.ACC.PL.N', 'FUT.IND.MID.3SG', 'PTCP.PF.PASS.NOM.ACC.PL.N', 'ART.ACC.SG.M', 'ART.GEN.PL',
        'ADJ.GEN.PL.M', 'N.ACC.SG.M',
    ],
    'section-43': [
        'CONJ', 'PREP', 'ART.DAT.PL.F', 'ADJ.DAT.PL.F', 'N.DAT.PL.F',
        'PREP', 'REL.DAT.PL.F', 'N.NOM.PL.F', 'ART.GEN.PL', 'N.GEN.PL.M',
        'PRS.IND.MID.3PL', 'CONJ', 'ART.ACC.SG.M', 'ART.GEN.SG.M', 'N.GEN.SG.M',
        'NAME.GEN.SG.M', 'NAME.GEN.SG.M', 'N.ACC.SG.M', 'PRS.INF.ACT',
    ],
    'section-45': [
        'CONJ', 'PREP', 'PRON.DAT.SG', 'AOR.SBJV.PASS.3SG', 'ART.NOM.ACC.PL.N',
        'PTCP.PRS.MID.PASS.NOM.ACC.PL.N', 'ART.DAT.SG.F', 'N.DAT.SG.F', 'ART.GEN.SG.F', 'N.GEN.SG.F',
    ],
    'section-47': [
        'CONJ', 'PRS.IND.ACT.3SG', 'ART.GEN.SG.M', 'N.GEN.SG.M', 'ART.GEN.SG.M',
        'ADJ.ACC.SG', 'PTCP.AOR.ACT.GEN.SG.M', 'ART.ACC.SG.F', 'PTCL', 'ADV',
        'N.ACC.SG.F', 'CONJ', 'ART.ACC.SG.F', 'ADV',
    ],
}

# Morpheme cut. The letters, ignoring the hyphen and the brackets, are the form.
G_SEG = {
    'ἀγαθῆι': 'ἀγαθ-ῆι', 'τύχηι': 'τύχ-ηι', 'ἔδοξεν': 'ἔ-δοξ-εν', 'ἱερεύσι': 'ἱερεύ-σι',
    'χώραν': 'χώρ-αν', 'ἱερῶν': 'ἱερ-ῶν', 'πάντων': 'πάντ-ων', 'ὑπάρχοντα': 'ὑπ-άρχ-οντα',
    'τ[ίμια': 'τ[ίμι-α', 'πάντα]': 'πάντ-α]', 'αἰωνοβίωι': 'αἰωνο-βί-ωι', 'βασιλεῖ': 'βασιλ-εῖ',
    'Πτολεμαίωι': 'Πτολεμαί-ωι', 'ἠγαπημένωι': 'ἠγαπη-μέν-ωι', 'θεῶι': 'θε-ῶι',
    'Ἐπιφανεῖ': 'Ἐπιφαν-εῖ', 'Εὐχαρίστωι': 'Εὐχαρίστ-ωι', 'ὁμοίως': 'ὁμοί-ως',
    'γονέων': 'γον-έων', 'Φιλ<ο>πατόρων': 'Φιλ<ο>-πατόρ-ων', 'προγόνων': 'προ-γόν-ων',
    'Εὐεργ[ετῶν': 'Εὐεργ[ετ-ῶν', 'Ἀδελφῶν': 'Ἀδελφ-ῶν', 'Σωτήρων': 'Σωτήρ-ων',
    'ἐπαύξειν': 'ἐπ-αύξ-ειν', 'μεγάλως': 'μεγάλ-ως', 'στῆσαι': 'στῆ-σαι',
    'αἰωνοβίου': 'αἰωνο-βί-ου', 'βασιλέως': 'βασιλ-έως', 'Πτο<λε>μαίου': 'Πτο<λε>-μαί-ου',
    'θεοῦ': 'θε-οῦ', 'Ἐπιφανοῦς': 'Ἐπιφαν-οῦς', 'Εὐχαρίστου': 'Εὐχαρίστ-ου',
    'εἰκόνα': 'εἰκόν-α', 'ἑκάστωι': 'ἑκάστ-ωι', 'ἱερῶι': 'ἱερ-ῶι',
    'ἐπιφα[νεστάτωι': 'ἐπιφα[νεστ-άτ-ωι', 'τόπωι]': 'τόπ-ωι]',
    'προσονομασθήσεται': 'προσ-ονομασ-θήσ-εται', 'Πτολεμαίου': 'Πτολεμαί-ου',
    'ἐπαμύναντος': 'ἐπ-αμύν-αντ-ος', 'Αἰγύπτωι': 'Αἰγύπτ-ωι',
    'παρεστήξεται': 'παρ-εστήξ-εται', 'κυριώτατος': 'κυρι-ώτατ-ος', 'θεὸς': 'θε-ὸς',
    'ἱεροῦ': 'ἱερ-οῦ', 'διδοὺς': 'διδ-οὺς', 'αὐτῶι': 'αὐτ-ῶι', 'ὅπλον': 'ὅπλ-ον',
    'νικητικόν': 'νικητικ-όν', 'ἔσται': 'ἔσ-ται', 'κατεσκευασμέν[α': 'κατεσκευασ-μέν-[α',
    'Αἰγυπτίων]': 'Αἰγυπτί-ων]', 'τρόπον': 'τρόπ-ον', 'μεγάλαις': 'μεγάλ-αις',
    'πανηγύρεσιν': 'πανηγύρ-εσιν', 'ἐξοδεῖαι': 'ἐξ-οδεῖ-αι', 'ναῶν': 'να-ῶν',
    'γίνονται': 'γίν-ονται', 'Εὐ[χαρίστου': 'Εὐ[χαρίστ-ου', 'ναὸν': 'να-ὸν',
    'συνε]ξοδεύειν': 'συν-ε]ξ-οδεύ-ειν', 'συν]τελεσθῆι': 'συν]τελεσ-θῆι',
    'νομιζόμενα': 'νομιζ-όμεν-α', 'παραλήψει': 'παρα-λήψ-ει', 'βασιλείας': 'βασιλεί-ας',
    'ἐστὶν': 'ἐστ-ὶν', 'ἐπιφανῆ': 'ἐπιφαν-ῆ', 'ποιήσαντος': 'ποιή-σαντ-ος',
}

D_GLOSS = {
    'pḥ': 'reach', '=s': '3SG.F', 'n': 'PREP', 'ḥꜣty': 'heart(M)', '(n)': 'PREP',
    'nꜣ': 'DEF.PL', 'wꜥb.w': 'priest(M)\\PL', Y + 'rpy.w': 'temple(M)\\PL',
    'kmy': 'Egypt', 'ḏr': 'limit', '=w': '3PL', 'md.t-pḥ.w': 'thing(F)=reach\\PL',
    'nty': 'REL', 'mtw': 'POSS', 'pr-ꜥꜣ': 'house=great', 'ptlwmyꜣs': 'Ptolemy',
    'ꜥnḫ-ḏ.t': 'live=eternity', 'pꜣ': 'DEF.M.SG', 'nṯr-pr': 'god=come_forth',
    'nty-nꜣ-ꜥn-tꜣy': 'REL=DEF.PL=beautiful=POSS.F',
    '=f-md.t-nfr.t': '3SG.M=thing(F)=good(F)', 'ẖn': 'in',
    Y + 'rm': 'with', 'nṯr.w-mr-' + Y + 't.ṱ=w': 'god\\PL=love=father\\PL',
    Y + '.' + Y + 'r': 'do\\PTCP', 'dy.t': 'give\\INF', 'ḫpr': 'happen',
    '=f': '3SG.M', 'nṯr.w-mnḫ.w': 'god\\PL=beneficent\\PL',
    'nṯr.w-sn.w': 'god\\PL=sibling\\PL', 'nṯr.w-nty-nḥm': 'god\\PL=REL=save',
    Y + 't.ṱ.w': 'father(M)\\PL', 'nꜣy': 'POSS.PL', 'r': 'PREP', 'ꜥy': 'great',
    'dy.t-ꜥḥꜥ': 'give\\INF=stand', 'wꜥ': 'INDF.M', 'twtw': 'statue(M)',
    'nty-nꜣ-ꜥn-tꜣy=f-md.t-nfr.t': 'REL=DEF.PL=beautiful=POSS.F=3SG.M=thing(F)=good(F)',
    'ḏd': 'say', 'nḏ': 'protector(M)', 'bqy': 'Egypt',
    'nty-' + Y + 'w': 'REL=CIRC', 'pꜣy': 'POSS.M', 'wḥm': 'explanation(M)',
    'nḫt.ṱ': 'protect', 'nṯr': 'god(M)', 'tꜣ': 'DEF.F.SG', 'nw.t': 'city(F)',
    Y + 'w': 'CIRC', 'ḫpš': 'sword(M)', 'qny': 'strong', Y + 'rpy': 'temple(M)',
    'sp-2': 'occasion=two', 'mꜣꜥ': 'place(M)', 'wnḥ': 'visible',
    'r-ẖ': 'according_to', 'wp(.t)': 'work(F)',
    'rmṯ-(n-)km(y)': 'person=of=Egypt', 'ḥb.w': 'feast(M)\\PL', 'ꜥy.w': 'great\\PL',
    'ḫꜥ': 'appear', 'nṯr.w': 'god(M)\\PL', 'n.' + Y + 'm': 'in',
    'gꜣ(.t)': 'chapel(F)', 'nṯr-nty-pr': 'god=REL=come_forth',
    'sḫnt': 'crown(F).DU', 'mtre.t': 'middle(F)', 'sḥn.w': 'crown(M)\\PL',
    'ḫꜣꜥ': 'place', 'wꜥ.t': 'INDF.F', 'ꜥrꜥy': 'uraeus(M)', '(wn)': 'be',
    'nbw': 'basket(M)', 'ẖr.r': 'under', 'ḥr': 'on', 'wt': 'papyrus(M)',
    'smḥ': 'left', 'sḥḏ': 'illuminate',     'šmꜥ': 'Upper_Egypt', 'mḥw': 'Lower_Egypt',
    'dy': 'give', 'smꜣ': 'slay', 'st': 'OBJ', 'ḫt': 'property', 'twt': 'gather',
    'ḥ.t-nṯr': 'temple', 'mn-nfr': 'Memphis', '(nꜣ)': 'DEF.PL',
    Y + ':' + Y + 'r': 'do', 'pꜣy=s-smt': 'like', 'swn': 'price',
    'šs-(n-)nsw.w': 'linen=of=king\\PL', '(r-)ꜥ.wy': 'to', Y + 'r': 'do',
    '(r)': 'PREP', 'pr-pr-ꜥꜣ': 'house=king', 'sṯꜣ.ṱ': 'income(F)', 'mn': 'remain',
    'nꜣ.w': 'DEF.PL', 'r-hn(-r)': 'as_far_as', 'ṱꜣ': 'land', '(n-)rn': 'in=name',
    'nb': 'gold', 'ḥḏ': 'silver', 'pr.t': 'grain', 'ꜥšꜣy': 'many',
    'k.t-ẖ.t': 'other=thing', 'nkt': 'thing', 'wbꜣ': 'opposite', 's.t-ḥp': 'place=Apis',
    'mnq': 'complete', 'wpe(.t)': 'work(F)', '(n)-mꜣy': 'anew', '(n-)mꜣy': 'anew',
    '(' + Y + 'w)': 'CIRC', 'nꜣ-ꜥn': 'beautiful', 'm-šs': 'very', 'qnḥy': 'chapel(F)',
    'h̭w': 'increase', 'šb.t': 'exchange(F)', 'ḏrꜣ': 'strength', 'nꜥš': 'might',
    'wḏꜣ': 'prosperity', 'snby': 'health', 'ky.w': 'other\\PL', 'md.t-nfr.w': 'thing(F)=good\\PL',
    'tꜣy': 'POSS.F', Y + 'ꜣw.t-(n-)pr-ꜥꜣ': 'office=of=king', 'smn': 'establish',
    'ẖrd.w': 'child\\PL', 'šꜥ': 'until', 'ḏ.t': 'eternity',
    '(n-)ḏr.t-ḫpr=f': 'since=3SG.M', Y + 'bd-4': 'month=four', 'šmw': 'harvest',
    'sw': 'day', 'ꜥrqy': 'last_day', 'hrw-ms': 'day=birth', 'ḥb': 'feast',
    'tꜣ-ḥꜣ.t': 'before', 'km(y)': 'Egypt', 'n-wꜣḥ-(r)': 'besides', 'rn': 'name(M)',
    'wꜥb': 'priest(M)', 'ꜥ.wy-(n-)ḏr.t': 'hand', 'rmṯ.w-mšꜥ': 'person\\PL=army',
    'ꜥn': 'again', 'wḫꜣ': 'wish', 'smt': 'manner(F)', 'gꜣ.t': 'chapel(F)',
    'nty-ḥry': 'REL=above', 'mꜣꜥ.w': 'place\\PL', 'ḫꜥ.w': 'appearance\\PL',
    'sẖ': 'write', 'ḥry': 'above', 'ẖr-rnp.t': 'under=year', 'pḥ(ṱ)': 'reach',
    '(r-)ẖ': 'according_to', 'hp': 'law(M)', 'mḥ-1': 'ORD=one', 'mḥ-2': 'ORD=two',
    'mḥ-3': 'ORD=three', Y + '.' + Y + 'r-ḏr.t': 'do=hand',
    'md(.t)-nfr.t': 'thing(F)=good(F)', 'ḥp': 'Apis', 'mr-wr': 'Mnevis',
    'ꜥꜥe.w': 'animal\\PL', 'h̭wy': 'be', '(n-)ḥw-(r)': 'more_than',
    'wn-nꜣ.w': 'PST', 'ḥ(ꜣ)': 'more', Y + 'ꜣw.t': 'office(F)',
    'glṱ.w': 'ring\\PL', 'šf': 'respect', 'ḥr-ꜣt': 'before',
}

# One paraphrase per script. Written here, not copied from a published translation.
PARA = {
    'section-37': {
        'H': (
            'よい運命が、上エジプトと下エジプトの二つの祠の清い者たちの心に入る。その多さのように。欠落のあと、彼らを生じさせ、守る二人の神と先祖たちとともに、その全体において、である。',
            'A good fortune enters the heart of the pure ones of the two shrines of Upper and Lower Egypt, as their quantity does. After the gap, it brings them into being, together with the two protecting gods and the ancestors, in their entirety.',
        ),
        'D': (
            'それはエジプトの神殿の神官すべての心に達する。永遠に生きる王プトレマイオス、出て来る神で、よい事柄が美しい者の、神殿にある名誉と、父を愛する神々、恵みある神々、兄弟の神々、救う神々、彼の父たちの父たちに属するものとであり、それらを大きくするため、である。',
            'It reaches the heart of all the priests of the temples of Egypt. It is the honours, in the temples, of King Ptolemy who lives forever, the god who comes forth and whose affair is good, and what belongs to the father-loving gods, the beneficent gods, the sibling gods, the saving gods, and the fathers of his fathers, so as to make them great.',
        ),
        'G': (
            'よい運とともに、その地のすべての神殿の神官たちが、プタハに愛され、現れ、恵みある、永遠に生きる王プトレマイオスと、その親と、先祖と、兄弟の神々と、救う神々とに、今ある名誉を大きくすることを決めた、である。角括弧の中は版が補っている。',
            'With good fortune, the priests of all the temples throughout the land resolved to increase the honours that exist for King Ptolemy, ever-living, beloved of Ptah, manifest and gracious, and for his parents, his ancestors, the sibling gods and the saving gods. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-38': {
        'H': (
            'そして、上下エジプトの王プトレマイオス、永遠に生き、プタハに愛され、出て来る神、よきことの主の像を立たせる。その名は「エジプトを守るプトレマイオス」と言われ、それは「エジプトを強くするプトレマイオス」を説く、である。末尾は欠ける。',
            'And a statue is set up of the king of Upper and Lower Egypt, Ptolemy, living forever, beloved of Ptah, the god who comes forth, lord of what is good. His name is to be said as Ptolemy who protects Egypt, which explains Ptolemy who strengthens Egypt. The end is missing.',
        ),
        'D': (
            'そして彼らは、永遠に生き、出て来る神で、よい事柄が美しい王プトレマイオスの像を立たせ、彼に「エジプトを守るプトレマイオス」と言う。それは、エジプトを守るプトレマイオスという、彼の説明である。町の神の像が、強い剣を彼に与えながら、神殿の、見えている場所に、二度、ある。それはエジプトの人の仕事に従ってなされる、である。',
            'And they cause a statue of King Ptolemy, living forever, the god who comes forth and whose affair is good, to stand, and they say for him Ptolemy, protector of Egypt. That is his explanation, Ptolemy who protects Egypt. A statue of the god of the city, while he gives him a strong sword, is in the temple, in the place that is visible, twice. It is done according to the work of a person of Egypt.',
        ),
        'G': (
            'そして、永遠に生き、現れ、恵みある神である王プトレマイオスの像を、それぞれの神殿の、最もよく見える場所に立たせる。それは、エジプトを助けるプトレマイオス、と呼ばれ、そのそばに神殿の最も主な神が立ち、勝利の武器を彼に与える。それはエジプトの人の仕方で作られる、である。角括弧の中は版が補っている。',
            'And to set up an image of King Ptolemy, ever-living, the manifest and gracious god, in each temple, in the most visible place. It will be called of Ptolemy who defends Egypt, and beside it the chief god of the temple will stand, giving him a weapon of victory. It will be made in the manner of the Egyptians. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-43': {
        'H': (
            'さて、大きな祭りのときに、神が彼の貴い厨子から、彼の家のあと、それらの中に出て来る。そして、出て来る神、よきことの主の貴い厨子を、彼らとともに現させる、である。',
            'Now, when the great festivals happen, the god comes forth from his noble shrine, after his house, in them. And the noble shrine of the god who comes forth, lord of what is good, is made to appear together with them.',
        ),
        'D': (
            '大きな祭り、すなわち彼らが神々を現させる祭りが起きるとき、出て来る神で、よい事柄が美しい者の厨子を、彼らとともに現させる、である。',
            'When the great festivals happen, the ones at which they cause the gods to appear, they cause the chapel of the god who comes forth, whose affair is good, to appear together with them.',
        ),
        'G': (
            'そして、大きな祭り、すなわち厨子の出る行列があるときに、現れ、恵みある神の厨子もともに出て行く、である。角括弧の中は版が補い、語は行をまたいで続く。',
            'And at the great festivals, at which processions of the shrines happen, the shrine of the manifest and gracious god also goes out with them. Letters inside square brackets are restored, and one word continues across the line.',
        ),
    },
    'section-45': {
        'H': (
            'その中で、メンフィスで、王の即位の儀式のすべてが彼のために神殿でなされたあと、彼が彼の大きな職を受け取ったときに、である。',
            'In it, in Memphis, after every rite of the king’s installation had been done for him in the temple, when he had received his great office.',
        ),
        'D': (
            '置いた文は、冠の部分だけである。そして二重の冠が、冠たちのまん中にある、である。',
            'The placed sentence is only the part about the crowns. And the double crown is in the middle of the crowns.',
        ),
        'G': (
            'その中で、王位を受け取ることに慣らわれていることが果たされるように、である。語の頭は版が補っている。',
            'So that, in it, what is customary for the taking up of the kingship be completed. The start of one word is what the edition restores.',
        ),
    },
    'section-47': {
        'H': (
            'パピルスがその東の隅にあり、それは上エジプトと下エジプトを照らす二人の女神を説く、である。語の頭は欠ける。',
            'A papyrus is at its eastern corner, which explains the Two Ladies who light Upper and Lower Egypt. The start of the word is missing.',
        ),
        'D': (
            'そして彼らはウラエウスを置き、籠がその下にあり、パピルスの上、左にある。それは、上エジプトと下エジプトを照らす王の説明である、である。',
            'And they place a uraeus, a basket being under it, on a papyrus, to the left. That is the explanation of the king who lights Upper and Lower Egypt.',
        ),
        'G': (
            'それは、上の地と下の地を明らかにした王のものである、である。語の頭は版が補っている。',
            'That it is of the king who made the upper land and the lower land manifest. The start of the word is what the edition restores.',
        ),
    },
    'sections-28-30': {
        'H': (
            '神の群れのすべてを守り、余るものにおいて、彼らの心があらゆる時に入る。彼が与えたすべての物を彼らは求め、体を清める。彼が取ったものは神殿へ、と欠落が続く、である。',
            'All the divine herds are protected, and in what is over, their heart enters at every time. They seek everything he gave, and the bodies are purified. What he took goes to the temples, and a gap follows.',
        ),
        'D': (
            '彼はエジプトで多くのよい事柄をなし、アピスとムネウィスと、そこにいる他の生き物に、以前の者たちより多く、である。',
            'He does many good things in Egypt, for Apis and Mnevis and the other living things that are there, more than those who were before.',
        ),
        'G': (
            'アピスとムネウィスと、エジプトにいる他の聖なる生き物に多くを与え、前の王たちより勝って、埋葬と神殿とにかかることを与える。地の名誉と法も保つ、である。角括弧の中は版が補っている。',
            'He gave much to Apis and Mnevis and the other sacred animals in Egypt, more than the kings before him, and he gives what is due for their burial and for the temples. He also keeps the honours of the land and the laws. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-36': {
        'H': (
            'これに応じて神々が彼に力と勝利と生命と栄えと健康と、すべてのよい物を与え、彼の大きな職と、彼と彼の子どもたちとが永遠に続く、である。',
            'In return the gods give him strength, victory, life, prosperity, health, and every good thing, and his great office, and he and his children, endure forever.',
        ),
        'D': (
            '交換と力と栄えと健康と他のよい事柄を、彼の王の職が彼の下に据えられ、彼の子どもたちが永遠まで、である。',
            'Exchange, strength, prosperity, health, and the other good things, his royal office established under him, and his children until eternity.',
        ),
        'G': (
            'これに応じて神々が彼に健康と勝利と力と、そのほかのよい物のすべてを与え、王の職が彼と子どもたちとに全き時まで残る、である。角括弧の中は版が補っている。',
            'In return the gods have given him health, victory, power, and all the other good things, the kingship remaining for him and for the children for the whole of time. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-39': {
        'H': (
            'すべての神殿で、彼の名において、この像に毎日三度仕える、である。',
            'In every temple, in his name, the statue is served three times in the course of the day.',
        ),
        'G': (
            'そして神官たちが像に、一日に三度、仕える、である。',
            'And the priests are to care for the images three times in the day.',
        ),
    },
    'section-40': {
        'H': (
            '彼らの前に必要なものを出し、神々になされるように、祭りと、彼の名の日とにおいて行う、である。',
            'What is required is placed before them, and it is done as it is done for the gods, at the festivals and on the day of his name.',
        ),
        'G': (
            'そして彼らに聖なる飾りとそのほか慣らわれたことを、他の神々に対するように、その地の祭りにおいて行う、である。角括弧の中は版が補っている。',
            'And to set sacred ornament before them and to complete the other customary things, as for the other gods, at the festivals throughout the land. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-41': {
        'H': (
            'そして、上下エジプトの王プトレマイオスの貴い像を、金とあらゆる本当の貴石で、すべての神殿で、彼の名において、産ませる。途中は欠ける、である。',
            'And an image of the king of Upper and Lower Egypt, Ptolemy, is brought forth, noble, in electrum inlaid with every real precious stone, in every temple, in his name. A gap stands in the middle.',
        ),
        'G': (
            'そして、プトレマイオスとアルシノエから出た、現れ恵みある神である王プトレマイオスのために、像と金の厨子をそれぞれの神殿に置く、である。角括弧と山括弧は版のものである。',
            'And to set up, for King Ptolemy, the manifest and gracious god, the son of King Ptolemy and Queen Arsinoe, the father-loving gods, an image and a golden shrine in each temple. Square brackets and angle brackets belong to the edition.',
        ),
    },
    'section-42': {
        'H': (
            '聖なる部屋に、ノモスの神々の厨子とともに、休む、である。',
            'It rests in the sacred room, together with the shrines of the gods of the nomes.',
        ),
        'G': (
            'そして他の厨子とともに、奥の部屋に据える、である。',
            'And to set it in the inner rooms together with the other shrines.',
        ),
    },
    'section-44': {
        'H': (
            'この厨子が今日から後まで知られるようにする。冠は他の厨子の上にある大きな二つのものと同じで、王の輝きが真ん中にある、である。欠落がある。',
            'The shrine is to be recognised from this day onward. The crowns are the same as the two great ones on the other shrines, and the king’s radiance is in the middle. There is a gap.',
        ),
        'G': (
            '今も後の時も目立つように、王の十の金の冠を厨子の上に置き、その真ん中にプスケントと呼ばれる冠がある、である。角括弧の中は版が補っている。',
            'So that it be plain now and in later time, the ten gold crowns of the king are placed on the shrine, and in their middle is the crown called pskhent. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-46': {
        'H': (
            'そして、この冠の外側の上の側に、正しい向きで与える。末尾は欠ける、である。',
            'And it is given on the upper side, on the outside of this crown, in the right direction. The end is missing.',
        ),
        'G': (
            'そして、先に言った冠の周りの四角の上に、金の守りを二つ置き、そこに書く、である。角括弧の中は版が補っている。',
            'And to place two gold phylacteries on the square around the crown already named, and to write on them. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-48': {
        'H': (
            'シェムウの第四の月の末日が、永遠に生きるよい神の誕生日であるから、である。',
            'Because the last day of the fourth month of shemu is the birthday of the perfect god who lives forever.',
        ),
        'D': (
            'それが起きてから、シェムウの第四の月の末日、王の誕生日を、祭りとして神殿の前に据える、である。',
            'Since it happened, the last day of the fourth month of the harvest, the king’s birthday, is established as a festival in front of the temples.',
        ),
        'G': (
            'そしてメソレの三十日、すなわち王の誕生日が行われる日であるから、である。山括弧と波括弧は版のものである。',
            'And since the thirtieth of Mesore, the day on which the king’s birthday is kept. Angle brackets and curly brackets belong to the edition.',
        ),
    },
    'section-50': {
        'H': (
            'そして、祭りにおいてなすべきすべてのことを、毎月、香と供物とともに置く、である。',
            'And everything that is to be done at the festivals is laid down each month, together with incense and an offering.',
        ),
        'G': (
            'そしてその中で犠牲と灌奠とそのほか慣らわれたことを、他の祭りにおけるように行う、である。',
            'And to complete in them sacrifices and libations and the other customary things, as at the other festivals.',
        ),
    },
    'section-51': {
        'H': (
            'これらの祭りでなされるすべてのことを、神殿で時を行うすべての人に導く、である。',
            'Everything that is done at these festivals is conducted to every person who performs his hour in the temple.',
        ),
        'G': (
            '神殿で供えられるもの、すなわち置かれるもの、である。角括弧の中は版が補い、途中は版が線で欠けると示している。',
            'And the offerings that are made for those who are provided for in the temples. Letters inside square brackets are restored, and the edition marks a gap with dashes.',
        ),
    },
    'section-53': {
        'H': (
            'すべての神殿の聖所の神官を、出て来る神、よきことの主の僕とも呼び、彼らの職に加えて、である。',
            'In every temple, the priests who belong to its sanctuaries are called, besides their own offices, servants of the god who comes forth and who is lord of goodness.',
        ),
        'D': (
            'エジプトの神殿の神官を、出て来る神のほかの名に加えて呼ぶ、である。',
            'The priests of the temples of Egypt are called by the other names of the god who comes forth, in addition.',
        ),
        'G': (
            '他の神々の神官が、現れ恵みある神の神官とも、彼らが祭司を務める神々の他の名に加えて、呼ばれる、である。角括弧の中は版が補っている。',
            'And the priests of the other gods are also to be called priests of the manifest and gracious god, in addition to the other names of the gods whose priesthood they hold. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-56': {
        'H': (
            '望む者の手の中に、同じ厨子を立たせ、彼らの家に置き、毎月と毎年の祭りを行わせることがある、である。',
            'It may be in the hands of those who wish, to set up the like shrine and to place it in their house, and to keep the festivals of each month and of each year.',
        ),
        'D': (
            '軍の人の手の中にあり、彼らが上に書いた仕方で厨子を立たせることを望む、である。',
            'It is in the hand of the army’s people, and they wish to set up the chapel in the manner written above.',
        ),
        'G': (
            '他の私人も祭りを行い、先に言った厨子を置き、月ごとと年ごとの祭りで慣らわれたことを行うことが許される、である。角括弧の中は版が補っている。',
            'And it is permitted to the other private persons to keep the festival, to set up the shrine already named, and to complete what is customary at the monthly and the yearly festivals. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-57': {
        'H': (
            '黒い地にいる者たちが崇めることが知られるようにする。末尾は欠ける、である。',
            'It is to be recognised that those who are in the black land honour him. The end is missing.',
        ),
        'D': (
            '毎年書かれた現れが、法に従って、出て来る神に達する、である。',
            'The appearances written for each year reach, according to the law, the god who comes forth.',
        ),
        'G': (
            'エジプトにいる者たちが、現れ恵みある神である王を大きくし敬うことが知られるように、である。角括弧の中は版が補っている。',
            'So that it be known that those in Egypt magnify and honour the king, the manifest and gracious god, as is customary for them. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-25': {
        'H': (
            '冒頭は欠ける。軍が彼らの頭にあり、彼らはホルスの岸を奪う、と続き、そのあとも欠ける、である。',
            'The opening is missing. An army is at their head, and they seize the banks of Horus, and a gap follows.',
        ),
        'D': (
            '彼は彼らをその財産において殺させ、メンフィスの神殿に集まる者たちが言う、である。',
            'He causes them to be slain in respect of the property, and those who gather for the temple of Memphis speak.',
        ),
        'G': (
            '父のときに離反を率い、地と神殿とを害した者たちを、メンフィスに来て、すべて相応に罰した、である。山括弧と角括弧は版のものである。',
            'Coming to Memphis, he punished, as was due, all who had led the revolt in his father’s time and who had harmed the land and the temples. Angle brackets and square brackets belong to the edition.',
        ),
    },
    'section-26': {
        'H': (
            '欠落のあと、陛下が同じことをリンネルについて行い、神殿の側に出す、である。語の頭は欠ける。',
            'After a gap, his majesty does the like with the linen and puts it out beside the temples. The start of the word is missing.',
        ),
        'D': (
            '神殿にある王のリンネルの代価と、彼の名の地に至るまで残る収入と、である。',
            'The price of the royal linen that is at the temples, and the income that remains, as far as the land of his name.',
        ),
        'G': (
            '神殿から王の倉に負っていたものを、穀物と銀の多くを、第八年まで放ち、仕上がっていないリンネルの代価も同様である、である。角括弧の中は版が補っている。',
            'He also released what was owed from the temples to the royal treasury up to the eighth year, a great amount of grain and of silver, and likewise the prices of the linen cloth that had not been finished. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-32': {
        'H': (
            '銀の欠落のあと、多くの物を、生きているアピスのいる場所へ置く、である。',
            'After a gap at the silver, many things are placed at the seat where the living Apis is.',
        ),
        'D': (
            '彼は金と銀と穀物と、そのほかの物を、アピスの場所に対して多く与える、である。',
            'He gives gold, silver, grain, and other things, in quantity, for the place of Apis.',
        ),
        'G': (
            'アピスの宮を費のかかる工事で作り、金と銀と高価な石を多くそこに供した、である。山括弧と角括弧は版のものである。',
            'He furnished the house of Apis with costly work, supplying much gold, silver, and costly stone. Angle brackets and square brackets belong to the edition.',
        ),
    },
    'section-33': {
        'H': (
            '陛下が優れた新しい仕事で飾り、生きているアピスを現させた、である。',
            'His majesty adorned it with excellent new work and caused the living Apis to appear.',
        ),
        'D': (
            '彼は仕事を新たに完成させ、それは非常に美しい、である。',
            'He caused the work to be completed anew, and it is very fine.',
        ),
    },
    'section-34': {
        'H': (
            '彼は神殿と祠に入った。そのあとは欠ける、である。',
            'He entered the temples and the shrines. What follows is missing.',
        ),
        'D': (
            '彼は神殿と祠を、神々のために、新たに完成させる、である。',
            'He causes the temples and the chapels to be completed anew for the gods.',
        ),
        'G': (
            '聖所と神殿と祭壇を置き、修理を要するものを直し、神殿の最も尊いことを自分の治世に新たに行う、である。角括弧の中は版が補っている。',
            'He set up sanctuaries, temples, and altars, and he repaired what needed repair, and he renewed what is most honoured in the temples during his own reign. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-49': {
        'H': (
            '現れの祭りを、アクテトの第二の月の十七日に、エジプトで行う、とあり、末尾は欠ける、である。',
            'The festival of appearance is kept on the seventeenth day of the second month of akhet, in Egypt, and the end is missing.',
        ),
        'G': (
            'ファオフィの十七日、父から王位を受け取った日も、神殿で名の日とし、その日々を祭りとして行う、である。角括弧と山括弧は版のものである。',
            'Likewise the seventeenth of Phaophi, the day he received the kingship from his father, is kept as a named day in the temples, and those days are held as festivals. Square brackets and angle brackets belong to the edition.',
        ),
    },
    'section-52': {
        'H': (
            '欠落のあと、プタハに愛され、永遠に生き、出て来る神、よきことの主であるプトレマイオスのために、年の頭から、である。',
            'After the gaps, for Ptolemy, living forever, beloved of Ptah, the god who comes forth, lord of goodness, beginning from the head of the year.',
        ),
        'G': (
            '永遠に生き、プタハに愛され、現れ恵みある王のために、トトの新月から五日、その地の神殿で祭りを行う、である。角括弧の中は版が補っている。',
            'And to keep a festival and a gathering for the ever-living king, beloved of Ptah, the manifest and gracious god, each year in the temples of the land, from the new moon of Thoth for five days. Letters inside square brackets are what the edition restores.',
        ),
    },
    'sections-54-55': {
        'H': (
            '写すことの欠落のあと、出て来る神の神官の職を、彼らの手の印の上に、である。',
            'After the gap in the copying, the office of priest of the god who comes forth is on the seal of their hand.',
        ),
        'D': (
            'そして彼らは、出て来る神の神官の職を自分たちの指輪に書き、それを自分たちの前に尊ぶ、である。',
            'And they write the office of priest of the god who comes forth on their rings, and they respect it before them.',
        ),
        'G': (
            'すべての公の文書に入れ、彼らが着ける指輪に彼の祭司職を刻む、である。角括弧の中は版が補っている。',
            'And to enter it in all the public records, and to engrave his priesthood on the rings they wear. Letters inside square brackets are what the edition restores.',
        ),
    },
    'section-58': {
        'H': (
            'この記録を、硬い石の台に、神の言葉と文書とエジプトの文字で書き、置く、である。',
            'This record is written on a block of hard stone, in the god’s words, in the script, and in the writing of Egypt, and it is set up.',
        ),
        'D': (
            'そして彼らはそれを、第一と第二と第三の神殿に、永遠に生きる王の像のそばに立たせる、である。',
            'And they cause it to stand in the temples of the first, the second, and the third rank, beside the statue of the king who lives forever.',
        ),
        'G': (
            'この決議を、硬い石の板に、聖なる文字と土地の文字とギリシアの文字で書き、第一と第二と第三の神殿のそれぞれに、永遠に生きる王の像のそばに立たせる、である。角括弧の中は版が補っている。',
            'This resolution is to be written on a block of hard stone, in the sacred script, the script of the land, and the Greek script, and set up in each of the temples of the first, the second, and the third rank, beside the image of the ever-living king. Letters inside square brackets are what the edition restores.',
        ),
    },
}


def _ids(word):
    ids = set()
    for key in ('tlaLemmaIds',):
        for item in word.get(key) or []:
            ids.add(str(item))
    wn = word.get('tlaWn')
    if wn:
        for item in str(wn).split(','):
            if item.strip():
                ids.add(item.strip())
    return ids


def _dem_gloss(tokens, index):
    tok = tokens[index]
    if tok == 'mtw':
        return 'CNJ' if index in DC.conjunctive_at(tokens) else 'POSS'
    if tok == 'n' and index + 1 < len(tokens) and tokens[index + 1].startswith('='):
        return 'DAT'
    if tok not in D_GLOSS:
        raise KeyError(tok)
    return D_GLOSS[tok]


def _greek_morph(form):
    morph = G_SEG.get(form, form)
    if letters(morph) != letters(form):
        raise RuntimeError(f'segmentation {morph} does not keep the letters of {form}')
    return morph


def _hiero_gloss(form, gloss):
    gloss = (gloss or '').strip()
    if gloss:
        return gloss
    bare = re.sub(r'[\[\]…⌈⌉{}()<>.:=x+\d]', '', form)
    if not bare:
        return 'LACUNA'
    if form in ('(ḥr)',):
        return 'PREP'
    if form in ('{1}',):
        return 'NUM'
    return 'LACUNA'


@functools.lru_cache(maxsize=1)
def build():
    """Tokens, glosses, and the pairs that may be linked."""
    align, pilot, dem, grk, ogis = _load()
    units = {u['rsoSection']: u for u in align['units']}
    codes = {}
    for w in pilot['wordsOut']:
        codes[(w['section'], w['id'])] = list(w.get('rsoCodes') or [])
    out = {}
    for sec in ACTIVE:
        unit = units[sec]
        hiero = []
        for w in unit['hieroglyphic']['words']:
            form = (w.get('translit') or '').strip()
            if not form:
                continue
            gloss = _hiero_gloss(form, w.get('gloss'))
            hiero.append({
                'form': form, 'morph': form, 'gloss': gloss, 'script': 'H',
                'codes': codes.get((sec, w['id']), []),
                'mark': mark_form(form),
                'id': w['id'],
            })
        dem_rows = []
        for sent in dem['sentences']:
            if sent['locatedBesideSection'] != sec:
                continue
            toks = sent['transliteration'].split()
            row = []
            for i, tok in enumerate(toks):
                row.append({
                    'form': tok, 'morph': tok, 'gloss': _dem_gloss(toks, i),
                    'script': 'D', 'mark': mark_form(tok),
                })
            dem_rows.append(row)
        greek = []
        if any(s['section'] == sec and s.get('text') for s in grk['sections']):
            raw = greek_tokens(sec, grk, ogis)
            if sec in G_GLOSS:
                glosses = G_GLOSS[sec]
                morphs = [_greek_morph(tok['form']) for tok in raw]
            else:
                import interlinear_auto as AUTO
                glosses = AUTO.glosses_for(sec, raw, unit['greek']['words'])
                morphs = [AUTO.segment(tok['form'], gloss) for tok, gloss in zip(raw, glosses)]
            if len(glosses) != len(raw) or any(not g for g in glosses):
                raise RuntimeError(f'{sec} Greek glosses do not cover the clause')
            for tok, gloss, morph in zip(raw, glosses, morphs):
                if letters(morph) != letters(tok['form']):
                    raise RuntimeError(f'{sec} morphemes of {tok["form"]} change its letters')
                greek.append({
                    'form': tok['form'], 'morph': morph, 'gloss': gloss,
                    'script': 'G', 'mark': tok['mark'],
                })
        out[sec] = {'H': hiero, 'D': dem_rows, 'G': greek, 'pairs': _pairs(sec, hiero, dem_rows, greek, dem, grk)}
    return out


def _pairs(sec, hiero, dem_rows, greek, dem, grk):
    dem_toks = [tok for row in dem_rows for tok in row]
    return _pair_list(sec, hiero, dem_toks, greek, dem, grk)


def _pair_list(sec, hiero, dem_toks, greek, dem, grk):
    align = json.loads((ROOT / 'data/rosetta/alignment.json').read_text(encoding='utf8'))
    words = next(u for u in align['units'] if u['rsoSection'] == sec)['hieroglyphic']['words']
    id_of = [_ids(w) for w in words]
    pairs = []
    seen = set()

    def take(kind, key, hi, di, gi):
        if key in seen:
            return
        ends = [(s, i) for s, i in (('H', hi), ('D', di), ('G', gi)) if i is not None]
        if len(ends) < 2:
            return
        seen.add(key)
        pairs.append({'id': key, 'kind': kind, 'ends': ends})

    for n, p in enumerate(p for p in dem['formMatched'] if p['section'] == sec):
        pid = str(p['hieroglyphic']['id'])
        want = stem(p['form'])
        hi = next((i for i, w in enumerate(hiero)
                   if pid in id_of[i] and (stem(w['form']) == want or stem(w['form']).startswith(want))), None)
        if hi is None and stem(p['hieroglyphic']['lemma']) == want:
            hi = next((i for i, w in enumerate(hiero) if stem(w['form']) == want), None)
        dwant = stem(p['demotic']['lemma'])
        di = next((i for i, w in enumerate(dem_toks)
                   if stem(w['form']) == dwant or stem(w['form']).startswith(dwant)), None)
        take('form', f'form-{n}', hi, di, None)
        if pairs and pairs[-1]['id'] == f'form-{n}':
            pairs[-1]['form'] = p['form']
    for n, p in enumerate(p for p in grk['nameMatched'] if p['section'] == sec):
        pid = str(p['hieroglyphic']['id'])
        gwant = letters(p['greek'])
        gi = next((i for i, w in enumerate(greek) if letters(w['form']) == gwant), None)
        lemma_stem = stem(p['hieroglyphic']['lemma'])
        exact = next((i for i, w in enumerate(hiero) if pid in id_of[i] and stem(w['form']) == lemma_stem), None)
        if exact is None:
            exact = next((i for i, w in enumerate(hiero) if pid in id_of[i] and lemma_stem.startswith(stem(w['form']))), None)
        take('name', f'name-{n}', exact, None, gi)
    for key, _ja, _en, rows in PF.FRAMES:
        mine = [r for r in rows if r[1] == sec]
        by_script = {}
        for script, _section, forms, _event, _ja, _en in mine:
            by_script.setdefault(script, forms)
        located = {}
        for script, forms in by_script.items():
            if script == 'H':
                located['H'] = _locate(hiero, forms)
            elif script == 'D':
                located['D'] = _locate(dem_toks, forms)
            elif script == 'G':
                located['G'] = _locate(greek, forms)
        ends = [(s, i) for s, i in located.items() if i is not None]
        if len({s for s, _i in ends}) >= 2:
            pairs.append({'id': f'frame-{key}', 'kind': 'frame', 'ends': ends})
    import suffix_role as SR
    tokens = {'H': hiero, 'D': dem_toks}
    for pair in pairs:
        ends = {script: index for script, index in pair['ends']}
        pair['same_role'] = True if pair['kind'] != 'form' else SR.same_role(tokens, ends)
    return pairs


def _locate(tokens, forms):
    stems = [stem(t['form']) for t in tokens]
    head, nxt = stem(forms[0]), stem(forms[1]) if len(forms) > 1 else None
    if nxt:
        for i, got in enumerate(stems):
            if got == head and (
                (i + 1 < len(stems) and stems[i + 1] == nxt)
                or (i > 0 and stems[i - 1] == nxt)
            ):
                return i
    for i, got in enumerate(stems):
        if got == head:
            return i
    return None


def mark_form(form):
    """Bracket flags for an Egyptian transliteration, one code per character."""
    depth = angle = curly = 0
    out = []
    for ch in form:
        if ch in '[⌈':
            depth += 1
            out.append('r')
        elif ch in ']⌉':
            out.append('r')
            depth = max(0, depth - 1)
        elif ch == '<':
            angle += 1
            out.append('a')
        elif ch == '>':
            out.append('a')
            angle = max(0, angle - 1)
        elif ch == '{':
            curly += 1
            out.append('o')
        elif ch == '}':
            out.append('o')
            curly = max(0, curly - 1)
        elif ch == '…':
            out.append('r')
        else:
            out.append('r' if depth else ('a' if angle else ('o' if curly else '.')))
    return ''.join(out)


def _paint(form, mark):
    if len(mark) != len(form):
        mark = ''
    out = []
    buf = []
    cur = ''

    def flush():
        if not buf:
            return
        text = html.escape(''.join(buf))
        buf.clear()
        if cur == 'r':
            out.append(f'<span class="il-rest">{text}</span>')
        elif cur == 'a':
            out.append(f'<span class="il-add">{text}</span>')
        elif cur == 'o':
            out.append(f'<span class="il-omit">{text}</span>')
        else:
            out.append(text)

    for i, ch in enumerate(form):
        flag = mark[i] if i < len(mark) else '.'
        if flag != cur:
            flush()
            cur = flag
        buf.append(ch)
    flush()
    return ''.join(out)


def _glyphs(codes):
    if not codes:
        return '<span class="il-gap">—</span>'
    out = []
    for code in codes:
        ch = QW.gardiner_to_char(code)
        if ch:
            out.append(f'<span class="h">{ch}</span>')
        else:
            out.append(f'<span class="il-gap">{html.escape(code)}</span>')
    return ''.join(out)


def _word(tok, pair_ids):
    rest = '1' if 'r' in (tok.get('mark') or '') else '0'
    codes = ','.join(tok.get('codes') or [])
    pairs = ' '.join(pair_ids)
    cls = 'il-w'
    if tok['gloss'] == 'LACUNA' or tok['form'] in ('[…]',) or tok['form'].endswith('[…]'):
        cls += ' il-lac'
    if rest == '1':
        cls += ' il-dmg'
    glyph = f'<div class="il-g">{_glyphs(tok.get("codes") or [])}</div>' if tok['script'] == 'H' else ''
    return (
        f'<div class="{cls}" data-script="{tok["script"]}" data-form="{html.escape(tok["form"], quote=True)}"'
        f' data-morph="{html.escape(tok["morph"], quote=True)}" data-gloss="{html.escape(tok["gloss"], quote=True)}"'
        f' data-rest="{rest}" data-codes="{html.escape(codes, quote=True)}" data-pair="{pairs}">'
        f'{glyph}<pre class="il-pre">{_paint(tok["form"], tok.get("mark") or "")}\n'
        f'{html.escape(tok["morph"])}\n{html.escape(tok["gloss"])}</pre></div>'
    )


def _row(label_ja, label_en, bi, tokens, pair_of):
    words = ''.join(_word(tok, pair_of.get(id(tok), [])) for tok in tokens)
    return (
        '<div class="il-script"><p class="il-lab">' + bi(label_ja, label_en) + '</p>'
        f'<div class="il-row">{words}</div></div>'
    )


def html_for(bi, sec):
    if sec not in ACTIVE:
        return ''
    data = build()[sec]
    drawn = [pair for pair in data['pairs'] if pair.get('same_role', True)]
    pair_of = {}
    for pair in drawn:
        for script, index in pair['ends']:
            if script == 'D':
                tok = [t for row in data['D'] for t in row][index]
            else:
                tok = data[script][index]
            pair_of.setdefault(id(tok), []).append(pair['id'])
    counts = (len(data['H']), sum(len(r) for r in data['D']), len(data['G']))
    lines = next((
        s for s in json.loads((ROOT / 'data/rosetta/greek-map.json').read_text(encoding='utf8'))['sections']
        if s['section'] == sec and s.get('text')), None)
    body = (
        '<div class="wide il" id="interlinear">'
        + '<h2>' + bi('逐語', 'Word by word') + '</h2>'
        + '<p>' + bi(
            f'この節の clause を、ある文字について、語の順にすべて書く。欠落は省かず、その場に置く。ヒエログリフは {counts[0]} 語、デモティックは {counts[1]} 語、ギリシア語は {counts[2]} 語である。ヒエログリフの上の記号は、その語の RSO の符号である。赤い字は版の角括弧の中、山括弧は版が足した字、波括弧は版が読まない字である。細い線は、form-matched と name-matched と、枠の行の最初の形を結ぶ。form-matched の接尾は、付く語の役割が両側で同じときだけ結ぶ。言い換えは、ここでの言い方であり、出版された訳ではない。',
            f'Every word of this section’s clause, in each script that has one, in order. A lacuna is kept where it stands. Hieroglyphic {counts[0]} words, Demotic {counts[1]} words, Greek {counts[2]} words. The signs above a hieroglyphic word are its RSO codes. Red letters stand inside the edition’s square brackets, angle brackets are letters the edition adds, and curly brackets are letters the edition does not read. A thin line joins a form-matched pair, a name-matched pair, or the first form of a frame row. A form-matched suffix is joined only when both hosts give it the same role. The paraphrase is the wording written here, and not a published translation.')
        + '</p>'
    )
    if lines:
        body += '<p class="meta">' + bi(
            f'ギリシア語は OGIS 90 の {lines["lineFrom"]}–{lines["lineTo"]} 行である。行末のハイフンで分かれた語は、一語に戻してある。',
            f'The Greek is OGIS 90, lines {lines["lineFrom"]}–{lines["lineTo"]}. A word split by a hyphen at the end of a line is put back together.') + '</p>'
    for script, title in (('H', ('ヒエログリフ', 'Hieroglyphic')), ('D', ('デモティック', 'Demotic')), ('G', ('ギリシア語', 'Greek'))):
        if script not in PARA[sec]:
            continue
        ja, en = PARA[sec][script]
        body += '<p class="il-para"><b>' + bi(*title) + '</b> ' + bi(ja, en) + '</p>'
    if data['H']:
        body += _row('ヒエログリフ', 'Hieroglyphic', bi, data['H'], pair_of)
    flat = []
    for n, row in enumerate(data['D']):
        if n:
            body += '<p class="meta">' + bi('次の文。', 'The next sentence.') + '</p>'
        body += _row('デモティック', 'Demotic', bi, row, pair_of)
        flat.extend(row)
    if data['G']:
        body += _row('ギリシア語', 'Greek', bi, data['G'], pair_of)
    if drawn:
        items = []
        for pair in drawn:
            bits = []
            for script, index in pair['ends']:
                tok = (data['H'] if script == 'H' else flat if script == 'D' else data['G'])[index]
                bits.append(html.escape(tok['form']))
            items.append('<li>' + pair['kind'] + ' · ' + ' · '.join(bits) + '</li>')
        body += '<ul class="il-key">' + ''.join(items) + '</ul>'
    else:
        body += '<p class="meta">' + bi(
            'この節で、二つの文字にまたがる form-matched、name-matched、枠の対はない。',
            'This section has no form-matched, name-matched, or frame pair that reaches two scripts.') + '</p>'
    body += '<svg class="il-svg" aria-hidden="true"></svg></div>'
    return body
