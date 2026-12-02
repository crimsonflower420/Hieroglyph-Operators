"""Guide term links stay on whole words and do not enter pre or an existing link."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import page_guide as G


def main():
    body = (
        '<span class="en">The blocks hold a quadrat. sdm.n.f is not sdm.</span>'
        '<pre>sdm.n.f</pre>'
        '<a href="/x">HYPOTHESIS</a> HYPOTHESIS'
    )
    out = G.link_terms(body)
    assert 'href="/guide#quadrat"' in out
    assert 'href="/guide#sdmnf"' in out
    assert '<pre>sdm.n.f</pre>' in out
    assert out.count('href="/guide#hypothesis"') == 1
    assert 'blocks' in out and 'block</a>s' not in out
    print('ok')


if __name__ == '__main__':
    main()
