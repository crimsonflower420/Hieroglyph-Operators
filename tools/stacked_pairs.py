"""Item 20 (2026-12-11): pair order and layout of the stacked pairs across the seven TLA-divided stelae,
and the two EA 581 words with F37 / I9 (Gardiner 1957 pages read on the page images, pdf = printed + 36):
  F37 p. 465: 'By confusion with M 21, phon. det. sm in [S29-G17-F37-roll] sm "succour"', n. 4 'Brit. Mus. 581'.
  I9 p. 476: 'For jt "father" see p. 43, n. 1'; p. 43 n. 1: 'The apparent f written in this word has been shown to be
  a determinative with some unascertained symbolic meaning'.
Writes data/stacked-pairs.json."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stacked_dets as S
ROOT = S.ROOT
PAIRS = [('A1', 'B1'), ('X2', 'X4'), ('F37', S.Y1VAR), ('I9', 'A40')]
def norm(c):
    for k, v in S.ALIAS.items():
        if c in v: return k
    return c
out = {'generated_by': 'tools/stacked_pairs.py', 'gardiner': {
    'F37': {'page': 465, 'pdf': 501, 'entry': "By confusion with M 21, phon. det. sm in sm 'succour' (n. 4: Brit. Mus. 581)"},
    'I9': {'page': 476, 'pdf': 512, 'entry': "For it 'father' see p. 43, n. 1"},
    'p43n1': {'page': 43, 'pdf': 79, 'entry': "The apparent f written in this word has been shown to be a determinative with some unascertained symbolic meaning"}},
    'pairs': []}
for a, b in PAIRS:
    rec = {'pair': [a, b], 'inOrder': 0, 'reversed': 0, 'tokens': []}
    for key, name in S.TEXTS:
        for t in S.toks_of(key):
            c = [norm(x) for x in t['codes']]
            while len(c) > 1 and c[-1] in S.STROKES: c.pop()
            if a in c[1:] and b in c[1:] and t['pos'] != 'pronoun':
                ia, ib = c.index(a), c.index(b)
                adj = abs(ia - ib) == 1
                order = 'in order' if ia < ib else 'reversed'
                rec['inOrder' if ia < ib else 'reversed'] += 1
                dets = [t['codes'][min(ia, ib)], t['codes'][max(ia, ib)]] if adj else None
                lay = S.locate(key, t['codes'], dets) if adj else []
                rec['tokens'].append({'text': name, 'tr': t['tr'], 'hiero': t['hiero'], 'gloss': t['gloss'], 'order': order,
                                      'adjacent': adj, 'final': max(ia, ib) == len(c) - 1,
                                      'layout': [{k: l[k] for k in ('line', 'how', 'detQuadrats', 'rel')} for l in lay[:1]]})
    rec['sameQuadrat'] = sum(1 for t in rec['tokens'] if t['layout'] and t['layout'][0]['detQuadrats'] == 1)
    rec['located'] = sum(1 for t in rec['tokens'] if t['layout'])
    out['pairs'].append(rec)
json.dump(out, open(ROOT / 'data/stacked-pairs.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for r in out['pairs']:
    print(r['pair'], 'in order', r['inOrder'], 'reversed', r['reversed'], 'located', r['located'], 'same quadrat', r['sameQuadrat'])
    for t in r['tokens']: print('   ', t['text'], t['tr'], t['hiero'], t['order'], 'adj' if t['adjacent'] else 'NONADJ', 'final' if t['final'] else 'nonfinal', t['layout'])
