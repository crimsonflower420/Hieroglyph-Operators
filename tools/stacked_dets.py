#!/usr/bin/env python3
"""Stacked determinatives (backlog #14): words with two or more determinatives in the seven TLA-divided stelae,
and the checked determinative uses of N23, N5, S28, X4, X2, O36, I5 in EA 581.

Inputs (all in this repository)
  data/ea{581,162,614,567,562,101,574}-tla-words.json   TLA word division and sign strings (AES, CC BY-SA 4.0)
  data/ea581-lines.json, data/second-text-lines.json, data/ea574-lines.json   Nederhof's Unicode quadrats (HieroJax, GPL-3.0)
  data/running-text.json                                  layer B of EA 581 (backlog 9) for the cross-check
  tools/determinatives.py                                 Gardiner 1957 entries already read on page images
Output  data/stacked-determinatives.json

Method
  1. A token's determinative run is its final run of signs from DETX (below), number strokes (Z1-Z5A, Z2B) dropped.
     The first sign of a token is never counted; A1/B1 on pronouns, O1 in pr / pr-nswt and N5 in rꜥ / hrw words are not
     counted (there the sign is the word, see GUARDS). Identical repeated signs (D54 D54 D54) are repetition, not stacking.
     DETX = determinatives.DETSET (A1 A40 B1 D19 D54 G37 N25 O49 O1) plus N23 N5 S28 X4 X2 O36 Y1 and the Y1 variant,
     each with its Gardiner 1957 page below (page images read; pdf page = printed page + 36).
  2. A word is STACKED when the run has two or more different signs. Each stacked token is then reviewed by hand against
     the sign-list entries (REVIEW), because a sign that is a determinative in one word is a phonogram or ideogram in
     another (W24 phon. nw, N26 phon. in Abydos, N25 in a name).
  3. Layout: each stacked token's sign string is searched in the Nederhof lines of its stela; the determinative signs are
     placed in the quadrat tree (same quadrat? lowest common operator?). Never guessed: no match -> 'not found'.
  4. Layer-B height of the three ways of writing the closure of a word with n determinatives (structure only, no
     function labels): single CLOSE, nested CLOSE(CLOSE(w d1) d2), flat CLOSE(w PAIR(d1 d2)); depth_compare.h rule.
A count is not a rule. Every tree is HYPOTHESIS (notation v1); nothing here is a syntactic claim.
"""
import json, re, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import determinatives as DT
import depth_compare as DC
from quadrat_word_align import token_signs, gardiner_to_char
from second_text import EncParser
from quadrat_census import leaves

NEW_GARDINER = {   # printed page, what the entry says (page images read 6 Dec 2026)
 'N5':  (485, "Ideo. or det. in rꜥ 'sun', 'day' and hrw 'day'; det. sun or actions of sun, time generally (exx. wnwt 'hour', ḥꜥw 'period', (n)ḥḥ 'eternity'; sf 'yesterday')"),
 'N23': (488, "Det. land (exx. tꜣ 'land', tꜣš 'boundary'); in Dyn. XVIII N21 tends to replace it"),
 'N18': (487, "Ideo. in jw 'island'; det. desert or foreign country (exx. ꜣḫt 'horizon', Ṯḥnw 'Libya')"),
 'O36': (496, "Ideo. or det. in jnb 'wall'; det. wall (exx. sbty 'surrounding wall', wmt.t 'bulwark')"),
 'S28': (507, "Det. in ḫbs (ḥbs) 'clothe', 'clothing'; det. cloth, notions connected with clothing (exx. 'naked', 'conceal', 'uncover')"),
 'X2':  (531, "Det. bread (ex. t 'bread'); the groups of bread and beer signs occur as a generic det. food (ex. prt-ḫrw)"),
 'X4':  (532, "Det. bread, food (exx. t 'bread', prt-ḫrw 'invocation offerings')"),
 'I5':  (475, "Det. in sḳ (sḳ) 'collect', 'gather together'; ꜣd 'be aggressive' is listed under I3 (p. 475), not I5"),
 'W24': (530, "Phon. nw; phon. det. in kd 'build', 'form' (M.K.); from M.K. accompanies Aa27 in nd 'protect', 'ask'; occasional alternative to W22/W23 as det. pot (p. 531)"),
 'N26': (489, "Ideo. dw 'mountain'; phon. ḏw (ḏwi 'call', ꜣbḏw 'Abydos'): a phonogram in ꜣbḏw, not a determinative"),
 'Y2':  (533, "O.K. form of Y1 ('use as last'); Y1: det. writing and things written, abstract notions (exx. mꜣꜥt 'truth', rḫ 'know')"),
}
GARD = {k: (v['page'], v['entry']) for k, v in {c: {'page': p, 'entry': e} for c, (p, e) in DT.GARDINER.items()}.items()}
GARD.update(NEW_GARDINER)
Y1VAR = DT.Y1VAR
DETX = set(DT.DETSET) | {'N23', 'N5', 'S28', 'X4', 'X2', 'O36', 'Y1', 'Y2', Y1VAR}
PHONDET = {('W24', 'qd')}      # Gardiner 1957 p. 530: W24 is a phonetic determinative in kd 'build', 'form'; counted only in qd
STROKES = {'Z1', 'Z2', 'Z2A', 'Z2B', 'Z3', 'Z4', 'Z5', 'Z5A', '2'}
GUARDS = {'N5': ('rꜥ', 'Rꜥ', 'Rꜥw', 'rꜥw', 'hrw')}     # words whose last element is the sun / day itself: N5 is the word

