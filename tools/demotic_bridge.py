"""Pair a hieroglyphic TLA lemma with a Demotic TLA lemma inside one RSO section.

The two TLA lemma lists use separate numbers. The bridge is the lemma
transliteration, after one normalisation, and only when that form is unique
on each side of the section.

Normalisation:
- Remove '.' and the parentheses. In these lemma spellings they mark endings.
- Fold j, y, and the Egyptological yod to j. TLA lemma search
  (LemmaSearchQueryBuilder.normalizeUnicode, and the lemma index
  transcription_unicode_workaround) maps the older yod spellings
  i + U+0313, i + U+0486, U+0131 + U+0357, and U+1EC9 onto U+A7BD.
  The hieroglyphic list writes that letter as j or as U+A7BD, and the
  Demotic list often writes it as y, so the same fold takes j, y, and
  U+A7BD to j. A weak i (i + U+032F) is the TLA's i, and it stays i.
"""
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'rosetta'

_YOD_TO = 'j'
_YOD_SPELLINGS = (
    '\ua7bd',           # Egyptological yod
    '\ua7bc',           # capital, after lowercase still possible
    '\u0131\u0357',     # dotless i + right half ring
    'i\u0357',
    'i\u0313',          # i + combining comma above
    '\u0131\u0313',     # dotless i + combining comma above
    'i\u0486',          # i + psili
    '\u1ec9',           # IFAO yod
)


def norm_lemma(s):
    s = (s or '').strip().lower()
    s = s.replace('i\u032f', 'i').replace('u\u032f', 'u')
    for spelling in _YOD_SPELLINGS:
        s = s.replace(spelling, _YOD_TO)
    s = s.replace('y', _YOD_TO)
    s = re.sub(r'[.()]', '', s)
    s = re.sub(r'\s+', '', s)
    return s


def _items(tla):
    if tla is None:
        return []
    if isinstance(tla, list):
        out = []
        for x in tla:
            out.extend(_items(x))
        return out
    if isinstance(tla, dict) and 'lemmaIds' in tla:
        return [tla]
    return []


def _units(rso):
    if isinstance(rso, dict):
        return [rso.get('unit')]
    if isinstance(rso, list):
        return [x.get('unit') for x in rso if isinstance(x, dict)]
    return []


def _one_form(forms):
    """One citation form per lemma id. An id with two different forms is dropped."""
    out = {}
    for i, seen in forms.items():
        if len(seen) == 1:
            form = next(iter(seen))
            if form:
                out[i] = form
    return out


def pairs_by_section(hieroglyphic, demotic):
    """hieroglyphic and demotic are section -> {lemma id: citation form}."""
    out = {}
    for sec in sorted(set(hieroglyphic) | set(demotic)):
        grouped_h = defaultdict(list)
        grouped_d = defaultdict(list)
        for i, form in hieroglyphic.get(sec, {}).items():
            key = norm_lemma(form)
            if key:
                grouped_h[key].append((i, form))
        for i, form in demotic.get(sec, {}).items():
            key = norm_lemma(form)
            if key:
                grouped_d[key].append((i, form))
        pairs = []
        for key in sorted(grouped_h):
            if len(grouped_h[key]) == 1 and len(grouped_d.get(key, ())) == 1:
                hi, hf = sorted(grouped_h[key])[0]
                di, df = sorted(grouped_d[key])[0]
                pairs.append({
                    'form': key,
                    'hieroglyphic': {'id': hi, 'lemma': hf},
                    'demotic': {'id': di, 'lemma': df},
                    'basis': 'form-matched',
                    'status': 'HYPOTHESIS',
                })
        out[sec] = pairs
    return out


def _load():
    align = json.load(open(DATA / 'alignment.json', encoding='utf8'))
    tmap = json.load(open(DATA / 'tla-map.json', encoding='utf8'))
    dem = json.load(open(DATA / 'demotic-map.json', encoding='utf8'))
    return align, tmap, dem


