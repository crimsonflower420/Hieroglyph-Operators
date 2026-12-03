"""Word order of the finite verb, the overt subject and the overt object.

Each clause is the stretch around one finite verb in the interlinear. The
labels are the order of those words. S and O are read off the gloss: a
nominative for Greek, a suffix pronoun written next to the verb for Egyptian;
an accusative noun not after a preposition for Greek, a bare noun before the
next preposition for Egyptian. A count that uses a restored word is marked.
"""
from __future__ import annotations

import re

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
PATTERNS = ('V', 'VS', 'SV', 'VO', 'OV', 'VSO', 'SVO', 'VOS', 'OVS', 'SOV', 'OSV', 'none')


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
        return g.endswith(':REL') or g.endswith('REL')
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
    if any(x in gloss for x in ('INF', 'PTCP', 'IPFV', 'PFV', 'SBJV', 'ANT', 'RES', 'PASS', 'REL')):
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
    if g in PREP_H or g.startswith('PREP'):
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


def _subject(tokens, verb, script):
    if script == 'G':
        for i in range(len(tokens)):
            if _nom(tokens[i]['gloss']) and _nearest_head(tokens, i, script) == verb:
                return i
        return None
    # The suffix written as the next word, or the word after =tw.
    nxt = verb + 1
    if nxt < len(tokens) and tokens[nxt]['gloss'] in ('-IMPRS',) and script == 'H':
        nxt += 1
    if nxt < len(tokens) and _suffix(tokens[nxt], script):
        return nxt
    return None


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


def _row(tokens, verb, script, section):
    if verb is None:
        return {
            'section': section, 'script': script, 'pattern': 'none',
            'verb': '', 'subj': '', 'obj': '', 'rest': False,
            'dat_after': 0, 'dat_before': 0, 'adv_after': 0, 'adv_before': 0,
        }
    subj = _subject(tokens, verb, script)
    obj = _object(tokens, verb, subj, script)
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
    return {
        'section': section, 'script': script,
        'pattern': _pattern(verb, subj, obj),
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
    rest = {script: {name: 0 for name in PATTERNS} for script in ('H', 'D', 'G')}
    extra = {script: {'dat_after': 0, 'dat_before': 0, 'adv_after': 0, 'adv_before': 0, 'clauses': 0, 'verb_only': 0} for script in ('H', 'D', 'G')}
    for row in rows:
        counts[row['script']][row['pattern']] += 1
        if row['rest']:
            rest[row['script']][row['pattern']] += 1
        ex = extra[row['script']]
        if row['pattern'] != 'none':
            ex['clauses'] += 1
        if row['pattern'] == 'V':
            ex['verb_only'] += 1
        for key in ('dat_after', 'dat_before', 'adv_after', 'adv_before'):
            ex[key] += row[key]
    return {'rows': rows, 'counts': counts, 'rest': rest, 'extra': extra, 'frames': frames()}
