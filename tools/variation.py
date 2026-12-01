#!/usr/bin/env python3
"""Variation in layout: the same written word laid out differently by period, material and source copy
(backlog item 8).

Input   HieroJax text pages (M.-J. Nederhof, repository nederhof/hierojax, GPL-3.0) at the pinned commit
        COMMIT, cached in --cache (default /tmp/hierojax-<commit>); --fetch downloads the pages used.
        Three kinds of encoding sit on those pages (each page says which):
          manual  Nederhof's own Unicode encodings (BM stelae, Tutankhamun)
          RES     converted automatically from the St Andrews corpus (Nederhof, RES); the corpus PDFs
                  name the printed transcription each text follows (recorded in TEXTS below)
          JSesh   converted automatically from files typed by S. Rosmorduc in JSesh (CC BY)
        data/ea581-lines.json and data/second-text-lines.json for line orientation of the BM stelae.
Output  data/variation.json  (counts and short layout signatures only; no running text)

Unit    a "written word" is a fixed sign sequence (e.g. D2 Z1 for hr), matched on consecutive signs in
        reading order. Nothing here is lemmatised: a match is the same spelling, which may belong to more
        than one lemma (hr 'face' and the preposition hr are both D2 Z1).
Layout  for each match, the layout tree of the quadrats it touches, cut down to the matched signs:
        [⿱ a b] = one above the other in one group, [⿰ a b] = side by side in one group,
        a | b = in different top-level groups, ins = insertion, enc = inside an enclosure.
Relation of two adjacent signs = the operator at their lowest common node, or 'apart'.
All of this is the encoder's layout. It is never a facsimile of the source.
"""
from __future__ import annotations
import argparse, difflib, unicodedata, hashlib, html, json, re, sys, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from second_text import EncParser  # noqa: E402

COMMIT = 'da318801e00b10b4b5c5ec8d9cc6f8fddcc9eb5a'
RAW = 'https://raw.githubusercontent.com/nederhof/hierojax/{c}/docs/texts/{p}.html'
LIVE = 'https://nederhof.github.io/hierojax/texts/{p}.html'
SA = 'https://mjn.host.cs.st-andrews.ac.uk/egyptian/texts/corpus/pdf/{f}.pdf'
BM = 'https://www.britishmuseum.org/collection/object/Y_EA{n}'

