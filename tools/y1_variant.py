#!/usr/bin/env python3
"""The Y1 variant US248Y1VARB (backlog #16, first half): what the JSesh sign definition says, where the shape occurs
on the seven stelae (TLA sign strings against Nederhof's Unicode lines), and what reading it as Y1 changes in layer B.

Inputs
  /tmp/jsesh/signs_description.xml   JSesh signs_description.xml (CC BY), rosmord/jsesh commit f463cdd (27 Oct 2026),
                                     fetched by `--fetch` from the pinned raw URL; sha256 is checked.
  data/*-tla-words.json              TLA/AES word division and sign strings (CC BY-SA 4.0)
  data/ea581-lines.json, data/ea162-lines.json, data/ea574-lines.json, data/second-text-lines.json   Nederhof's Unicode (GPL-3.0)
  data/running-text.json             layer-B rows of EA 581 and the Y1 sensitivity run (tools/running_text.py)
Output
  data/y1-variant.json

The three JSesh entries (Y1, US248Y1VARB, Y2) are stored as text with the JSesh markup turned into plain text
(a sign code between +s- and - is kept; the other +x markers are dropped). Nothing else is taken from JSesh.
Dates of the stelae are the British Museum collection records read on 1 Dec 2026 (basis strings in data/variation.json);
EA 581 under Senusret I is from data/second-text.json.
"""
import json, re, sys, hashlib, argparse, urllib.request
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SHA = 'f463cdd61bc4066e2fe8960cda9a2ec1fa74ee5e'
URL = f'https://raw.githubusercontent.com/rosmord/jsesh/{SHA}/jsesh/src/main/resources/jsesh/glyphs/resources/signs_description.xml'
SHA256 = '4701c34ee0012c50b0a291027c0ed48b4389404a4cb92a81808fcc4d4c85d8cd'
XML = Path('/tmp/jsesh/signs_description.xml')
# Families compared between the two encodings. TLA codes Y1v and Y2v are the TLA's own further variants; Nederhof writes them with
# U+133DC (Y1A) and U+133DD (Y2), so the comparison is by family: Y1 family, Y2 family, and the 12th-Dynasty variant.
FAM = {'Y1 family': (['Y1', 'Y1v'], [0x133DB, 0x133DC]), 'Y2 family': (['Y2', 'Y2v'], [0x133DD]),
       'US248Y1VARB': (['US248Y1VARB'], [0x143CF])}
STELAE = [('ea614', 'EA 614', 'Tjetji', '11th Dynasty'), ('ea101', 'EA 101', 'Nebipusenusret', '12th Dynasty'),
          ('ea162', 'EA 162', 'Imeny', '12th Dynasty'), ('ea562', 'EA 562', 'Intef', '12th Dynasty'),
          ('ea567', 'EA 567', 'Amenemhat', '12th Dynasty'), ('ea574', 'EA 574', '', '12th Dynasty'),
          ('ea581', 'EA 581', 'Intef son of Senet', '12th Dynasty, Senusret I')]


def plain(s):
    s = re.sub(r'\+s-([A-Za-z0-9:*]+)-', r'\1', s)   # a sign code between +s- and -
    s = re.sub(r'\+s-!?', '', s)
    s = re.sub(r'\+[a-z]', '', s)
    s = re.sub(r'\s*\n\s*', ' ', s)
    return re.sub(r'\s+([.,])', r'\1', s).strip()


def jsesh_entries():
    x = XML.read_text(encoding='utf8')
    out = {}
    for code in ('Y1', 'US248Y1VARB', 'Y2'):
        m = re.search(r'<sign [^>]*sign="%s">(.*?)</sign>' % re.escape(code), x, re.S)
        desc = re.search(r'<signDescription lang="en" sign="%s">(.*?)</signDescription>' % re.escape(code), m.group(1), re.S)
        var = re.findall(r'<variantOf baseSign="([^"]+)" isSimilar="([^"]*)" linguistic="([^"]*)"', m.group(1))
        out[code] = {'description': plain(desc.group(1)) if desc else '', 'descriptionRaw': desc.group(1) if desc else '',
                     'variantOf': [{'base': b, 'isSimilar': i, 'linguistic': l} for b, i, l in var],
                     'tags': re.findall(r'<hasTag sign="%s" tag="([^"]+)"' % re.escape(code), m.group(1)),
                     'transliterations': re.findall(r'<hasTransliteration sign="%s" transliteration="([^"]+)" type="([^"]+)"' % re.escape(code), m.group(1))}
    return out


