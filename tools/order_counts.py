"""Word order of the finite verb, the overt subject and the overt object.

Each clause is the stretch around one finite verb in the interlinear. The
labels are the order of those words. S and O are read off the gloss: a
nominative for Greek, a suffix pronoun written next to the verb for Egyptian;
an accusative noun not after a preposition for Greek, a bare noun before the
next preposition for Egyptian. A count that uses a restored word is marked.
"""
from __future__ import annotations

import re
import unicodedata

import interlinear as IL
import page_frames as PF

D_VERBS = {
    'give', 'do', 'happen', 'say', 'stand', 'appear', 'write', 'slay', 'reach',
    'complete', 'establish', 'illuminate', 'place', 'wish', 'remain', 'put',
}
PREP_H = {
    'in=', 'to=', 'of', 'on', 'PREP', 'together_with', 'after', 'when', 'RCPT',
    'BEN', 'DAT', 'in', 'with',
}
# Finite-verb order. These rows, and only these, are the order table.
FINITE = ('V', 'VS', 'SV', 'VO', 'OV', 'VSO', 'SVO', 'VOS', 'OVS', 'SOV', 'OSV')
# A clause with no finite verb. The conjunctive verb is an infinitive.
NONFINITE = ('none', 'fp', 'pseudo', 'stat', 'jw', 'cnj')
PATTERNS = FINITE + NONFINITE
# The counts published before noun subjects were picked up. The page shows the move.
BEFORE = {
    'H': {'V': 7, 'VS': 11, 'SV': 0, 'VO': 9, 'OV': 0, 'VSO': 8, 'SVO': 0, 'VOS': 0, 'OVS': 0, 'SOV': 0, 'OSV': 0, 'none': 8, 'fp': 0, 'pseudo': 0, 'stat': 0, 'jw': 0, 'cnj': 0},
    'D': {'V': 21, 'VS': 13, 'SV': 0, 'VO': 10, 'OV': 0, 'VSO': 4, 'SVO': 0, 'VOS': 0, 'OVS': 0, 'SOV': 0, 'OSV': 0, 'none': 1, 'fp': 0, 'pseudo': 0, 'stat': 0, 'jw': 0, 'cnj': 0},
    'G': {'V': 15, 'VS': 1, 'SV': 3, 'VO': 2, 'OV': 4, 'VSO': 1, 'SVO': 0, 'VOS': 0, 'OVS': 1, 'SOV': 0, 'OSV': 0, 'none': 12, 'fp': 0, 'pseudo': 0, 'stat': 0, 'jw': 0, 'cnj': 0},
}
NAMES_GLOSS = {'Ptolemy', 'Memphis', 'Apis', 'Mnevis', 'Ptah'}


def finite(tok, script):
    g = tok['gloss']
    if script == 'G':
        if 'PTCP' in g or 'INF' in g:
            return False
        parts = set(g.split('.'))
        return bool(parts & {'IND', 'SBJV', 'OPT', 'IMP'}) or g == 'IND'
    if any(x in g for x in ('INF', 'PTCP', 'RES', 'NMLZ')):
        return False
    if script == 'H':
        if any(x in g for x in ('IPFV', 'PFV', 'SBJV', 'ANT')):
            return True
        if 'PASS' in g and not g.startswith('-'):
            return True
        return g.endswith(':REL') or 'REL.' in g
    head = g.split('\\')[0].split('=')[0]
    return head in D_VERBS


def restored(tok):
    mark = tok.get('mark') or ''
    return 'r' in mark or '[' in tok['form'] or '⌈' in tok['form']


def _suffix(tok, script):
    g = tok['gloss']
    form = tok['form']
    if script == 'H':
        return g.startswith('-3') or g == '-IMPRS' or (form.startswith('=') and '3' in g)
    if script == 'D':
        return g in ('3SG.M', '3SG.F', '3PL') and form.startswith('=')
    return False


def _noun_h(gloss):
    if any(x in gloss for x in ('INF', 'PTCP', 'IPFV', 'PFV', 'SBJV', 'ANT', 'RES', 'PASS', ':REL')):
        return False
    return any(x in gloss for x in ('[SG]', '[PL]', '[DU]', '(M)', '(F)', 'COLL'))


