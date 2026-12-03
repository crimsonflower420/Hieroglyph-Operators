"""Tense and aspect of the verbs in each aligned section.

An aligned clause is one RSO section. The form is read off the interlinear
gloss and the spelling. Allen’s names on the hieroglyphs are a hypothesis.
Simpson’s names on the Demotic are the names already used for these spellings.
A gloss that does not decide the form is footnoted and is not given a second name.
"""
from __future__ import annotations

import interlinear as IL

# Hieroglyphic form names, in table order.
H_FORMS = ('sdmf', 'sdmnf', 'sdmw', 'sdmtw', 'stative', 'inf', 'ptcp', 'imp')
# Demotic form names. A second tense is not separated: j.jr is glossed as a participle.
D_FORMS = ('perfect', 'conjunctive', 'inf', 'fp', 'ptcp')
# Greek tense-aspect stems.
G_STEMS = ('prs', 'aor', 'pf', 'fut')
G_MOODS = ('IND', 'SBJV', 'OPT', 'IMP', 'INF', 'PTCP')

H_LABEL = {
    'sdmf': ('sḏm.f', 'sḏm.f'),
    'sdmnf': ('sḏm.n.f', 'sḏm.n.f'),
    'sdmw': ('sḏm.w', 'sḏm.w'),
    'sdmtw': ('sḏm.tw', 'sḏm.tw'),
    'stative': ('状態形', 'stative'),
    'inf': ('不定詞', 'infinitive'),
    'ptcp': ('分詞の綴り', 'participle'),
    'imp': ('命令', 'imperative'),
}
D_LABEL = {
    'perfect': ('完了', 'perfect'),
    'conjunctive': ('接続法', 'conjunctive'),
    'inf': ('不定詞', 'infinitive'),
    'fp': ('第一現在', 'First Present'),
    'ptcp': ('分詞の綴り', 'participle'),
}
G_LABEL = {
    'prs': ('現在', 'present'),
    'aor': ('アオリスト', 'aorist'),
    'pf': ('完了', 'perfect'),
    'fut': ('未来', 'future'),
}
MOOD_LABEL = {
    'IND': ('直説法', 'indicative'),
    'SBJV': ('SBJV', 'subjunctive'),
    'OPT': ('希求法', 'optative'),
    'IMP': ('命令', 'imperative'),
    'INF': ('不定詞', 'infinitive'),
    'PTCP': ('分詞の綴り', 'participle'),
}

_D_HEAD = {
    'give', 'do', 'happen', 'say', 'stand', 'appear', 'write', 'slay', 'reach',
    'complete', 'establish', 'illuminate', 'place', 'wish', 'remain', 'put', 'be',
    'gather', 'increase', 'protect',
}
# Heads the order count already treats as verbs. The others are read off a one-word gloss.
_D_SURE = {
    'give', 'do', 'happen', 'say', 'stand', 'appear', 'write', 'slay', 'reach',
    'complete', 'establish', 'illuminate', 'place', 'wish', 'remain', 'put',
}
_ADJ_RES = ('great', 'holy', 'perfect', 'beloved', 'good')


def _head(gloss):
    return gloss.split('\\')[0].split('=')[0].split(':')[0]


def _has(gloss, mark):
    """A gloss mark. PFV does not match the end of IPFV."""
    if mark == 'PFV':
        return 'PFV' in gloss.replace('IPFV', '')
    return mark in gloss


def _h_skip(tok):
    gloss = tok['gloss']
    form = tok['form']
    if gloss.startswith('-') or form in ('=tw', '[=tw]', '.tw'):
        return True
    if gloss == 'REL':
        return True
    return False


def _h_one(tok):
    """(label, notes) or None. notes is a tuple of footnote ids."""
    if _h_skip(tok):
        return None
    gloss = tok['gloss']
    form = tok['form']
    notes = []
    if '(?)' in gloss or 'oder' in gloss:
        notes.append('gloss-unsure')
    if _has(gloss, 'IMP') and not _has(gloss, 'IMPRS') and not _has(gloss, 'IPFV'):
        return 'imp', tuple(notes)
    if _has(gloss, 'INF') or _has(gloss, 'NMLZ'):
        return 'inf', tuple(notes)
    if _has(gloss, 'RES'):
        if any(gloss.startswith(stem) for stem in _ADJ_RES):
            return None
        return 'stative', tuple(notes)
    if _has(gloss, 'PASS') or _has(gloss, 'IMPRS'):
        if 'tw' in form:
            return 'sdmtw', tuple(notes)
        if _has(gloss, 'PFV') or _has(gloss, 'PTCP') or 'PTCT' in gloss:
            notes.append('pass-gloss')
        return 'sdmw', tuple(notes)
    if _has(gloss, 'PTCP') or 'PTCT' in gloss:
        return 'ptcp', tuple(notes)
    if _has(gloss, 'ANT') or ('.n' in form and _has(gloss, 'PFV')):
        if form.startswith('['):
            notes.append('stem-lost')
        return 'sdmnf', tuple(notes)
    if _has(gloss, 'IPFV') or _has(gloss, 'PFV') or _has(gloss, 'SBJV') or _has(gloss, 'REL'):
        if _has(gloss, 'PFV') and '.n' not in form and not _has(gloss, 'ANT'):
            notes.append('pfv-no-n')
        if _has(gloss, 'REL'):
            notes.append('relative')
        return 'sdmf', tuple(notes)
    return None


