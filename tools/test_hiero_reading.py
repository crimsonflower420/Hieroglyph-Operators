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
    check('open count', D['signRoles']['OPEN'] == 141, str(D['signRoles']['OPEN']))
    qb, hn, sx = rows[82], rows[159], rows[212]
    check('qb det', qb['roles'] == ['PHON', 'PHON', 'DET'] and qb['status'] == 'decided' and qb['hieroAllen'][2] == 'W15')
    check('hnms det', hn['roles'][-1] == 'DET' and hn['status'] == 'decided' and hn['hieroAllen'][-1] == 'A21')
    check('sxa phon', sx['roles'][2] == 'PHON' and sx['hieroAllen'][2] == 'M12' and 'M104:PHON2' in sx['B'])
    nn, n1 = rows[169], rows[179]
    check('nn stays open', nn['roles'] == ['OPEN', 'OPEN'] and nn['hieroAllen'][0] == 'D35')
    check('bare n from Unikemet', n1['roles'] == ['LOGO'] and n1['B'] == 'D35A:LOGO'
          and n1['secondSource'][0]['fval'] == 'n' and n1['secondSource'][0]['cp'] == 'U+139C2')
    us = [r for r in D['rows'] if r.get('codes') and 'US248Y1VARB' in r['codes'].split('-')]
    det = open_ = 0
    for r in us:
        for c, ro in zip(r['codes'].split('-'), r['roles']):
            if c != 'US248Y1VARB': continue
            det += ro == 'DET'; open_ += ro == 'OPEN'
    check('Y1B counts', (det, open_) == (34, 3), f'{det} {open_}')
    check('E145 det', rows[6]['roles'][2] == 'DET' and rows[6]['roles'][0] == 'OPEN')
    check('mdd logo', rows[249]['roles'] == ['LOGO', 'DET'] and rows[249]['status'] == 'decided')
    check('I9A open', rows[147]['roles'][0] == 'OPEN')
    check('U91 open', rows[239]['roles'][2] == 'OPEN')
    check('sn unchanged', rows[0]['B'] == '[CLOSE [CMPL2 T22:PHON2 N35:COMPL] D19:DET]')
    check('still listed', {'Ff4', 'Y2', 'Z5A', '2'} <= set(D['signNotInAllen']))
    check('P7 unikemet', rows[14]['roles'] == ['PHON', 'PHON', 'DET'] and rows[14]['secondSource'][0]['fval'] == 'ꜥḥꜥ')
    check('O3 unikemet', rows[63]['roles'] == ['LOGO'] and 'prtḫrw' in rows[63]['secondSource'][0]['value'])
    check('M8E unikemet', rows[29]['roles'][0] == 'PHON' and rows[29]['roles'][1] == 'COMPL')
    # TLA boundary: "." -> INFL, "," stays PHON and drops a reading that crosses the comma.
    check('n.t infl', rows[20]['roles'] == ['PHON', 'INFL'] and 'X1:INFL' in rows[20]['B'])
    check('mrwt', rows[78]['roles'][2] == 'PHON' and rows[78]['codes'].split('-')[2] == 'X1')
    check('aw-drt', rows[172]['roles'][2] == 'PHON' and rows[172]['roles'][1] == 'OPEN')
    check('jwn', rows[56]['roles'] == ['PHON', 'OPEN', 'DET'])
    check('nn still open', rows[169]['roles'] == ['OPEN', 'OPEN'])
    check('title carry', rows[8]['roles'][4] == 'PHON' and rows[8]['roles'][5] == 'PHON'
          and rows[8]['carry'][0]['sources'] == [66] and rows[8]['carry'][1]['sources'] == [66]
          and rows[66]['roles'][3] == 'PHON' and 'carry' not in rows[66])
    check('z1 filler', rows[141]['roles'] == ['PHON', 'OPEN'])
    check('Y1 variant not missing-list', 'US248Y1VARB' not in D['signNotInAllen'])
    print('ok' if not bad else f'{bad} failed')
    print('OPEN', D['signRoles']['OPEN'])
    print('still', ' '.join(f'{c}:{n}' for c, n in D['signNotInAllen'].items()))
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
