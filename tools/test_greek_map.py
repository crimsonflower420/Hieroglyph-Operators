#!/usr/bin/env python3
"""OGIS 90 aligned to the RSO sections, and the name bridge.
Run: python3 tools/test_greek_map.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import greek_map as G


def main():
    bad = 0

    def check(name, ok, detail=''):
        nonlocal bad
        if not ok:
            print('FAIL', name, detail)
            bad += 1

    lines = G.load_lines()
    check('54 lines', len(lines) == 54 and lines[0]['n'] == 1 and lines[-1]['n'] == 54)
    check('opens with the decree', lines[0]['text'].startswith('βασιλεύοντος'))

    built = G.build()
    by = {s['section']: s for s in built['sections']}
    check('section 25 starts at line 27', by['section-25']['lineFrom'] == 27)
    check('section 33 has no clause', by['section-33']['text'] is None)
    check('27 sections', built['counts']['sectionsCovered'] == 27)
    check('covered list omits 33', 'section-33' not in built['counts']['sectionsCoveredList'])
    check('45 and 48 found', by['section-45']['text'] and by['section-48']['text'])

    names = {(p['section'], p['name']) for p in built['nameMatched']}
    check('Apis in 28-30', ('sections-28-30', 'Apis') in names)
    check('Ptolemy in 38', ('section-38', 'Ptolemy') in names)
    check('marked', all(p['basis'] == 'name-matched' and p['status'] == 'HYPOTHESIS'
                        for p in built['nameMatched']))
    check('hp.t is not Apis', not any(
        p['name'] == 'Apis' and p['hieroglyphic']['lemma'].replace('.', '') == 'ḥpt'
        for p in built['nameMatched']))
    check('count', built['counts']['nameMatched'] == len(built['nameMatched']) > 0)

    print('ok' if not bad else f'{bad} failed')
    print('names', built['counts']['nameMatched'])
    for p in built['nameMatched']:
        print(p['section'], p['name'], p['greek'], p['hieroglyphic']['lemma'])
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