# ---------------------------------------------------------------- groups and their evidence (checked 1 Dec 2026)
GROUPS = {
 'stelaeMK': {'ja': '中王国の石灰岩の石碑（Nederhof の手入力）', 'en': 'Middle Kingdom limestone stelae (Nederhof, manual)',
              'enc': 'manual', 'period': 'MK', 'material': 'limestone stela',
              'basis': 'British Museum collection records (read 1 Dec 2026): EA 614 11th Dynasty; EA 101, 162, 562, 567, 574, 581, 586 12th Dynasty; all limestone. Allen 2010, p. 10: Middle Kingdom = Dynasties 11-13.'},
 'tutNK': {'ja': 'ツタンカーメンの石棺と黄金のマスク（Nederhof の手入力）', 'en': 'Tutankhamun: sarcophagus and golden mask (Nederhof, manual)',
           'enc': 'manual', 'period': 'NK', 'material': 'royal funerary objects (golden mask; sarcophagus, material not checked)',
           'basis': 'HieroJax page titles "Sarcophagus of Tutankhamun", "Golden mask of Tutankhamun"; Allen 2010, p. 10: Tutankhamun among the successors of Akhenaten at the end of Dynasty 18 (New Kingdom).'},
 'urkNK': {'ja': '第18王朝の記念物（Sethe『Urkunden IV』の写しによる、RES）', 'en': '18th-Dynasty monuments via Sethe, Urkunden IV (RES)',
           'enc': 'RES', 'period': 'NK', 'material': 'monuments (stelae, tomb walls, statues, rock inscriptions, a coffin, a spearhead) in a printed hand copy',
           'basis': 'St Andrews corpus PDFs urkIV-NNN: "following the transcription of Sethe (1927), number N", K. Sethe, Urkunden der 18. Dynastie I (Leipzig 1927). Exceptions: no. 39 "with layout following Mariette (1880), plate 31"; no. 40 "with layout following Naville (1898), plate 80".'},
 'stelaMKres': {'ja': '中王国の石碑 Berlin 1157（Lepsius の写しによる、RES）', 'en': 'Middle Kingdom stela Berlin 1157 via Lepsius (RES)',
                'enc': 'RES', 'period': 'MK', 'material': 'stela in a printed copy',
                'basis': 'St Andrews corpus "Second Semneh stela under Sesostris III": "Berlin 1157, following Lepsius (1849-1859), p. 136". Allen 2010, p. 10: Dynasty 12 is Middle Kingdom.'},
 'hieraticRES': {'ja': 'ヒエラティックのパピルス（現代の翻字転写による、RES）', 'en': 'Hieratic papyri via modern hieroglyphic transcriptions (RES)',
                 'enc': 'RES', 'period': 'MK (texts; manuscript dates not checked except P. Hermitage 1115)', 'material': 'papyrus, hieratic, transcribed into hieroglyphs',
                 'basis': 'St Andrews corpus PDFs (see TEXTS). Poe 2010, Preface pp. iii-iv: P. Hermitage 1115 dated by Golénischeff to no later than Senusret II (12th Dynasty).'},
 'ebersNK': {'ja': 'パピルス・エーベルス（Möller の転写による、RES）', 'en': 'Papyrus Ebers via Möller (RES)',
             'enc': 'RES', 'period': 'NK (early 18th Dynasty)', 'material': 'papyrus, hieratic, transcribed into hieroglyphs',
             'basis': 'St Andrews corpus "Ebers Papyrus": "Transcription of parts of Papyrus Ebers, on the basis of Möller (1927), pp. 23-25". Its calendar is Sethe 1927 (Urkunden der 18. Dynastie) no. 13 (St Andrews urkIV-013, "Ebers Papyrus, calendar").'},
 'controlJSesh': {'ja': '対照：同じパピルスの JSesh 版（Rosmorduc）', 'en': 'Control: JSesh files of the same papyri (Rosmorduc)',
                  'enc': 'JSesh', 'period': '-', 'material': 'papyrus, hieratic, transcribed into hieroglyphs',
                  'basis': 'HieroJax pages "P. Berlin 3033" (Westcar; the RES Westcar PDF names it "Papyrus Westcar (Berlin Papyrus 3033)") and "P. Prisse: Teaching of Kagemni" (subtitle "Teaching of Kagemni; Sethe, Lesestücke"), both "Typed by S. Rosmorduc in JSesh, licence: Creative commons CC-BY".'},
}
TEXTS = {
 # manual
 **{f'BritishMuseumEA{n}': {'group': 'stelaeMK', 'label': f'BM EA {n}', 'record': BM.format(n=n)} for n in (101, 162, 562, 567, 574, 581, 586, 614)},
 'TutankhamunCoffin': {'group': 'tutNK', 'label': 'Tutankhamun, sarcophagus'},
 'TutankhamunGoldMask': {'group': 'tutNK', 'label': 'Tutankhamun, golden mask'},
 # RES
 'StelaBerlin1157': {'group': 'stelaMKres', 'label': 'Berlin 1157 (Semna)', 'follows': 'Lepsius, Denkmäler II (1849-1859), p. 136', 'sa': 'SecondSemnehSesostrisIII'},
 'PWestcar': {'group': 'hieraticRES', 'label': 'P. Westcar (Berlin 3033)', 'follows': 'Blackman 1988', 'sa': 'Westcar'},
 'PBerlin3023': {'group': 'hieraticRES', 'label': 'P. Berlin 3023 (Peasant B1)', 'follows': 'Parkinson 1991 (B1, from line 33)', 'sa': 'Peasant'},
 'PBerlin3025': {'group': 'hieraticRES', 'label': 'P. Berlin 3025 (Peasant B2)', 'follows': 'Parkinson 1991 (B2, from line 91)', 'sa': 'Peasant'},
 'PBerlin3024': {'group': 'hieraticRES', 'label': 'P. Berlin 3024 (Man and his Ba)', 'follows': 'photographs in Erman 1896, on the basis of Faulkner 1956 and Allen 2011', 'sa': 'Dispute'},
 'PHermitage1115': {'group': 'hieraticRES', 'label': 'P. Hermitage 1115 (Shipwrecked Sailor)', 'follows': 'Blackman 1932, pp. 41-48 ("For the relative positioning of signs, the encoding requires further checking against a facsimile.")', 'sa': 'Shipwrecked'},
 'PPrisseTeachingPtahhotep': {'group': 'hieraticRES', 'label': 'P. Prisse, Ptahhotep', 'follows': 'Zába 1956', 'sa': 'Ptahhotep'},
 'PBerlin10499': {'group': 'hieraticRES', 'label': 'P. Berlin 10499', 'follows': 'not checked (OPEN)', 'sa': None},
 'PEbers': {'group': 'ebersNK', 'label': 'P. Ebers (parts)', 'follows': 'Möller 1927, pp. 23-25', 'sa': 'Ebers'},
 # JSesh control
 'PBerlin3033': {'group': 'controlJSesh', 'label': 'P. Berlin 3033 (Westcar), JSesh', 'follows': 'not stated on the page'},
 'PPrisseTeachingKagemni': {'group': 'controlJSesh', 'label': 'P. Prisse, Kagemni, JSesh', 'follows': 'Sethe, Lesestücke (page subtitle)'},
}
URK = ['1', '2', '3', '4', '5', '6A', '6B', '7', '8', '9', '10', '12', '14', '15', '16', '17', '18', '19', '20', '21', '22', '23', '24', '25',
       '26', '27', '28', '29', '30', '31', '32', '33', '34', '35', '36', '37', '38', '39', '40', '41', '42', '43', '44', '45']
