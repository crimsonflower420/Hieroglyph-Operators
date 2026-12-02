"""Counts for the Demotic articles and the conjunctive, beside the other two scripts."""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUFFIXES = {'=f', '=s', '=w', '=tw', '=k', '=t'}
ARTS = ('pꜣ', 'tꜣ', 'nꜣ')
AFTER = {'ḫpr', 'dy.t', 'ḫꜥ', 'sẖ', 'ḏd', 'jr', 'dy.t-ꜥḥꜥ'}
GREEK_ART = {
    'ο', 'η', 'το', 'του', 'της', 'των', 'τω', 'τωι', 'τη', 'τηι',
    'τοις', 'ταις', 'τον', 'την', 'τους', 'τας', 'οι', 'αι', 'τα',
}
INF_END = ('ειν', 'σαι', 'σθαι', 'ναι', 'εναι')
PTC_END = (
    'μενος', 'μενη', 'μενον', 'μενοι', 'μεναι', 'μενα', 'μενων',
    'σας', 'σαντος', 'σαντι', 'σαντα', 'σαντες', 'σαντων',
    'θεντος', 'θεντι', 'θεντα', 'θεντες', 'θεντων',
)
NOUN_MARK = ('[SG]', '[PL]', '[DU]', '[COLL]', '(M)', '(F)')


def art_core(tok):
    core = (tok or '').strip('()')
    return core if core in ARTS else None


def conjunctive_at(tokens):
    """Indexes where mtw is the conjunctive spelling, not nty mtw plus a noun."""
    out = []
    for i, tok in enumerate(tokens):
        if tok != 'mtw' or i + 1 >= len(tokens):
            continue
        nxt = tokens[i + 1]
        if nxt in SUFFIXES:
            out.append(i)
            continue
        # mtw + article is the conjunctive only at the start of the sentence.
        # nty mtw + article is the preposition "belonging to".
        if i == 0 and art_core(nxt) and any(t in AFTER for t in tokens[i + 2:i + 5]):
            out.append(i)
    return out


def _bare(word):
    word = re.sub(r'[<>{}\[\]]', '', word or '')
    return ''.join(
        ch for ch in unicodedata.normalize('NFD', word) if unicodedata.category(ch) != 'Mn'
    ).lower()


def greek_scan(text):
    raw = re.sub(r'[<>{}\[\]]', '', text or '')
    words = re.findall(r"[\u0370-\u03FF\u1F00-\u1FFF]+", raw)
    arts, infs, ptcs = [], [], []
    for w in words:
        b = _bare(w)
        if b in GREEK_ART:
            arts.append(w)
        if len(b) >= 5 and b.endswith(INF_END):
            infs.append(w)
        if len(b) >= 6 and b.endswith(PTC_END):
            ptcs.append(w)
    return {'words': words, 'arts': arts, 'infs': infs, 'ptcs': ptcs}


def load():
    dem = json.loads((ROOT / 'data/rosetta/demotic-map.json').read_text(encoding='utf8'))
    align = json.loads((ROOT / 'data/rosetta/alignment.json').read_text(encoding='utf8'))
    grk = json.loads((ROOT / 'data/rosetta/greek-map.json').read_text(encoding='utf8'))
    by = {}
    for s in dem['sentences']:
        by.setdefault(s['locatedBesideSection'], []).append(s)
    units = {u['rsoSection']: u for u in align['units']}
    greek = {s['section']: s for s in grk['sections']}
    return by, units, greek


def _is_noun(gloss):
    return any(mark in (gloss or '') for mark in NOUN_MARK)


def _is_hiero_art(word):
    tr = re.sub(r'[\[\]{}⌈⌉…]', '', word.get('translit') or '')
    return tr in ARTS and not _is_noun(word.get('gloss') or '')


def counts():
    by, units, greek = load()
    secs = sorted(by)
    art_sec = {a: set() for a in ARTS}
    art_tok = {a: 0 for a in ARTS}
    conj_sec, conj_tok = set(), 0
    for sec, rows in by.items():
        for s in rows:
            toks = s['transliteration'].split()
            seen = set()
            for tok in toks:
                core = art_core(tok)
                if core:
                    art_tok[core] += 1
                    seen.add(core)
            for core in seen:
                art_sec[core].add(sec)
            n = len(conjunctive_at(toks))
            if n:
                conj_sec.add(sec)
                conj_tok += n
    nouns = 0
    noun_sec = set()
    preceded = 0
    hiero_mtw_sec = set()
    hiero_mtw_tok = 0
    for sec in secs:
        words = units[sec]['hieroglyphic']['words']
        for i, w in enumerate(words):
            if _is_noun(w.get('gloss') or ''):
                nouns += 1
                noun_sec.add(sec)
                if i and _is_hiero_art(words[i - 1]):
                    preceded += 1
            if (w.get('translit') or '') == 'mtw':
                hiero_mtw_sec.add(sec)
                hiero_mtw_tok += 1
    g_art_sec, g_art_tok = set(), 0
    g_inf_sec, g_inf_tok = set(), 0
    g_ptc_sec, g_ptc_tok = set(), 0
    g_either = set()
    no_greek = []
    for sec in secs:
        text = (greek.get(sec) or {}).get('text') or ''
        if not text:
            no_greek.append(sec)
            continue
        scan = greek_scan(text)
        if scan['arts']:
            g_art_sec.add(sec)
            g_art_tok += len(scan['arts'])
        if scan['infs']:
            g_inf_sec.add(sec)
            g_inf_tok += len(scan['infs'])
        if scan['ptcs']:
            g_ptc_sec.add(sec)
            g_ptc_tok += len(scan['ptcs'])
        if scan['infs'] or scan['ptcs']:
            g_either.add(sec)
    return {
        'sections': len(secs),
        'art_sec': {a: len(art_sec[a]) for a in ARTS},
        'art_tok': art_tok,
        'any_art': len(set().union(*art_sec.values())),
        'nouns': nouns,
        'noun_sec': len(noun_sec),
        'preceded': preceded,
        'conj_sec': len(conj_sec),
        'conj_tok': conj_tok,
        'conj_list': sorted(conj_sec),
        'hiero_mtw_sec': len(hiero_mtw_sec),
        'hiero_mtw_tok': hiero_mtw_tok,
        'hiero_mtw_list': sorted(hiero_mtw_sec),
        'g_art_sec': len(g_art_sec),
        'g_art_tok': g_art_tok,
        'g_inf_sec': len(g_inf_sec),
        'g_inf_tok': g_inf_tok,
        'g_ptc_sec': len(g_ptc_sec),
        'g_ptc_tok': g_ptc_tok,
        'g_either': len(g_either),
        'no_greek': no_greek,
    }