TEXTS = [('ea581', 'EA 581'), ('ea162', 'EA 162'), ('ea614', 'EA 614'), ('ea567', 'EA 567'), ('ea562', 'EA 562'),
         ('ea101', 'EA 101'), ('ea574', 'EA 574')]

# hand review of every stacked token (the unit is the lexical item: same word, same spelling)
REVIEW = {
 ('A1', 'B1'): dict(
   word="rmṯ 'people'", cls='same class (man + woman)',
   note_en="Gardiner lists A1 (man, p. 442) and B1 (woman, p. 448) each as a determinative and also lists 'people' as one generic determinative of its own (§24, p. 31): the pair is a listed unit.",
   note_ja="ガーディナーは A1（男、p. 442）と B1（女、p. 448）をそれぞれ限定符として挙げ、さらに「人々」を独立した総称限定符として挙げる（§24、p. 31）。この対は記号表に載った一つの単位である。",
   verdict='two determinatives'),
 ('X2', 'X4'): dict(
   word="tʾ 'bread' / ḥtp 'offering'", cls='same class (bread, food)',
   note_en="X2 is a determinative 'bread' (p. 531) and X4 a determinative 'bread, food' (p. 532); Gardiner says groups of bread (and beer) signs serve as a generic determinative 'food' (p. 531), but he does not list the pair X2+X4 itself.",
   note_ja="X2 は限定符「パン」（p. 531）、X4 は限定符「パン、食べ物」（p. 532）である。ガーディナーはパン（とビール）の記号の組が総称限定符「食べ物」として働くと述べる（p. 531）が、X2+X4 の対そのものは挙げていない。",
   verdict='two determinatives'),
 ('D54', 'A40'): dict(
   word="šms.w 'retinue'", cls='different classes (movement + god)',
   note_en="D54 is a determinative of movement (p. 457) and A40 of a god (p. 446). Whether A40 closes the word as 'of the god' is not stated in the sign list.",
   note_ja="D54 は動きの限定符（p. 457）、A40 は神の限定符（p. 446）である。A40 が語を「神の」として閉じるかどうかは記号表に書かれていない。",
   verdict='two determinatives (A40 reading OPEN)'),
 ('X2', 'B1'): dict(
   word="Jtʾ (name)", cls='not stacked',
   note_en="X1 is the word-sign for t (p. 531); the role of the loaf X2 after it (a second t or a determinative 'bread') is not stated, so only B1 is counted.",
   note_ja="X1 は語の記号 t である（p. 531）。その後ろのパンの記号 X2 の役割（二つ目の t か、限定符「パン」か）は書かれていないので、数えるのは B1 だけにする。",
   verdict='not stacked (X2 role OPEN)'),
 ('W24', 'Y2'): dict(
   word="qd 'character'", cls='phonetic determinative + determinative',
   note_en="W24 is a 'phonetic determinative' in kd 'build', 'form' (p. 530) and Y2 is the O.K. form of Y1, determinative of writing and abstract notions (p. 533). So the first is a sounded determinative, the second a plain one.",
   note_ja="W24 は kd「建てる」「形」の「音を伴う限定符」（p. 530）、Y2 は Y1 の古王国の形で書くことと抽象概念の限定符（p. 533）である。つまり前者は音を伴う限定符、後者は通常の限定符である。",
   verdict='phonetic determinative + determinative'),
}
EXCLUDED = [
 dict(sign='D54 D54 D54', word="nmt.t 'stride' (EA 574)", why_en="the same sign three times: repetition of one determinative (plural or intensity is not stated), not three different determinatives.",
      why_ja="同じ記号の三連であり、異なる三つの限定符ではなく一つの限定符の反復である（複数か強調かは記号表に書かれていない）。"),
 dict(sign='D54-D54-D54 type run in names', word='', why_en='', why_ja=''),
]
EXCLUDED = EXCLUDED[:1]
NEAR = [   # signs that look like a second determinative and are not (read on the sign list)
 dict(sign='N26 O49', word="nb-ꜣbḏ.w 'lord of Abydos' (EA 101, 15 tokens)", page=489,
      en="N26 is a phonogram in ꜣbḏw 'Abydos' (p. 489); only O49 (town, p. 498) is the determinative.",
      ja="N26 は ꜣbḏw「アビュドス」の中で音を表す（p. 489）。限定符は O49（町、p. 498）だけである。"),
 dict(sign='W24 + D54 / O1 / O49 / Y1-variant', word='ꜥn.w, m-ẖnw, Jwn.w, sfn.w (EA 581)', page=530,
      en="W24 is nw (phonogram), p. 530; the determinative is the last sign (D54, O1, O49).",
      ja="W24 は nw（音）である（p. 530）。限定符は最後の記号（D54、O1、O49）である。"),
 dict(sign='N25 A17', word="Z(m).tj-šrj (name, EA 574)", page=488,
      en="Two words in one TLA token (Zmtj, šrj): the N25 closes the first, the child sign the second; not stacked.",
      ja="TLA の一つの語形に語が二つある（Zmtj と šrj）。N25 は前の語を、子どもの記号は後の語を閉じる。重なりではない。"),
 dict(sign='N17 N23', word="tp.j-tꜣ (EA 567)", page=487,
      en="N17 is the word-sign for 'land' (N16, p. 487) and N23 its determinative: one determinative.",
      ja="N17 は「土地」の語の記号（N16、p. 487）、N23 がその限定符である。限定符は一つである。"),
]