def _noun_d(gloss):
    if gloss.startswith(('DEF', 'PREP', 'REL', 'CNJ', 'POSS', 'CIRC', '3', 'INDF')):
        return False
    if 'INF' in gloss or 'PTCP' in gloss:
        return False
    if gloss.split('\\')[0].split('=')[0] in D_VERBS:
        return False
    return '(' in gloss or gloss.endswith('\\PL') or '=' in gloss


def _prep(tok, script):
    g = tok['gloss']
    if script == 'G':
        return g == 'PREP' or g == 'ADV'
    if g in PREP_H or g.startswith(('PREP', 'in=', 'to=', 'on=')):
        return True
    return False


def _parts(gloss):
    return gloss.split('.')


def _nom(gloss):
    parts = _parts(gloss)
    if parts[0] not in ('N', 'NAME', 'PRON'):
        return False
    return 'NOM' in parts and 'ACC' not in parts


def _acc_noun(gloss):
    parts = _parts(gloss)
    if parts[0] not in ('N', 'NAME'):
        return False
    return 'ACC' in parts and 'NOM' not in parts


def _dat(gloss):
    parts = _parts(gloss)
    if parts[0] not in ('N', 'NAME', 'PRON'):
        return False
    return 'DAT' in parts


def _governed(tokens, index, script):
    """True when a preposition is the nearest word to the left, skipping articles."""
    j = index - 1
    while j >= 0 and tokens[j]['gloss'].startswith('ART'):
        j -= 1
    return j >= 0 and tokens[j]['gloss'] == 'PREP'


def _pattern(v, s, o):
    pts = [(i, name) for name, i in (('V', v), ('S', s), ('O', o)) if i is not None]
    pts.sort()
    return ''.join(name for _, name in pts) or 'none'


def _head(tok, script):
    g = tok['gloss']
    return finite(tok, script) or 'INF' in g or 'PTCP' in g


def _nearest_head(tokens, index, script):
    best = None
    best_d = 10 ** 9
    for i, tok in enumerate(tokens):
        if i == index or not _head(tok, script):
            continue
        dist = abs(i - index)
        if dist < best_d:
            best_d = dist
            best = i
    return best


def _article(tok):
    return tok['gloss'].startswith(('DEF', 'INDF', 'ART'))


def _name(tok):
    g = tok['gloss']
    return g in NAMES_GLOSS or g.startswith('Ptolemy') or g.startswith('Ptah(')


def _nominal(tok, script):
    if _name(tok):
        return True
    if script == 'H':
        return _noun_h(tok['gloss'])
    return _noun_d(tok['gloss'])


def _suffix_subject(tokens, verb, script):
    """The old rule: a personal suffix written as the next word."""
    nxt = verb + 1
    if nxt < len(tokens) and tokens[nxt]['gloss'] == '-IMPRS' and script == 'H':
        nxt += 1
    if nxt < len(tokens) and _suffix(tokens[nxt], script) and tokens[nxt]['gloss'] != '-IMPRS':
        return nxt
    return None


def _noun_after(tokens, start, stop, script):
    """A noun or name in [start, stop), skipping articles, stopping at a preposition."""
    i = start
    while i < stop and _article(tokens[i]):
        i += 1
    if i < stop and not _prep(tokens[i], script) and _nominal(tokens[i], script):
        return i
    return None


def _conjunctive(tok):
    """Simpson's conjunctive mtw. Possessive mtw, as in nty mtw, is not this."""
    if tok['gloss'] == 'POSS' or tok['gloss'].startswith('POSS'):
        return False
    return tok['gloss'] in ('CNJ', 'COORD') or tok['form'] == 'mtw'


def _after_mtw(tokens, verb, script):
    for j in range(verb - 1, -1, -1):
        if not _conjunctive(tokens[j]):
            continue
        return _noun_after(tokens, j + 1, verb, script)
    return None


