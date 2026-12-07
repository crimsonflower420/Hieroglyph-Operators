#!/usr/bin/env python3
"""Layer B on running text (backlog #9): every TLA word of BM EA 581 (Intef) gets a layer-B function tree,
and hB, hBx, hBin are measured on the whole text and set against the 25 Rahman derivations.

Inputs
  data/ea581-tla-words.json   TLA word division of EA 581 (AES, CC BY-SA 4.0): transliteration + Gardiner codes per token
  data/ea581-lines.json       Nederhof's quadrat encoding (HieroJax, GPL-3.0), via determinatives.tokens_and_groups()
  data/running-text-signs.json  per-sign values read from Allen 2010, Sign List pp. 425-455
                              (made by `--rebuild-signs` from sources/res4/allen2010.pdf with pdftotext -layout)
  data/depth-compare.json     Rahman figures for the comparison
Output
  data/running-text.json

What decides a sign's function
  The TLA gives, per word, (a) the transliteration of what is written (written_form) and (b) the signs in order.
  Allen's Sign List gives, per sign, its phonogram values, the words it is an ideogram for, and its determinative uses.
  Where Allen has no value that fits, Unicode Unikemet kEH_Func/kEH_FVal is the one second source
  (data/unikemet-ea581.json, from Unikemet.txt read 2 Dec 2026). It never replaces an Allen value,
  and it is not used to break a tie between Allen readings. A tree that uses it records that basis.
  A sign's function is DECIDED only when an assignment of roles to ALL signs of the word exists in which
    PHON   a listed value equals the next written consonants,
    COMPL  a listed value repeats consonants read by an adjacent multiliteral (PHON2/3), adding none,
    LOGO   a listed ideogram word equals the next written consonants (and no listed phonogram value does),
    DET    the sign has a listed determinative use (a class, or a word equal to this word) and sits after all
           phonetic signs,
    PL     the TLA marks a graphic plural (".pl", BTS transliteration help) and the sign is a plural stroke
           (Z2/Z3 and variants),
    STROKE Z1 directly after a LOGO,
  is the ONLY assignment with the fewest OPEN signs. Otherwise the sign is OPEN (no listed role fits,
  or two roles fit equally). Nothing is guessed to fill a gap.
  Written units in round brackets (TLA: phonemes added by the editor) and i̯ / ʾ are not required to be covered.
  Words with editorial braces {} or 〈〉 in the transliteration are left OPEN as a whole.
  Boundary marks of the TLA transliteration (BTS: "," = ending within a word-stem, "." = grammatical ending,
  "-" = join, "≡" / "=" = suffix) are a tie-break, not a new value. When two assignments have the same
  number of OPEN signs, an assignment that lets one sign read consonants on both sides of a mark is dropped
  if another assignment does not. A sign that then reads only the consonants after "." is INFL; a sign that
  reads only the consonants after "," is PHON of that piece of the stem.   Where the marks do not separate
  the remaining readings, the sign stays OPEN.
  A sign that still has two fits may take the role of the same sign at the same place in the stem
  consonants in another spelling of the same lemma, if that spelling was decided by Allen or Unikemet
  and the decided spellings agree. A carried reading is not a source for a further carry.
Tree rules (the repertoire of the 26 derivations, same height rule as depth_compare.py)
  stem units -> one unit alone | SPELLk (k >= 2); multiliteral + complements -> CMPLk; ideogram + stroke -> LOGO node;
  then, in sign order, INFL (grammatical ending), CLOSE (stem + determinative, determinative is head),
  PL (graphic plural) wrap what precedes. Several determinatives nest CLOSE (flat variant also counted: backlog 14).
  JOIN = parts joined by "-" or "≡" in the TLA transliteration (names, titles).
Every tree is HYPOTHESIS (standard v1 section 6); nothing here is a syntactic claim.
"""
import json, re, subprocess, sys, unicodedata, argparse
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

ALLEN_PDF = ROOT.parent / 'sources/res4/allen2010.pdf'
PDF_OFFSET = 14           # pdf page = printed page + 14 (sign list: printed 425-455 -> pdf 439-469)
SIGN_PAGES = range(439, 470)
MANGLED = {'æ': 'ꜣ', 'œ': 'ḥ', 'ë': 'ꜥ', 'ÿ': 'ḏ', 'ã': 'ḫ', 'ï': 'ṯ', 'õ': 'ẖ'}   # the PDF text layer's font mapping
ALPHA = set('ꜣjyꜥwbpfmnrhḥḫẖszšqkgtṯdḏ')
SKIP = {'i̯', 'ʾ'}
PLCODES = {'Z2', 'Z2A', 'Z3', 'Z3A'}

def contains(u, v):
    return any(tuple(u[i:i + len(v)]) == tuple(v) for i in range(len(u) - len(v) + 1))

def fix(s): return ''.join(MANGLED.get(c, c) for c in s)

def units(s):
    s = unicodedata.normalize('NFC', s).lower(); out = []
    for ch in s:
        if unicodedata.combining(ch) and out and ch == '\u032f': out[-1] += ch
        else: out.append(ch)
    return tuple(out)

# ------------------------------------------------------------------ Allen sign list -> values
def split_sentences(t):
    out, cur, q = [], '', 0
    for i, ch in enumerate(t):
        cur += ch
        if ch == '“': q += 1
        elif ch == '”': q = max(0, q - 1)
        elif ch == '.' and q == 0 and (i + 1 >= len(t) or t[i + 1] == ' '): out.append(cur.strip()); cur = ''
        if ch == '”' and q == 0 and i > 0 and t[i - 1] == '.' and (i + 1 >= len(t) or t[i + 1] == ' '): out.append(cur.strip()); cur = ''
    if cur.strip(): out.append(cur.strip())
    return out

def words_in(s):
    """Egyptian-looking words (only transliteration letters) in a string."""
    res = []
    for w in re.findall(r"[^\s“”\"(),;:.]+", s):
        w2 = w.lower().replace('/', '')
        if len(w2) >= 2 and all(c in ALPHA for c in w2): res.append(w.lower())
    return res