for n in URK:
    TEXTS[f'UrkIV{n}'] = {'group': 'urkNK', 'label': f'Urk. IV {n}', 'follows': 'Sethe 1927' + {'39': '; layout after Mariette 1880, pl. 31', '40': '; layout after Naville 1898, pl. 80'}.get(n, ''),
                          'sa': 'urkIV-%03d%s' % (int(re.sub('[AB]', '', n)), re.sub(r'\d', '', n))}

WORDS = [
 ('hr', 'ḥr', ['D2', 'Z1']), ('ib', 'jb', ['F34', 'Z1']), ('rn', 'rn', ['D21', 'N35']), ('pr', 'pr', ['O1', 'Z1']),
 ('hm', 'ḥm', ['U36', 'Z1']), ('mAa-xrw', 'mꜣꜥ-ḫrw', ['Aa11', 'P8']), ('wsir', 'Wsjr (Q1 D4)', ['Q1', 'D4']), ('wsir2', 'Wsjr (D4 Q1)', ['D4', 'Q1']),
 ('Htp', 'ḥtp', ['R4', 'X1', 'Q3']), ('nswt', 'nswt', ['M23', 'X1', 'N35']), ('anx', 'ꜥnḫ', ['S34', 'N35', 'Aa1']),
 ('imn', 'Jmn / jmn', ['M17', 'Y5', 'N35']), ('Dt', 'ḏt', ['I10', 'X1', 'N17']), ('it', 'jt', ['M17', 'X1', 'I9']),
]
OPS = {'ver': '⿱', 'hor': '⿰', 'ovl': 'ovl', 'enc': 'enc', 'ins': 'ins'}

# Shipwrecked Sailor: line orientation of the papyrus (Poe 2010, Preface p. iv)
SHIP_ORIENT = [(1, 123, 'col'), (124, 176, 'row'), (177, 189, 'col')]


# ---------------------------------------------------------------- sign names (Python's Unicode database)
def gardiner(cp):
    try: c = unicodedata.name(chr(cp)).replace('EGYPTIAN HIEROGLYPH ', '')
    except ValueError: return '%X' % cp
    m = re.match(r'([A-Z]+)0*(\d+)([A-Z]*)$', c)
    return ((m.group(1).capitalize() if m.group(1) == 'AA' else m.group(1)) + m.group(2) + m.group(3).lower()) if m else c
def nm(leaf): return gardiner(leaf['sign'])


# ---------------------------------------------------------------- pages
def fetch(cache: Path, names):
    cache.mkdir(parents=True, exist_ok=True)
    for p in names:
        f = cache / f'{p}.html'
        if not f.exists():
            print('fetch', p); urllib.request.urlretrieve(RAW.format(c=COMMIT, p=p), f)

def enc_kind(page):
    head = page[:3000]
    if 'Rosmorduc' in head: return 'JSesh'
    if 'RES' in head: return 'RES'
    return 'manual'