def _subject(tokens, verb, script):
    if script == 'G':
        for i in range(len(tokens)):
            if _nom(tokens[i]['gloss']) and _nearest_head(tokens, i, script) == verb:
                return i
        return None
    suf = _suffix_subject(tokens, verb, script)
    if suf is not None:
        return suf
    nxt = verb + 1
    if nxt < len(tokens) and tokens[nxt]['gloss'] == '-IMPRS':
        return None
    noun = _noun_after(tokens, verb + 1, len(tokens), script)
    if noun is not None:
        return noun
    return _after_mtw(tokens, verb, script)


def _object(tokens, verb, subj, script):
    start = verb + 1
    if subj is not None and subj >= start:
        start = subj + 1
    if script == 'G':
        for i in range(len(tokens)):
            if i == verb:
                continue
            if _acc_noun(tokens[i]['gloss']) and not _governed(tokens, i, script) and _nearest_head(tokens, i, script) == verb:
                return i
        return None
    for i in range(start, len(tokens)):
        if _prep(tokens[i], script) and tokens[i]['gloss'] != 'ADV':
            return None
        noun = _noun_h(tokens[i]['gloss']) if script == 'H' else _noun_d(tokens[i]['gloss'])
        if noun and _nearest_head(tokens, i, script) == verb:
            return i
        if noun:
            return None
    return None


def clause_rows(tokens, script, section):
    """One row per finite verb, or one row when the stretch has none."""
    fins = [i for i, tok in enumerate(tokens) if finite(tok, script)]
    if not fins:
        return [_row(tokens, None, script, section)]
    rows = []
    for n, verb in enumerate(fins):
        start = 0 if n == 0 else fins[n - 1] + 1
        end = fins[n + 1] if n + 1 < len(fins) else len(tokens)
        rows.append(_row(tokens[start:end], verb - start, script, section))
    return rows


def _adj_stat(tok):
    g = tok['gloss']
    return any(g.startswith(stem) for stem in ('great', 'holy', 'perfect', 'beloved', 'good'))


def _jw_before(tokens, index):
    for j in range(max(0, index - 3), index):
        if 'jw' in tokens[j]['form']:
            return True
    return False


def _special(tokens, verb, subj, script):
    """Subject-first shapes that are not a verb-then-subject order.

    Demotic names are Simpson's. Hieroglyphic names are Allen's, and applying
    Allen here is recorded as HYPOTHESIS on the page, not in the pattern code.
    """
    if subj is None:
        return None
    # mtw + noun + verb is the conjunctive. The verb is an infinitive, not a finite sdm.
    if script == 'D' and verb is not None and subj < verb and _after_mtw(tokens, verb, script) == subj:
        return 'cnj'
    if verb is not None and subj < verb and 'INF' in tokens[verb]['gloss'] and script == 'D':
        if not any(tokens[j]['gloss'] == 'do\\PTCP' for j in range(subj)):
            return 'fp'
    if verb is not None and 'RES' in tokens[verb]['gloss'] and not _adj_stat(tokens[verb]):
        if _jw_before(tokens, subj):
            return 'jw'
        return 'stat'
    if verb is not None and subj < verb:
        for k in range(subj + 1, verb):
            if _prep(tokens[k], script) and k + 1 < len(tokens) and 'INF' in tokens[k + 1]['gloss']:
                return 'pseudo'
    return None


def _span_special(tokens, script):
    """A stretch with no finite verb may still be noun + infinitive, or noun + stative."""
    for i, tok in enumerate(tokens):
        verbal = 'INF' in tok['gloss'] or ('RES' in tok['gloss'] and not _adj_stat(tok))
        if not verbal:
            continue
        subj = _noun_after(tokens, 0, i, script) if False else None
        # The noun immediately before the predicate, skipping one suffix.
        j = i - 1
        if j >= 0 and _suffix(tokens[j], script):
            j -= 1
        while j >= 0 and _article(tokens[j]):
            j -= 1
        if j < 0 or not _nominal(tokens[j], script):
            continue
        if tok['gloss'].startswith('be_alive') and (_name(tokens[j]) or 'King' in tokens[j]['gloss'] or 'king' in tokens[j]['gloss']):
            continue
        if 'RES' in tok['gloss']:
            return 'jw' if _jw_before(tokens, j) else 'stat', j
        if script == 'D' and 'INF' in tok['gloss']:
            if any(tokens[k]['gloss'] == 'do\\PTCP' for k in range(j)):
                continue
            for k in range(j + 1, i):
                if _prep(tokens[k], script):
                    return 'pseudo', j
            if i == j + 1 or (i == j + 2 and _article(tokens[j + 1])):
                return 'fp', j
    return None, None