def toks_of(key):
    W = json.load(open(ROOT / f'data/{key}-tla-words.json', encoding='utf8'))
    out = []
    for s in W['sentences']:
        for t in s['token']:
            if not t.get('hiero'): continue
            codes = [c for c in re.split(r'[-:*&\s()]+', t['hiero']) if c]
            out.append({'key': key, 'tr': t['written_form'], 'lemma': t.get('lemma_form'), 'pos': t.get('pos'),
                        'gloss': t.get('cotext_translation'), 'hiero': t['hiero'], 'codes': codes, 'tok': t})
    return out


def det_run(t):
    c = list(t['codes'])
    while len(c) > 1 and c[-1] in STROKES: c.pop()
    def ok(s):
        if (s, t['tr']) in PHONDET: return True
        if s not in DETX: return False
        if s in ('A1', 'B1') and t['pos'] == 'pronoun': return False
        if s == 'O1' and t['tr'] in DT.NOT_DET_O1: return False
        if s == 'N5' and any(t['tr'].endswith(g) for g in GUARDS['N5']): return False
        return True
    n = 0
    while len(c) - n > 1 and ok(c[-1 - n]): n += 1
    return c[:len(c) - n], c[len(c) - n:]


def lines_of(key):
    if key == 'ea581':
        return [(l['line'], l['unicode']) for l in json.load(open(ROOT / 'data/ea581-lines.json', encoding='utf8'))['lines']]
    if key == 'ea574':
        return [(l['n'], l['unicode']) for l in json.load(open(ROOT / 'data/ea574-lines.json', encoding='utf8'))['lines']]
    d = json.load(open(ROOT / 'data/second-text-lines.json', encoding='utf8'))
    t = next(x for x in d['texts'] if x['key'] == key)
    return [(l['n'], l['unicode']) for l in t['lines']]


