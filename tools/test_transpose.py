#!/usr/bin/env python3
"""Checks for the v1.x scoped-TRANSPOSE rules and per-layer SETTLED (run: python3 tools/test_transpose.py)."""
import copy, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import derivations as DV
D = {d['id']: d for d in DV.parse_file(Path(__file__).resolve().parent.parent / 'data/derivations/rahman.drv')}['d20']

def errs_with(**kv):
    d = copy.deepcopy(D); d.update(kv)
    if 'reorder' in kv: d['reorder_list'] = DV.parse_reorders(kv['reorder'])
    return DV.check(d)

G, H = 'TRANSPOSE(graphic) [n10] [n9]', 'TRANSPOSE(honorific) [n13 n14 n15] [n16 n17 n18]'
cases = [
    ('as recorded', dict(reorder=f'{G}; {H}'), None),
    ('missing (honorific dropped)', dict(reorder=G), 'needed but missing'),
    ('declared but changes nothing (swap + undo)', dict(reorder=f'{G}; {H}; TRANSPOSE(graphic) [n9] [n10]; TRANSPOSE(graphic) [n10] [n9]'), 'changes nothing'),
    ('not adjacent at that point', dict(reorder=f'{H}; TRANSPOSE(graphic) [n10] [n11]'), 'not adjacent'),
    ('kind outside the closed list', dict(reorder=f'{G}; TRANSPOSE(phonetic) [n13 n14 n15] [n16 n17 n18]'), 'closed list'),
    ('B SETTLED without a standard reference', {'B.status': 'SETTLED (our reading)'}, 'standard reference'),
    ('A.book without a source', {'A.book.source': ''}, 'A.book.source'),
]
bad = 0
for name, kv, want in cases:
    e = errs_with(**kv)
    ok = (not e) if want is None else any(want in x for x in e)
    print('ok ' if ok else 'FAIL', name, '|', '; '.join(e) or '-'); bad += not ok
sys.exit(1 if bad else 0)
