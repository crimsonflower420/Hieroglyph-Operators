"""A form-matched suffix stays only when both hosts give it the same role.

The host is the word written immediately before the suffix. The role is read
off that word: the subject of a verb, the object of an infinitive, the suffix
of a dative, the subject of a conjunctive, the suffix of another preposition,
or a possessive on a noun.
"""
from __future__ import annotations

import functools
import json
from pathlib import Path

import order_counts as OC

ROOT = Path(__file__).resolve().parent.parent


def host_role(tokens, index, script):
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


def same_role(tokens, ends):
    """True when the link is not a suffix, or both suffixes have the same host role."""
    if 'H' not in ends or 'D' not in ends:
        return True
    hieroglyphic = tokens['H'][ends['H']]
    if not (OC._personal_suffix(hieroglyphic, 'H') or str(hieroglyphic['form']).startswith('=')):
        return True
    return host_role(tokens['H'], ends['H'], 'H') == host_role(tokens['D'], ends['D'], 'D')


@functools.lru_cache(maxsize=1)
def report():
    """The  citation-form total, and the total after unlike suffix links are dropped."""
    import interlinear as IL

    IL.build.cache_clear()
    data = IL.build()
    dem = json.loads((ROOT / 'data/rosetta/demotic-map.json').read_text(encoding='utf8'))
    per = {sec: {'before': n, 'after': n} for sec, n in dem['counts']['formMatchedPerSection'].items()}
    unlike = []
    for section, block in data.items():
        tokens = {'H': block['H'], 'D': [tok for row in block['D'] for tok in row]}
        for item in block['pairs']:
            if item['kind'] != 'form':
                continue
            ends = {script: index for script, index in item['ends']}
            if same_role(tokens, ends):
                continue
            form = item.get('form') or tokens['H'][ends['H']]['form']
            unlike.append({
                'section': section,
                'form': form,
                'hieroglyphic': host_role(tokens['H'], ends['H'], 'H'),
                'demotic': host_role(tokens['D'], ends['D'], 'D'),
            })
            cell = per.setdefault(section, {'before': 0, 'after': 0})
            cell['after'] = max(0, cell['after'] - 1)
    before = dem['counts']['formMatchedPairs']
    dropped = len(unlike)
    return {
        'before': before,
        'after': before - dropped,
        'dropped': dropped,
        'per': per,
        'unlike': unlike,
    }