def lca_op(g, i, j, base=0):
    """Operator at the lowest node holding leaves i and j (indices within g); None if g is a leaf."""
    if 'sign' in g: return None
    k = base
    for a in g['args']:
        n = len(leaves(a))
        if k <= i < k + n and k <= j < k + n:
            return lca_op(a, i, j, k)
        k += n
    return g['op']


ALIAS = {'X2': ['X2', 'X3'], 'X4': ['X4', 'X4A', 'X4B']}   # Gardiner 1957 p. 532: X3 is an alternative form of X2; X4A/X4B are sign variants


def alts(code):
    out = {gardiner_to_char(a) for a in ALIAS.get(code, [code])}
    return {c for c in out if c}


def locate(key, token_codes, det_codes):
    """Search the token's sign string (then the determinative pair alone, either order) in the Nederhof lines."""
    token_chars = [alts(c) for c in token_codes]; det_chars = [alts(c) for c in det_codes]
    res = []
    for ln, u in lines_of(key):
        try: frag = EncParser(u).fragment()
        except Exception: continue
        flat = []   # (char, group index, leaf index within group)
        for gi, g in enumerate(frag):
            for li, l in enumerate(leaves(g)): flat.append((chr(l['sign']), gi, li))
        chars = [f[0] for f in flat]
        for pat, how in ((token_chars, 'whole token'), (det_chars, 'determinatives only'), (det_chars[::-1], 'determinatives only, reversed')):
            m = len(pat)
            hits = [p for p in range(len(chars) - m + 1) if all(chars[p + q] in pat[q] for q in range(m))]
            if hits:
                for p in hits:
                    seg = flat[p:p + m]; dseg = seg[m - len(det_chars):]
                    groups = sorted({f[1] for f in seg}); dgroups = sorted({f[1] for f in dseg})
                    same = len(dgroups) == 1
                    op = lca_op(frag[dgroups[0]], dseg[0][2], dseg[-1][2]) if same else None
                    if same and len(groups) == 1 and len(seg) > len(dseg): rel = 'determinatives share a quadrat with the base'
                    elif same: rel = 'determinatives share a quadrat, base elsewhere'
                    else: rel = 'determinatives in different quadrats'
                    res.append({'line': ln, 'how': how, 'quadrats': len(groups), 'detQuadrats': len(dgroups), 'op': op, 'rel': rel})
                break
    return res


def hh(base_signs, nd):
    """Layer-B heights, structure only."""
    leaf = lambda i: {'id': i}
    w = leaf('w0') if base_signs == 1 else {'op': 'SPELL', 'kids': [leaf(f'b{i}') for i in range(base_signs)]}
    d = [leaf(f'd{i}') for i in range(nd)]
    single = {'op': 'CLOSE', 'kids': [w, d[0]]}
    nested = single
    for x in d[1:]: nested = {'op': 'CLOSE', 'kids': [nested, x]}
    flat = {'op': 'CLOSE', 'kids': [w, {'op': 'PAIR', 'kids': d} if nd > 1 else d[0]]}
    return DC.h(single), DC.h(nested), DC.h(flat)


