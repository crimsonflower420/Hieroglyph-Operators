"""The stone-quadrat counts on /layers stay the partition of the readable sections."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rosetta_layers as L


def main():
    d = L.compute()
    assert d['one'] == 113
    assert d['part'] == 197
    assert d['two'] == 100
    assert d['one'] + d['part'] + d['two'] == 410
    assert d['skipped'] == 0
    assert d['sufQ'] == 36
    assert d['baseN'] == 411
    assert d['baseC']['suf'] == 47 and d['shareC']['suf'] == 37 and d['splitC']['suf'] == 9
    assert d['baseC']['pl'] == 41 and d['splitC']['pl'] == 24 and d['shareC']['pl'] == 18
    assert d['baseC']['cl'] == 67 and d['splitC']['cl'] == 32 and d['shareC']['cl'] == 30
    assert d['stats']['substitutions'] == 18 and d['stats']['teiOnly'] == 6
    hit = [q for qi, q in enumerate(d['quads'])
           if 'PTOL_0935' in [d['words'][w]['id'] for w in L.quadrat_words(d, qi)]]
    assert len(hit) == 1
    assert hit[0]['bracket'] == '[⿳ Aa15 [⿰ Z7 Z7] [⿰ X1 X1]]'
    assert hit[0]['signs'] == ['Aa15', 'Z7', 'Z7', 'X1', 'X1']
    print('ok')


if __name__ == '__main__':
    main()
