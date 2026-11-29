#!/usr/bin/env python3
"""Backlog item 6: what the Mainz AKU-PAL palaeography says about stroke sequences in hieratic,
and whether a walk layer (WALK_stroke) can be written for hieratic.

Source data
  AKU-PAL, Paläographie des Hieratischen und der Kursivhieroglyphen (Akademie der Wissenschaften und der
  Literatur Mainz), software 1.5.0, data of 27 Aug 2026, https://aku-pal.uni-mainz.de, read 28 Nov 2026.
  The site's own JSON endpoints are used (the same ones its pages call):
    /api/graphemes        all graphemes with their hieratograms (id, SVG file, facsimile creator, dating, text)
    /api/signs/<id>       one hieratogram: facsimile type and origin, preservation, licence, writing direction
    /img/data/ht/svg/ht_<id>.svg   the vector facsimile
  Facsimiles are CC BY 4.0 per record (licence field stored per hieratogram below). No image is copied into
  this repo; only ids, metadata and counts derived from the SVG geometry.

What is measured
  Gülden 2018, p. 95: AKU facsimiles draw the outline of each single stroke instead of the outline of the whole
  sign "where the single strokes are recognisable"; p. 96: a second variant fills the outlined areas white to
  document the stroke arrangement. So the number of separate outlines (<path> elements) in a vector facsimile,
  and which of them overlap, is what the data can say about strokes. Nothing in the records states an order:
  there is no stroke-number field, and the order of <path> elements in a file is not documented as a writing
  order. The file order is therefore only described (first vs last outline), never read as a walk.

Sample
  The graphemes whose standard MdC code is one of the Gardiner codes in the 26 Rahman derivations
  (data/derivations/rahman.json). For each, hieratograms whose facsimile creator is not Georg Möller (the
  Möller plates are retro-digitised scans, not stroke outlines), sorted by id, up to --per evenly spaced.
  Kept for the stroke counts: facsimile type "Digitalisat" (not "Retro-Digitalisat") and preservation
  "vollständig" (complete), so that separate outlines are not lacunae.

Usage
  tools/hieratic_strokes.py --fetch      # download into --cache (polite: one request at a time, --delay s)
  tools/hieratic_strokes.py              # analyse the cache, write data/hieratic-strokes.json
Needs: shapely, svgpathtools, requests (pip install shapely svgpathtools requests).
"""
from __future__ import annotations
import argparse, json, re, sys, time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://aku-pal.uni-mainz.de'
UA = 'Hieroglyph-Operators research (github.com/crimsonflower420/Hieroglyph-Operators)'
OVERLAP_MIN = 0.01   # two outlines overlap if their shared area is >= 1% of the smaller outline


_SESSION = None


def get(url: str, dest: Path, delay: float) -> bytes:
    """One request at a time over a kept-alive connection (requests.Session), cached on disk."""
    global _SESSION
    if dest.exists() and dest.stat().st_size > 0:
        return dest.read_bytes()
    if _SESSION is None:
        import requests
        _SESSION = requests.Session(); _SESSION.headers['User-Agent'] = UA
    for attempt in range(3):
        try:
            r = _SESSION.get(url, timeout=60); r.raise_for_status()
            b = r.content
            dest.write_bytes(b)
            time.sleep(delay)
            return b
        except Exception as e:  # noqa: BLE001
            print('retry', url, e, file=sys.stderr)
            time.sleep(2 + 3 * attempt)
    raise RuntimeError(url)


def rahman_codes() -> dict[str, list[str]]:
    d = json.load(open(ROOT / 'data/derivations/rahman.json', encoding='utf8'))['derivations']
    out: dict[str, list[str]] = defaultdict(list)
    for x in d:
        for s in x['signs_list']:
            if s['code'] != '?' and x['id'] not in out[s['code']]:
                out[s['code']].append(x['id'])
    return dict(out)


def select(graphemes: list, codes: dict, per: int):
    sel = []
    for g in graphemes:
        std = [m['label'] for m in g['data'].get('mdc', {}).get('values', []) if m['key'] == 'std']
        hit = [c for c in std if c in codes]
        if not hit:
            continue
        hts = []
        for dc in g['data'].get('datingCollection', {}).get('values', []):
            for h in dc['hieratograms']:
                hts.append({'id': h['id'], 'creator': h.get('creator') or '', 'dating': dc['label'],
                            'text': (h.get('text') or {}).get('values', [''])[0], 'svg': h['filename']})
        allht = len(hts)
        hts = sorted({h['id']: h for h in hts if 'Möller' not in h['creator']}.values(), key=lambda h: h['id'])
        if len(hts) > per:
            step = len(hts) / per
            hts = [hts[int(i * step)] for i in range(per)]
        sel.append({'grapheme': g['id'], 'akuNumber': g['data']['graphemeNumber']['values'][0], 'mdc': hit[0],
                    'derivations': codes[hit[0]], 'hieratogramsAll': allht, 'sample': hts})
    return sel