def _row(tokens, verb, script, section):
    if verb is None:
        kind, subj = _span_special(tokens, script)
        return {
            'section': section, 'script': script, 'pattern': kind or 'none',
            'old': 'none',
            'verb': '', 'subj': tokens[subj]['form'] if subj is not None else '',
            'obj': '', 'rest': bool(subj is not None and restored(tokens[subj])),
            'dat_after': 0, 'dat_before': 0, 'adv_after': 0, 'adv_before': 0,
        }
    subj = _subject(tokens, verb, script)
    old_subj = _suffix_subject(tokens, verb, script) if script != 'G' else subj
    obj = _object(tokens, verb, subj, script)
    old_obj = _object(tokens, verb, old_subj, script)
    used = {verb, subj, obj}
    rest = restored(tokens[verb]) or any(restored(tokens[i]) for i in (subj, obj) if i is not None)
    dat_after = dat_before = adv_after = adv_before = 0
    for i, tok in enumerate(tokens):
        adv = tok['gloss'] == 'ADV' or (script == 'G' and tok['gloss'] == 'PREP') or (script != 'G' and _prep(tok, script))
        if script == 'G' and _dat(tok['gloss']) and not _governed(tokens, i, script):
            if i > verb:
                dat_after += 1
            elif i < verb:
                dat_before += 1
        elif script != 'G' and _benef(tokens, i, script):
            if i > verb:
                dat_after += 1
            elif i < verb:
                dat_before += 1
        if adv and tok['gloss'] != 'ADV':
            # a preposition is the adverbial phrase; ADV is too
            pass
        if tok['gloss'] == 'ADV' or (script == 'G' and tok['gloss'] == 'PREP') or (script != 'G' and tok['gloss'] in PREP_H):
            if i > verb:
                adv_after += 1
            elif i < verb:
                adv_before += 1
    pattern = _special(tokens, verb, subj, script) or _pattern(verb, subj, obj)
    old = _pattern(verb, old_subj, old_obj)
    return {
        'section': section, 'script': script,
        'pattern': pattern, 'old': old,
        'verb': tokens[verb]['form'],
        'subj': tokens[subj]['form'] if subj is not None else '',
        'obj': tokens[obj]['form'] if obj is not None else '',
        'rest': rest,
        'dat_after': dat_after, 'dat_before': dat_before,
        'adv_after': adv_after, 'adv_before': adv_before,
    }


def _benef(tokens, index, script):
    """n plus a suffix, or a gloss already marked as dative or recipient."""
    tok = tokens[index]
    if tok['gloss'] in ('DAT', 'RCPT', 'BEN'):
        return True
    form = tok['form'].strip('()')
    if form == 'n' and index + 1 < len(tokens) and _suffix(tokens[index + 1], script):
        return True
    return False


GIVE_ORDERS = ('RT', 'TR', 'T', 'R', 'N')


def _give_verb(tok, script):
    """Hieroglyphic rdj/dj, Demotic dj, and Greek δίδωμι. Birth and δωρέομαι are not these."""
    gloss = tok['gloss']
    if gloss.startswith('give') and not gloss.startswith('give_birth'):
        return True
    if script != 'G':
        return False
    bare = ''.join(ch for ch in unicodedata.normalize('NFD', tok['form']) if not unicodedata.combining(ch))
    return bare.startswith(('διδ', 'δεδωκ', 'δωκ', 'δοθ', 'δουν', 'δωσ', 'διδω'))


def _inner_verb(tok, script):
    """A verb written after give, other than give itself.

    A Greek participle can be the theme, so it does not end the stretch.
    """
    if _give_verb(tok, script):
        return False
    if script == 'G':
        return finite(tok, script)
    gloss = tok['gloss']
    if any(mark in gloss for mark in ('INF', 'PTCP', 'SBJV', 'IMP', 'IPFV', 'PFV', 'ANT')):
        return True
    if finite(tok, script):
        return True
    head = gloss.split('\\')[0].split('=')[0].split(':')[0]
    return head in D_VERBS or head in ('appear', 'complete', 'great', 'stand', 'recognize', 'be', 'slay', 'do', 'happen')


