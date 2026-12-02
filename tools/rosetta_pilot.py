"""Rerun the Rosetta function-tree pilot after taking TLA MdC codes for sign identity.

A TLA code replaces an RSO code only when tla-map.json pairs the words by lemma, the two
editions have the same number of signs, and the RSO code is a known stand-in or has no Allen
entry. Layout is not touched. The running-text rules are Allen, then Unikemet, then the TLA
boundary rule inside classify_token. The same-lemma carry is not used.

Writes data/rosetta/pilot-mdc.json.
"""
import json, re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import running_text as RT

ROOT = Path(__file__).resolve().parent.parent
STANDIN = {'D36', 'Aa15', 'F45A', 'Z13', 'O4', 'O49', 'H6'}

def codes_of(word):
    return [sg['code'] for sg in (word.get('signs') or []) if sg['code'] != 'GAP']

def row_tr(w):
    t = w.get('tla')
    if isinstance(t, dict): return t.get('translit') or ''
    if isinstance(t, list) and t: return t[0].get('translit') or ''
    return ''

def glyphless(tr, rso):
    """A restored word with no letters left outside brackets has no hieroglyphs."""
    if isinstance(rso, dict): return False
    s = re.sub(r'\[[^\]]*\]', '', tr)
    s = re.sub(r'[⸢⸣.()=\-\s]+', '', s)
    s = re.sub(r'(PL|DU)$', '', s)
    return s == ''

def align(rows, mwords, pilot):
    """Map rows (TLA/RSO pairs) onto MdC words. Equal lengths zip. Otherwise a small alignment
    that prefers equal sign counts and shared codes, and may skip a glyph-less restoration."""
    if len(rows) == len(mwords):
        return list(enumerate(range(len(mwords))))
    n, m = len(rows), len(mwords)
    NEG = -10 ** 9
    dp = [[NEG] * (m + 1) for _ in range(n + 1)]
    bt = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(1, n + 1):
        dp[i][0] = dp[i - 1][0] - 1; bt[i][0] = 'M'
    for j in range(1, m + 1):
        dp[0][j] = dp[0][j - 1] - 4; bt[0][j] = 'D'
    rcodes = []
    for w in rows:
        rso = w.get('rso') if isinstance(w.get('rso'), dict) else None
        pw = pilot.get(rso['id']) if rso else None
        rcodes.append(pw.get('codes') if pw else None)
    for i in range(1, n + 1):
        rc = rcodes[i - 1]
        gl = glyphless(row_tr(rows[i - 1]), rows[i - 1].get('rso'))
        for j in range(1, m + 1):
            tc = mwords[j - 1]
            if rc is None:
                sc = 2
            else:
                inter = len(set(rc) & set(tc))
                if len(rc) == len(tc) and inter: sc = 12
                elif len(rc) == len(tc): sc = 5
                elif inter: sc = 1
                else: sc = -3
            best, how = dp[i - 1][j - 1] + sc, 'X'
            skipm = dp[i - 1][j] - (0.4 if (rc is None or gl) else 5)
            if skipm > best: best, how = skipm, 'M'
            skipd = dp[i][j - 1] - 4
            if skipd > best: best, how = skipd, 'D'
            dp[i][j], bt[i][j] = best, how
    i, j, pairs = n, m, []
    while i or j:
        how = bt[i][j]
        if how == 'X':
            pairs.append((i - 1, j - 1)); i -= 1; j -= 1
        elif how == 'M':
            i -= 1
        else:
            j -= 1
    pairs.reverse()
    return pairs

def in_allen(S, code):
    info, _ = RT.sign_info(S, code)
    return info is not None

def take_tla(rso, tla, S):
    """Per sign, TLA replaces RSO only for a stand-in or a code Allen does not list."""
    out, src = [], []
    for a, b in zip(rso, tla):
        if a != b and (a in STANDIN or not in_allen(S, a)):
            out.append(b); src.append('TLA')
        else:
            out.append(a); src.append('RSO')
    return out, src

def hiero(codes):
    return '-'.join(codes)

def run_one(w, codes, S, uni, variant_b):
    lemma = w.get('tlaLemma') or w.get('writtenForm') or ''
    if variant_b and re.sub(r'[.\-].*$', '', lemma) in ('sḫꜥ', 'sḫꜥj') or (w.get('translit') or '').startswith('sḫꜥ'):
        lemma = 'sḫꜥj'
    token = {'written_form': w.get('writtenForm') or '', 'hiero': hiero(codes), 'lemma_form': lemma}
    extra = None
    if variant_b:
        extra = [None] * len(codes)
        for i, c in enumerate(codes):
            add = {'phon': [], 'logo': [], 'detR': []}
            if c == 'O34': add['phon'] = ['s']
            if c == 'Aa15': add['phon'] = ['m']
            if add['phon']:
                extra[i] = add
        if not any(extra): extra = None
    res = RT.classify_token(token, S, extra=extra)
    uses = []
    if res is not None:
        res, uses = RT.apply_unikemet(token, res, S, None, uni)
    if res is None:
        return {'roles': [], 'B': None, 'status': 'open', 'unikemet': False}
    roles = [RT.shown_role(res, k) for k in range(len(res['roles']))]
    nopen = sum(r == 'OPEN' for r in roles)
    if res.get('noparse') or (roles and nopen == len(roles)):
        status = 'open'
    elif nopen == 0:
        status = 'decided'
    else:
        status = 'partial'
    tree = RT.build(res) if not res.get('emend') and not res.get('noparse') else None
    return {'roles': roles, 'B': RT.bracket(tree) if tree else None, 'status': status,
            'unikemet': bool(uses)}

def section_key(section):
    m = re.search(r'(\d+)', section or '')
    return int(m.group(1)) if m else 0

