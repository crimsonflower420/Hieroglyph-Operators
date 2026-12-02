#!/usr/bin/env python3
"""The form-match bridge between hieroglyphic and Demotic TLA lemmas.
Run: python3 tools/test_demotic_bridge.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import demotic_bridge as B

YOD = '\ua7bd'          # Egyptological yod
YOD_OLD = '\u0131\u0357'  # dotless i + right half ring
YOD_COMMA = 'i\u0313'   # i + combining comma above


def main():
    bad = 0

    def check(name, ok, detail=''):
        nonlocal bad
        if not ok:
            print('FAIL', name, detail)
            bad += 1

    check('strip ending marks', B.norm_lemma('šm.w') == B.norm_lemma('šmw') == 'šmw')
    check('parentheses', B.norm_lemma('nfr(.t)') == 'nfrt')
    check('yod fold',
          B.norm_lemma('j\u1e25') == B.norm_lemma('y\u1e25') == B.norm_lemma(YOD + '\u1e25')
          == B.norm_lemma(YOD_OLD + '\u1e25') == B.norm_lemma(YOD_COMMA + '\u1e25') == 'j\u1e25')
    check('weak i stays', B.norm_lemma('jri\u032f') == 'jri')
    check('weak i is not y', B.norm_lemma('jri\u032f') != B.norm_lemma('jry'))

    h = {'S': {'1': 'šm.w', '2': 'n', '3': 'nb'}, 'T': {'4': 'n', '5': 'n'}}
    d = {'S': {'d1': 'šmw', 'd2': 'n', 'd4': 'n'}, 'T': {'d3': 'n'}}
    pairs = B.pairs_by_section(h, d)
    check('unique pair', pairs['S'] == [{
        'form': 'šmw',
        'hieroglyphic': {'id': '1', 'lemma': 'šm.w'},
        'demotic': {'id': 'd1', 'lemma': 'šmw'},
        'basis': 'form-matched',
        'status': 'HYPOTHESIS',
    }])
    check('two hieroglyphic forms stay apart', pairs['T'] == [])
    check('missing section', pairs.get('U', []) == [])

    built = B.build()
    check('sections covered', built['counts']['sectionsCovered'] == 18)
    by = {}
    for p in built['formMatchedFlat']:
        by.setdefault(p['section'], []).append(p)
    check('nd pair', any(
        p['hieroglyphic']['id'] == '90950' and p['demotic']['id'] == 'd3328'
        for p in by.get('section-38', [])))
    check('harvest pair', any(
        p['hieroglyphic']['lemma'] == 'šm.w' and p['demotic']['lemma'] == 'šmw'
        for p in by.get('section-48', [])))
    check('per section sums',
          sum(built['counts']['formMatchedPerSection'].values()) == len(built['formMatchedFlat']) == 44)
    check('uncovered section has no pairs',
          built['counts']['formMatchedPerSection']['section-39'] == 0)

    print('ok' if not bad else f'{bad} failed')
    print('pairs', len(built['formMatchedFlat']) if bad == 0 or 'formMatchedFlat' in built else '')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