TOK = re.compile(r'<h3>(.*?)</h3>|<span[^>]*>\(([^)<]{1,12})\)</span>|<span class="hierojax"[^>]*>(.*?)</span>', re.S)
def read_page(cache, p):
    raw = (cache / f'{p}.html').read_bytes(); page = raw.decode('utf8')
    lines, sec, lab, fails = [], None, None, 0
    for m in TOK.finditer(page):
        if m.group(1) is not None: sec = m.group(1); continue
        if m.group(2) is not None: lab = m.group(2); continue
        s = ''.join(c for c in html.unescape(m.group(3)) if not c.isspace())
        try:
            fr = EncParser(s).fragment()
        except ValueError:
            fails += 1; continue
        lines.append({'section': sec, 'label': lab, 'unicode': s, 'frag': fr})
    return {'sha256': hashlib.sha256(raw).hexdigest(), 'kind': enc_kind(page), 'title': re.search(r'<title>(.*?)</title>', page, re.S).group(1).strip(),
            'lines': lines, 'failed': fails}


# ---------------------------------------------------------------- trees
def leaves(n, acc):
    if 'sign' in n: acc.append(n); return acc
    for a in n['args']: leaves(a, acc)
    return acc

def proj(n, S):
    if 'sign' in n: return nm(n) if id(n) in S else None
    xs = [p for p in (proj(a, S) for a in n['args']) if p is not None]
    if not xs: return None
    if len(xs) == 1 and n['op'] != 'enc': return xs[0]
    return '[' + OPS.get(n['op'], n['op']) + ' ' + ' '.join(xs) + ']'

def flat(fr):
    """(leaf, group index, path of nodes from the group root) for every sign of a line."""
    out = []
    def rec(n, gi, path):
        if 'sign' in n: out.append((n, gi, path)); return
        for a in n['args']: rec(a, gi, path + [n])
    for gi, g in enumerate(fr): rec(g, gi, [])
    return out

def relation(a, b):
    if a[1] != b[1]: return 'apart'
    lca = None
    for x, y in zip(a[2], b[2]):
        if x is y: lca = x
        else: break
    return OPS.get(lca['op'], lca['op'])

def occurrences(fr, seq):
    F = flat(fr); names = [nm(x[0]) for x in F]; k = len(seq)
    for i in range(len(F) - k + 1):
        if names[i:i + k] == seq:
            S = {id(x[0]) for x in F[i:i + k]}
            gs = sorted({x[1] for x in F[i:i + k]})
            sig = ' | '.join(proj(fr[g], S) for g in gs)
            shared = any(id(l) not in S for g in gs for l in leaves(fr[g], []))
            yield {'sig': sig, 'shared': shared, 'rel': [relation(F[j], F[j + 1]) for j in range(i, i + k - 1)]}


def pair_class(o):
    r = o['rel'][0]
    return r if r in ('⿱', '⿰', 'apart') else 'other'


# ---------------------------------------------------------------- orientation of BM stelae lines (from earlier passes)
def stela_orientation():
    o = {}
    e = json.load(open(ROOT / 'data/ea581-lines.json', encoding='utf8'))
    for l in e['lines']: o[('BritishMuseumEA581', l['unicode'])] = {'hrl': 'row', 'vrl': 'col'}.get(l['direction'])
    s = json.load(open(ROOT / 'data/second-text-lines.json', encoding='utf8'))
    for t in s['texts']:
        page = t['hierojax'].rsplit('/', 1)[1][:-5]
        for l in t['lines']:
            if l['orientation']: o[(page, l['unicode'])] = l['orientation']
    return o

def ship_orientation(label):
    try: n = int(label)
    except (TypeError, ValueError): return None
    for a, b, o in SHIP_ORIENT:
        if a <= n <= b: return o
    return None