def main():
    S = RT.apply_extended_a(json.load(open(ROOT / 'data/running-text-signs.json', encoding='utf8'))['signs'])
    uni = RT.load_unikemet()
    pilot = json.load(open(ROOT / 'data/rosetta/pilot-all.json', encoding='utf8'))
    mp = json.load(open(ROOT / 'data/rosetta/tla-map.json', encoding='utf8'))
    la = json.load(open(ROOT / 'data/rosetta/layer-a.json', encoding='utf8'))
    by_id = {w['id']: w for w in pilot['words']}
    mdc_words = defaultdict(list)
    for w in la['words']:
        if w['kind'] == 'word':
            mdc_words[w['sentence']].append(codes_of_word(w))
    # pair RSO id -> TLA codes, only when the sign counts match
    tla_codes = {}
    paired = matched_len = replaced_words = 0
    for s in mp['sentences']:
        rows = s['words']
        mwords = mdc_words[s['n']]
        for i, j in align(rows, mwords, by_id):
            rso = rows[i].get('rso')
            if not isinstance(rso, dict): continue
            pw = by_id.get(rso['id'])
            if not pw or not pw.get('codes'): continue
            paired += 1
            tc = mwords[j]
            rc = pw['codes']
            if len(tc) != len(rc): continue
            # unequal-length sentences: require a shared code so a 1-sign word is not swapped
            positional = len(rows) == len(mwords) or len([w for w in rows if not glyphless(row_tr(w), w.get('rso'))]) == len(mwords)
            if not positional and not (set(rc) & set(tc)): continue
            matched_len += 1
            new, src = take_tla(rc, tc, S)
            if new != rc:
                tla_codes[rso['id']] = (new, src)
                replaced_words += 1
            else:
                tla_codes[rso['id']] = (rc, ['RSO'] * len(rc))
    words_out = []
    counts = {k: Counter() for k in ('strict', 'b')}
    base = {k: Counter() for k in ('strict', 'b')}
    by_sec = defaultdict(lambda: {k: Counter() for k in ('strict_old', 'b_old', 'strict', 'b')})
    for w in pilot['words']:
        if not w.get('codes'): continue
        old_s = (w.get('tla_strict') or {}).get('status')
        old_b = (w.get('tla_b') or {}).get('status')
        if old_s: base['strict'][old_s] += 1
        if old_b: base['b'][old_b] += 1
        codes, src = tla_codes.get(w['id'], (w['codes'], ['RSO'] * len(w['codes'])))
        rec = {'id': w['id'], 'section': w.get('section'), 'unit': w.get('unit'),
               'translit': w.get('translit'), 'rsoCodes': w['codes'], 'codes': codes, 'codeSource': src}
        for key, variant in (('strict', False), ('b', True)):
            got = run_one(w, codes, S, uni, variant)
            rec[key] = got
            counts[key][got['status']] += 1
        sec = w.get('section') or ''
        by_sec[sec]['strict_old'][old_s or ''] += 1
        by_sec[sec]['b_old'][old_b or ''] += 1
        by_sec[sec]['strict'][rec['strict']['status']] += 1
        by_sec[sec]['b'][rec['b']['status']] += 1
        words_out.append(rec)
    def pack(c):
        return {'decided': c.get('decided', 0), 'partial': c.get('partial', 0), 'open': c.get('open', 0)}
    sections = []
    for sec, bags in by_sec.items():
        sections.append({
            'section': sec,
            'n': sum(bags['b'].values()),
            'strict': pack(bags['strict']), 'strictOld': pack(bags['strict_old']),
            'b': pack(bags['b']), 'bOld': pack(bags['b_old']),
            'bDecidedDelta': bags['b']['decided'] - bags['b_old']['decided'],
        })
    sections.sort(key=lambda r: -r['bDecidedDelta'])
    out = {
        'rule': 'TLA MdC code replaces an RSO code only when the words are paired by lemma, the sign counts are equal, and the RSO code is a stand-in (D36, Aa15, F45A, Z13, O4, O49, H6) or has no Allen entry. Layout is not changed. Rules: Allen, then Unikemet, then the TLA boundary rule. No same-lemma carry.',
        'paired': paired, 'sameSignCount': matched_len, 'wordsWithAReplacement': replaced_words,
        'words': len(words_out),
        'counts': {'strict': pack(counts['strict']), 'b': pack(counts['b']),
                   'publishedStrict': {'decided': 215, 'partial': 231, 'open': 190},
                   'publishedB': {'decided': 269, 'partial': 204, 'open': 163}},
        'sections': sections,
        'wordsOut': words_out,
    }
    (ROOT / 'data/rosetta/pilot-mdc.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    print('paired', paired, 'same count', matched_len, 'replaced words', replaced_words)
    print('strict', pack(counts['strict']))
    print('b', pack(counts['b']))
    print('top sections')
    for row in sections[:8]:
        print(f"  {row['section']:20} n={row['n']:3} b {row['bOld']['decided']}->{row['b']['decided']} ({row['bDecidedDelta']:+d}) strict {row['strictOld']['decided']}->{row['strict']['decided']}")

def codes_of_word(w):
    return [sg['code'] for sg in (w.get('signs') or []) if sg['code'] != 'GAP']

def row_tr(w):
    t = w.get('tla')
    if isinstance(t, dict): return t.get('translit') or ''
    if isinstance(t, list) and t: return t[0].get('translit') or ''
    return ''

def glyphless(tr, rso):
    if isinstance(rso, dict): return False
    s = re.sub(r'\[[^\]]*\]', '', tr or '')
    s = re.sub(r'[⸢⸣.()=\-\s]+', '', s)
    s = re.sub(r'(PL|DU)$', '', s)
    return s == ''

if __name__ == '__main__':
    main()
