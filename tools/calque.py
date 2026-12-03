"""Whose order the hieroglyphic text follows, where a word is already aligned.

Alignments are the form-matched, name-matched, and frame links drawn on the
interlinear. A word-level pair is two aligned words that are neighbours in
the hieroglyphic order. They agree with another script when that script
writes them in the same left-to-right order. A phrase-level comparison is
the order of verb, subject, object, dative, and adverbial phrase among the
aligned words that are one of those.
"""
from __future__ import annotations

import interlinear as IL
import order_counts as OC

KINDS = ('both', 'demotic', 'greek', 'own')


def _flat(block, script):
    if script == 'H':
        return block['H']
    if script == 'D':
        return [tok for row in block['D'] for tok in row]
    return block['G']


def _adv(tok, script):
    if OC._dative_marker(tok):
        return False
    gloss = tok['gloss']
    if script == 'G':
        return gloss == 'PREP'
    if OC._prep(tok, script):
        return True
    return gloss in ('to', 'in', 'on', 'of', 'with', 'under', 'before', 'after', 'from')


def _role(tokens, index, script):
    tok = tokens[index]
    if OC._dative_marker(tok) or (script == 'G' and OC._dat(tok['gloss']) and not OC._governed(tokens, index, script)):
        return 'Dat'
    if _adv(tok, script):
        return 'Adv'
    if OC.finite(tok, script) or any(mark in tok['gloss'] for mark in ('INF', 'PTCP')):
        return 'V'
    if OC._personal_suffix(tok, script) and index and OC._verb_token(tokens[index - 1], script):
        return 'O' if 'INF' in tokens[index - 1]['gloss'] else 'S'
    if OC._dependent(tok, script):
        return 'O'
    if script == 'G' and OC._nom(tok['gloss']):
        return 'S'
    if script == 'G' and OC._acc_noun(tok['gloss']) and not OC._governed(tokens, index, script):
        return 'O'
    return None


def _host_role(tokens, index, script):
    """The role of a suffix, read off the word it is written on."""
    if index <= 0:
        return 'loose'
    host = tokens[index - 1]
    gloss = host['gloss']
    if OC._dative_marker(host):
        return 'dative'
    if host['form'] == 'mtw' or gloss in ('CNJ', 'COORD'):
        return 'conjunctive'
    if 'INF' in gloss:
        return 'infinitive'
    if OC.finite(host, script) or any(mark in gloss for mark in ('PTCP', 'SBJV', 'IPFV', 'PFV', 'IMP')):
        return 'verb'
    if gloss.startswith('POSS'):
        return 'possessive'
    if OC._prep(host, script) or gloss in ('under', 'ALL', 'to', 'PREP') or gloss.startswith(('in=', 'to=', 'on=')):
        return 'preposition'
    return 'noun'


def _suffix_same_role(tokens, ends):
    """A form-matched suffix counts only when both hosts give it the same role."""
    h = tokens['H'][ends['H']]
    if not (OC._personal_suffix(h, 'H') or h['form'].startswith('=')):
        return True
    if 'D' not in ends:
        return True
    return _host_role(tokens['H'], ends['H'], 'H') == _host_role(tokens['D'], ends['D'], 'D')


# Predicates /lexical sets side by side as one event. Rows that page calls
# "not one predicate" or "not the same event" are left out.
LEXICAL = (
    ('sections-28-30', {'H': 'rd.t.n', 'D': 'jr', 'G': 'ἐδωρήσατο'}),
    ('section-36', {'H': 'rd', 'D': 'dy', 'G': 'δεδώκασιν'}),
    ('section-38', {'H': 's:ꜥḥꜥ', 'D': 'dy.t-ꜥḥꜥ', 'G': 'στῆσαι'}),
    ('section-39', {'H': 'šms', 'G': 'θεραπεύειν'}),
    ('section-40', {'H': 'rd', 'G': 'παρατιθέναι'}),
    ('section-41', {'H': 'ms(.t)', 'G': 'ἱδρύσασθαι'}),
    ('section-43', {'H': 'ḫp(r)', 'D': 'ḫpr', 'G': 'γίνονται'}),
    ('section-53', {'H': 'kꜣ.tw', 'D': 'ḏd', 'G': 'προσαγορε[ύεσθαι'}),
)