def parse_entry(code, text):
    text = fix(re.sub(r'\s+', ' ', text)).replace('- ', '').replace('\u00ad', '')
    e = {'phon': [], 'phonR': [], 'logo': [], 'det': False, 'detClass': [], 'detR': [], 'alias': []}
    for s in split_sentences(text):
        if re.match(r'Variants?\b', s):
            e['alias'] += [c.upper() if re.search(r'\d[a-z]$', c) else c for c in re.findall(r'\(([A-Z][a-z]?\d+[a-z]?)\)', s)]
        m = re.match(r'Phon(?:ograms?|emes?)\s+(.*?)\.?$', s)
        if m:
            body = m.group(1).split(';')[0]
            restricted = bool(re.search(r'\b(in|as)\b', re.sub(r'\([^)]*\)', '', body)))
            head = re.split(r'\s+(?:in|as)\s+', re.sub(r'\([^)]*\)', '', body))[0]
            vals = [v for part in re.split(r',|\band\b', head) for v in re.split('/', part.strip()) if v.strip()]
            vals = [v.strip().lower() for v in vals if all(c in ALPHA for c in v.strip().lower().replace('/', '')) and v.strip()]
            if restricted:
                rw = words_in(re.split(r'\s+(?:in|as)\s+', body, maxsplit=1)[1]) if re.search(r'\s(in|as)\s', body) else []
                e['phonR'].append({'values': vals, 'words': rw, 'rule': body[:60]})
            else: e['phon'] += vals
        mo = re.match(r'Often phonogram for (\S+) “', s)
        if mo:
            raw = fix(mo.group(1)); opt = re.findall(r'\(([^)]*)\)', raw); core = re.sub(r'\([^)]*\)', '', raw)
            variants = {core}
            if opt:
                variants = set()
                import itertools
                segs = re.split(r'(\([^)]*\))', raw)
                for keep in itertools.product([0, 1], repeat=sum(1 for x in segs if x.startswith('('))):
                    it = iter(keep); variants.add(''.join((x[1:-1] if next(it) else '') if x.startswith('(') else x for x in segs))
            wordfull = ''.join(re.sub(r'[()]', '', raw))
            e['phonR'].append({'values': sorted(v.lower() for v in variants if v), 'words': [wordfull.lower()], 'rule': 'often phonogram for ' + wordfull})
        if re.match(r'(Occasional |With .*?, )?[Ii]deograms?', s) or re.search(r'\bIdeograms? (for|in)\b', s):
            for w in re.findall(r"(?:for|and|or|in)\s+([^\s“”()]+)\s+“", s):
                wl = w.lower()
                if wl and all(c in ALPHA for c in wl): e['logo'].append(wl)
        if s.startswith('Determinative'):
            e['det'] = True
            cls_ = re.findall(r'\b[A-Z]{3,}\b', s)
            ws = words_in(re.sub(r'Determinative', '', s))
            if cls_: e['detClass'] += cls_
            elif ws: e['detR'] += ws
            else: e['detClass'].append('(actions/other)')
    return e

