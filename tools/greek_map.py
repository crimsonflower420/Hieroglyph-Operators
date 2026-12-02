"""Align the public-domain Greek of OGIS 90 to the 28 RSO sections.

The text is Wilhelm Dittenberger, Orientis Graeci Inscriptiones Selectae I,
no. 90 (Leipzig 1903), which is in the public domain. The lines were read
on 2 Dec 2026 from PHI Greek Inscriptions, text 219002, which reproduces
that edition: https://inscriptions.packhum.org/text/219002

A section receives the OGIS clause whose opening letters match the Greek
clause already cut for that section. Section 33 has no clause of its own.
The cut is not a claim about word order.

Name bridge, applied the same way in every section. A closed list of names
is paired when the Greek of the section has a word beginning with the name's
stem and a hieroglyphic TLA lemma of the section has that name as a whole
hyphen-piece. ḥp.t does not match Apis. Each pair is name-matched and
HYPOTHESIS.
"""
import json
import re
import unicodedata
from pathlib import Path

import demotic_bridge as BR

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data' / 'rosetta'
OGIS = DATA / 'ogis90.txt'

# stem, piece of a normalised hieroglyphic lemma, English name
NAMES = (
    ('πτολεμαι', 'ptwlmjs', 'Ptolemy'),
    ('αρσινο', 'jrzjnt', 'Arsinoe'),
    ('απει', 'ḥp', 'Apis'),
    ('μνευ', 'mr-wr', 'Mnevis'),
    ('φθα', 'ptḥ', 'Ptah'),
    ('μεμφ', 'mn-nfr', 'Memphis'),
)


def load_lines():
    rows = []
    for line in OGIS.read_text(encoding='utf8').splitlines():
        if not line.strip():
            continue
        n, text = line.split('\t', 1)
        rows.append({'n': int(n), 'text': text})
    return rows


def _letters(s):
    s = s.lower().replace('ς', 'σ')
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c))
    return re.sub(r'[^a-zα-ω]', '', s)


def _tokens(lines):
    """Words of the inscription, with the stone line of each word.

    A hyphen at the end of a stone line continues the word on the next line.
    """
    out = []
    pending = ''
    pending_line = None
    for row in lines:
        words = row['text'].split()
        if not words:
            continue
        if pending:
            words[0] = pending + words[0]
            first_line = pending_line
            pending = ''
            pending_line = None
        else:
            first_line = row['n']
        if re.search(r'[-\]]$', words[-1]) and _letters(words[-1]):
            pending = re.sub(r'[-\]]+$', '', words[-1])
            pending_line = row['n'] if len(words) > 1 else first_line
            words = words[:-1]
        for i, w in enumerate(words):
            letters = _letters(w)
            if letters:
                out.append({'line': first_line if i == 0 else row['n'], 'word': w, 'letters': letters})
    stream = ''
    spans = []
    for i, tok in enumerate(out):
        spans.append((len(stream), i))
        stream += tok['letters']
    return out, stream, spans
    stream = ''
    spans = []  # letter index -> token index
    for i, tok in enumerate(out):
        start = len(stream)
        stream += tok['letters']
        spans.append((start, i))
    return out, stream, spans


def _find(stream, spans, needle, cursor):
    needle = _letters(needle)[:40]
    if len(needle) < 12:
        return None
    at = stream.find(needle, cursor)
    if at < 0:
        return None
    for start, idx in spans:
        if start <= at:
            found = idx
        else:
            break
    return found, at


def _pieces(form):
    n = BR.norm_lemma(form)
    parts = {p for p in n.split('-') if p}
    parts.add(n)
    return parts


def _hiero_by_section(align, tmap):
    """Lemma citation forms per section, from the TLA map."""
    unit_section = {u['unit']: u['rsoSection'] for u in align['units']}
    by = {u['rsoSection']: {} for u in align['units']}

    def items(tla):
        if tla is None:
            return []
        if isinstance(tla, list):
            out = []
            for x in tla:
                out.extend(items(x))
            return out
        if isinstance(tla, dict) and 'lemmaIds' in tla:
            return [tla]
        return []

    def units(rso):
        if isinstance(rso, dict):
            return [rso.get('unit')]
        if isinstance(rso, list):
            return [x.get('unit') for x in rso if isinstance(x, dict)]
        return []

    for sent in tmap['sentences']:
        for w in sent.get('words') or []:
            secs = set()
            for unit in units(w.get('rso')):
                if unit in unit_section:
                    secs.add(unit_section[unit])
            if not secs:
                secs = set(sent.get('sections') or [])
            for it in items(w.get('tla')):
                ids = [str(i) for i in (it.get('lemmaIds') or [])]
                forms = list(it.get('lemma') or [])
                while len(forms) < len(ids):
                    forms.append('')
                for i, form in zip(ids, forms):
                    if not form:
                        continue
                    for sec in secs:
                        by.setdefault(sec, {}).setdefault(i, form)
    return by