def _locate_form(tokens, form):
    want = IL.stem(form)
    for index, tok in enumerate(tokens):
        if IL.stem(tok['form']) == want:
            return index
    return None


def _lexical_links(section, tokens):
    out = []
    for sec, forms in LEXICAL:
        if sec != section:
            continue
        ends = {'id': 'lexical', 'kind': 'lexical'}
        for script, form in forms.items():
            index = _locate_form(tokens[script], form)
            if index is not None:
                ends[script] = index
        if 'H' in ends and ('D' in ends or 'G' in ends):
            out.append(ends)
    return out


def _alignments(block):
    """One link per hieroglyphic word. A form match wins over a name, and a name over a frame."""
    rank = {'form': 0, 'name': 1, 'frame': 2}
    chosen = {}
    for pair in block['pairs']:
        ends = {script: index for script, index in pair['ends']}
        if 'H' not in ends:
            continue
        ends['id'] = pair['id']
        ends['kind'] = pair['kind']
        prev = chosen.get(ends['H'])
        if prev is None or rank[pair['kind']] < rank[prev['kind']]:
            chosen[ends['H']] = ends
    return [chosen[index] for index in sorted(chosen)]


def _obstacle(tokens, left, right):
    """What stands between two hieroglyphic words whose Demotic order is reversed."""
    window = tokens[max(0, left - 1):right + 1]
    pronoun = any(OC._personal_suffix(tok, 'H') or OC._dependent(tok, 'H') for tok in window)
    royal = any(
        'majesty' in tok['gloss'] or 'king' in tok['gloss'] or tok['form'] in ('ḥm', 'nsw') or OC._name(tok)
        for tok in window)
    if pronoun and royal:
        return 'honorific'
    if pronoun:
        return 'pronoun'
    return 'nomatch'


def _phrase(tokens, script, items):
    ordered = sorted((item for item in items if script in item), key=lambda item: item[script])
    return tuple(lab for item in ordered if (lab := _role(tokens, item[script], script)))


def _verdict(same, other):
    """same/other are True, False, or None when that script has no comparison."""
    if same is True and other is True:
        return 'both'
    if same is True and other is None:
        return 'demotic'
    if same is True and other is False:
        return 'demotic'
    if other is True and same is None:
        return 'greek'
    if other is True and same is False:
        return 'greek'
    if same is False or other is False:
        return 'own'
    return None


