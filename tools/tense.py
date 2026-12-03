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
# perfect is only Simpson's ḏy=f sḏm / jr=f sḏm. A bare verb whose gloss names no
# tense is unmarked, not that perfect.
D_FORMS = ('perfect', 'sdmf', 'unmarked', 'conjunctive', 'inf', 'infprep', 'fp', 'ptcp', 'rel', 'circ')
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
    'sdmf': ('接尾の完了', 'suffix perfect'),
    'unmarked': ('時制なし', 'no tense in the gloss'),
    'conjunctive': ('接続法', 'conjunctive'),
    'inf': ('不定詞', 'infinitive'),
    'infprep': ('前置詞の不定詞', 'infinitive after a preposition'),
    'fp': ('第一現在', 'First Present'),
    'ptcp': ('分詞の綴り', 'participle'),
    'rel': ('関係', 'relative'),
    'circ': ('状況', 'circumstantial'),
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


def _suffix_pronoun(tok):
    return tok['form'].startswith('=') and tok['gloss'] in ('3SG.M', '3SG.F', '3PL', '1SG', '2SG.M', '2SG.F')


def _lexical_after_aux(tok):
    """The sḏm of ḏy=f sḏm: a verb, not a noun."""
    gloss = tok['gloss']
    if gloss.startswith(('PREP', 'DEF', 'INDF', 'POSS', 'CNJ', 'REL', 'CIRC', 'ADJ')):
        return False
    if '(' in gloss and 'INF' not in gloss and _head(gloss) not in _D_HEAD:
        return False
    return _head(gloss) in _D_HEAD or 'INF' in gloss


def _periphrastic(tokens):
    """Simpson's perfect is ḏy=f sḏm or jr=f sḏm, not every verb whose gloss names no tense."""
    aux = {}
    lex = {}
    for i, tok in enumerate(tokens):
        if 'INF' in tok['gloss'] or 'PTCP' in tok['gloss']:
            continue
        if _head(tok['gloss']) not in ('give', 'do'):
            continue
        if i + 2 >= len(tokens) or not _suffix_pronoun(tokens[i + 1]):
            continue
        nxt = tokens[i + 2]
        if not _lexical_after_aux(nxt):
            continue
        aux[i] = i + 2
        lex[i + 2] = i
    return aux, lex


def _prep(tok):
    return tok['gloss'] == 'PREP' or tok['gloss'].startswith('PREP')


def _rel_gloss(tok):
    return tok['gloss'] == 'REL' or tok['gloss'].startswith('REL')


def _circ_gloss(tok):
    return tok['gloss'] == 'CIRC'


def _certain_form(tokens, i):
    """Simpson's form read off the spelling around a verb whose gloss names no tense.

    Returns (label, notes). label is None when the spelling does not decide.
    """
    tok = tokens[i]
    prev = tokens[i - 1] if i else None
    prev2 = tokens[i - 2] if i >= 2 else None
    nxt = tokens[i + 1] if i + 1 < len(tokens) else None
    if prev is not None and _prep(prev):
        return 'infprep', ()
    if prev is not None and _rel_gloss(prev) and 'CIRC' not in prev['gloss']:
        return 'rel', ()
    if prev is not None and _suffix_pronoun(prev) and prev2 is not None and _rel_gloss(prev2):
        return 'rel', ()
    if prev is not None and _suffix_pronoun(prev) and prev2 is not None and _circ_gloss(prev2):
        return 'circ', ()
    if nxt is not None and _suffix_pronoun(nxt):
        blocked = prev is not None and (
            _prep(prev) or _rel_gloss(prev) or _circ_gloss(prev) or prev['gloss'] in ('CNJ', 'INF')
            or 'PTCP' in prev['gloss'] or 'INF' in prev['gloss'])
        # A relative converter a few words back leaves the suffix conjugation ambiguous.
        if any(_rel_gloss(earlier) for earlier in tokens[max(0, i - 4):i]):
            blocked = True
        if not blocked:
            return 'sdmf', ('sdmf',)
    # Looked at, and the spelling does not decide.
    why = []
    if prev is not None and prev['gloss'] == 'do\\PTCP':
        why.append('after-jjr')
    elif i > 0 and 'INF' in tokens[i - 1]['gloss']:
        why.append('after-inf')
    else:
        why.append('form-open')
    return None, tuple(why)


