"""Quadrat boundaries against RSO word boundaries on the Rosetta stone.

The quadrats are the top-level groups of the RSO TEI (the stone's layout).
The words are the RSO segmentation in alignment.json, with the sign codes
recorded for each word. The TLA MdC layout is not read.
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
TEI = ROOT / 'data/rosetta/rso-v1.1.epidoc.xml'
NS = '{http://www.tei-c.org/ns/1.0}'

READABLE = {
    'sections-28-30', 'section-36', 'section-37', 'section-38', 'section-39',
    'section-40', 'section-41', 'section-42', 'section-43', 'section-44',
    'section-45', 'section-46', 'section-47', 'section-48', 'section-50',
    'section-51', 'section-53', 'section-56', 'section-57',
}


def _local(tag):
    return tag.split('}')[-1]


def _is_sign(ch):
    c = ord(ch)
    return 0x13000 <= c <= 0x1342F or 0x13460 <= c <= 0x143FF


def code_of(ch):
    name = unicodedata.name(ch)
    m = re.fullmatch(r'EGYPTIAN HIEROGLYPH ([A-Z]+)(\d+)([A-Z]?)', name)
    cat, num, suf = m.groups()
    return f'{cat[0]}{cat[1:].lower()}{int(num)}{suf}'


def _rendition(el):
    return (el.attrib.get('rendition') or '').lstrip('#').strip()


def _rend(el):
    return (el.attrib.get('rend') or '').strip()


def _nest(op2, op3, parts):
    if not parts:
        return None
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return f'[{op2} {parts[0]} {parts[1]}]'
    if len(parts) == 3 and op3:
        return f'[{op3} {" ".join(parts)}]'
    acc = parts[0]
    for p in parts[1:]:
        acc = f'[{op2} {acc} {p}]'
    return acc


def _contents(el):
    """Bracket strings of the signs and groups inside el, in document order."""
    out = []

    def add_text(s):
        if not s:
            return
        for ch in s:
            if _is_sign(ch):
                out.append(code_of(ch))

    add_text(el.text)
    for c in list(el):
        tag = _local(c.tag)
        if tag == 'gap':
            pass
        elif tag == 'g':
            out.append((c.attrib.get('ref') or '?').lstrip('#'))
        elif tag in ('damage', 'unclear'):
            out.extend(_contents(c))
        else:
            out.append(_layout(c))
        add_text(c.tail)
    return [p for p in out if p]


def _layout(el):
    tag = _local(el.tag)
    if tag == 'g':
        return (el.attrib.get('ref') or '?').lstrip('#')
    kids = _contents(el)
    if not kids:
        return None
    direction = _rendition(el)
    extra = _rend(el)
    if extra == 'cartouche':
        inner = _nest('⿱', '⿳', kids) if direction == 'vert' else _nest('⿰', '⿲', kids)
        return f'[CARTOUCHE {inner}]'
    if extra == 'stacking' and len(kids) == 2:
        return f'[OVERLAY {kids[0]} {kids[1]}]'
    if extra.startswith('insert'):
        # The TEI names the corner left or right. This site's insertion labels
        # are start and end, which are not the same names, so the TEI name is kept.
        name = 'INS_' + extra.replace('insert_', '').replace(' ', '')
        return '[' + name + ' ' + ' '.join(kids) + ']'
    if direction == 'vert':
        return _nest('⿱', '⿳', kids)
    if direction == 'hori':
        return _nest('⿰', '⿲', kids)
    if len(kids) == 1:
        return kids[0]
    return _nest('⿰', '⿲', kids)


def _signs(el):
    out = []

    def walk(e):
        if e.text:
            for ch in e.text:
                if _is_sign(ch):
                    out.append(code_of(ch))
        for c in list(e):
            tag = _local(c.tag)
            if tag == 'g':
                out.append((c.attrib.get('ref') or '?').lstrip('#'))
            elif tag != 'gap':
                walk(c)
            if c.tail:
                for ch in c.tail:
                    if _is_sign(ch):
                        out.append(code_of(ch))

    walk(el)
    return out


def load_quadrats():
    root = ET.parse(TEI).getroot()
    zone = next(z for z in root.iter(NS + 'zone') if z.attrib.get('n') == 'hieroglyphic_version')
    quads = []
    for line in zone.findall(NS + 'line'):
        items = []
        if line.text:
            for ch in line.text:
                if _is_sign(ch):
                    code = code_of(ch)
                    items.append({'line': line.attrib.get('n'), 'signs': [code], 'bracket': code})
        for c in list(line):
            tag = _local(c.tag)
            if tag == 'gap':
                pass
            elif tag == 'g':
                code = (c.attrib.get('ref') or '?').lstrip('#')
                items.append({'line': line.attrib.get('n'), 'signs': [code], 'bracket': code})
            else:
                sigs = _signs(c)
                if sigs:
                    items.append({'line': line.attrib.get('n'), 'signs': sigs, 'bracket': _layout(c)})
            if c.tail:
                for ch in c.tail:
                    if _is_sign(ch):
                        code = code_of(ch)
                        items.append({'line': line.attrib.get('n'), 'signs': [code], 'bracket': code})
        quads.extend(items)
    return quads


def load_words():
    align = json.loads((ROOT / 'data/rosetta/alignment.json').read_text(encoding='utf8'))
    pilot = json.loads((ROOT / 'data/rosetta/pilot-mdc.json').read_text(encoding='utf8'))
    byid = {w['id']: w for w in pilot['wordsOut']}
    words = []
    for u in align['units']:
        for w in u['hieroglyphic']['words']:
            pw = byid.get(w['id']) or {}
            words.append({
                'id': w['id'],
                'sec': u['rsoSection'],
                'tr': w['translit'],
                'sp': w.get('spelling') or '',
                'codes': list(pw.get('rsoCodes') or []),
            })
    return words


def _align(A, B):
    """A: TEI sign codes. B: list of (code, word index). Return word index per TEI sign."""
    n, m = len(A), len(B)
    INF = 10 ** 9
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    P = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if i == j == 0:
                continue
            best, bp = INF, None
            if i and j:
                c = 0 if A[i - 1] == B[j - 1][0] else 1
                if D[i - 1][j - 1] + c < best:
                    best, bp = D[i - 1][j - 1] + c, 'M'
            if i and D[i - 1][j] + 1 < best:
                best, bp = D[i - 1][j] + 1, 'I'
            if j and D[i][j - 1] + 1 < best:
                best, bp = D[i][j - 1] + 1, 'D'
            D[i][j], P[i][j] = best, bp
    assign = [None] * n
    subs = ins = dels = 0
    i, j = n, m
    while i or j:
        op = P[i][j]
        if op == 'M':
            if A[i - 1] != B[j - 1][0]:
                subs += 1
            assign[i - 1] = B[j - 1][1]
            i -= 1
            j -= 1
        elif op == 'I':
            ins += 1
            i -= 1
        elif op == 'D':
            dels += 1
            j -= 1
        else:
            break
    # A TEI sign left between two signs of the same word belongs to that word.
    for i, a in enumerate(assign):
        if a is not None:
            continue
        left = next((assign[k] for k in range(i - 1, -1, -1) if assign[k] is not None), None)
        right = next((assign[k] for k in range(i + 1, n) if assign[k] is not None), None)
        if left is not None and left == right:
            assign[i] = left
    return assign, {'cost': D[n][m], 'substitutions': subs, 'teiOnly': ins, 'rsoOnly': dels}


def _klass(w):
    parts = (w['sp'] or '').split('–')
    return {
        'suf': w['tr'].startswith('='),
        'cl': 'CL' in parts,
        'pl': 'PL' in parts,
    }


def compute():
    quads = load_quadrats()
    words = load_words()
    A, qof, B = [], [], []
    for qi, q in enumerate(quads):
        for s in q['signs']:
            A.append(s)
            qof.append(qi)
    for wi, w in enumerate(words):
        for s in w['codes']:
            B.append((s, wi))
    assign, stats = _align(A, B)
    word_quads = defaultdict(set)
    for i, wi in enumerate(assign):
        if wi is not None:
            word_quads[wi].add(qof[i])

    def words_of(qi):
        return {assign[i] for i, qq in enumerate(qof) if qq == qi and assign[i] is not None}

    def open_sign(qi):
        return any(assign[i] is None for i, qq in enumerate(qof) if qq == qi)

    one = part = two = skipped = 0
    for qi in range(len(quads)):
        wis = words_of(qi)
        if open_sign(qi) and len(wis) < 2:
            secs = {words[w]['sec'] for w in wis}
            if secs and secs <= READABLE:
                skipped += 1
            continue
        if not wis:
            continue
        secs = {words[w]['sec'] for w in wis}
        if not secs <= READABLE:
            continue
        if len(wis) >= 2:
            two += 1
        elif word_quads[next(iter(wis))] == {qi}:
            one += 1
        else:
            part += 1

    def tally(pred):
        c = Counter()
        n = 0
        for wi, w in enumerate(words):
            if w['sec'] not in READABLE or not word_quads.get(wi):
                continue
            if not pred(wi):
                continue
            n += 1
            k = _klass(w)
            for name, on in k.items():
                if on:
                    c[name] += 1
        return n, c

    def shares(wi):
        for qi in word_quads[wi]:
            if len(words_of(qi)) > 1:
                return True
        return False

    split_n, split_c = tally(lambda wi: len(word_quads[wi]) > 1)
    share_n, share_c = tally(shares)
    base = Counter()
    base_n = 0
    for wi, w in enumerate(words):
        if w['sec'] not in READABLE or not word_quads.get(wi):
            continue
        base_n += 1
        for name, on in _klass(w).items():
            if on:
                base[name] += 1
    suf_q = 0
    for qi in range(len(quads)):
        wis = words_of(qi)
        secs = {words[w]['sec'] for w in wis}
        if len(wis) >= 2 and secs <= READABLE and any(words[w]['tr'].startswith('=') for w in wis):
            suf_q += 1
    return {
        'quads': quads,
        'words': words,
        'assign': assign,
        'qof': qof,
        'wordQuads': word_quads,
        'stats': stats,
        'teiSigns': len(A),
        'rsoSlots': len(B),
        'one': one,
        'part': part,
        'two': two,
        'skipped': skipped,
        'splitN': split_n,
        'shareN': share_n,
        'splitC': split_c,
        'shareC': share_c,
        'baseN': base_n,
        'baseC': base,
        'sufQ': suf_q,
    }


def quadrat_words(data, qi):
    wis = []
    seen = set()
    for i, qq in enumerate(data['qof']):
        if qq != qi or data['assign'][i] is None:
            continue
        wi = data['assign'][i]
        if wi not in seen:
            seen.add(wi)
            wis.append(wi)
    return wis


if __name__ == '__main__':
    d = compute()
    print('signs', d['teiSigns'], 'slots', d['rsoSlots'], d['stats'])
    print('one', d['one'], 'part', d['part'], 'two', d['two'], 'skipped', d['skipped'])
    print('base', d['baseN'], dict(d['baseC']))
    print('split', d['splitN'], dict(d['splitC']))
    print('share', d['shareN'], dict(d['shareC']))
    print('suffix quadrats', d['sufQ'])
    # mtw block
    for qi, q in enumerate(d['quads']):
        wis = quadrat_words(d, qi)
        ids = [d['words'][w]['id'] for w in wis]
        if 'PTOL_0935' in ids:
            print('MTW', qi, q['signs'], q['bracket'], [(d['words'][w]['tr'], d['words'][w]['sec']) for w in wis])
