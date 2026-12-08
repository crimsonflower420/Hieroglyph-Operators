"""Folding page data (backlog: folding orthography). Writes data/folding.json.

(a) Writing order against reading order on the Rosetta hieroglyphic text.
    Writing order = the order of the signs in the RSO TEI v1.1 layout (the stone).
    Reading order = the RSO transliteration of the word. The rules below compare the two.
(b) Quadrats of the TEI layout that hold signs of two or more RSO words.
(c) Each case is set against the aligned Demotic and Greek of the same section. There is no
    word-to-word alignment in the repo beyond the form-, name- and frame-matched pairs of
    interlinear.py, so a case is judged on the section's own tokens (evidence forms below) and
    a quadrat only counts as aligned when two of its words are both in such pairs.
"""
from __future__ import annotations

import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

import interlinear as IL
import order_counts as OC
import rosetta_layers as LY

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'data/folding.json'

NTR, HR = {'R8'}, {'G5', 'G7D', 'G7'}
PTAH = ['Q3', 'X1', 'V28']


def _sec_label(sec):
    return '§' + sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')


def tei_signs_by_word(d):
    A = [s for q in d['quads'] for s in q['signs']]
    out = defaultdict(list)
    for i, wi in enumerate(d['assign']):
        if wi is not None:
            out[wi].append((i, A[i], d['qof'][i]))
    return A, out


def detect_cases(d):
    """Return the writing/reading order differences, each with its identification rule."""
    words, quads = d['words'], d['quads']
    A, tw = tei_signs_by_word(d)
    idx = {w['id']: i for i, w in enumerate(words)}
    cases = []

    def add(kind, rule, sec, wids, qi, label, read, written_first, wsigns):
        q = quads[qi]
        cases.append({'kind': kind, 'rule': rule, 'sec': sec, 'wordIds': wids, 'quad': qi, 'line': q['line'],
                      'label': label, 'read': read, 'writtenFirst': written_first, 'writtenSigns': wsigns,
                      'signs': list(q['signs'])})

    for wi, w in enumerate(words):
        t = [x[1] for x in tw.get(wi, [])]
        if not t:
            continue
        tr = w['tr']
        qi = tw[wi][0][2]
        sec = w['sec']
        # H1: an honorific element at the end of a compound is written first.
        if re.search(r'-\(?Ḥr$', tr) and t[0] in HR:
            add('honorific', 'H1', sec, [w['id']], qi, 'jdb.w-Ḥr', 'jdb.w, then Ḥr', 'Ḥr (falcon)', [t[0]])
        elif re.fullmatch(r'pr-\(n\)sw', tr) and t[0] == 'M23':
            add('honorific', 'H1', sec, [w['id']], qi, 'pr-nsw', 'pr, then nsw', 'nsw (sedge)', t[:2])
        elif re.search(r'ḥw\.\(?w?\)?t-nṯr', tr.replace('⌉', '').replace('⌈', '')) and t[0] in NTR:
            add('honorific', 'H1', sec, [w['id']], qi, 'ḥw.t-nṯr', 'ḥw.t, then nṯr', 'nṯr', [t[0]])
        elif re.search(r'md\(w\)\.\(w\)-nṯr$', tr) and t[0] in NTR:
            add('honorific', 'H1', sec, [w['id']], qi, 'md(w).(w)-nṯr', 'md.w, then nṯr', 'nṯr', [t[0]])
        elif tr == 'ḥm-' and t[0] in NTR:
            nxt = words[wi + 1]
            add('honorific', 'H2', sec, [w['id'], nxt['id']], qi, 'ḥm- nṯr', 'ḥm, then nṯr', 'nṯr', [t[0]])
    # Cartouches: the d20 epithet. Graphic (ꜥnḫ ḏt) and honorific (mry Ptḥ).
    for qi, q in enumerate(quads):
        sg = q['signs']
        wis = LY.quadrat_words(d, qi)
        secs = {words[w]['sec'] for w in wis}
        if (q['bracket'] or '').startswith('[CARTOUCHE') and 'S34' in sg and 'I10' in sg:
            sec = sorted(secs)[0]
            wids = [words[w]['id'] for w in wis]
            if sg.index('I10') < sg.index('S34'):
                add('graphic', 'G1', sec, wids, qi, 'ꜥnḫ ḏ.t', 'ꜥnḫ, then ḏ.t', 'ḏ (cobra I10)', ['I10'])
            k = sg.index('V28') if 'V28' in sg else None
            if k is not None and sg[k - 2:k + 1] == PTAH and sg[k + 1:k + 3] != [] and 'M17' in sg[k + 1:]:
                add('honorific', 'H3', sec, wids, qi, 'mr.y Ptḥ', 'mr.y, then Ptḥ', 'Ptḥ', PTAH)
        # mtw=tw interleaved in one block
        if sg == ['Aa15', 'Z7', 'Z7', 'X1', 'X1']:
            sec = sorted(secs)[0]
            add('graphic', 'G2', sec, [words[w]['id'] for w in wis], qi, 'mtw=tw', 'm-w-t, then w-t',
                'both w, then both t', list(sg))
    return cases