def _names(section, words, lemmas):
    bag = set()
    for form in lemmas.values():
        bag |= _pieces(form)
    found = []
    for stem, piece, name in NAMES:
        if piece not in bag:
            continue
        greek = next((w['word'].strip('.,;·:') for w in words if w['letters'].startswith(stem)), None)
        if not greek:
            continue
        lemma_id, lemma = next((i, f) for i, f in lemmas.items() if piece in _pieces(f))
        found.append({
            'section': section,
            'name': name,
            'greek': greek,
            'hieroglyphic': {'id': lemma_id, 'lemma': lemma},
            'basis': 'name-matched',
            'status': 'HYPOTHESIS',
        })
    return found


def build():
    lines = load_lines()
    tokens, stream, spans = _tokens(lines)
    align = json.load(open(DATA / 'alignment.json', encoding='utf8'))
    tmap = json.load(open(DATA / 'tla-map.json', encoding='utf8'))
    lemmas = _hiero_by_section(align, tmap)
    cursor = 0
    located = []
    for u in align['units']:
        text = (u.get('greek') or {}).get('text') or ''
        if not text.strip():
            located.append({'unit': u['unit'], 'section': u['rsoSection'], 'at': None})
            continue
        hit = _find(stream, spans, text, cursor)
        if hit is None:
            raise SystemExit('no OGIS match for ' + u['rsoSection'])
        idx, at = hit
        located.append({'unit': u['unit'], 'section': u['rsoSection'], 'at': idx, 'letter': at})
        cursor = at + 12

    sections = []
    names = []
    for i, loc in enumerate(located):
        if loc['at'] is None:
            sections.append({
                'unit': loc['unit'],
                'section': loc['section'],
                'lineFrom': None,
                'lineTo': None,
                'text': None,
                'note': 'No Greek clause is cut for this section.',
            })
            continue
        nxt = next((x['at'] for x in located[i + 1:] if x['at'] is not None), len(tokens))
        chunk = tokens[loc['at']:nxt]
        sections.append({
            'unit': loc['unit'],
            'section': loc['section'],
            'lineFrom': chunk[0]['line'],
            'lineTo': chunk[-1]['line'],
            'text': ' '.join(t['word'] for t in chunk),
        })
        names.extend(_names(loc['section'], chunk, lemmas.get(loc['section'], {})))

    covered = [s['section'] for s in sections if s['text']]
    return {
        'lines': lines,
        'sections': sections,
        'nameMatched': names,
        'counts': {
            'greekLines': len(lines),
            'sectionsCovered': len(covered),
            'sectionsCoveredList': covered,
            'sectionsWithoutAClause': [s['section'] for s in sections if not s['text']],
            'nameMatched': len(names),
        },
    }


def write_map(built=None):
    built = built or build()
    out = {
        'meta': {
            'edition': 'Wilhelm Dittenberger, Orientis Graeci Inscriptiones Selectae, vol. I, no. 90, Leipzig: Hirzel, 1903.',
            'licence': 'public domain',
            'readFrom': 'PHI Greek Inscriptions, text 219002, https://inscriptions.packhum.org/text/219002, read 2 Dec 2026. The file reproduces OGIS 90.',
            'lines': 54,
            'alignment': 'Each of the 28 RSO sections used on the Rosetta page is given the OGIS clause that opens with the same letters as the Greek clause of that section. Lines 1–26 precede section 25, where the hieroglyphic text is lost. Section 33 has no Greek clause of its own. The cut is not a claim about word order.',
            'nameMatch': 'Inside a section, a name from the closed list (Ptolemy, Arsinoe, Apis, Mnevis, Ptah, Memphis) is paired when a Greek word begins with that name’s stem and a hieroglyphic TLA lemma has the name as a whole hyphen-piece. Each pair is name-matched and HYPOTHESIS.',
        },
        'counts': built['counts'],
        'lines': built['lines'],
        'sections': built['sections'],
        'nameMatched': built['nameMatched'],
    }
    path = DATA / 'greek-map.json'
    json.dump(out, open(path, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    path.write_text(path.read_text(encoding='utf8') + '\n', encoding='utf8')
    return built


if __name__ == '__main__':
    b = write_map()
    print('covered', b['counts']['sectionsCovered'], b['counts']['sectionsCoveredList'])
    print('without', b['counts']['sectionsWithoutAClause'])
    print('names', b['counts']['nameMatched'])
    for p in b['nameMatched']:
        print(p['section'], p['name'], p['greek'], p['hieroglyphic'])