# ------------------------------------------------------------------ geometry
def path_polygon(d: str):
    from svgpathtools import parse_path
    from shapely.geometry import Polygon
    from shapely.validation import make_valid
    p = parse_path(d)
    rings, cur, start = [], [], None
    for seg in p:
        if start is not None and abs(seg.start - start) > 1e-6:
            if len(cur) >= 3:
                rings.append(cur)
            cur = []
        n = 1 if seg.__class__.__name__ == 'Line' else 12
        pts = [seg.point(t / n) for t in range(n)]
        cur += [(z.real, z.imag) for z in pts]
        start = seg.end
    if len(cur) >= 3:
        rings.append(cur)
    geom = None
    for r in rings:  # even-odd: inner rings become holes
        pg = make_valid(Polygon(r))
        geom = pg if geom is None else geom.symmetric_difference(pg)
    return geom, len(rings)


def analyse_svg(txt: str):
    ds = re.findall(r'<path\b[^>]*?\sd="([^"]+)"', txt, flags=re.S)
    other = re.findall(r'<(polygon|polyline|rect|circle|ellipse|image)\b', txt)
    polys, subs = [], 0
    for d in ds:
        g, n = path_polygon(d)
        subs += n
        polys.append(g)
    pairs = []
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            a, b = polys[i], polys[j]
            if a is None or b is None or not a.intersects(b):
                continue
            inter = a.intersection(b).area
            m = min(a.area, b.area)
            if m > 0 and inter / m >= OVERLAP_MIN:
                pairs.append([i, j, round(inter / m, 3)])
    # connected groups of overlapping outlines
    parent = list(range(len(polys)))
    def f(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for i, j, _ in pairs:
        parent[f(i)] = f(j)
    groups = len({f(i) for i in range(len(polys))})
    first_last = None
    if len(polys) >= 2 and polys[0] is not None and polys[-1] is not None:
        c0, c1 = polys[0].centroid, polys[-1].centroid
        bx = polys[0].union(polys[-1]).bounds
        w, h = bx[2] - bx[0] or 1, bx[3] - bx[1] or 1
        first_last = {'dx': round((c1.x - c0.x) / w, 3), 'dy': round((c1.y - c0.y) / h, 3)}  # SVG y grows downwards
    return {'paths': len(ds), 'subpaths': subs, 'otherShapes': len(other),
            'overlapPairs': pairs, 'groups': groups, 'firstLast': first_last}


def detail_fields(js) -> dict:
    rec = js[0]
    out = {'imageTypes': [i['type'] for i in rec.get('images', [])], '_keys': []}
    for sec in rec.get('details', []):
        for it in sec.get('items', []):
            v = it.get('values') or []
            v = [re.sub(r'<[^>]+>', '', str(x)) for x in v]
            out[it['key']] = v[0] if len(v) == 1 else v
            out['_keys'].append(it['key'])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fetch', action='store_true')
    ap.add_argument('--cache', default=str(ROOT.parent / 'akupal-cache'))
    ap.add_argument('--per', type=int, default=20)
    ap.add_argument('--delay', type=float, default=0.25)
    a = ap.parse_args()
    cache = Path(a.cache); (cache / 'signs').mkdir(parents=True, exist_ok=True); (cache / 'svg').mkdir(exist_ok=True)
    codes = rahman_codes()
    gj = cache / 'graphemes.json'
    if a.fetch:
        get(f'{BASE}/api/graphemes', gj, a.delay)
    graphemes = json.load(open(gj, encoding='utf8'))
    sel = select(graphemes, codes, a.per)
    if a.fetch:
        n = sum(len(s['sample']) for s in sel); k = 0
        for s in sel:
            for h in s['sample']:
                get(f'{BASE}/api/signs/{h["id"]}', cache / 'signs' / f'{h["id"]}.json', a.delay)
                get(BASE + h['svg'], cache / 'svg' / f'{h["id"]}.svg', a.delay)
                k += 1
                if k % 50 == 0:
                    print(f'{k}/{n}', file=sys.stderr)
        print('fetched', n)
        return

    recs = []
    for s in sel:
        for h in s['sample']:
            det = detail_fields(json.load(open(cache / 'signs' / f'{h["id"]}.json', encoding='utf8')))
            raw = (cache / 'svg' / f'{h["id"]}.svg').read_bytes()
            vector = b'<svg' in raw[:4000] and b'<path' in raw
            geo = analyse_svg(raw.decode('utf8')) if vector else {'paths': 0, 'subpaths': 0, 'otherShapes': 0,
                                                                   'overlapPairs': [], 'groups': 0, 'firstLast': None}
            recs.append({'ht': h['id'], 'grapheme': s['grapheme'], 'mdc': s['mdc'], 'creator': h['creator'],
                         'dating': h['dating'], 'text': h['text'],
                         'facsimileTyp': det.get('facsimileTyp'), 'facsimileHerkunft': det.get('facsimileHerkunft'),
                         'processingStatus': det.get('processingStatus'), 'preservation': det.get('preservation'),
                         'licence': det.get('licenseTxt'), 'writingDirection': det.get('writingDirection'),
                         'scriptType': det.get('scriptType'), 'imageTypes': det.get('imageTypes'), 'vector': vector,
                         '_keys': det['_keys'], **geo})

    def kept(r): return r['vector'] and r['facsimileTyp'] == 'Digitalisat' and r['preservation'] == 'vollständig'
    K = [r for r in recs if kept(r)]

    def cls(r):
        if r['paths'] <= 1:
            return 'one outline'
        if r['overlapPairs']:
            return 'several outlines, some overlapping'
        return 'several outlines, none overlapping'
    for r in recs:
        r['class'] = cls(r); r['kept'] = kept(r)
        r['outlineView'] = 'outline' in (r['imageTypes'] or [])
        n = r['paths']
        ovs = {(i, j) for i, j, _ in r['overlapPairs']}
        r['pairsAll'] = n * (n - 1) // 2
        # consecutive outlines in file order that overlap; if all do, the painted superimposition fixes the whole order
        r['consecutiveOverlapping'] = sum(1 for k in range(n - 1) if (k, k + 1) in ovs)
        r['orderFixedByOverlap'] = n >= 2 and r['consecutiveOverlapping'] == n - 1

    by_g = []
    for s in sel:
        rs = [r for r in K if r['grapheme'] == s['grapheme']]
        by_g.append({'mdc': s['mdc'], 'grapheme': s['grapheme'], 'akuNumber': s['akuNumber'], 'derivations': s['derivations'],
                     'hieratogramsAll': s['hieratogramsAll'], 'sampled': len(s['sample']), 'kept': len(rs),
                     'byClass': dict(Counter(r['class'] for r in rs)),
                     'outlineView': sum(1 for r in rs if r['outlineView']),
                     'orderFixedByOverlap': sum(1 for r in rs if r['outlineView'] and r['orderFixedByOverlap']),
                     'pathsMax': max((r['paths'] for r in rs), default=0),
                     'pathsMedian': sorted(r['paths'] for r in rs)[len(rs) // 2] if rs else None})
    multi = [r for r in K if r['paths'] >= 2]
    ov = [r for r in K if r['overlapPairs']]
    fl = [r['firstLast'] for r in ov if r['firstLast']]
    # file order, described only: is the last outline to the left (dx<0) / below (dy>0) of the first?
    rtl = [r for r in ov if r['firstLast'] and 'linksläufig' in str(r['writingDirection'])]
    OV = [r for r in K if r['outlineView']]
    OVm = [r for r in OV if r['paths'] >= 2]
    outline_view = {
        'note': ("Records whose image list offers the 'Umriss' (outline) view, /api/svg/ht_<id>.svg/outline: the same <path> "
                 "elements in the same order, filled #f1f1f0 with black outlines, so a later path is painted over an earlier one. "
                 "In that view the file order is what the reader sees as the upper stroke wherever two outlines overlap."),
        'sampledWithView': sum(1 for r in recs if r['outlineView']), 'keptWithView': len(OV),
        'byClass': dict(Counter(r['class'] for r in OV)),
        'byCreator': dict(Counter(r['creator'] for r in OV).most_common()),
        'multi': len(OVm),
        'strokes': sum(r['paths'] for r in OVm),
        'pairs': sum(r['pairsAll'] for r in OVm),
        'overlappingPairs': sum(len(r['overlapPairs']) for r in OVm),
        'orderFixedByOverlap': sum(1 for r in OVm if r['orderFixedByOverlap']),
        'orderFixedByOverlapByPaths': {str(k): [sum(1 for r in OVm if r['paths'] == k and r['orderFixedByOverlap']), sum(1 for r in OVm if r['paths'] == k)]
                                       for k in sorted({r['paths'] for r in OVm})},
        'lastBelowFirst': sum(1 for r in OVm if r['firstLast'] and r['firstLast']['dy'] > 0),
        'lastAboveFirst': sum(1 for r in OVm if r['firstLast'] and r['firstLast']['dy'] < 0),
        'lastRightOfFirst': sum(1 for r in OVm if r['firstLast'] and r['firstLast']['dx'] > 0),
        'lastLeftOfFirst': sum(1 for r in OVm if r['firstLast'] and r['firstLast']['dx'] < 0),
    }
    by_creator = defaultdict(Counter)
    for r in K:
        by_creator[r['creator']][r['class']] += 1
    summary = {
        'sampled': len(recs), 'kept': len(K),
        'dropped': dict(Counter(('no vector facsimile' if not r['vector'] else 'retro-digitised' if r['facsimileTyp'] != 'Digitalisat' else 'not complete') for r in recs if not r['kept'])),
        'byClass': dict(Counter(r['class'] for r in K)),
        'pathsHistogram': dict(sorted(Counter(r['paths'] for r in K).items())),
        'overlapPairsTotal': sum(len(r['overlapPairs']) for r in K),
        'overlapPairsHistogram': dict(sorted(Counter(len(r['overlapPairs']) for r in ov).items())),
        'byCreator': {k: dict(v) for k, v in sorted(by_creator.items(), key=lambda kv: -sum(kv[1].values()))},
        'imageTypes': dict(Counter(t for r in recs for t in (r['imageTypes'] or []))),
        'licences': dict(Counter(str(r['licence']) for r in recs)),
        'writingDirections': dict(Counter(str(r['writingDirection']) for r in K)),
        'fileOrder': {
            'note': 'Order of <path> elements in the file, first vs last outline, hieratograms with overlapping outlines. Described only; not documented as a writing order.',
            'n': len(fl),
            'lastLeftOfFirst': sum(1 for x in fl if x['dx'] < 0), 'lastRightOfFirst': sum(1 for x in fl if x['dx'] > 0),
            'lastBelowFirst': sum(1 for x in fl if x['dy'] > 0), 'lastAboveFirst': sum(1 for x in fl if x['dy'] < 0),
            'rtlN': len(rtl),
            'rtlLastLeftOfFirst': sum(1 for r in rtl if r['firstLast']['dx'] < 0),
        },
        'outlineView': outline_view,
        'detailKeys': sorted({k for r in recs for k in r.get('_keys', [])}),
    }
    for r in recs:
        r.pop('_keys', None)
    meta = json.load(open(gj, encoding='utf8'))
    out = {
        'generated_by': 'tools/hieratic_strokes.py',
        'source': {'name': 'AKU-PAL (Akademie der Wissenschaften und der Literatur Mainz)', 'url': BASE,
                   'software': '1.5.0', 'dataDate': '2026-08-27', 'read': '2026-11-28',
                   'endpoints': ['/api/graphemes', '/api/signs/<id>', '/img/data/ht/svg/ht_<id>.svg'],
                   'graphemesTotal': len(meta),
                   'hieratogramsTotal': sum(len(dc['hieratograms']) for g in meta for dc in g['data'].get('datingCollection', {}).get('values', [])),
                   'compositeGraphemes': sum(1 for g in meta if any(re.search(r'[&:\-]|\*\w', m['label']) for m in g['data'].get('mdc', {}).get('values', []) if m['key'] == 'std')),
                   'compositeNote': "graphemes whose standard MdC code joins two or more signs (&, :, -, or * between codes; a trailing * as in 'A15*' is not counted)",
                   'licenceNote': 'Facsimiles CC BY 4.0 per record (field licence); only ids, metadata and derived counts stored here.'},
        'method': {'per': a.per, 'overlapMin': OVERLAP_MIN,
                   'kept': "vector facsimile and facsimileTyp == 'Digitalisat' and preservation == 'vollständig'",
                   'excludedUpfront': "creator contains 'Möller' (retro-digitised plates)"},
        'graphemes': by_g, 'summary': summary, 'records': recs,
    }
    recs_out = out.pop('records')
    txt = json.dumps(out, ensure_ascii=False, indent=1)[:-2]  # one record per line keeps the file diffable and small
    txt += ',\n "records": [\n' + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in recs_out) + '\n ]\n}\n'
    (ROOT / 'data/hieratic-strokes.json').write_text(txt, encoding='utf8')
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