# ---------------------------------------------------------------- analysis
def analyse(P):
    ORI = stela_orientation()
    res = {'texts': {}, 'groups': {}, 'words': {}}
    rel_g = defaultdict(Counter); dens = defaultdict(lambda: Counter())
    W = {w: defaultdict(lambda: defaultdict(Counter)) for w, _, _ in WORDS}
    Wori = {w: defaultdict(Counter) for w, _, _ in WORDS}
    for p, T in TEXTS.items():
        d = P[p]; g = T['group']
        assert d['kind'] == GROUPS[g]['enc'], (p, d['kind'])
        tc = Counter(); signs = groups = multi = 0
        for ln in d['lines']:
            F = flat(ln['frag']); signs += len(F); groups += len(ln['frag'])
            multi += sum(1 for gnode in ln['frag'] if len(leaves(gnode, [])) > 1)
            for j in range(len(F) - 1): tc[relation(F[j], F[j + 1])] += 1
            ori = ORI.get((p, ln['unicode'])) if g == 'stelaeMK' else (ship_orientation(ln['label']) if p == 'PHermitage1115' else None)
            for w, _, seq in WORDS:
                for o in occurrences(ln['frag'], seq):
                    W[w][g][p][o['sig']] += 1
                    if ori: Wori[w][(p, ori)][pair_class(o) if len(seq) == 2 else o['sig']] += 1
        res['texts'][p] = {'group': g, 'label': T['label'], 'title': d['title'], 'kind': d['kind'], 'sha256': d['sha256'],
                           'hierojax': LIVE.format(p=p), 'follows': T.get('follows'), 'stAndrews': SA.format(f=T['sa']) if T.get('sa') else None,
                           'record': T.get('record'), 'lines': len(d['lines']), 'linesFailed': d['failed'], 'signs': signs, 'groups': groups,
                           'multiSignGroups': multi, 'relations': dict(tc)}
        rel_g[g].update(tc); dens[g].update({'signs': signs, 'groups': groups, 'texts': 1, 'lines': len(d['lines']), 'failed': d['failed']})
    for g, G in GROUPS.items():
        c = rel_g[g]; n = sum(c.values()); D = dens[g]
        res['groups'][g] = {**G, 'texts': D['texts'], 'lines': D['lines'], 'linesFailed': D['failed'], 'signs': D['signs'], 'groups': D['groups'],
                            'signsPerGroup': round(D['signs'] / D['groups'], 2) if D['groups'] else None,
                            'pairs': n, 'relations': dict(c.most_common()),
                            'share': {k: round(v / n, 3) for k, v in c.items()} if n else {}}
    for w, tr, seq in WORDS:
        byg = {}
        for g in GROUPS:
            per = W[w][g]; tot = Counter()
            for c in per.values(): tot.update(c)
            cls = Counter()
            if len(seq) == 2:
                for sig, v in tot.items():
                    cls['apart' if '|' in sig else ('⿱' if sig.startswith('[⿱') else '⿰' if sig.startswith('[⿰') else 'other')] += v
            byg[g] = {'n': sum(tot.values()), 'signatures': dict(tot.most_common()), 'classes': dict(cls) if cls else None,
                      'perText': {p: dict(c) for p, c in sorted(per.items())}}
        res['words'][w] = {'tr': tr, 'signs': seq, 'byGroup': byg,
                           'byOrientation': {f'{p}|{o}': dict(c) for (p, o), c in sorted(Wori[w].items())}}
    return res


def westcar(P):
    """Same manuscript, two encoders: RES (Blackman 1988) against JSesh (Rosmorduc), aligned line by line."""
    def by_label(p):
        d = defaultdict(list)
        for ln in P[p]['lines']: d[ln['label']].append(ln['frag'])
        return d
    R, J = by_label('PWestcar'), by_label('PBerlin3033')
    labs = [l for l in R if l in J and l is not None]
    conf = Counter(); matched = total_r = total_j = 0; hr = Counter(); lines_used = 0
    for lab in labs:
        FR = [x for fr in R[lab] for x in flat(fr)]; FJ = [x for fr in J[lab] for x in flat(fr)]
        total_r += len(FR); total_j += len(FJ); lines_used += 1
        sm = difflib.SequenceMatcher(None, [nm(x[0]) for x in FR], [nm(x[0]) for x in FJ], autojunk=False)
        M = {}
        for b in sm.get_matching_blocks():
            for t in range(b.size): M[b.a + t] = b.b + t
        matched += len(M)
        for i in range(len(FR) - 1):
            if i in M and i + 1 in M and M[i + 1] == M[i] + 1:
                a, b = relation(FR[i], FR[i + 1]), relation(FJ[M[i]], FJ[M[i] + 1])
                conf[(a, b)] += 1
                if nm(FR[i][0]) == 'D2' and nm(FR[i + 1][0]) == 'Z1': hr[(a, b)] += 1
    n = sum(conf.values()); agree = sum(v for (a, b), v in conf.items() if a == b)
    def marg(i):
        c = Counter()
        for k, v in conf.items(): c[k[i]] += v
        return dict(c.most_common())
    return {'labelsShared': lines_used, 'labelsRES': len(R), 'labelsJSesh': len(J), 'signsRES': total_r, 'signsJSesh': total_j,
            'signsMatched': matched, 'pairs': n, 'agree': agree, 'agreeShare': round(agree / n, 4),
            'confusion': [{'RES': a, 'JSesh': b, 'n': v} for (a, b), v in conf.most_common()],
            'marginRES': marg(0), 'marginJSesh': marg(1),
            'hr': [{'RES': a, 'JSesh': b, 'n': v} for (a, b), v in hr.most_common()]}