def _run(data, keep, lexical):
    """keep(section, tokens, item) decides whether a narrow link stays."""
    sections = []
    pairs = []
    departures = []
    dropped = []
    links = {kind: 0 for kind in ('form', 'name', 'frame', 'lexical')}
    for section, block in data.items():
        tokens = {script: _flat(block, script) for script in 'HDG'}
        items = []
        for item in _alignments(block):
            if keep(section, tokens, item):
                items.append(item)
                links[item['kind']] += 1
            elif item['kind'] == 'form':
                dropped.append({'section': section, 'id': item['id'], 'form': tokens['H'][item['H']]['form']})
        if lexical:
            for extra in _lexical_links(section, tokens):
                # A lexical link is new when that hieroglyphic word is not already aligned.
                if any(item['H'] == extra['H'] for item in items):
                    continue
                items.append(extra)
                links['lexical'] += 1
        items.sort(key=lambda item: item['H'])
        word = {script: {'same': 0, 'depart': 0} for script in 'DG'}
        for left, right in zip(items, items[1:]):
            if left['H'] >= right['H']:
                continue
            has_d = 'D' in left and 'D' in right
            has_g = 'G' in left and 'G' in right
            d_same = left['D'] < right['D'] if has_d else None
            g_same = left['G'] < right['G'] if has_g else None
            if d_same is True:
                word['D']['same'] += 1
            elif d_same is False:
                word['D']['depart'] += 1
            if g_same is True:
                word['G']['same'] += 1
            elif g_same is False:
                word['G']['depart'] += 1
            kind = _verdict(d_same, g_same)
            if kind is None:
                continue
            pair = {
                'section': section, 'kind': kind,
                'link': left['kind'] if left['kind'] == right['kind'] else 'mixed',
                'left': left['id'], 'right': right['id'],
                'h': (tokens['H'][left['H']]['form'], tokens['H'][right['H']]['form']),
                'd': (tokens['D'][left['D']]['form'], tokens['D'][right['D']]['form']) if has_d else None,
                'g': g_same,
            }
            pairs.append(pair)
            if has_d and d_same is False:
                why = _obstacle(tokens['H'], left['H'], right['H'])
                departures.append({
                    'section': section, 'why': why,
                    'h': pair['h'], 'd': pair['d'],
                })
        phrases = {script: _phrase(tokens[script], script, items) for script in 'HDG'}
        # One role has no internal order. A comparison needs two phrase roles on each side.
        d_phrase = phrases['H'] == phrases['D'] if len(phrases['H']) >= 2 and len(phrases['D']) >= 2 else None
        g_phrase = phrases['H'] == phrases['G'] if len(phrases['H']) >= 2 and len(phrases['G']) >= 2 else None
        sections.append({
            'section': section,
            'word': word,
            'word_kind': _verdict(
                None if word['D']['same'] + word['D']['depart'] == 0 else word['D']['depart'] == 0,
                None if word['G']['same'] + word['G']['depart'] == 0 else word['G']['depart'] == 0,
            ),
            'phrase': phrases,
            'phrase_kind': _verdict(d_phrase, g_phrase),
        })
    totals = {
        'word_same_D': sum(row['word']['D']['same'] for row in sections),
        'word_depart_D': sum(row['word']['D']['depart'] for row in sections),
        'word_same_G': sum(row['word']['G']['same'] for row in sections),
        'word_depart_G': sum(row['word']['G']['depart'] for row in sections),
    }
    for kind in KINDS:
        totals[f'pair_{kind}'] = sum(1 for pair in pairs if pair['kind'] == kind)
        totals[f'sec_word_{kind}'] = sum(1 for row in sections if row['word_kind'] == kind)
        totals[f'sec_phrase_{kind}'] = sum(1 for row in sections if row['phrase_kind'] == kind)
    by_kind = {}
    for kind in ('form', 'name', 'frame', 'lexical', 'mixed'):
        mine = [pair for pair in pairs if pair.get('link') == kind]
        by_kind[kind] = {
            'pairs': len(mine),
            'same_D': sum(1 for pair in mine if pair['d'] and pair['kind'] in ('both', 'demotic')),
            'depart_D': sum(1 for pair in mine if pair['d'] and pair['kind'] in ('own', 'greek')),
            'same_G': sum(1 for pair in mine if pair['g'] is True),
            'depart_G': sum(1 for pair in mine if pair['g'] is False),
        }
    totals['by_kind'] = by_kind
    totals['links'] = links
    return {'sections': sections, 'pairs': pairs, 'departures': departures, 'totals': totals, 'dropped': dropped}


def compute():
    IL.build.cache_clear()
    data = IL.build()

    def raw_keep(_section, _tokens, _item):
        return True

    def narrow_keep(_section, tokens, item):
        if item['kind'] != 'form' or 'D' not in item:
            return True
        return _suffix_same_role(tokens, item)

    raw = _run(data, raw_keep, lexical=False)
    narrow = _run(data, narrow_keep, lexical=False)
    wide = _run(data, narrow_keep, lexical=True)
    return {'raw': raw, 'narrow': narrow, 'wide': wide}