def _nominal_d(tok):
    gloss = tok['gloss']
    if gloss.startswith(('DEF', 'PREP', 'REL', 'CNJ', 'POSS', 'CIRC', '3', 'INDF', 'ADJ')):
        return False
    if 'INF' in gloss or 'PTCP' in gloss:
        return False
    if _head(gloss) in _D_HEAD:
        return False
    return '(' in gloss or gloss.endswith('\\PL') or gloss in ('property', 'temple', 'gold', 'silver', 'grain')


def _conjunctive_indexes(tokens):
    """The verb after mtw and its subject. Possessive mtw is not this mtw."""
    found = set()
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok['gloss'] == 'CNJ' and tok['form'] == 'mtw':
            j = i + 1
            if j < len(tokens) and tokens[j]['form'].startswith('='):
                j += 1
            else:
                while j < len(tokens) and tokens[j]['gloss'].startswith(('DEF', 'INDF')):
                    j += 1
                if j < len(tokens) and (_nominal_d(tokens[j]) or '(' in tokens[j]['gloss']):
                    j += 1
            if j < len(tokens) and tokens[j]['gloss'] not in ('PREP', 'CNJ'):
                found.add(j)
            i = max(j + 1, i + 1)
        else:
            i += 1
    return found


def _fp_indexes(tokens):
    """Simpson’s First Present: a noun, then an infinitive, not after j.jr."""
    found = set()
    for i, tok in enumerate(tokens):
        if 'INF' not in tok['gloss']:
            continue
        j = i - 1
        while j >= 0 and tokens[j]['gloss'].startswith(('DEF', 'INDF')):
            j -= 1
        if j < 0 or not _nominal_d(tokens[j]):
            continue
        if any(tokens[k]['gloss'] == 'do\\PTCP' for k in range(j)):
            continue
        if i == j + 1 or (i == j + 2 and tokens[j + 1]['gloss'].startswith(('DEF', 'INDF'))):
            found.add(i)
    return found


def _d_verbs(tokens):
    conj = _conjunctive_indexes(tokens)
    fp = _fp_indexes(tokens)
    out = []
    for i, tok in enumerate(tokens):
        gloss = tok['gloss']
        if gloss == 'PST' or tok['form'].startswith('wn-n'):
            continue
        label = None
        notes = []
        if i in conj:
            label = 'conjunctive'
            if _head(gloss) not in _D_HEAD and 'INF' not in gloss and 'PTCP' not in gloss:
                notes.append('gloss-unsure')
        elif gloss == 'do\\PTCP' or (gloss.startswith('do') and 'PTCP' in gloss):
            label = 'ptcp'
            # A noun between j.jr and a later infinitive is the shape of a second tense.
            for k in range(i + 1, min(i + 8, len(tokens))):
                if 'INF' in tokens[k]['gloss'] and any(_nominal_d(tokens[n]) for n in range(i + 1, k)):
                    notes.append('second-possible')
                    break
        elif i in fp:
            label = 'fp'
        elif 'INF' in gloss:
            label = 'inf'
        elif _head(gloss) in _D_HEAD and 'PTCP' not in gloss and '=' not in gloss.split('\\')[0]:
            # A gloss like place=Apis is a compound noun, not the verb place.
            label = 'perfect'
            if _head(gloss) not in _D_SURE:
                notes.append('gloss-unsure')
            if i > 0 and 'INF' in tokens[i - 1]['gloss']:
                notes.append('after-inf')
        if label is None:
            continue
        out.append({'form': tok['form'], 'label': label, 'notes': tuple(notes), 'index': i})
    return out


def _g_one(tok):
    gloss = tok['gloss']
    if gloss == 'IND':
        return None
    parts = gloss.split('.')
    mood = next((m for m in G_MOODS if m in parts), None)
    if mood is None and 'INF' in gloss:
        mood = 'INF'
    if mood is None and 'PTCP' in gloss:
        mood = 'PTCP'
    if mood is None:
        return None
    notes = []
    if 'FUT' in parts:
        stem = 'fut'
    elif 'AOR' in parts:
        stem = 'aor'
    elif 'PF' in parts:
        stem = 'pf'
    elif 'PRS' in parts or 'IMPF' in parts:
        stem = 'prs'
        if 'IMPF' in parts:
            notes.append('imperfect')
    elif tok['form'] == 'ἱδρύσασθαι':
        # The voice page already calls this an aorist middle infinitive. The gloss does not.
        stem = 'aor'
        notes.append('stem-from-voice')
    else:
        stem = None
        notes.append('no-stem')
    if stem is None:
        return {'form': tok['form'], 'stem': None, 'mood': mood, 'notes': tuple(notes), 'gloss': gloss}
    return {'form': tok['form'], 'stem': stem, 'mood': mood, 'notes': tuple(notes), 'gloss': gloss}


