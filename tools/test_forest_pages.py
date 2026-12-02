#!/usr/bin/env python3
"""Trees on /depth, /variation and /determinatives keep the existing counts.
Run: python3 tools/test_forest_pages.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import page_depth as PD
import page_variation as PV
import page_determinatives as PDT
import running_layout as RL

def bi(ja, en, tag='span', cls=''):
    c = f' {cls}' if cls else ''
    return f'<{tag} class="ja{c}" lang="ja">{ja}</{tag}><{tag} class="en{c}" lang="en">{en}</{tag}>'

def main():
    bad = 0
    def check(name, ok, detail=''):
        nonlocal bad
        if not ok:
            print('FAIL', name, detail)
            bad += 1

    t, signs = RL.parse_layout_expr('[⿱ R4 [⿰ X1 Q3]]')
    check('htp ops', t['op'] == '⿱' and t['kids'][1]['op'] == '⿰')
    check('htp leaves', [s['code'] for s in signs] == ['R4', 'X1', 'Q3'])
    t2, s2 = RL.parse_layout_expr('[⿱ R4 X1] | Q3')
    check('apart is LINE', t2['op'] == 'LINE2' and [s['code'] for s in s2] == ['R4', 'X1', 'Q3'])
    check('no role invented', all(s.get('role') is None or 'role' not in s for s in s2))

    depth = PD.pages(bi)
    check('depth counts', '2.08' in depth and 'hBx' in depth)
    check('depth trees', depth.count('class="dtree rtree"') >= 25)
    check('depth claim kept', '層 B の高さは <b>OPEN</b> である' in depth)
    check('depth legend', 'r-phon' in depth and 'phonogram' in depth)

    det = PDT.pages(bi)
    check('det counts', 'CLOSE' in det and 'mean' not in 'skip')
    check('det trees', det.count('<h3>d03</h3>') == 1 and 'class="dtree rtree"' in det)
    check('det claim kept', '層 B は OPEN である' in det or 'has no layer B yet' in det)

    var = PV.pages(bi)
    check('variation counts', '写しの種類' in var and 'kind of copy' in var)
    check('variation trees', var.count('class="dtree rtree"') == 4)
    check('variation B open', var.count('<p class="meta"><b>OPEN</b></p>') == 4)
    check('variation line', 'LINE2' in var and '[⿱ R4 X1] | Q3' in var)
    check('no sentence level', 'sentence level' not in depth and 'sentence level' not in det and 'sentence level' not in var)
    import page_rosetta as PRO
    ros = PRO.pages(bi)
    check('rosetta counts', '95.0%' in ros and '269' in ros and '215' in ros and '⿳' in ros)
    check('rosetta grant', 'グラントへの未決の問い' in ros and 'Open question for Grant' in ros)
    check('rosetta trees', ros.count('class="dtree rtree"') == 6)
    check('rosetta identity', '273' in ros and '297' in ros and 'A6 = TLA' in ros)
    check('rosetta no syntax jargon', 'sentence level' not in ros and 'Merge' not in ros and 'X-bar' not in ros and 'θ' not in ros)
    check('rosetta demotic', 'デモティック文との対応' in ros and 'CC BY-SA 4.0' in ros
          and '18節' in ros and 'form-matched' in ros and 'HYPOTHESIS' in ros
          and 'nḏ' in ros and 'šm.w' in ros and 'どの節も 0' not in ros)
    check('rosetta greek', 'ギリシア語との対応' in ros and 'Dittenberger' in ros
          and '27節' in ros and 'name-matched' in ros and 'Ἄπει' in ros)

    print('ok' if not bad else f'{bad} failed')
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