def rebuild_signs():
    pages = {p: subprocess.run(['pdftotext', '-layout', '-f', str(p), '-l', str(p), str(ALLEN_PDF), '-'],
                               capture_output=True, text=True).stdout for p in SIGN_PAGES}
    ent, sec = {}, None
    for p in SIGN_PAGES:
        cur = None
        for line in pages[p].split('\n'):
            m = re.match(r'^\s*([A-Z][a-z]?)\. [A-Z]', line)
            if m and not re.match(r'^\s*\d', line): sec = m.group(1); cur = None; continue
            m = re.match(r'^\s{0,6}(\d+[a-z]?)\s{2,}(\S.*)$', line)
            if m and sec:
                cur = sec + m.group(1)
                if cur in ent: cur = None; continue
                parts_ = re.split(r'\s{3,}', m.group(2).strip(), maxsplit=1)
                ent[cur] = {'page': p - PDF_OFFSET, 'text': parts_[1] if len(parts_) > 1 else ''}
            elif cur and re.match(r'^\s{20,}\S', line) and line.strip(): ent[cur]['text'] += ' ' + line.strip()
    signs = {c: parse_entry(c, e['text']) | {'page': e['page']} for c, e in ent.items()}
    out = {'source': 'Allen, J. P. Middle Egyptian, 2nd ed., CUP 2010, Sign List pp. 425-455 (pdftotext -layout of the PDF text layer, '
                     'font-mapped letters repaired; values only, no running text kept)',
           'note': 'Parsed by tools/running_text.py (--rebuild-signs). Spot-checked against page images (see page running-text).',
           'signs': signs}
    (ROOT / 'data/running-text-signs.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    print('signs', len(signs))

# ------------------------------------------------------------------ the word grammar
def sign_info(S, code):
    """Return the Allen record for a TLA code, following 'Variant (Xn)' aliases; None if absent."""
    if code in S: return S[code], code
    for k, v in S.items():
        if code in v['alias']: return v, k
    return None, None

def gardiner_from_char(ch):
    """Unicode name 'EGYPTIAN HIEROGLYPH D035' -> 'D35'. None when the name gives no Gardiner code."""
    if not ch or ch == '?': return None
    n = unicodedata.name(ch, '')
    m = re.match(r'EGYPTIAN HIEROGLYPH ([A-Z]+)0*(\d+)([A-Z]?)$', n)
    if not m: return None
    cat = m.group(1)
    cat = 'Aa' if cat == 'AA' else (cat[0] + cat[1:].lower() if len(cat) > 1 else cat)
    return f'{cat}{int(m.group(2))}{m.group(3)}'

def apply_extended_a(S):
    """Add records for Extended-A signs (U+13460–U+143FF) from Unicode Unikemet.txt
    (kEH_UniK, kEH_Desc, kEH_Func, kEH_FVal, kEH_JSesh; read 2 Dec 2026).
    A class use takes Allen's classes for the same object. A logogram or a
    word-specific classifier takes only the value Unikemet records. The TLA code
    stays the name of the leaf. Nothing is added for a value that is not in that file."""
    S = dict(S)
    y = S['Y1']
    # U+143CF Y001B, JSesh US248Y1VARB: papyrus roll, classifier of abstract words.
    # Allen Y1 (same object) gives the classes; its ideogram words are not this sign's recorded function.
    S['US248Y1VARB'] = {
        'phon': [], 'phonR': [], 'logo': [], 'det': True,
        'detClass': list(y['detClass']), 'detR': ['gr'], 'alias': [], 'page': y['page'],
    }
    # U+13A91 E145C: jackal on a standard, classifier of wp-wꜣ.wt. Not Allen's E15 (jnpw).
    S['E145A'] = {
        'phon': [], 'phonR': [], 'logo': [], 'det': True, 'detClass': [],
        'detR': ['wp-wꜣ.wt'], 'alias': [], 'page': None,
    }
    # U+13D54 I009D, JSesh I9A: a snake, classifier of ꜥḥꜥ. The lemmas here are not that word.
    S['I9A'] = {
        'phon': [], 'phonR': [], 'logo': [], 'det': True, 'detClass': [],
        'detR': ['ꜥḥꜥ'], 'alias': [], 'page': None,
    }
    # U+142E4 U091, JSesh U91: a balance, classifier of mḫꜣ.t. The lemma here is not that word.
    S['U91'] = {
        'phon': [], 'phonR': [], 'logo': [], 'det': True, 'detClass': [],
        'detR': ['mḫꜣ.t'], 'alias': [], 'page': None,
    }
    # U+1430F AA023M, JSesh Aa23M: logogram mḏd. Allen lists Aa23 only as a variant of Aa24, a determinative of mḏd.
    aa = dict(S['Aa24'])
    aa['logo'] = list(aa.get('logo') or []) + (['mḏd'] if 'mḏd' not in (aa.get('logo') or []) else [])
    S['Aa23'] = aa
    return S

def hiero_allen_map(toks, by_tok, S):
    """TLA code -> Allen code, per sign, from the HieroJax character at that place.
    Only when the code is not itself in Allen, the other signs of the word match one to one,
    and exactly one sign has no Unicode of its own. The returned code is Allen's own code."""
    import quadrat_word_align as QW
    out = {}
    for i, tt in enumerate(toks):
        codes = tt['codes']
        pairs = by_tok.get(i, [])
        ids = [None] * len(codes)
        out[i] = ids
        if len(pairs) != len(codes) or not codes: continue
        wild = [k for k, c in enumerate(codes) if QW.gardiner_to_char(c) is None]
        if len(wild) != 1: continue
        if any(tt['signs'][k] != '?' and tt['signs'][k] != pairs[k][1] for k in range(len(codes)) if k not in wild):
            continue
        k = wild[0]
        if sign_info(S, codes[k])[0] is not None: continue
        gc = gardiner_from_char(pairs[k][1])
        info, base = sign_info(S, gc) if gc else (None, None)
        if info is not None: ids[k] = base
    return out

def parse_written(wf):
    """TLA written_form -> (units list with (unit, part, kind), flags).  kind: stem | comma | dot."""
    flags = {'emend': bool(re.search(r'[{}〈〉\[\]]', wf)), 'pl': False, 'du': False}
    s = unicodedata.normalize('NFC', wf)
    s = re.sub(r'\([^)]*\)', '', s)                    # editor-added phonemes
    s = s.replace('≡', '-≡')                           # suffix part
    parts = s.split('-') if s else []
    out, pi = [], 0
    for pi, part in enumerate(parts):
        suff = part.startswith('≡'); part = part.lstrip('≡').lstrip('=')
        kind = 'stem'
        segs = re.split(r'([.,])', part)
        k = 0
        while k < len(segs):
            seg = segs[k]
            if seg in ('.', ','):
                kind = 'dot' if seg == '.' else 'comma'; k += 1; continue
            if seg.lower() == 'pl': flags['pl'] = True
            elif seg.lower() == 'du': flags['du'] = True
            else:
                # "w.pl" style: letters before .pl are phonetic and stay
                for u in units(seg):
                    if u not in SKIP: out.append((u, pi, kind))
            k += 1
    return out, flags, len(parts)

def _fval_forms(s):
    """Unikemet kEH_FVal → consonant strings. Dots and hyphens are punctuation.
    Parentheses are optional. 'a > b' records two spellings of one value. U+A7BD is j."""
    import itertools
    s = unicodedata.normalize('NFC', s).strip().lower().replace('\ua7bd', 'j')
    out = []
    for part in (p.strip() for p in re.split(r'\s*>\s*', s) if p.strip()):
        segs = re.split(r'(\([^)]*\))', part)
        groups = [x for x in segs if x.startswith('(')]
        for mask in itertools.product((0, 1), repeat=len(groups)):
            it = iter(mask); bits = []
            for x in segs:
                if x.startswith('('):
                    if next(it): bits.append(x[1:-1])
                else: bits.append(x)
            w = ''.join(bits).replace('.', '').replace('-', '').replace(' ', '')
            u = units(w)
            if u and all(x in ALPHA or x in SKIP for x in u) and any(x in ALPHA for x in u) and w not in out:
                out.append(w)
    return out

def load_unikemet():
    """kEH_Func and kEH_FVal from data/unikemet-ea581.json, keyed by TLA/JSesh code.
    Built from Unicode Unikemet.txt (read 2 Dec 2026). A missing code has no second value."""
    data = json.load(open(ROOT / 'data/unikemet-ea581.json', encoding='utf8'))
    return data['byCode']

def unikemet_record(entry):
    """Map one Unikemet entry onto Allen-shaped fields. No value is invented from the English gloss.
    A phonemogram supplies PHON, a logogram supplies LOGO, a classifier supplies a word-specific DET.
    An entry with no kEH_FVal supplies nothing."""
    if not entry or not entry.get('fval') or not entry.get('func'): return None
    forms = _fval_forms(entry['fval'])
    if not forms: return None
    kind = entry['func'].lower()
    phon, logo, det = 'phonemogram' in kind, 'logogram' in kind, 'classifier' in kind
    rec = {'phon': forms if phon else [], 'logo': forms if logo else [],
           'detR': forms if det and not phon and not logo else [],
           'func': entry['func'], 'fval': entry['fval'], 'cp': entry.get('cp', '')}
    if not rec['phon'] and not rec['logo'] and not rec['detR']: return None
    return rec

def merge_info(info, extra):
    """Allen's values stay. Unikemet adds only a value Allen does not already list."""
    if not extra: return info, []
    if info is None:
        info = {'phon': [], 'phonR': [], 'logo': [], 'det': False, 'detClass': [], 'detR': [], 'alias': [], 'page': None}
    else:
        info = dict(info)
        info['phon'] = list(info.get('phon') or [])
        info['logo'] = list(info.get('logo') or [])
        info['detR'] = list(info.get('detR') or [])
    added = []
    for key, role in (('phon', 'PHON'), ('logo', 'LOGO'), ('detR', 'DET')):
        for v in extra.get(key) or []:
            if v in info[key]: continue
            info[key].append(v); added.append((role, v))
    if info['detR']: info['det'] = True
    return info, added

def classify_token(t, S, allen_for=None, extra=None):
    """Roles for the signs of one token. Returns dict or None.
    allen_for: per sign, an Allen code to use when the TLA code itself is not in the list
    (the HieroJax character's Gardiner number). The TLA code stays the leaf's name.
    extra: per sign, a Unikemet record already merged, or None. Used only where Allen has no fit."""
    codes = [c for c in re.split(r'[-:*&\s()]+', t.get('hiero') or '') if c]
    wf = t['written_form']
    if not codes: return None
    W, flags, nparts = parse_written(wf)
    lemma = unicodedata.normalize('NFC', t.get('lemma_form') or '').lower().replace('i̯', 'j')
    wnorm = ''.join(u for u, _, _ in W)
    rec = []
    for i, c in enumerate(codes):
        info, base = sign_info(S, c)
        if info is None and allen_for and i < len(allen_for) and allen_for[i]:
            info, base = sign_info(S, allen_for[i])
        if extra and i < len(extra) and extra[i]:
            info, _added = merge_info(info, extra[i])
        rec.append((c, info, base))
    if flags['emend']:
        return {'codes': codes, 'roles': [('OPEN', 'emend') for _ in codes], 'W': W, 'flags': flags, 'emend': True, 'ambig': 0, 'nparts': nparts}

    def vals_for(info):
        v = [units(x) for x in info['phon']]
        for r in info['phonR']:
            if any(w == lemma or w == wnorm or (len(w) > 1 and w in wnorm) for w in r['words']) or any(w in lemma for w in r['words']):
                v += [units(x) for x in r['values']]
        return list(dict.fromkeys(v))
    def logos_for(info): return list(dict.fromkeys(units(x) for x in info['logo']))
    def det_ok(info):
        if info['detClass']: return True
        return any(w == lemma or w == wnorm or w in lemma for w in info['detR'])

    n, m = len(codes), len(W)
    Wu = [u for u, _, _ in W]
    results = []
    def rec_(i, pos, roles, cost):
        if i == n:
            if pos == m: results.append((cost, list(roles)))
            return
        c, info, base = rec[i]
        opts = []
        if info is not None:
            pv = vals_for(info)
            for v in pv:
                if tuple(Wu[pos:pos + len(v)]) == v and len(v) >= 1: opts.append((('PHON', v), len(v)))
                opts.append((('COMPL', v), 0))
            lv = [v for v in logos_for(info) if v not in pv]
            for v in lv:
                if tuple(Wu[pos:pos + len(v)]) == v: opts.append((('LOGO', v), len(v)))
            if det_ok(info) and not (c in PLCODES and flags['pl']): opts.append((('DET', None), 0))
            if base in PLCODES or c in PLCODES: pass
        if c in PLCODES and flags['pl']: opts.append((('PL', None), 0))
        if c == 'Z1' and roles and roles[-1][0] == 'LOGO': opts.append((('STROKE', None), 0))
        for k in range(0, min(5, m - pos) + 1): opts.append((('OPEN', k), k))
        for role, used in opts:
            cst = cost + (1 if role[0] == 'OPEN' else 0)
            roles.append(role); rec_(i + 1, pos + used, roles, cst); roles.pop()
    rec_(0, 0, [], 0)

    def valid(roles):
        # consumed spans
        pos, spans = 0, []
        for r in roles:
            used = len(r[1]) if r[0] in ('PHON', 'LOGO') else (r[1] if r[0] == 'OPEN' else 0)
            spans.append((pos, pos + used)); pos += used
        # DET after all phonetic signs
        for k, r in enumerate(roles):
            if r[0] == 'DET' and any(x[0] in ('PHON', 'LOGO', 'COMPL', 'OPEN', 'STROKE') for x in roles[k + 1:]): return None
        # COMPL: repeats consonants of an adjacent PHON of 2+ units (through other COMPLs)
        att = {}
        for k, r in enumerate(roles):
            if r[0] != 'COMPL': continue
            v = r[1]; found = None
            j = k - 1
            while j >= 0 and roles[j][0] == 'COMPL': j -= 1
            if j >= 0 and roles[j][0] == 'PHON' and len(roles[j][1]) >= 2 and contains(roles[j][1], v): found = j
            if found is None:
                j = k + 1
                while j < n and roles[j][0] == 'COMPL': j += 1
                if j < n and roles[j][0] == 'PHON' and len(roles[j][1]) >= 2 and contains(roles[j][1], v): found = j
            if found is None: return None
            att[k] = found
        return spans, att
    good = []
    for cost, roles in results:
        v = valid(roles)
        if v: good.append((cost, roles, v))
    if not good:
        return {'codes': codes, 'roles': [('OPEN', 'no-parse') for _ in codes], 'W': W, 'flags': flags, 'emend': False, 'ambig': 0, 'nparts': nparts,
                'noparse': True}
    best = min(g[0] for g in good)
    cand = [g for g in good if g[0] == best]
    # TLA morpheme boundary (BTS). A span crosses when one sign reads units from two sides of
    # "." / "," / "-" / "≡". Among equal-OPEN assignments, drop the crossing ones if any assignment
    # stays inside the marks. This chooses INFL (after ".") against PHON (the stem, or after ",")
    # and does not invent a role where every equal assignment still crosses, or none does.
    def crosses(spans):
        for a, b in spans:
            if b - a >= 2 and len({(W[x][1], W[x][2]) for x in range(a, b)}) > 1: return True
        return False
    if any(not crosses(g[2][0]) for g in cand):
        cand = [g for g in cand if not crosses(g[2][0])]
    final, ambig = [], 0
    for k in range(n):
        # OPEN readings that cover different consonants are two fits, not one.
        kinds = set()
        for g in cand:
            r = g[1][k]
            if r[0] == 'OPEN': kinds.add(('OPEN', g[2][0][k]))
            elif r[0] in ('PHON', 'LOGO', 'COMPL'): kinds.add((r[0], r[1]))
            else: kinds.add((r[0], None))
        if len(kinds) == 1: final.append(cand[0][1][k])
        else: final.append(('OPEN', 'ambiguous')); ambig += 1
    # when some sign became OPEN through ambiguity the other roles of that parse family stay (they agreed in every parse)
    # keep spans/attach from the first candidate that agrees with `final` where final is decided
    g0 = next(g for g in cand if all(final[k][0] == 'OPEN' or g[1][k][0] == final[k][0] for k in range(n)))
    seen, packed = set(), []
    for g in cand:
        sig = tuple((g[1][k][0], g[1][k][1] if g[1][k][0] in ('PHON', 'LOGO', 'COMPL') else None, g[2][0][k]) for k in range(n))
        if sig in seen: continue
        seen.add(sig); packed.append((g[1], g[2][0], g[2][1]))
    return {'codes': codes, 'roles': final, 'spans': g0[2][0], 'att': g0[2][1], 'W': W, 'flags': flags, 'emend': False,
            'ambig': ambig, 'nparts': nparts, 'candidates': len(cand), 'cost': best, 'cands': packed}

# ------------------------------------------------------------------ trees
def leaf(i, role, code, extra=None): return {'id': i, 'role': role, 'code': code}
def node(op, kids): return {'op': op, 'kids': kids}
def h(t): return 0 if 'id' in t else max(h(k) for k in t['kids']) + (1 if len(t['kids']) >= 2 else 0)
def yids(t): return [t['id']] if 'id' in t else [x for k in t['kids'] for x in yids(k)]
def path_count(t, pred):
    if 'id' in t: return 0
    return (1 if (len(t['kids']) >= 2 and pred(t)) else 0) + max(path_count(k, pred) for k in t['kids'])
def ops(t): return [] if 'id' in t else [re.sub(r'\d+$', '', t['op'])] + [o for k in t['kids'] for o in ops(k)]
def bracket(t):
    if 'id' in t: return f"{t['code']}:{t['role']}"
    return '[' + t['op'] + ' ' + ' '.join(bracket(k) for k in t['kids']) + ']'

def wrap_stem(units_):
    return units_[0] if len(units_) == 1 else node(f'SPELL{len(units_)}', units_)

def build(res, flat_det=False):
    """Tree from classify_token result, or None when no sign is decided (emend / no parse)."""
    codes, roles, W = res['codes'], res['roles'], res['W']
    spans = res.get('spans')
    if spans is None: return None
    n = len(codes)
    part_of, kind_of = [0] * n, ['stem'] * n
    last = (0, 'stem')
    for k in range(n):
        a, b = spans[k]
        if b > a:
            _, pi, kd = W[a]; last = (pi, kd)
            part_of[k] = pi
            kinds = {W[x][2] for x in range(a, b)}
            kind_of[k] = 'dot' if kinds == {'dot'} else ('stem' if 'dot' not in kinds else 'mixed')
        else:
            part_of[k] = last[0]; kind_of[k] = 'stem'
    att = res['att']
    # leaves
    L = {}
    for k in range(n):
        r = roles[k][0]
        role = {'PHON': 'PHON%d' % min(3, len(roles[k][1])) if r == 'PHON' else '', 'COMPL': 'COMPL', 'LOGO': 'LOGO', 'DET': 'DET',
                'PL': 'PL', 'STROKE': 'STROKE', 'OPEN': 'OPEN'}[r]
        if r == 'PHON' and kind_of[k] == 'dot': role = 'INFL'
        L[k] = leaf(k, role, codes[k])
    parts = []
    for pi in sorted(set(part_of)):
        ks = [k for k in range(n) if part_of[k] == pi]
        stem, tail = [], []
        i = 0
        # stem units: group COMPL with their multiliteral, LOGO with STROKE
        done = set()
        while i < len(ks):
            k = ks[i]; r = roles[k][0]
            if r in ('DET', 'PL') or (r == 'PHON' and kind_of[k] == 'dot') or (r == 'OPEN' and stem and False):
                tail.append(k); i += 1; continue
            if tail and r != 'STROKE':
                tail.append(k); i += 1; continue      # anything after a tail element stays in order (rare)
            if r in ('PHON', 'COMPL') and (r == 'COMPL' or len(roles[k][1]) >= 2):
                # collect the contiguous group around the multiliteral
                grp = [k]
                if r == 'COMPL':
                    m0 = att[k]; grp = [x for x in range(min(k, m0), max(k, m0) + 1)]
                    while grp and any(roles[x][0] not in ('COMPL', 'PHON') for x in grp): grp = grp[1:]
                else:
                    a = k
                    while a - 1 >= 0 and roles[a - 1][0] == 'COMPL' and att.get(a - 1) == k: a -= 1
                    b = k
                    while b + 1 < n and roles[b + 1][0] == 'COMPL' and att.get(b + 1) == k: b += 1
                    grp = list(range(a, b + 1))
                grp = [x for x in grp if x in ks and x not in done]
                if len(grp) == 1: stem.append(L[grp[0]])
                else:
                    pk = next(x for x in grp if roles[x][0] == 'PHON')
                    left = [x for x in grp if x < pk]; right = [x for x in grp if x > pk]
                    if len(grp) <= 3: node_ = node(f'CMPL{len(grp)}', [L[x] for x in grp])
                    else:   # 4+: the phonogram with its nearest complements flat, further complements wrapped one by one
                        take_l = left[-1:]; take_r = right[:1]
                        inner = [L[x] for x in take_l] + [L[pk]] + [L[x] for x in take_r]
                        node_ = node(f'CMPL{len(inner)}', inner)
                        lo, hi = (take_l[0] if take_l else pk), (take_r[0] if take_r else pk)
                        for x in reversed(left[:-1]): node_ = node('CMPL2', [L[x], node_])
                        for x in right[1:]: node_ = node('CMPL2', [node_, L[x]])
                    stem.append(node_)
                done |= set(grp)
                i = max(i, ks.index(grp[-1]) + 1) if grp[-1] in ks else i + 1
                continue
            if r == 'LOGO' and i + 1 < len(ks) and roles[ks[i + 1]][0] == 'STROKE':
                stem.append(node('LOGO', [L[k], L[ks[i + 1]]])); i += 2; continue
            stem.append(L[k]); i += 1
        if not stem: stem = [L[k] for k in tail[:1]]; tail = tail[1:]
        t = wrap_stem(stem)
        # tail in sign order
        infl = [k for k in tail if roles[k][0] == 'PHON']
        pending_infl = []
        def flush(t):
            nonlocal pending_infl
            while pending_infl:
                grp = pending_infl[:2]; pending_infl = pending_infl[2:]
                t = node(f'INFL{1 + len(grp)}', [t] + [L[x] for x in grp])
            return t
        ndet = 0
        for k in tail:
            r = roles[k][0]
            if r == 'PHON': pending_infl.append(k); continue
            t = flush(t)
            if r == 'DET':
                if flat_det and ndet >= 1: ndet += 1; continue
                t = node('CLOSE', [t, L[k]]); ndet += 1
            elif r == 'PL': t = node('PL', [t, L[k]])
            else: t = node('CLOSE', [t, L[k]])
        t = flush(t)
        parts.append(t)
    return parts[0] if len(parts) == 1 else node(f'JOIN{len(parts)}' if len(parts) <= 9 else 'JOIN9', parts)

def measure(tree, qof):
    ids = yids(tree)
    out = {'hB': h(tree)}
    def span(t): return len({qof.get(l) for l in yids(t)})
    if any(qof.get(l) is None for l in ids): out['hBx'] = out['hBin'] = None
    else:
        out['hBx'] = path_count(tree, lambda x: span(x) >= 2)
        out['hBin'] = path_count(tree, lambda x: span(x) == 1)
    return out

def shown_role(res, k):
    """PHON whose consonants are only the TLA grammatical ending (after ".") is INFL.
    A comma is an ending inside the stem (BTS), so that sign stays PHON."""
    r = res['roles'][k]
    spans = res.get('spans')
    if r[0] == 'PHON' and spans:
        a, b = spans[k]
        if b > a and {res['W'][x][2] for x in range(a, b)} == {'dot'}: return 'INFL'
    return 'OPEN' if r[0] == 'OPEN' else r[0]

def apply_unikemet(t, res, S, allen_for, uni):
    """Where a sign is OPEN and it is not a tie between Allen readings, add Unikemet's value
    if Allen does not already list it, and keep the new reading when no Allen-decided sign becomes OPEN."""
    if not res or res.get('emend'): return res, []
    extra = [None] * len(res['codes'])
    for k, c in enumerate(res['codes']):
        role = res['roles'][k]
        if role[0] != 'OPEN' or role[1] == 'ambiguous': continue
        ent = uni.get(c)
        rec = unikemet_record(ent) if ent else None
        if not rec: continue
        info, _ = sign_info(S, c)
        if info is None and allen_for and k < len(allen_for) and allen_for[k]:
            info, _ = sign_info(S, allen_for[k])
        _, added = merge_info(info, rec)
        if added: extra[k] = rec
    if not any(extra): return res, []
    res2 = classify_token(t, S, allen_for, extra)
    old = [shown_role(res, k) for k in range(len(res['codes']))]
    new = [shown_role(res2, k) for k in range(len(res2['codes']))]
    if any(a != 'OPEN' and b == 'OPEN' for a, b in zip(old, new)): return res, []
    if old == new: return res, []
    uses = []
    for k, (a, b) in enumerate(zip(old, new)):
        if a == b: continue
        role = res2['roles'][k]
        val = ''.join(role[1]) if role[0] in ('PHON', 'LOGO', 'COMPL') and isinstance(role[1], tuple) else ''
        item = {'code': res['codes'][k], 'from': a, 'role': b, 'value': val}
        if extra[k]:
            item.update({'source': 'Unikemet', 'cp': extra[k]['cp'], 'func': extra[k]['func'], 'fval': extra[k]['fval']})
        else:
            item['source'] = 'Allen'
        uses.append(item)
    return res2, uses

def _lemma_key(t):
    return unicodedata.normalize('NFC', t.get('lemma_form') or '').lower().replace('i̯', 'j')

def _stem_before(W, i):
    return tuple(u for u, _, k in W[:i] if k != 'dot')

def _covered(W, a, b):
    return tuple((u, k) for u, _, k in W[a:b])

def _rval(role):
    return role[1] if role[0] in ('PHON', 'LOGO', 'COMPL') else None

def carry_same_lemma(toks, ress):
    """Tie-break for a sign with two Allen/Unikemet fits and no TLA mark: copy the role from another
    spelling of the same lemma where that sign, at the same place in the stem consonants, is already
    decided. Sources are only those decided readings. A carry is never itself a source. If the
    decided spellings disagree, or none exist, the sign stays OPEN."""
    src = defaultdict(lambda: defaultdict(lambda: defaultdict(set)))
    for i, (t, res) in enumerate(zip(toks, ress)):
        if not res or res.get('emend') or not res.get('spans'): continue
        W = res['W']
        for k, c in enumerate(res['codes']):
            role = res['roles'][k]
            if role[0] == 'OPEN': continue
            a, b = res['spans'][k]
            src[_lemma_key(t)][(c, _stem_before(W, a), _covered(W, a, b))][(role[0], _rval(role))].add(i)
    carries = [[] for _ in ress]
    out = list(ress)
    for i, (t, res) in enumerate(zip(toks, ress)):
        if not res or not res.get('cands'): continue
        amb = [k for k in range(len(res['codes'])) if res['roles'][k] == ('OPEN', 'ambiguous')]
        if not amb: continue
        W = res['W']
        cons = {}
        for k in amb:
            c = res['codes'][k]
            matched = set()
            blocked = False
            for roles, spans, _att in res['cands']:
                a, b = spans[k]
                key = (c, _stem_before(W, a), _covered(W, a, b))
                bucket = src[_lemma_key(t)].get(key)
                if not bucket: continue
                others_roles = {rv for rv, ws in bucket.items() if ws - {i}}
                if not others_roles: continue
                if len(others_roles) != 1:
                    blocked = True
                    break
                role, val = roles[k][0], _rval(roles[k])
                if (role, val) not in others_roles: continue
                words = frozenset(bucket[(role, val)] - {i})
                matched.add((role, val, key, words))
            if blocked or len({(r, v, ky) for r, v, ky, _w in matched}) != 1: continue
            role, val, key, words = next(iter(matched))
            cons[k] = (role, val, key, set(words))
        if not cons: continue
        def fits(roles, spans):
            for k, (role, val, key, _w) in cons.items():
                a, b = spans[k]
                if roles[k][0] != role or _rval(roles[k]) != val: return False
                if (res['codes'][k], _stem_before(W, a), _covered(W, a, b)) != key: return False
            return True
        kept = [c for c in res['cands'] if fits(c[0], c[1])]
        if not kept: continue
        n = len(res['codes'])
        final = []
        for k in range(n):
            kinds = set()
            for roles, spans, _att in kept:
                rr = roles[k]
                if rr[0] == 'OPEN': kinds.add(('OPEN', spans[k]))
                elif rr[0] in ('PHON', 'LOGO', 'COMPL'): kinds.add((rr[0], rr[1]))
                else: kinds.add((rr[0], None))
            final.append(kept[0][0][k] if len(kinds) == 1 else ('OPEN', 'ambiguous'))
        g0 = next(c for c in kept if all(final[k][0] == 'OPEN' or c[0][k][0] == final[k][0] for k in range(n)))
        res = dict(res)
        res['roles'] = final
        res['spans'] = g0[1]
        res['att'] = g0[2]
        res['ambig'] = sum(r[0] == 'OPEN' and r[1] == 'ambiguous' for r in final)
        out[i] = res
        for k, (role, val, _key, words) in cons.items():
            if final[k][0] == 'OPEN': continue
            carries[i].append({'code': res['codes'][k], 'role': shown_role(res, k),
                               'value': ''.join(val) if isinstance(val, tuple) else '',
                               'sources': sorted(words)})
    return out, carries

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--rebuild-signs', action='store_true'); a = ap.parse_args()
    if a.rebuild_signs: rebuild_signs()
    S = apply_extended_a(json.load(open(ROOT / 'data/running-text-signs.json', encoding='utf8'))['signs'])
    import determinatives as DT
    import depth_compare as DC
    toks, groups = DT.tokens_and_groups()
    raw = json.load(open(ROOT / 'data/ea581-tla-words.json', encoding='utf8'))
    rtok = [t for s in raw['sentences'] for t in s['token']]
    assert len(rtok) == len(toks)
    # sign -> quadrat id per token, only when the aligned Nederhof signs equal the TLA signs one-to-one and in order
    by_tok = defaultdict(list)
    for gi, g in enumerate(groups):
        for si, lab in enumerate(g['labels']):
            if lab is not None: by_tok[lab].append((gi, g['signs'][si]))
    allen_by = hiero_allen_map(toks, by_tok, S)
    uni = load_unikemet()
    def process(S):
        parsed, uses_of = [], []
        for i, t in enumerate(rtok):
            af = allen_by.get(i)
            res = classify_token(t, S, af)
            uses = []
            if res is not None:
                res, uses = apply_unikemet(t, res, S, af, uni)
            parsed.append(res); uses_of.append(uses)
        parsed, carries = carry_same_lemma(rtok, parsed)
        rows, rolecount = [], Counter()
        for i, t in enumerate(rtok):
            tt = toks[i]
            res, uses = parsed[i], uses_of[i]
            row = {'i': i, 'line': tt['line'], 'tr': t['written_form'], 'lemma': t.get('lemma_form'), 'pos': t.get('pos'),
                   'gloss': t.get('cotext_translation'), 'codes': '-'.join(tt['codes'])}
            if res is None:
                row.update({'status': 'no signs in the TLA data'}); rows.append(row); continue
            codes = res['codes']
            row['nSigns'] = len(codes)
            shown = [shown_role(res, k) for k in range(len(res['roles']))]
            row['roles'] = shown
            row['openWhy'] = [r[1] if r[0] == 'OPEN' else '' for r in res['roles']]
            bases = []
            if uses:
                row['secondSource'] = uses
                bases.append('Unicode Unikemet kEH_Func/kEH_FVal (2 Dec 2026)')
            if carries[i]:
                row['carry'] = carries[i]
                bases.append('same-lemma spelling elsewhere')
            if bases: row['Bbasis'] = '; '.join(bases)
            row['hieroAllen'] = [a or '' for a in allen_by.get(i, [])]
            nopen = sum(r == 'OPEN' for r in shown)
            row['nOpen'] = nopen
            for r in shown: rolecount[r] += 1
            tree = build(res) if not res.get('emend') and not res.get('noparse') else None
            # quadrats
            qof = {}
            ch = [(gi, c) for gi, c in by_tok[i]]
            exact = len(ch) == len(codes) and all(a == b or b == '?' for (_, a), b in zip(ch, tt['signs']))
            if exact:
                ids = {}
                for k, (gi, c) in enumerate(ch): qof[k] = gi
            row['quadratsExact'] = exact
            if exact: row['quadrats'] = len(set(qof.values()))
            if tree is not None:
                row['B'] = bracket(tree)
                row['ops'] = sorted(set(ops(tree)))
                m = measure(tree, qof if exact else {})
                row.update(m)
                row['unit'] = 'multi' if any(o.startswith('JOIN') for o in ops(tree)) else 'word'
                res2 = build(res, flat_det=True)
                row['hBflat'] = h(res2)
                row['nDet'] = sum(1 for r in res['roles'] if r[0] == 'DET')
            row['status'] = ('emend' if res.get('emend') else 'noparse' if res.get('noparse') else 'decided' if nopen == 0 else 'partial')
            rows.append(row)
        return rows, rolecount
    rows, rolecount = process(S)
    def dist(v): return {str(k): c for k, c in sorted(Counter(v).items())}
    def mean(v): return round(sum(v) / len(v), 3) if v else None
    def summ(rs):
        ex = [r for r in rs if r.get('hBx') is not None]
        return {'n': len(rs), 'hB': dist(r['hB'] for r in rs), 'meanHB': mean([r['hB'] for r in rs]),
                'meanHBflat': mean([r['hBflat'] for r in rs]),
                'withCLOSE': sum('CLOSE' in r['ops'] for r in rs), 'withCMPL': sum(any(o.startswith('CMPL') for o in r['ops']) for r in rs),
                'withSPELL': sum(any(o.startswith('SPELL') for o in r['ops']) for r in rs),
                'withINFL': sum(any(o.startswith('INFL') for o in r['ops']) for r in rs), 'withPL': sum('PL' in r['ops'] for r in rs),
                'quadratExactN': len(ex), 'hBx': dist(r['hBx'] for r in ex), 'hBin': dist(r['hBin'] for r in ex),
                'meanHBx': mean([r['hBx'] for r in ex]), 'meanHBin': mean([r['hBin'] for r in ex]),
                'meanHB_exact': mean([r['hB'] for r in ex]),
                'Bx_gt_in': sum(r['hBx'] > r['hBin'] for r in ex), 'Bx_eq_in': sum(r['hBx'] == r['hBin'] for r in ex),
                'Bx_lt_in': sum(r['hBx'] < r['hBin'] for r in ex)}
    withsigns = [r for r in rows if r.get('nSigns')]
    dec = [r for r in withsigns if r['status'] == 'decided']
    par = [r for r in withsigns if r['status'] == 'partial']
    multi_dec = [r for r in dec if r['nSigns'] >= 2]
    multi_par = [r for r in par if r['nSigns'] >= 2]
    content = {'substantive', 'verb', 'adjective', 'entity_name', 'epitheton_title'}
    # sign-level
    code_missing = Counter(); open_reason = Counter(); open_code = Counter()
    tot_signs = sum(r['nSigns'] for r in withsigns)
    role_total = Counter()
    for r in withsigns:
        ha = r.get('hieroAllen') or []
        for k, (c, ro, why) in enumerate(zip(r['codes'].split('-'), r['roles'], r['openWhy'])):
            role_total[ro] += 1
            if ro == 'OPEN':
                mapped = ha[k] if k < len(ha) else ''
                info, _ = sign_info(S, c)
                if mapped and why == 'ambiguous': why2 = 'two or more roles fit equally'
                elif mapped: why2 = 'no listed role fits this sign in this word'
                elif info is None: why2 = 'sign not in Allen list (or code unknown)'; code_missing[c] += 1
                elif why == 'emend': why2 = 'word has editorial braces in the transliteration'
                elif why == 'no-parse': why2 = 'no listed value or role fits the word'
                elif why == 'ambiguous': why2 = 'two or more roles fit equally'
                else: why2 = 'no listed role fits this sign in this word'
                open_reason[why2] += 1; open_code[c] += 1
    def pack_hiero(pred):
        g = {}
        for r in withsigns:
            ha = r.get('hieroAllen') or []
            for c, a, ro in zip(r['codes'].split('-'), ha, r['roles']):
                if not a or not pred(ro): continue
                g.setdefault((c, a, ro), []).append(r['tr'])
        return [{'tla': c, 'allen': a, 'role': ro, 'n': len(ws), 'words': ws}
                for (c, a, ro), ws in sorted(g.items(), key=lambda kv: -len(kv[1]))]
    hiero_reading = {
        'rule': 'A TLA code absent from Allen is read as the Gardiner number of its HieroJax character only when Unicode names that character with a Gardiner number, that number is in Allen, the other signs of the word match one to one, and this is the only sign without a Unicode character of its own. The role is then decided by the same unique fit as any listed sign. The TLA lemma is already used for restricted phonetic values and determinative words. A sign that still has two fits, or no fit, stays OPEN.',
        'resolved': pack_hiero(lambda ro: ro != 'OPEN'),
        'identifiedStillOpen': pack_hiero(lambda ro: ro == 'OPEN'),
    }
    # cross-check Allen determinative flag against Gardiner 1957 entries already read on the page image (determinatives.py)
    gcheck = []
    for c, (pg, txt) in DT.GARDINER.items():
        info, base = sign_info(S, c)
        gdet = 'det' in txt.lower()
        gcheck.append({'code': c, 'gardinerPage': pg, 'gardinerDet': gdet, 'allenFound': info is not None,
                       'allenDet': bool(info and info['det']), 'allenPage': info['page'] if info else None})
    # earlier determinative band (determinatives.py), and this pass's DET roles
    prev = {}
    for r in withsigns:
        t = toks[r['i']]
        d = DT.det_run(t['codes'], t['pos'], t['tr'])
        prev[r['i']] = d is not None
    mine = {r['i'] for r in withsigns if 'DET' in r['roles']}
    detcmp = {'previousBand': sum(prev.values()), 'thisPassDetWords': len(mine),
              'both': sum(1 for i in mine if prev[i]), 'previousOnly': sum(1 for i, v in prev.items() if v and i not in mine),
              'thisOnly': sum(1 for i in mine if not prev[i]),
              'previousOnlyWords': [rows[i]['tr'] + ' ' + rows[i]['codes'] + ' [' + rows[i]['status'] + ']' for i, v in prev.items() if v and i not in mine][:40],
              'thisOnlyWords': [rows[i]['tr'] + ' ' + rows[i]['codes'] for i in sorted(mine) if not prev[i]][:40]}
    S2 = dict(S); S2['US248Y1VARB'] = dict(S['Y1'], note='JSesh signs_description.xml: variant of Y1 (isSimilar y); Y1 entry copied (backlog 16, data/y1-variant.json)')
    rows2, _ = process(S2)
    d2 = [r for r in rows2 if r.get('nSigns') and r['status'] == 'decided' and r['nSigns'] >= 2]
    p2 = [r for r in rows2 if r.get('nSigns') and r['status'] == 'partial' and r['nSigns'] >= 2]
    sens = {'assumption': 'US248Y1VARB read as Y1 (source: JSesh signs_description.xml, "Early 12th dynasty variant of Y1"; Allen: determinative ABSTRACT/WRITING; Gardiner p. 533), so it can be a determinative and carries Y1\'s ideogram words',
            'decidedMulti': summ(d2), 'partialMulti': summ(p2),
            'signOpenShare': round(sum(1 for r in rows2 if r.get('roles') for x in r['roles'] if x == 'OPEN') / tot_signs, 3),
            # backlog 16: how many rows differ from the main run when the variant carries a full copy of the Y1 entry
            'rowsDifferingFromMainRun': sum(1 for r, q in zip(rows, rows2) if (r.get('roles'), r.get('status'), r.get('B')) != (q.get('roles'), q.get('status'), q.get('B')))}
    DCJ = json.load(open(ROOT / 'data/depth-compare.json', encoding='utf8'))['rahman']
    pick = lambda d: {k: d[k] for k in ('n', 'meanHB', 'meanHBx', 'meanHBin', 'hB', 'hBx', 'hBin', 'Bx_gt_in', 'Bx_eq_in', 'Bx_lt_in')}
    out = {
        'generated_by': 'tools/running_text.py',
        'source': {'words': raw['source'], 'signs': 'Allen 2010, Sign List pp. 425-455 (data/running-text-signs.json)',
                   'quadrats': 'Nederhof, HieroJax EA 581 (data/ea581-lines.json)'},
        'tokens': {'total': len(rows), 'withSigns': len(withsigns), 'noSigns': len(rows) - len(withsigns),
                   'status': dict(Counter(r['status'] for r in rows)), 'signs': tot_signs},
        'signRoles': dict(role_total), 'openReasons': dict(open_reason.most_common()),
        'openCodes': dict(open_code.most_common(25)), 'signNotInAllen': dict(code_missing.most_common()),
        'hieroReading': hiero_reading,
        'allenGardinerCheck': gcheck, 'detCompare': detcmp,
        'decided': {'all': summ(dec), 'multiSign': summ(multi_dec),
                    'content': summ([r for r in multi_dec if r['pos'] in content]),
                    'function': summ([r for r in multi_dec if r['pos'] not in content]),
                    'single': len([r for r in dec if r['nSigns'] == 1])},
        'partial': {'multiSign': summ(multi_par), 'note': 'OPEN signs are leaves in the stem; this is a lower figure, not a measurement'},
        'rahman': {'all': pick(DCJ['all']), 'words': pick(DCJ['words'])},
        'y1Sensitivity': sens,
        'rows': rows,
    }
    (ROOT / 'data/running-text.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    print(json.dumps({k: out[k] for k in ('tokens', 'signRoles', 'openReasons', 'detCompare', 'rahman')}, ensure_ascii=False, indent=1)[:3500])
    for k in ('all', 'multiSign', 'content', 'function'):
        x = out['decided'][k]; print(k, {q: x[q] for q in ('n', 'meanHB', 'meanHBflat', 'hB', 'quadratExactN', 'meanHBx', 'meanHBin', 'withCLOSE')})
    print('partial', {q: out['partial']['multiSign'][q] for q in ('n', 'meanHB', 'hB')})
    print([ (g['code'],g['gardinerDet'],g['allenDet']) for g in gcheck])

if __name__ == '__main__':
    main()
