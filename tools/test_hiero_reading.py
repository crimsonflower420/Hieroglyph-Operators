#!/usr/bin/env python3
"""OPEN signs read from a HieroJax Gardiner number only when Allen has that number and the fit is unique.
Run: python3 tools/test_hiero_reading.py
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import running_text as RT

ROOT = Path(__file__).resolve().parent.parent

def main():
    bad = 0
    def check(name, ok, detail=''):
        nonlocal bad
        if not ok:
            print('FAIL', name, detail)
            bad += 1
    D = json.load(open(ROOT / 'data/running-text.json', encoding='utf8'))
    rows = {r['i']: r for r in D['rows']}
    check('open count', D['signRoles']['OPEN'] == 193, str(D['signRoles']['OPEN']))
    qb, hn, sx = rows[82], rows[159], rows[212]
    check('qb det', qb['roles'] == ['PHON', 'PHON', 'DET'] and qb['status'] == 'decided' and qb['hieroAllen'][2] == 'W15')
    check('hnms det', hn['roles'][-1] == 'DET' and hn['status'] == 'decided' and hn['hieroAllen'][-1] == 'A21')
    check('sxa phon', sx['roles'][2] == 'PHON' and sx['hieroAllen'][2] == 'M12' and 'M104:PHON2' in sx['B'])
    nn, n1 = rows[169], rows[179]
    check('nn stays open', nn['roles'] == ['OPEN', 'OPEN'] and nn['hieroAllen'][0] == 'D35')
    check('bare n stays open', n1['roles'] == ['OPEN'] and n1['hieroAllen'][0] == 'D35')
    us = [r for r in D['rows'] if r.get('codes') and 'US248Y1VARB' in r['codes'].split('-')]
    check('Y1 variant not decided', all('US248Y1VARB' not in ''.join(r.get('hieroAllen') or []) and
          r['roles'][r['codes'].split('-').index('US248Y1VARB')] == 'OPEN' for r in us), str(len(us)))
    check('sn unchanged', rows[0]['B'] == '[CLOSE [CMPL2 T22:PHON2 N35:COMPL] D19:DET]')
    still = {x['code'] for x in [{'code': c} for c in D['signNotInAllen']]}
    # the codes that remain without an Allen entry
    check('still listed', {'US248Y1VARB', 'Ff4', 'Y2', 'Z5A', '2', 'U91', 'M8E', 'P7'} <= set(D['signNotInAllen']))
    print('ok' if not bad else f'{bad} failed')
    print('OPEN', D['signRoles']['OPEN'])
    print('still', ' '.join(f'{c}:{n}' for c, n in D['signNotInAllen'].items()))
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