def _d_verbs(tokens):
    conj = _conjunctive_indexes(tokens)
    fp = _fp_indexes(tokens)
    aux, lex = _periphrastic(tokens)
    out = []
    nouns = []
    for i, tok in enumerate(tokens):
        gloss = tok['gloss']
        if gloss == 'PST' or tok['form'].startswith('wn-n'):
            continue
        label = None
        notes = []
        if i in aux:
            label = 'perfect'
        elif i in conj:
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
        elif 'INF' in gloss or i in lex:
            label = 'inf'
            if i in lex:
                notes.append('periphrastic')
        elif _head(gloss) in _D_HEAD and '\\PL' in gloss and 'INF' not in gloss and 'PTCP' not in gloss:
            # place\PL is a plural noun. The head "place" is also a verb gloss.
            nouns.append(tok['form'])
            continue
        elif _head(gloss) in _D_HEAD and 'PTCP' not in gloss and '=' not in gloss.split('\\')[0]:
            # The gloss names no tense. A certain spelling is taken out of that residue.
            label, extra = _certain_form(tokens, i)
            notes.extend(extra)
            if label is None:
                label = 'unmarked'
                if _head(gloss) not in _D_SURE:
                    notes.append('gloss-unsure')
        if label is None:
            continue
        out.append({'form': tok['form'], 'label': label, 'notes': tuple(notes), 'index': i})
    return out, nouns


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


def _verb_at(verbs, index):
    if index is None:
        return None
    for verb in verbs:
        if verb['index'] == index:
            return verb
    return None


def _frame_verbs(form_lists, verbs):
    found = []
    seen = set()
    for forms in form_lists:
        for form in forms:
            want = IL.stem(form)
            if len(want) < 2:
                continue
            for verb in verbs:
                if verb['index'] in seen:
                    continue
                if IL.stem(verb['form']) == want:
                    found.append(verb)
                    seen.add(verb['index'])
                    break
    return found


def verb_pairs(sections, blocks):
    """An Egyptian verb paired with one Greek verb only by a link that names both."""
    import calque as CQ
    import page_frames as PF

    by = {row['section']: row for row in sections}
    pairs = []
    seen = set()

    def add(section, side, egy, greek, src):
        if egy is None or greek is None or not greek.get('stem'):
            return
        key = (section, side, egy['index'], greek['index'])
        if key in seen:
            return
        seen.add(key)
        pairs.append({'section': section, 'side': side, 'src': src, 'egy': egy, 'greek': greek})

    for section, forms in CQ.LEXICAL:
        if 'G' not in forms or section not in by:
            continue
        row = by[section]
        tokens = {script: _flat(blocks[section], script) for script in 'HDG'}
        greek = _verb_at(row['G'], CQ._locate_form(tokens['G'], forms['G']))
        for side in 'HD':
            if side not in forms:
                continue
            egy = _verb_at(row[side], CQ._locate_form(tokens[side], forms[side]))
            add(section, side, egy, greek, 'lexical')

    for _key, _ja, _en, rows in PF.FRAMES:
        for section in {row[1] for row in rows}:
            if section not in by:
                continue
            got = by[section]
            hv = _frame_verbs([row[2] for row in rows if row[0] == 'H' and row[1] == section], got['H'])
            dv = _frame_verbs([row[2] for row in rows if row[0] == 'D' and row[1] == section], got['D'])
            gv = _frame_verbs([row[2] for row in rows if row[0] == 'G' and row[1] == section], got['G'])
            # Two Greek verbs in one frame do not say which Egyptian verb is which.
            if len(gv) != 1:
                continue
            if len(hv) == 1:
                add(section, 'H', hv[0], gv[0], 'frame')
            if len(dv) == 1:
                add(section, 'D', dv[0], gv[0], 'frame')

    for section, block in blocks.items():
        row = by[section]
        for pair in block['pairs']:
            if pair['kind'] not in ('form', 'name') or not pair.get('same_role', True):
                continue
            ends = {script: index for script, index in pair['ends']}
            if 'G' not in ends:
                continue
            greek = _verb_at(row['G'], ends['G'])
            for side in 'HD':
                if side not in ends:
                    continue
                add(section, side, _verb_at(row[side], ends[side]), greek, pair['kind'])
    return pairs