def section_lemmas(align, tmap, dem):
    unit_section = {u['unit']: u['rsoSection'] for u in align['units']}
    order = [u['rsoSection'] for u in align['units']]
    known = {}
    by_id = defaultdict(lambda: defaultdict(set))
    for sent in tmap['sentences']:
        for w in sent.get('words') or []:
            secs = set()
            for unit in _units(w.get('rso')):
                if unit in unit_section:
                    secs.add(unit_section[unit])
            if not secs:
                secs = set(sent.get('sections') or [])
            for it in _items(w.get('tla')):
                ids = [str(i) for i in (it.get('lemmaIds') or [])]
                forms = list(it.get('lemma') or [])
                while len(forms) < len(ids):
                    forms.append('')
                for i, form in zip(ids, forms):
                    if form:
                        known.setdefault(i, form)
                    for sec in secs:
                        if form:
                            by_id[sec][i].add(form)
    for sec, ids in by_id.items():
        for i, seen in list(ids.items()):
            if not seen and i in known:
                ids[i].add(known[i])
    hieroglyphic = {sec: _one_form(ids) for sec, ids in by_id.items()}

    demotic_ids = defaultdict(lambda: defaultdict(set))
    covered = []
    for sent in dem['sentences']:
        sec = sent['locatedBesideSection']
        if sec not in covered:
            covered.append(sec)
        for tok in sent['lemmatization']:
            if tok.get('lemma'):
                demotic_ids[sec][tok['id']].add(tok['lemma'])
    demotic = {sec: _one_form(ids) for sec, ids in demotic_ids.items()}
    covered_set = set(covered)
    covered_ordered = [s for s in order if s in covered_set]
    return order, hieroglyphic, demotic, covered_ordered


def build():
    align, tmap, dem = _load()
    order, hieroglyphic, demotic, covered = section_lemmas(align, tmap, dem)
    found = pairs_by_section(hieroglyphic, demotic)
    per = {sec: len(found.get(sec, [])) for sec in order}
    flat = []
    for sec in order:
        for pair in found.get(sec, []):
            flat.append({'section': sec, **pair})
    return {
        'counts': {
            'sectionsCovered': len(covered),
            'sectionsCoveredList': covered,
            'formMatchedPairs': len(flat),
            'formMatchedPerSection': per,
        },
        'formMatched': found,
        'formMatchedFlat': flat,
    }


def write_into_map(built=None):
    built = built or build()
    path = DATA / 'demotic-map.json'
    dem = json.load(open(path, encoding='utf8'))
    dem['meta']['lemmaLists'] = (
        'The hieroglyphic TLA lemma list and the Demotic TLA lemma list are '
        'separate numberings. A lemma id on one side is not the lemma id on the other. '
        'A cross-script pairing needs a bridge.'
    )
    dem['meta']['formMatch'] = (
        'Inside one RSO section, pair a hieroglyphic TLA lemma with a Demotic TLA '
        'lemma when norm_lemma of the two citation forms is the same and that form '
        'is unique on each side. norm_lemma strips "." and parentheses and folds '
        'j, y, and the Egyptological yod to j. See tools/demotic_bridge.py. '
        'Each pair is form-matched and HYPOTHESIS. It is not a word-order claim.'
    )
    c = dem['counts']
    c['sectionsCovered'] = built['counts']['sectionsCovered']
    c['sectionsCoveredList'] = built['counts']['sectionsCoveredList']
    c['formMatchedPairs'] = built['counts']['formMatchedPairs']
    c['formMatchedPerSection'] = built['counts']['formMatchedPerSection']
    c['sharedLemmaIds'] = 0
    c.pop('sharedLemmasPerSection', None)
    dem['formMatched'] = built['formMatchedFlat']
    json.dump(dem, open(path, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    path.write_text(path.read_text(encoding='utf8') + '\n', encoding='utf8')
    return built


if __name__ == '__main__':
    b = write_into_map()
    print('covered', b['counts']['sectionsCovered'], b['counts']['sectionsCoveredList'])
    print('pairs', b['counts']['formMatchedPairs'])
    for sec, n in b['counts']['formMatchedPerSection'].items():
        print(f'{n:3} {sec}')