def _h_verbs(tokens):
    out = []
    for i, tok in enumerate(tokens):
        got = _h_one(tok)
        if got is None:
            continue
        label, notes = got
        out.append({'form': tok['form'], 'label': label, 'notes': notes, 'index': i})
    return out


def _g_verbs(tokens):
    out = []
    for i, tok in enumerate(tokens):
        got = _g_one(tok)
        if got is None:
            continue
        got['index'] = i
        out.append(got)
    return out


def _flat(block, script):
    if script == 'D':
        return [tok for row in block['D'] for tok in row]
    return block[script]


def compute():
    IL.build.cache_clear()
    data = IL.build()
    sections = []
    for section, block in data.items():
        row = {
            'section': section,
            'H': _h_verbs(_flat(block, 'H')),
            'D': _d_verbs(_flat(block, 'D')),
            'G': _g_verbs(_flat(block, 'G')),
        }
        sections.append(row)
    return {'sections': sections, 'cross': _cross(sections), 'notes': _notes(sections)}


def _cross(sections):
    """A section is counted once in a cell when it has that form and that Greek stem."""
    h = {a: {b: [] for b in G_STEMS} for a in H_FORMS}
    d = {a: {b: [] for b in G_STEMS} for a in D_FORMS}
    one = []
    for row in sections:
        g_stems = {verb['stem'] for verb in row['G'] if verb['stem']}
        h_labels = {verb['label'] for verb in row['H']}
        d_labels = {verb['label'] for verb in row['D']}
        for label in h_labels:
            for stem in g_stems:
                h[label][stem].append(row['section'])
        for label in d_labels:
            for stem in g_stems:
                d[label][stem].append(row['section'])
        if len(h_labels) == 1 and len(g_stems) == 1:
            one.append({'section': row['section'], 'H': next(iter(h_labels)), 'G': next(iter(g_stems)), 'side': 'H'})
        if len(d_labels) == 1 and len(g_stems) == 1:
            one.append({'section': row['section'], 'D': next(iter(d_labels)), 'G': next(iter(g_stems)), 'side': 'D'})
    return {'H': h, 'D': d, 'one': one}


def _notes(sections):
    bag = []
    for row in sections:
        for script in 'HD':
            for verb in row[script]:
                for note in verb['notes']:
                    bag.append((row['section'], script, verb['form'], verb['label'], note))
        for verb in row['G']:
            for note in verb['notes']:
                bag.append((row['section'], 'G', verb['form'], verb.get('stem'), note))
    return bag


def expect(data=None):
    """Every data-k on /tense. Cell counts are sections, not tokens."""
    data = data or compute()
    out = counts(data)
    for label in H_FORMS:
        for stem in G_STEMS:
            out[f'xh-{label}-{stem}'] = len(data['cross']['H'][label][stem])
    for label in D_FORMS:
        for stem in G_STEMS:
            out[f'xd-{label}-{stem}'] = len(data['cross']['D'][label][stem])
    return out


def counts(data=None):
    """Headline numbers for the audit and /findings."""
    data = data or compute()
    out = {}
    for label in H_FORMS:
        out[f'h-{label}'] = sum(1 for row in data['sections'] for verb in row['H'] if verb['label'] == label)
    for label in D_FORMS:
        out[f'd-{label}'] = sum(1 for row in data['sections'] for verb in row['D'] if verb['label'] == label)
    for stem in G_STEMS:
        out[f'g-{stem}'] = sum(1 for row in data['sections'] for verb in row['G'] if verb['stem'] == stem)
    out['g-nostem'] = sum(1 for row in data['sections'] for verb in row['G'] if not verb['stem'])
    out['g-impf'] = sum(1 for row in data['sections'] for verb in row['G'] if 'imperfect' in verb['notes'])
    out['second'] = sum(1 for _s, _sc, _f, _l, note in data['notes'] if note == 'second-possible')
    out['unsure'] = sum(1 for _s, _sc, _f, _l, note in data['notes'] if note == 'gloss-unsure')
    # One-to-one sections: a single hieroglyphic form and a single Greek stem.
    one_h = [row for row in data['cross']['one'] if row['side'] == 'H']
    one_d = [row for row in data['cross']['one'] if row['side'] == 'D']
    out['one-h'] = len(one_h)
    out['one-d'] = len(one_d)
    out['one-h-sdmf-aor'] = sum(1 for row in one_h if row['H'] == 'sdmf' and row['G'] == 'aor')
    out['one-h-inf-prs'] = sum(1 for row in one_h if row['H'] == 'inf' and row['G'] == 'prs')
    out['one-d-pf-aor'] = sum(1 for row in one_d if row['D'] == 'perfect' and row['G'] == 'aor')
    out['one-d-cnj-prs'] = sum(1 for row in one_d if row['D'] == 'conjunctive' and row['G'] == 'prs')
    out['one-d-cnj-aor'] = sum(1 for row in one_d if row['D'] == 'conjunctive' and row['G'] == 'aor')
    out['aligned'] = sum(1 for row in data['sections'] if row['H'] and row['G'])
    out['aligned-d'] = sum(1 for row in data['sections'] if row['D'] and row['G'])
    return out