def _vp_cross(pairs):
    grids = {'H': {}, 'D': {}}
    for pair in pairs:
        cell = grids[pair['side']].setdefault(pair['egy']['label'], {}).setdefault(pair['greek']['stem'], {})
        cell.setdefault(pair['greek']['mood'], []).append(pair)
    return grids


def compute():
    IL.build.cache_clear()
    data = IL.build()
    sections = []
    for section, block in data.items():
        demotic, nouns = _d_verbs(_flat(block, 'D'))
        row = {
            'section': section,
            'H': _h_verbs(_flat(block, 'H')),
            'D': demotic,
            'D_noun': nouns,
            'G': _g_verbs(_flat(block, 'G')),
        }
        sections.append(row)
    pairs = verb_pairs(sections, data)
    return {
        'sections': sections,
        'cross': _cross(sections),
        'notes': _notes(sections),
        'pairs': pairs,
        'vp': _vp_cross(pairs),
    }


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
    """Every data-k on /tense. Co-occurrence cells are sections. Verb cells are pairs."""
    data = data or compute()
    out = counts(data)
    for label in H_FORMS:
        for stem in G_STEMS:
            out[f'xh-{label}-{stem}'] = len(data['cross']['H'][label][stem])
    for label in D_FORMS:
        for stem in G_STEMS:
            out[f'xd-{label}-{stem}'] = len(data['cross']['D'][label][stem])
    for side, prefix in (('H', 'vh'), ('D', 'vd')):
        grid = data['vp'][side]
        for label, stems in grid.items():
            for stem, moods in stems.items():
                for mood, items in moods.items():
                    out[f'{prefix}-{label}-{stem}-{mood}'] = len(items)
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
    out['peri'] = sum(1 for _s, _sc, _f, _l, note in data['notes'] if note == 'periphrastic')
    out['d-noun'] = sum(len(row.get('D_noun') or []) for row in data['sections'])
    out['d-was'] = 43
    out['d-bare'] = 36
    out['vp'] = len(data['pairs'])
    out['vp-h'] = sum(1 for pair in data['pairs'] if pair['side'] == 'H')
    out['vp-d'] = sum(1 for pair in data['pairs'] if pair['side'] == 'D')
    out['vp-sdmnf-aor'] = sum(
        1 for pair in data['pairs']
        if pair['side'] == 'H' and pair['egy']['label'] == 'sdmnf' and pair['greek']['stem'] == 'aor')
    out['vp-h-inf-prs'] = sum(
        1 for pair in data['pairs']
        if pair['side'] == 'H' and pair['egy']['label'] == 'inf'
        and pair['greek']['stem'] == 'prs' and pair['greek']['mood'] == 'INF')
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
    out['one-d-un-aor'] = sum(1 for row in one_d if row.get('D') == 'unmarked' and row['G'] == 'aor')
    out['one-d-sdmf-aor'] = sum(1 for row in one_d if row.get('D') == 'sdmf' and row['G'] == 'aor')
    out['aligned'] = sum(1 for row in data['sections'] if row['H'] and row['G'])
    out['aligned-d'] = sum(1 for row in data['sections'] if row['D'] and row['G'])
    return out