NESTED = []  # filled by compute: ḥw.t-nṯr with nṯr set inside O6 (INS_center O6 R8)


def compute():
    d = LY.compute()
    words, quads = d['words'], d['quads']
    cases = detect_cases(d)
    order_key = lambda c: (c['quad'],)
    cases.sort(key=order_key)

    nested = []
    for qi, q in enumerate(quads):
        if 'INS_center O6 R8' in (q['bracket'] or ''):
            wis = LY.quadrat_words(d, qi)
            nested.append({'quad': qi, 'sec': words[wis[0]]['sec'], 'line': q['line']})
    ins_n = sum(1 for q in quads if 'INS' in (q['bracket'] or ''))

    # D / G of the same section, judged on the section's tokens.
    IB = IL.build()
    # evidence forms (stem-compared) that must be present in the section's own tokens
    EV = {
        'H1:jdb.w-Ḥr@section-25': (('U', 'no counterpart: Demotic has no "Egypt" in this clause'), ('U', 'one word: χώραν "land"'), [], []),
        'H1:jdb.w-Ḥr@section-49': (('U', 'one word: Km(j) "Egypt"'), ('U', 'one word: Αἴγυπτον "Egypt"'), ['km'], ['αιγυπτον']),
        'H1:pr-nsw@section-26': (('S', 'pr-pr-ꜥꜣ "house of Pharaoh": head, then possessor'), ('U', 'one word: βασιλικὸν "royal", no head noun'), ['prprꜥꜣ'], ['βασιλικον']),
        'H1:ḥw.t-nṯr@sections-28-30': (('U', 'one word: ı͗rpj.w "temple"'), ('U', 'one word: ἱερὰ "temples"'), ['irpi'], ['ιερα']),
        'H2:ḥm- nṯr@section-53': (('S', 'wꜥb (n) pꜣ nṯr-pr "priests of the god": head, then god (a different head noun)'), ('S', 'ἱερεῖς τοῦ θεοῦ "priests of the god": head, then god (a different head noun)'), ['wꜥb', 'nṯrpr'], ['ιερεις', 'θεου']),
        'H1:md(w).(w)-nṯr@section-58': (('S', 'a Demotic compound “writing of the words of the god”: md, then nṯr'), ('X', 'ἱεροῖς γράμμασιν "sacred letters": the modifier first (an adjective, a different construction)'), ['sẖmdnṯr'], ['ιεροις', 'γραμμασιν']),
        'H3:mr.y Ptḥ@section-38': (('U', 'no counterpart: the epithet is not in the Demotic clause'), ('U', 'no counterpart: the epithet is not in the Greek clause'), [], []),
        'H3:mr.y Ptḥ@section-52': (('U', 'no counterpart: not in the Demotic clause'), ('S', 'ἠγαπημένωι ὑπὸ τοῦ Φθᾶ "beloved by Ptah": beloved, then Ptah (the phrase stands before the king\'s name)'), [], ['ηγαπημενωι', 'φθα']),
        'H3:mr.y Ptḥ@section-58': (('U', 'no counterpart: not in the Demotic clause'), ('U', 'no counterpart: not in the Greek clause'), [], []),
        'G1:ꜥnḫ ḏ.t@section-38': (('S', 'ꜥnḫ-ḏ.t: ꜥnḫ, then ḏ.t'), ('U', 'one word: αἰωνοβίου "ever-living" (placed before the king\'s name)'), ['ꜥnḫḏt'], ['αιωνοβιου']),
        'G1:ꜥnḫ ḏ.t@section-52': (('S', 'ꜥnḫ-ḏ.t: ꜥnḫ, then ḏ.t'), ('U', 'one word: αἰωνοβίωι "ever-living" (placed before the king\'s name)'), ['ꜥnḫḏt'], ['αιωνοβιωι']),
        'G1:ꜥnḫ ḏ.t@section-58': (('S', 'ꜥnḫ-ḏ.t: ꜥnḫ, then ḏ.t'), ('U', 'one word: αἰωνοβίου "ever-living" (placed before the king\'s name)'), ['ꜥnḫḏt'], ['αιωνοβιου']),
        'G2:mtw=tw@section-38': (('S', 'mtw =w: the conjunctive marker, then the pronoun'), ('U', 'no counterpart: the Greek has an infinitive (στῆσαι)'), ['mtw'], []),
        'G2:mtw=tw@section-43': (('S', 'mtw =w: the conjunctive marker, then the pronoun'), ('U', 'no counterpart: the Greek has an infinitive'), ['mtw'], []),
        'G2:mtw=tw@section-46': (('S', 'mtw =w: the conjunctive marker, then the pronoun'), ('U', 'no counterpart: the Greek has an infinitive (ἐπιθεῖναι)'), ['mtw'], []),
    }

    def n_d(s):
        return IL.stem(s)

    ALIGN = {u['rsoSection']: u for u in json.loads((ROOT / 'data/rosetta/alignment.json').read_text(encoding='utf8'))['units']}

    def present_d(sec, forms):
        """Demotic forms of the section: the located TLA sentence (interlinear) or the RSO Demotic line."""
        have = {IL.stem(t['form']) for row in IB[sec]['D'] for t in row}
        have |= {IL.stem(w['translit']) for w in ALIGN[sec]['demotic']['words']}
        return all(any(IL.stem(f) in h or h in IL.stem(f) for h in have if h) for f in forms)

    def present_g(sec, forms):
        have = ''.join(IL.letters(t['form']).lower() for t in IB[sec]['G'])
        import unicodedata
        have = ''.join(c for c in unicodedata.normalize('NFD', have) if not unicodedata.combining(c))
        def strip(x):
            return ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c)).lower()
        return all(strip(f).replace('ς', 'σ') in have.replace('ς', 'σ') for f in forms)

    for c in cases:
        key = f"{c['rule']}:{c['label']}@{c['sec']}"
        if key not in EV:
            raise SystemExit('case without a D/G judgement: ' + key)
        (dr, dn), (gr, gn), dform, gform = EV[key]
        c['D'] = {'rel': dr, 'note': dn}
        c['G'] = {'rel': gr, 'note': gn}
        c['evidenceFound'] = {'D': present_d(c['sec'], dform), 'G': present_g(c['sec'], gform)}
        c['secLabel'] = _sec_label(c['sec'])
    bad = [c for c in cases if not all(c['evidenceFound'].values())]
    if bad:
        raise SystemExit('evidence forms missing: ' + str([(c['label'], c['sec'], c['evidenceFound']) for c in bad]))

    # (b) crossing quadrats
    hid = {}
    for sec, v in IB.items():
        for i, t in enumerate(v['H']):
            if t.get('id'):
                hid[t['id']] = (sec, i)
    wq = d['wordQuads']
    crossing = []
    for qi, q in enumerate(quads):
        wis = LY.quadrat_words(d, qi)
        if len(wis) < 2:
            continue
        ids = [words[w]['id'] for w in wis]
        sec = words[wis[0]]['sec']
        secs = {words[w]['sec'] for w in wis}
        readable = secs <= LY.READABLE
        link = {}
        for script in 'DG':
            partner = {}
            for p in IB[sec]['pairs']:
                ends = {}
                for s, i in p['ends']:
                    ends.setdefault(s, i)
                if 'H' in ends and script in ends and p.get('same_role', True):
                    for x in ids:
                        if x in hid and hid[x][1] == ends['H']:
                            partner.setdefault(x, ends[script])
            order = [partner[x] for x in ids if x in partner]
            if len(order) < 2:
                rel = 'U'
            elif order == sorted(order) and len(set(order)) == len(order):
                rel = 'S'
            else:
                rel = 'X'
            link[script] = {'linkedWords': len(order), 'rel': rel}
        crossing.append({
            'quad': qi, 'sec': sec, 'secLabel': _sec_label(sec), 'line': q['line'], 'readable': readable,
            'cartouche': (q['bracket'] or '').startswith('[CARTOUCHE'),
            'words': [words[w]['tr'] for w in wis], 'wordIds': ids, 'signs': list(q['signs']),
            'D': link['D'], 'G': link['G'],
            'transposed': any(qi == c['quad'] for c in cases),
        })

    # class of adjacent word pairs (readable sections), and how often a pair shares a quadrat
    PREP = {'m', 'r', 'n', 'ḥr', 'ḥn(ꜥ)', 'ḥ(n)ꜥ', 'jn', 'ẖr', 'mj', 'm-bꜣḥ', 'm-ḫt', 'm-ꜥ', 'r-sꜣ', 'm-ḥꜣ.w',
            'ẖr-ḥꜣ.t', 'ḥnꜥ', 'r-gs', 'm-rw.t', 'm-ꜥqꜣ', 'r-ꜣw'}

    def klass(a, b):
        ta, tb = words[a]['tr'], words[b]['tr']
        if ta == 'mtw' and tb == '=tw':
            return 'conj'
        if tb.startswith('=') or (tb.startswith('.') and len(tb) <= 4):
            return 'suffix'
        if tb == 'nb':
            return 'nb'
        if ta == 'nb-':
            return 'epithet'
        if ta in ('n(ï)', 'n(ï).w'):
            return 'gen'
        if ta in PREP:
            return 'prep'
        return 'other'

    idx = {w['id']: i for i, w in enumerate(words)}
    align = json.loads((ROOT / 'data/rosetta/alignment.json').read_text(encoding='utf8'))
    tot, cr = Counter(), Counter()
    for u in align['units']:
        if u['rsoSection'] not in LY.READABLE:
            continue
        ids = [w['id'] for w in u['hieroglyphic']['words']]
        for x, y in zip(ids, ids[1:]):
            a, b = idx[x], idx[y]
            if not wq.get(a) or not wq.get(b):
                continue
            k = klass(a, b)
            tot[k] += 1
            if wq[a] & wq[b]:
                cr[k] += 1
    classes = {k: {'pairs': tot[k], 'inOneQuadrat': cr[k]} for k in tot}

    # per section: crossing share against the verb position of the finite clauses in D and G
    oc = OC.compute()
    fin = defaultdict(lambda: {'D': [0, 0], 'G': [0, 0], 'H': [0, 0]})
    for r in oc['rows']:
        if r['pattern'] in OC.FINITE:
            f = fin[r['section']][r['script']]
            f[1] += 1
            f[0] += r['pattern'].startswith('V')
    per = {}
    for sec in sorted(LY.READABLE):
        n_one = n_all = 0
        for qi in range(len(quads)):
            wis = LY.quadrat_words(d, qi)
            if not wis or {words[w]['sec'] for w in wis} != {sec}:
                continue
            n_all += 1
            n_one += len(wis) >= 2
        per[sec] = {'quadrats': n_all, 'crossing': n_one, 'fin': fin[sec]}
    xs, gs = [], []
    for sec, v in per.items():
        g = v['fin']['G']
        if v['quadrats'] and g[1]:
            xs.append(v['crossing'] / v['quadrats'])
            gs.append(1 - g[0] / g[1])

    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r

    def rho(a, b):
        ra, rb = rank(a), rank(b)
        n = len(a)
        ma, mb = sum(ra) / n, sum(rb) / n
        num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
        den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
        return num / den if den else 0.0

    r0 = rho(xs, gs)
    rnd = random.Random(7)
    hit = 0
    for _ in range(20000):
        sh = gs[:]
        rnd.shuffle(sh)
        hit += abs(rho(xs, sh)) >= abs(r0) - 1e-12
    dfin = sum(per[s]['fin']['D'][1] for s in per)
    dfirst = sum(per[s]['fin']['D'][0] for s in per)

    allfin = {k: [sum(fin[s][k][0] for s in fin), sum(fin[s][k][1] for s in fin)] for k in 'HDG'}

    out = {
        'meta': {
            'made': '7 Dec 2026',
            'tei': 'RSO TEI v1.1 (CC BY-SA 4.0), hieroglyphic_version zone',
            'readableSections': sorted(LY.READABLE),
            'teiSigns': d['teiSigns'], 'rsoSlots': d['rsoSlots'], 'alignment': d['stats'],
            'unassignedTeiSigns': sum(1 for a in d['assign'] if a is None),
        },
        'cases': cases,
        'nested': nested,
        'insertQuadrats': ins_n,
        'crossing': crossing,
        'quadratClasses': {'readable': {'oneWord': d['one'], 'partOfWord': d['part'], 'crossing': d['two']}},
        'pairClasses': classes,
        'perSection': per,
        'sectionTest': {'n': len(xs), 'rho': r0, 'pPermutation': hit / 20000},
        'finiteVerbInitial': allfin,
        'demoticReadable': [dfirst, dfin],
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    return out


if __name__ == '__main__':
    o = compute()
    c = o['cases']
    print('cases', len(c), Counter(x['kind'] for x in c))
    print('D', Counter(x['D']['rel'] for x in c), 'G', Counter(x['G']['rel'] for x in c))
    for x in c:
        print(x['secLabel'], x['kind'], x['label'], x['writtenFirst'], x['D']['rel'], x['G']['rel'])
    cr = o['crossing']
    print('crossing all', len(cr), 'readable', sum(1 for x in cr if x['readable']))
    for r in (True, False):
        s = [x for x in cr if x['readable'] == r]
        print('readable' if r else 'damaged', len(s), 'D', Counter(x['D']['rel'] for x in s), 'G', Counter(x['G']['rel'] for x in s), 'cart', sum(x['cartouche'] for x in s), 'transposed', sum(x['transposed'] for x in s))
    print(o['quadratClasses'], o['pairClasses'])
    print(o['sectionTest'], o['finiteVerbInitial'], o['demoticReadable'], o['meta']['unassignedTeiSigns'], o['nested'], o['insertQuadrats'])