def tla_tokens(key):
    d = json.load(open(ROOT / f'data/{key}-tla-words.json', encoding='utf8'))
    return [t for s in d['sentences'] for t in s['token']]


def unicode_text(key):
    if key == 'ea581':
        return ''.join(l['unicode'] for l in json.load(open(ROOT / 'data/ea581-lines.json', encoding='utf8'))['lines'])
    if key == 'ea162':
        return json.dumps(json.load(open(ROOT / 'data/ea162-lines.json', encoding='utf8'))['lines'], ensure_ascii=False)
    if key == 'ea574':
        return json.dumps(json.load(open(ROOT / 'data/ea574-lines.json', encoding='utf8'))['lines'], ensure_ascii=False)
    for t in json.load(open(ROOT / 'data/second-text-lines.json', encoding='utf8'))['texts']:
        if t['key'] == key:
            return json.dumps(t['lines'], ensure_ascii=False)
    raise KeyError(key)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--fetch', action='store_true'); a = ap.parse_args()
    if a.fetch:
        XML.parent.mkdir(parents=True, exist_ok=True)
        XML.write_bytes(urllib.request.urlopen(URL).read())
    assert hashlib.sha256(XML.read_bytes()).hexdigest() == SHA256, 'JSesh file differs from the pinned commit'
    jes = jsesh_entries()

    stela = []
    for key, name, who, date in STELAE:
        toks = tla_tokens(key)
        tla = Counter()
        for t in toks:
            for c in (t.get('hiero') or '').split('-'):
                for f, (codes, _) in FAM.items():
                    if c in codes: tla[f] += 1
        u = unicode_text(key)
        uni = {f: sum(u.count(chr(cp)) for cp in cps) for f, (_, cps) in FAM.items()}
        stela.append({'key': key, 'name': name, 'who': who, 'date': date, 'tokens': len(toks),
                      'tla': {f: tla.get(f, 0) for f in FAM}, 'nederhof': uni,
                      'agree': all(tla.get(f, 0) == uni[f] for f in FAM)})

    rt = json.load(open(ROOT / 'data/running-text.json', encoding='utf8'))
    words = []
    for r in rt['rows']:
        codes = (r.get('codes') or '').split('-')
        if 'US248Y1VARB' not in codes: continue
        roles = r['roles']
        pos = [i for i, c in enumerate(codes) if c == 'US248Y1VARB']
        for i in pos:
            after = codes[i + 1:]
            where = ('last sign' if not after else 'before a plural stroke' if all(c.startswith('Z2') or c.startswith('Z3') for c in after)
                     else 'before further signs')
            words.append({'tr': r['tr'], 'pos': r['pos'], 'gloss': r['gloss'], 'codes': r['codes'], 'at': i + 1, 'where': where,
                          'role': roles[i], 'row': r['i'], 'wordStatus': r['status'], 'line': r['line']})
    sens = rt['y1Sensitivity']
    out = {
        'generated_by': 'tools/y1_variant.py',
        'jsesh': {'repo': 'https://github.com/rosmord/jsesh', 'commit': SHA, 'commitDate': '2026-10-27',
                  'file': 'jsesh/src/main/resources/jsesh/glyphs/resources/signs_description.xml', 'sha256': SHA256,
                  'licence': 'CC BY (the file header per the JSesh README)',
                  'note': 'description is an approximate plain-text rendering of descriptionRaw (JSesh markup; sign pictures are lost), descriptionRaw is exact', 'entries': jes},
        'stelae': stela,
        'words': words,
        'wordSummary': {'signs': len(words), 'tokens': len({w['row'] for w in words}),
                        'where': dict(Counter(w['where'] for w in words)), 'role': dict(Counter(w['role'] for w in words))},
        'sensitivity': {'rowsDifferingFromMainRun': sens['rowsDifferingFromMainRun'], 'decidedMulti': sens['decidedMulti']['n'],
                        'meanHB': sens['decidedMulti']['meanHB'], 'meanHBin': sens['decidedMulti']['meanHBin'],
                        'mainDecidedMulti': rt['decided']['multiSign']['n'], 'mainMeanHB': rt['decided']['multiSign']['meanHB'],
                        'mainMeanHBin': rt['decided']['multiSign']['meanHBin']},
    }
    (ROOT / 'data/y1-variant.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    print(json.dumps({k: out[k] for k in ('stelae', 'wordSummary', 'sensitivity')}, ensure_ascii=False, indent=1))
    print(jes['US248Y1VARB']['description'])


if __name__ == '__main__':
    main()