def _dative_at(tokens, index, script):
    """The dative n, or a Greek dative that is not an article and not after a preposition."""
    tok = tokens[index]
    gloss = tok['gloss']
    if script == 'G':
        parts = gloss.split('.')
        if parts[0] in ('N', 'NAME', 'PRON', 'ADJ') and 'DAT' in parts and not _governed(tokens, index, script):
            return True
        return False
    if gloss in ('RCPT', 'DAT', 'BEN') or gloss.startswith('BEN'):
        return True
    form = re.sub(r'[()⌈⌉\[\]]', '', tok['form'])
    return form == 'n' and index + 1 < len(tokens) and _suffix(tokens[index + 1], script)


def _theme_at(tokens, index, script):
    """A bare noun, or a Greek accusative noun. An accusative participle counts when no noun does."""
    tok = tokens[index]
    gloss = tok['gloss']
    if script == 'G':
        if _governed(tokens, index, script):
            return False
        parts = gloss.split('.')
        if 'ACC' not in parts or 'DAT' in parts:
            return False
        return parts[0] in ('N', 'NAME') or 'PTCP' in gloss
    if _name(tok):
        return True
    if script == 'H':
        return _noun_h(gloss)
    if gloss.startswith(('DEF', 'PREP', 'REL', 'CNJ', 'POSS', 'CIRC', 'INDF', 'ORD', '3')):
        return False
    if any(mark in gloss for mark in ('INF', 'PTCP', 'SBJV')):
        return False
    if gloss in ('OBJ', 'PREP', 'DAT', 'RCPT', 'CIRC') or gloss.startswith('BEN'):
        return False
    head = gloss.split('\\')[0].split('=')[0].split(':')[0]
    if head in D_VERBS or head in ('appear', 'complete', 'great', 'stand', 'happen', 'slay', 'do', 'be'):
        return False
    if _noun_d(gloss):
        return True
    return bool(re.fullmatch(r'[A-Za-z].*', gloss))


def _skip_phrase(tokens, index, stop, script):
    while index < stop and _article(tokens[index]):
        index += 1
    if index < stop and (_suffix(tokens[index], script) or _theme_at(tokens, index, script) or _name(tokens[index])):
        index += 1
    return index


def _give_pair(tokens, verb, stop, script):
    """Theme and recipient written after the verb, before another verb."""
    index = verb + 1
    if index < stop and _suffix(tokens[index], script) and tokens[index]['gloss'] != '-IMPRS':
        index += 1
    theme = recip = None
    while index < stop:
        if _inner_verb(tokens[index], script):
            break
        if _dative_at(tokens, index, script):
            start = index
            if script == 'G':
                while start > verb and tokens[start - 1]['gloss'].startswith('ART'):
                    start -= 1
            if recip is None:
                recip = start
            index += 1
            if script != 'G' and index < stop and _suffix(tokens[index], script):
                index += 1
            continue
        if _prep(tokens[index], script) and not _dative_at(tokens, index, script):
            break
        if theme is None and _theme_at(tokens, index, script):
            theme = index
        index += 1
    return theme, recip


def _give_order(theme, recip):
    if theme is None and recip is None:
        return 'N'
    if theme is None:
        return 'R'
    if recip is None:
        return 'T'
    if theme < recip:
        return 'TR'
    return 'RT'


def give_clauses():
    """Every rdj/dj, Demotic dj, and δίδωμι, and the order of theme and recipient after the verb."""
    IL.build.cache_clear()
    data = IL.build()
    found = []
    for section, block in data.items():
        groups = (
            ('H', [block['H']]),
            ('D', block['D']),
            ('G', [block['G']] if block['G'] else []),
        )
        for script, sentences in groups:
            for tokens in sentences:
                if not tokens:
                    continue
                verbs = [i for i, tok in enumerate(tokens) if _give_verb(tok, script)]
                for n, verb in enumerate(verbs):
                    stop = verbs[n + 1] if n + 1 < len(verbs) else len(tokens)
                    theme, recip = _give_pair(tokens, verb, stop, script)
                    found.append({
                        'section': section,
                        'script': script,
                        'verb': tokens[verb]['form'],
                        'order': _give_order(theme, recip),
                        'theme': tokens[theme]['form'] if theme is not None else '',
                        'recip': tokens[recip]['form'] if recip is not None else '',
                    })
    return found