def main():
    per, stacked, bytext = {}, [], {}
    for key, name in TEXTS:
        ts = toks_of(key)
        n_det, runs, stk, rep = 0, Counter(), [], []
        for t in ts:
            base, run = det_run(t)
            if not run: continue
            n_det += 1; runs[len(run)] += 1
            if len(run) >= 2:
                if len(set(run)) == 1: rep.append(t); continue
                stk.append((t, base, run))
        bytext[key] = {'name': name, 'tokens': len(ts), 'written': sum(1 for t in ts if t['codes']), 'detFinal': n_det,
                       'runLengths': {str(k): v for k, v in sorted(runs.items())}, 'repeated': [r['tr'] for r in rep],
                       'stackedTokens': len(stk)}
        for t, base, run in stk: stacked.append((key, t, base, run))
    # group the stacked tokens: same TLA word form + same sign string
    groups = {}
    for key, t, base, run in stacked:
        # the determinative pair actually reviewed: the last two signs of the run
        pair = tuple(run[-2:])
        g = groups.setdefault((t['tr'], t['hiero']), {'tr': t['tr'], 'hiero': t['hiero'], 'gloss': t['gloss'], 'lemma': t['lemma'],
                                                    'pos': t['pos'], 'pair': pair, 'run': run, 'baseSigns': len(base), 'texts': Counter()})
        g['texts'][key] += 1
    out_groups, notstacked = [], []
    for (tr, hiero), g in groups.items():
        rv = REVIEW.get(g['pair'])
        codes = [c for c in g['hiero'].split('-') if c not in STROKES]
        lay = []
        for key in g['texts']:
            for r in locate(key, codes, list(g['pair'])): r = dict(r, text=key); lay.append(r)
        single, nested, flat = hh(g['baseSigns'], 2)
        (notstacked if (rv and rv['verdict'].startswith('not stacked')) else out_groups).append({'tr': tr, 'hiero': hiero, 'gloss': g['gloss'], 'lemma': g['lemma'], 'pos': g['pos'],
                           'pair': list(g['pair']), 'baseSigns': g['baseSigns'], 'texts': dict(g['texts']),
                           'tokens': sum(g['texts'].values()), 'review': rv['verdict'] if rv else 'UNREVIEWED',
                           'layout': lay, 'hSingle': single, 'hNested': nested, 'hFlat': flat})
    # EA 581 cross-check against the running-text pass (Allen 2010 sign list)
    rt = json.load(open(ROOT / 'data/running-text.json', encoding='utf8'))
    two = [{'tr': r['tr'], 'codes': r['codes'], 'B': r['B'], 'hB': r['hB'], 'hBflat': r.get('hBflat'), 'status': r['status']}
           for r in rt['rows'] if (r.get('nDet') or 0) >= 2]
    # EA 581: the six signs of the backlog note, word by word
    e581 = [t for t in toks_of('ea581')]
    word = {'N23': [], 'O36': [], 'S28': [], 'X4': [], 'N5': [], 'I5': []}
    for t in e581:
        for s in word:
            if s in t['codes']:
                base, run = det_run(t)
                role = 'determinative (counted)' if s in run else ('first sign: the word itself' if t['codes'][0] == s else 'not counted')
                word[s].append({'tr': t['tr'], 'hiero': t['hiero'], 'gloss': t['gloss'], 'role': role})
    # EA 581 lower band with the new signs, using DETX without Y1 variant and the old guards
    old, new, newy = 0, 0, 0
    for t in e581:
        r_old = DT.det_run(t['codes'], t['pos'], t['tr'])
        base, run = det_run(t)
        if r_old and Y1VAR not in r_old[1]: old += 1
        if run and Y1VAR not in run: new += 1
        if run: newy += 1
    out = {'generated_by': 'tools/stacked_dets.py', 'standard': 'SUBLEXICAL-DERIVATIONS-v1 (notation v1); every tree HYPOTHESIS',
           'method': __doc__.split('Method')[1].split('A count is not a rule')[0].strip(),
           'gardiner': {k: {'page': v[0], 'entry': v[1]} for k, v in GARD.items() if k in set(NEW_GARDINER) | DETX},
           'detx': sorted(DETX), 'texts': bytext, 'stacked': out_groups, 'stackedTokens': sum(g['tokens'] for g in out_groups), 'stackedWords': len(out_groups), 'stackedLemmas': len({g['lemma'] for g in out_groups}), 'review': {'|'.join(k): v for k, v in REVIEW.items()},
           'notStacked': notstacked, 'excluded': EXCLUDED, 'near': NEAR,
           'ea581': {'words': word, 'lowerBandOld': old, 'lowerBandNew': new, 'withY1var': newy, 'runningTextTwoDet': two}}
    (ROOT / 'data/stacked-determinatives.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    for k, v in bytext.items(): print(k, v)
    for g in out_groups: print(g['tr'], g['hiero'], g['pair'], g['texts'], g['review'], g['hSingle'], g['hNested'], g['hFlat'], g['layout'])
    print('EA581 band', old, new, newy, two)
    for s, v in word.items(): print(s, v)

if __name__ == '__main__':
    main()