TLA_CHECK = {
 'checked': '1 Dec 2026',
 'tlaEarlierEgyptianV18': {'dataset': 'thesaurus-linguae-aegyptiae/tla-Earlier_Egyptian_original-v18-premium (Hugging Face, CC BY-SA 4.0)',
                           'sentences': 12773, 'withFormatControls': 0},
 'tlaLateEgyptianV19': {'dataset': 'thesaurus-linguae-aegyptiae/tla-late_egyptian-v19-premium (Hugging Face, revision 8af85941, CC BY-SA 4.0)',
                        'sentences': 3606, 'withFormatControls': 0},
 'aes': {'dataset': 'AES (S. D. Schweitzer), commit 35276d25: field "hiero" is a dash-separated sign list (e.g. "D21-Q3-D36"); '
                    'in _aes_sawlit.json no token has ":" or "*" (the MdC layout operators).', 'layout': False},
}

def tla_check(paths):
    """Optional recount: python3 tools/variation.py --tla FILE.jsonl ... (Hugging Face train.jsonl files)."""
    out = {}
    for f in paths:
        n = w = 0
        for l in open(f, encoding='utf8'):
            r = json.loads(l); n += 1
            w += any(0x13430 <= ord(ch) <= 0x1345F for ch in r.get('hieroglyphs', ''))
        out[f] = {'sentences': n, 'withFormatControls': w}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fetch', action='store_true')
    ap.add_argument('--cache', default=f'/tmp/hierojax-{COMMIT[:8]}')
    ap.add_argument('--tla', nargs='*')
    a = ap.parse_args()
    cache = Path(a.cache)
    if a.fetch: fetch(cache, list(TEXTS))
    if a.tla: print(json.dumps(tla_check(a.tla), indent=1)); return
    P = {p: read_page(cache, p) for p in TEXTS}
    res = analyse(P)
    res['westcar'] = westcar(P)
    res['prisse'] = {p: res['words']['hr']['byGroup'][TEXTS[p]['group']]['perText'].get(p, {}) for p in ('PPrisseTeachingPtahhotep', 'PPrisseTeachingKagemni')}
    res['tlaCheck'] = TLA_CHECK
    res['source'] = {
     'encoding': f'M.-J. Nederhof, HieroJax text pages, repository nederhof/hierojax commit {COMMIT} (GPL-3.0); '
                 'pages marked RES are converted from the St Andrews corpus (Nederhof); pages marked JSesh were typed by S. Rosmorduc (CC BY). '
                 'Only counts and short layout signatures of the matched signs are stored here.',
     'note': "Every layout here is the encoder's (and, for RES and JSesh, the printed transcription's). None is a facsimile.",
     'grammar': 'quadrat_census.Parser + second_text.EncParser (enclosures)'}
    (ROOT / 'data/variation.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf8')
    g = res['groups']
    for k, v in g.items(): print(f"{k:13s} texts {v['texts']:2d} signs {v['signs']:6d} signs/group {v['signsPerGroup']} shares {v['share']}")
    for w in ('hr', 'Htp', 'ib'):
        print(w, {k: v['classes'] or v['signatures'] for k, v in res['words'][w]['byGroup'].items()})
    wc = res['westcar']; print('westcar agree', wc['agree'], '/', wc['pairs'], wc['agreeShare'])


if __name__ == '__main__':
    main()