def frames():
    """Give and set-up, one cell per section per script: the frame forms in written order."""
    out = {'give': {}, 'setup': {}}
    groups = (('give', PF.GIVE), ('setup', PF.SETUP))
    data = IL.build()
    for key, rows in groups:
        for script, section, forms, _event, _ja, _en in rows:
            bag = out[key].setdefault(section, {'H': [], 'D': [], 'G': []})
            tokens = _tokens(data, section, script)
            found = []
            for form in forms:
                if any(_same(tok['form'], form) for tok in tokens):
                    found.append(form)
            if found:
                bag[script].append(found)
    return out


def _tokens(data, section, script):
    if section not in data:
        return []
    if script == 'D':
        return [tok for row in data[section]['D'] for tok in row]
    return list(data[section][script])


def _same(token, form):
    return IL.stem(token) == IL.stem(form) or IL.letters(token) == IL.letters(form)


def compute():
    IL.build.cache_clear()
    data = IL.build()
    rows = []
    for section, block in data.items():
        rows.extend(clause_rows(block['H'], 'H', section))
        for sent in block['D']:
            rows.extend(clause_rows(sent, 'D', section))
        if block['G']:
            rows.extend(clause_rows(block['G'], 'G', section))
    counts = {script: {name: 0 for name in PATTERNS} for script in ('H', 'D', 'G')}
    before = {script: {name: 0 for name in PATTERNS} for script in ('H', 'D', 'G')}
    rest = {script: {name: 0 for name in PATTERNS} for script in ('H', 'D', 'G')}
    extra = {script: {'dat_after': 0, 'dat_before': 0, 'adv_after': 0, 'adv_before': 0, 'clauses': 0, 'verb_only': 0} for script in ('H', 'D', 'G')}
    for row in rows:
        counts[row['script']][row['pattern']] += 1
        old = row.get('old') or 'none'
        if old not in before[row['script']]:
            old = 'none'
        before[row['script']][old] += 1
        if row['rest']:
            rest[row['script']][row['pattern']] += 1
        ex = extra[row['script']]
        if row['pattern'] not in NONFINITE:
            ex['clauses'] += 1
        if row['pattern'] == 'V':
            ex['verb_only'] += 1
        for key in ('dat_after', 'dat_before', 'adv_after', 'adv_before'):
            ex[key] += row[key]
    return {
        'rows': rows, 'counts': counts, 'before': before, 'rest': rest, 'extra': extra,
        'frames': frames(), 'recon': reconcile(counts, rows), 'recon_before': reconcile(before, rows),
    }


PRON_ROLES = ('subj', 'obj', 'dat')
PRON_PLACES = ('before', 'after', 'alone')


def _verb_token(tok, script):
    """A verb form that can take a post-verbal pronoun. An adjective stative does not."""
    if _adj_stat(tok):
        return False
    gloss = tok['gloss']
    if finite(tok, script):
        return True
    if any(mark in gloss for mark in ('INF', 'PTCP', 'IMP')):
        return True
    return 'RES' in gloss


def _personal_suffix(tok, script):
    return _suffix(tok, script) and tok['gloss'] not in ('-IMPRS',)


def _dependent(tok, script):
    """The dependent pronoun, not a noun that is spelled like one."""
    if script == 'D' and tok['gloss'] == 'OBJ' and tok['form'] in ('st', 'sw', 'sj', 'sy'):
        return True
    if script == 'H' and (tok['gloss'] in ('DEP', 'OBJ') or tok['gloss'].startswith('DEP')):
        return True
    return False


def _dative_marker(tok):
    gloss = tok['gloss']
    return gloss in ('RCPT', 'DAT', 'BEN', 'RCPT=', 'BEN=') or gloss.startswith(('BEN', 'RCPT', 'DAT'))


def _full_noun(tok, script):
    if _personal_suffix(tok, script) or _dependent(tok, script):
        return False
    if script == 'G':
        return tok['gloss'].split('.')[0] in ('N', 'NAME')
    return _nominal(tok, script)


def _prep_phrase(tok, script):
    if script == 'G':
        return tok['gloss'] == 'PREP'
    return _prep(tok, script)


def _greek_argument(tok):
    """An unstressed or αὐτ- pronoun in nominative, accusative, or dative, not after a preposition."""
    gloss = tok['gloss']
    if not gloss.startswith('PRON'):
        return None
    form = tok['form']
    bare = ''.join(ch for ch in unicodedata.normalize('NFD', form) if not unicodedata.combining(ch))
    enclitic = bare in {'με', 'μου', 'μοι', 'σε', 'σου', 'σοι', 'μιν', 'ἑ', 'οἱ', 'νιν', 'σφε', 'σφι'}
    autos = 'αὐτ' in form or 'αὑτ' in form or bare.startswith(('αυτ', 'αὑτ'))
    if not enclitic and not autos:
        return None
    parts = set(gloss.split('.'))
    if 'DAT' in parts:
        return 'dat'
    if 'ACC' in parts and 'NOM' not in parts:
        return 'obj'
    if 'NOM' in parts and 'ACC' not in parts:
        return 'subj'
    return None


def _pronoun_place(indices, pronoun):
    if not indices:
        return 'alone'
    if all(index > pronoun for index in indices):
        return 'before'
    return 'after'


def pronoun_places():
    """Post-verbal subject, object, and dative pronouns against later nouns and phrases.

    A suffix on the finite verb is the subject. A suffix on the infinitive is the
    object. A dependent pronoun is the object. n, or a word glossed as dative or
    recipient, plus a suffix is the dative. Greek role is the case of an αὐτ- form
    or an enclitic personal pronoun that does not stand after a preposition.
    """
    IL.build.cache_clear()
    data = IL.build()
    found = []
    groups = []
    for section, block in data.items():
        groups.append(('H', section, [block['H']]))
        groups.append(('D', section, block['D']))
        groups.append(('G', section, [block['G']] if block['G'] else []))
    for script, section, sentences in groups:
        for tokens in sentences:
            if not tokens:
                continue
            verbs = [i for i, tok in enumerate(tokens) if _verb_token(tok, script)]
            for n, verb in enumerate(verbs):
                stop = verbs[n + 1] if n + 1 < len(verbs) else len(tokens)
                for index in range(verb + 1, stop):
                    tok = tokens[index]
                    role = None
                    own_prep = None
                    if script == 'G':
                        if _governed(tokens, index, script):
                            continue
                        role = _greek_argument(tok)
                    elif _personal_suffix(tok, script) and index > 0 and _dative_marker(tokens[index - 1]):
                        role = 'dat'
                        own_prep = index - 1
                    elif _personal_suffix(tok, script) and index > 0 and _verb_token(tokens[index - 1], script):
                        role = 'obj' if 'INF' in tokens[index - 1]['gloss'] else 'subj'
                    elif _dependent(tok, script):
                        role = 'obj'
                    if role is None:
                        continue
                    anchors = [
                        other for other in range(verb + 1, stop)
                        if other != own_prep and (_full_noun(tokens[other], script) or _prep_phrase(tokens[other], script))
                    ]
                    found.append({
                        'section': section,
                        'script': script,
                        'verb': tokens[verb]['form'],
                        'pron': tok['form'],
                        'role': role,
                        'place': _pronoun_place(anchors, index),
                    })
    return found


def reconcile(counts, rows):
    """Finite clauses plus non-finite clauses, which must equal the clause total."""
    out = {}
    for script in ('H', 'D', 'G'):
        finite = sum(number for name, number in counts[script].items() if name not in NONFINITE)
        nonfinite = sum(counts[script][name] for name in NONFINITE)
        total = sum(1 for row in rows if row['script'] == script)
        out[script] = {'fin': finite, 'nonfin': nonfinite, 'all': total}
    return out
