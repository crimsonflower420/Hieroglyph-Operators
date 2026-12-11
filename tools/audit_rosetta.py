#!/usr/bin/env python3
"""Consistency audit of the Rosetta study pages.

Run: python3 tools/audit_rosetta.py

Checks site/read/, site/morphosyntax.html, site/lexical.html, site/layers.html
and site/guide.html against data/rosetta.

(a) A hieroglyphic transliteration on the page is a word, or a piece of a word,
    in alignment.json or pilot-mdc.json. A lemma in a form-matched or
    name-matched pair is that pair in demotic-map.json or greek-map.json.
    Grammatical names sḏm.f and sdm.n.f are labels, not quotations.
(b) A Greek word of four letters or more is in the OGIS 90 text in
    greek-map.json, after Unicode NFC. LEXICON holds dictionary headwords,
    which are not words of the inscription. A section's mono paragraph is
    that section's clause.
(c) A section's Demotic mono paragraph is a sentence in demotic-map.json,
    and the lemma line under it is that sentence's lemmatization.
    A Demotic gloss line is a prefix of that sentence, and each gloss is the
    closed Leipzig label for that token. The German translation is not copied.
    A Greek gloss line is the opening of that section's OGIS 90 clause, and
    each glossed form is that text. Restored letters keep the edition's brackets.
    The article and conjunctive counts on /morphosyntax match a fresh count.
(d) The verb-first table, the block table, and the sentences that state
    those counts match a fresh count from the data.
(e) Outside the date tag, the Japanese and the English of a page contain
    the same digits.
(f) The phrase "sentence level" does not occur. A Parallel box carries the
    Japanese label and the English label.
The licences page must carry the audit note.
"""
from __future__ import annotations

import html, json
import re
import sys
import unicodedata
from collections import Counter
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
DATA = ROOT / 'data' / 'rosetta'
sys.path.insert(0, str(ROOT / 'tools'))

import rosetta_layers as LY  # noqa: E402

# Dictionary headwords. They name a lexeme; they are not words of OGIS 90.
LEXICON = {
    'δίδωμι', 'δοκέω', 'ἵστημι', 'εἰμί', 'αὐξάνω', 'γίγνομαι', 'συντελέω',
    'ἐπιτίθημι', 'ἄγω', 'ἔξεστι', 'προσαγορεύω', 'καθιδρύω', 'ἱδρύω',
    'παρατίθημι', 'θεραπεύω', 'δωρέομαι', 'ποιεῖν',
}
GRAMMAR = {'sḏm.f', 'sḏm.n.f', 'sḏm.w', 'sḏm.tw', 'sdm.f', 'sdm.n.f', 'sdm.w', 'sdm.tw'}
EGY_MARK = set('ꜣꜥḥḫẖṯḏṱšïı') | {'\ua7bd'}
PREP_GLOSS = {'to=', 'in=', 'in', 'since=COMP', 'together_with'}
NOT_VERB_GLOSS = PREP_GLOSS | {'COORD', 'TOPZ', 'PTCL'}


def fail(errors, where, msg):
    errors.append(f'{where}: {msg}')


def fold_eg(s):
    s = (s or '').strip()
    s = s.replace('i\u032f', 'i').replace('u\u032f', 'u')
    s = s.replace('\ua7bc', 'j').replace('\ua7bd', 'j').replace('ï', 'j').replace('ı͗', 'j').replace('ı', 'j')
    s = s.replace('ṱ', 'tj')
    # The alignment sometimes writes ayin with a curly quote.
    s = s.replace('\u2018', 'ꜥ').replace('\u2019', 'ꜥ').replace("'", 'ꜥ').replace('’', 'ꜥ')
    s = s.replace('⌈', '').replace('⌉', '').replace('⸢', '').replace('⸣', '')
    s = re.sub(r'[\[\]{}]', '', s)
    return s


def norm_eg(s):
    """Keep optional endings, drop the parentheses and dots that mark them."""
    s = fold_eg(s)
    s = re.sub(r'[()]', '', s)
    return s.replace('.', '').replace('-', '')


def norm_stem(s):
    """Drop optional endings written in parentheses."""
    s = fold_eg(s)
    s = re.sub(r'\([^)]*\)', '', s)
    return s.replace('.', '').replace('-', '')


def greek_letters(s):
    s = unicodedata.normalize('NFC', strip_editorial(s or ''))
    return ''.join(ch for ch in s if 'GREEK' in unicodedata.name(ch, ''))


def strip_editorial(s):
    return re.sub(r'[<>{}\[\]]', '', s or '')


def load():
    align = json.loads((DATA / 'alignment.json').read_text(encoding='utf8'))
    pilot = json.loads((DATA / 'pilot-mdc.json').read_text(encoding='utf8'))
    dem = json.loads((DATA / 'demotic-map.json').read_text(encoding='utf8'))
    grk = json.loads((DATA / 'greek-map.json').read_text(encoding='utf8'))
    return align, pilot, dem, grk


def egy_index(align, pilot, dem, grk):
    by_sec = {}
    ids = set()

    def add(sec, val):
        if not (val or '').strip():
            return
        bag = by_sec.setdefault(sec, set())
        bag.add(val)
        for piece in re.split(r'[\s]+', val):
            if piece:
                bag.add(piece)

    for u in align['units']:
        sec = u['rsoSection']
        for w in u['hieroglyphic']['words']:
            add(sec, w.get('translit') or '')
            add(sec, w.get('tlaTranslit') or '')
            for n in w.get('tlaLemmaIds') or []:
                ids.add(str(n))
            if w.get('tlaWn'):
                ids.add(str(w['tlaWn']))
    for w in pilot['wordsOut']:
        add(w['section'], w.get('translit') or '')
    for p in dem['formMatched']:
        add(p['section'], p['hieroglyphic']['lemma'])
        add(p['section'], p['demotic']['lemma'])
    for p in grk['nameMatched']:
        add(p['section'], p['hieroglyphic']['lemma'])
    for s in dem['sentences']:
        ids.update(str(t.get('id') or '').lstrip('d') for t in s.get('lemmatization') or [])
        ids.discard('')
    all_forms = set()
    for bag in by_sec.values():
        all_forms |= bag
    return by_sec, all_forms, ids


def page_list():
    found = sorted((SITE / 'read').glob('*.html'))
    for name in ('morphosyntax.html', 'lexical.html', 'frames.html', 'causatives.html', 'voice.html', 'layers.html', 'guide.html', 'findings.html', 'order.html', 'calque.html', 'tense.html'):
        found.append(SITE / name)
    found.append(SITE / 'hieroglyphs' / 'folding.html')
    return found


def section_of(path):
    return path.stem if path.stem.startswith('section') else None


def drop_tag(html):
    return re.sub(r'<p class="tag">.*?</p>', '', html, flags=re.S)


def ja_en(html):
    html = drop_tag(html)

    def grab(cls):
        bits = []
        for m in re.finditer(rf'<span class="{cls}(?:\s[^"]*)?"[^>]*>(.*?)</span>', html, re.S):
            bits.append(re.sub(r'<[^>]+>', '', m.group(1)))
        return unescape(' '.join(bits))

    return grab('ja'), grab('en')


def visible(html):
    html = re.sub(r'<script[\s\S]*?</script>', ' ', html)
    html = re.sub(r'<style[\s\S]*?</style>', ' ', html)
    return unescape(re.sub(r'<[^>]+>', ' ', html))


def egy_tokens(text):
    """Transliteration tokens. A parenthesis alone does not make an English word Egyptian."""
    pat = re.compile(r"[⌈⌉⸢⸣…\[\]{}<>A-Za-z0-9ꜣꜥḥḫẖṯḏjïıŠḤḪḎṮ\ua7bc\ua7bd=.():\-ṱš]+")
    out = []
    for m in pat.finditer(text):
        tok = m.group(0).strip('.,;:、。・')
        if not tok or tok in GRAMMAR or re.fullmatch(r'[\[\]{}()….<>\-]+', tok):
            continue
        if len(norm_eg(tok)) < 2 and tok not in SUFFIXES:
            continue
        marked = any(ch in EGY_MARK for ch in tok)
        suffix = bool(re.fullmatch(r'=[A-Za-z]+', tok))
        genitive = tok in {'n(j)', 'n(ï)', 'n(y)'}
        if not (marked or suffix or genitive):
            continue
        out.append(tok)
    return out


def body_prose(html):
    """Page text without the chrome, the full script paragraphs, or gloss lines."""
    html = re.sub(r'<footer[\s\S]*?</footer>', ' ', html)
    html = re.sub(r'<header[\s\S]*?</header>', ' ', html)
    html = re.sub(r'<p class="mono">.*?</p>', ' ', html, flags=re.S)
    html = re.sub(r'<pre[\s\S]*?</pre>', ' ', html)
    return visible(html)


def greek_tokens(text):
    return re.findall(r'[\u0370-\u03FF\u1F00-\u1FFF]{4,}', text)


SUFFIXES = {'=f', '=s', '=tw', '=sn', '=w', '=k', '=tn', '=t'}


def _close(a, b):
    if not a or not b:
        return False
    if a == b:
        return True
    # A plural .w may be kept on one side and folded into the stem on the other.
    if a.startswith(b) and a[len(b):] in ('w',):
        return True
    if b.startswith(a) and b[len(a):] in ('w',):
        return True
    return False


def in_forms(token, allowed):
    if not token:
        return True
    keys = {norm_eg(token), norm_stem(token)}
    for form in allowed:
        forms = {norm_eg(form), norm_stem(form)}
        if any(_close(a, b) for a in keys for b in forms):
            return True
    if token in SUFFIXES:
        body = token[1:]
        for form in allowed:
            if norm_eg(form).endswith(body) or ('.' + body) in form or ('=' + body) in form:
                return True
    return False


def check_numbers(path, html, errors):
    ja, en = ja_en(html)
    cj, ce = Counter(re.findall(r'\d+', ja)), Counter(re.findall(r'\d+', en))
    if cj != ce:
        fail(errors, path.name, f'JA/EN digits differ: only JA {dict(cj - ce)}, only EN {dict(ce - cj)}')


def check_labels(path, html, errors):
    if re.search(r'sentence level', visible(html), re.I):
        fail(errors, path.name, 'contains "sentence level"')
    for m in re.finditer(r'<div class="flag spec">(.*?)</div>', html, re.S):
        block = m.group(1)
        if '並行（グラントの承認待ち）' not in block:
            fail(errors, path.name, 'Parallel box is missing the Japanese label')
        if 'Parallel (for Grant to approve)' not in block:
            fail(errors, path.name, 'Parallel box is missing the English label')


def demotic_index(dem):
    by_sec = {}
    all_forms = set()
    for s in dem['sentences']:
        sec = s['locatedBesideSection']
        bag = by_sec.setdefault(sec, set())
        src = s.get('transliteration') or ''
        if src:
            bag.add(src)
            all_forms.add(src)
            for tok in re.split(r'\s+', src):
                if tok:
                    bag.add(tok)
                    all_forms.add(tok)
        for t in s.get('lemmatization') or []:
            lem = t.get('lemma') or ''
            if lem:
                bag.add(lem)
                all_forms.add(lem)
    for p in dem['formMatched']:
        lem = p['demotic']['lemma']
        by_sec.setdefault(p['section'], set()).add(lem)
        all_forms.add(lem)
    return by_sec, all_forms


def check_hiero(path, html, by_sec, all_forms, dem_sec, dem_all, errors):
    sec = section_of(path)
    allowed = by_sec.get(sec, set()) if sec else all_forms
    dem_ok = dem_sec.get(sec, set()) if sec else dem_all
    if sec:
        for m in re.finditer(r'<p><b>([^<]*)</b>', html):
            shown = unescape(m.group(1)).strip()
            if shown and shown != '…' and not in_forms(shown, allowed):
                fail(errors, path.name, f'word head {shown!r} is not a transliteration of {sec}')
    for tok in egy_tokens(body_prose(html)):
        if in_forms(tok, allowed):
            continue
        if in_forms(tok, dem_ok):
            continue
        fail(errors, path.name, f'transliteration {tok!r} is in neither the hieroglyphic nor the Demotic data')


def check_pairs_and_scripts(path, html, dem, grk, errors):
    sec = section_of(path)
    if not sec:
        return
    forms = {(p['hieroglyphic']['lemma'], p['demotic']['lemma'])
             for p in dem['formMatched'] if p['section'] == sec}
    names = {(p['greek'], p['hieroglyphic']['lemma'])
             for p in grk['nameMatched'] if p['section'] == sec}
    clause = next((s.get('text') or '') for s in grk['sections'] if s['section'] == sec)
    clause_l = greek_letters(clause)
    for m in re.finditer(r'<li>(.*?)</li>', html, re.S):
        item = unescape(re.sub(r'<[^>]+>', '', m.group(1)))
        parts = [p.strip() for p in item.split('·')]
        if 'form-matched' in item and len(parts) >= 3:
            pair = (parts[-2], parts[-1])
            if pair not in forms:
                fail(errors, path.name, f'form-matched pair {pair} is not in demotic-map.json')
        if 'name-matched' in item and len(parts) >= 3:
            pair = (parts[-2], parts[-1])
            if pair not in names:
                fail(errors, path.name, f'name-matched pair {pair} is not in greek-map.json')
            if greek_letters(pair[0]) not in clause_l:
                fail(errors, path.name, f'name-matched Greek {pair[0]!r} is not in the OGIS clause')
    # Full script paragraphs.
    monos = [unescape(re.sub(r'<[^>]+>', '', m)).strip()
             for m in re.findall(r'<p class="mono">(.*?)</p>', html, re.S)]
    greek_mono = [m for m in monos if re.search(r'[\u0370-\u03FF\u1F00-\u1FFF]', m)]
    dem_mono = [m for m in monos if m not in greek_mono and any(ch in EGY_MARK or '=' in m for ch in m)]
    if clause:
        if len(greek_mono) != 1 or greek_mono[0] != clause:
            fail(errors, path.name, 'Greek mono paragraph is not the OGIS clause')
    elif greek_mono:
        fail(errors, path.name, 'page prints a Greek clause but greek-map.json has none')
    sents = [s for s in dem['sentences'] if s['locatedBesideSection'] == sec]
    sent_text = {s['transliteration'] for s in sents}
    if sents and not dem_mono:
        fail(errors, path.name, 'Demotic sentence is in the data but not on the page')
    for shown in dem_mono:
        if shown not in sent_text:
            fail(errors, path.name, 'Demotic mono paragraph is not a sentence in demotic-map.json')
    # Lemma line: the meta paragraph of space-separated lemmas, if present.
    for s in sents:
        lemmas = ' '.join(t.get('lemma') or '' for t in s.get('lemmatization') or [])
        if lemmas and lemmas not in html and lemmas not in unescape(html):
            fail(errors, path.name, 'Demotic lemma line is missing for a sentence on this section')


def check_greek_quotes(path, html, grk, corpus, errors):
    sec = section_of(path)
    by = {s['section']: s for s in grk['sections']}
    # A quotation may point at another section. It still has to be OGIS 90.
    hay = greek_letters(corpus)
    prose = re.sub(r'<p class="mono">.*?</p>', ' ', html, flags=re.S)
    for tok in greek_tokens(visible(prose)):
        nfc = unicodedata.normalize('NFC', tok)
        if nfc in LEXICON:
            continue
        if greek_letters(nfc) in hay:
            continue
        fail(errors, path.name, f'Greek word {tok!r} is not in the OGIS 90 text')
    if sec and by.get(sec):
        src = by[sec]
        ja, en = ja_en(html)
        for text, side in ((ja, 'JA'), (en, 'EN')):
            m = re.search(r'(\d+)\s*[–-]\s*(\d+)', text)
            if src.get('text') and m:
                a, b = int(m.group(1)), int(m.group(2))
                if a != src.get('lineFrom') or b != src.get('lineTo'):
                    fail(errors, path.name, f'{side} line span {a}–{b} is not {src.get("lineFrom")}–{src.get("lineTo")}')


def verb_first(align, dem, grk):
    """Recompute the narrow and wide verb-first sets from the recorded glosses."""
    units = {u['rsoSection']: u for u in align['units']}
    greek = {s['section']: s for s in grk['sections']}
    first_dem = {}
    for s in dem['sentences']:
        first_dem.setdefault(s['locatedBesideSection'], s['transliteration'].split()[0])

    def h_kind(gloss, translit):
        g = gloss or ''
        if g == 'COORD' or translit == 'mtw':
            return 'mtw'
        if g == 'TOPZ' or translit in ('jr', 'j.jr', 'jrf'):
            return 'jr'
        if g in NOT_VERB_GLOSS or g.startswith('since') or '[SG]' in g or '[PL]' in g or g.startswith('['):
            return 'other'
        if re.fullmatch(r'[a-zA-Z]+', g) and g not in NOT_VERB_GLOSS:
            return 'verb'
        return 'other'

    def d_kind(tok):
        folded = tok.replace('\ua7bd', 'j').replace('ï', 'j')
        if folded == 'mtw':
            return 'mtw'
        # j.jr is the auxiliary. A bare jr is the verb "do".
        if folded == 'j.jr' or folded.startswith('j.jr'):
            return 'jr'
        if folded == 'jr':
            return 'verb'
        if folded.startswith('(n-)') or folded.startswith('n-'):
            return 'other'
        if folded in ('nꜣ', 'pꜣ', 'tꜣ', 'n', 'r', 'm') or folded.startswith('nꜣ'):
            return 'other'
        return 'verb'

    def g_kind(text):
        raw = strip_editorial(text or '')
        words = re.findall(r"[\u0370-\u03FF\u1F00-\u1FFF’']+", raw)
        if words and words[0] in ('καὶ', 'καί'):
            words = words[1:]
        if len(words) >= 2 and words[1] in ('δὲ', 'δέ'):
            words = [words[0]] + words[2:]
        if not words:
            return 'other'
        bare = ''.join(ch for ch in unicodedata.normalize('NFD', words[0])
                       if unicodedata.category(ch) != 'Mn')
        if bare.endswith(('ειν', 'σαι', 'σθαι', 'ναι')):
            return 'verb'
        return 'other'

    narrow = {'H': set(), 'D': set(), 'G': set()}
    wide = {'H': set(), 'D': set(), 'G': set()}
    dem_n = 0
    for sec in sorted(LY.READABLE):
        word = units[sec]['hieroglyphic']['words'][0]
        kind = h_kind(word.get('gloss') or '', word.get('translit') or '')
        if kind == 'verb':
            narrow['H'].add(sec)
            wide['H'].add(sec)
        elif kind in ('mtw', 'jr'):
            wide['H'].add(sec)
        if sec in first_dem:
            dem_n += 1
            dk = d_kind(first_dem[sec])
            if dk == 'verb':
                narrow['D'].add(sec)
                wide['D'].add(sec)
            elif dk in ('mtw', 'jr'):
                wide['D'].add(sec)
        gk = g_kind((greek.get(sec) or {}).get('text') or '')
        if gk == 'verb':
            narrow['G'].add(sec)
            wide['G'].add(sec)
    return narrow, wide, dem_n


def sec_set(text):
    found = set()
    for m in re.finditer(r'§\s*(\d+)(?:\s*[–-]\s*(\d+))?', text):
        a = int(m.group(1))
        b = int(m.group(2) or a)
        if a == 28 and b == 30:
            found.add('sections-28-30')
        elif a == b and a >= 25:
            found.add(f'section-{a}')
    return found


def check_counts(html, align, dem, grk, errors):
    narrow, wide, dem_n = verb_first(align, dem, grk)
    morph = (SITE / 'morphosyntax.html').read_text(encoding='utf8')
    rows = re.findall(r'<td class="num">(\d+)</td>', morph)
    # The verb-first table is the first three rows of three cells: narrow, wide, sections.
    if rows[:9] != [
        str(len(narrow['H'])), str(len(wide['H'])), '19',
        str(len(narrow['D'])), str(len(wide['D'])), str(dem_n),
        str(len(narrow['G'])), str(len(wide['G'])), '19',
    ]:
        fail(errors, 'morphosyntax.html',
             f'verb-first table {rows[:9]} != recomputed '
             f'{len(narrow["H"])}/{len(wide["H"])}/19 '
             f'{len(narrow["D"])}/{len(wide["D"])}/{dem_n} '
             f'{len(narrow["G"])}/{len(wide["G"])}/19')
    ja, _en = ja_en(morph)
    # The eighteen-section count is a later section. It is checked on its own.
    ja = ja.split('十八節の三つの文字')[0]
    # The results paragraph uses the ideographic full stop: 狭い数え方。 / 広い数え方。
    bits = re.findall(r'(狭い数え方。|広い数え方。)(.*?)(?=狭い数え方。|広い数え方。|$)', ja)
    said = {}
    for label, chunk in bits:
        said[label] = sec_set(chunk)
    narrow_said = said.get('狭い数え方。', set())
    # "the same three, plus …" does not repeat the narrow Demotic sections.
    # Greek is "unchanged" from the narrow count, and Demotic says "the same three, plus".
    wide_said = said.get('広い数え方。', set()) | narrow['D'] | narrow['G']
    if narrow_said != (narrow['H'] | narrow['D'] | narrow['G']):
        fail(errors, 'morphosyntax.html',
             f'narrow sections said {sorted(narrow_said)} != {sorted(narrow["H"] | narrow["D"] | narrow["G"])}')
    if wide_said != (wide['H'] | wide['D'] | wide['G']):
        fail(errors, 'morphosyntax.html',
             f'wide sections said {sorted(wide_said)} != {sorted(wide["H"] | wide["D"] | wide["G"])}')

    layers = LY.compute()
    page = (SITE / 'layers.html').read_text(encoding='utf8')
    nums = re.findall(r'<td class="num">(\d+)</td>', page)
    expect = [
        layers['one'], layers['part'], layers['two'],
        layers['baseC']['suf'], layers['splitC']['suf'], layers['shareC']['suf'],
        layers['baseC']['pl'], layers['splitC']['pl'], layers['shareC']['pl'],
        layers['baseC']['cl'], layers['splitC']['cl'], layers['shareC']['cl'],
    ]
    if [int(n) for n in nums] != expect:
        fail(errors, 'layers.html', f'block table {nums} != recomputed {expect}')
    total = layers['one'] + layers['part'] + layers['two']
    plain = visible(page)
    for n in (total, layers['two'], layers['sufQ'], layers['baseN'], layers['splitN'], layers['shareN']):
        if str(n) not in plain:
            fail(errors, 'layers.html', f'prose does not state recomputed count {n}')


def check_greek_glosses(path, html, grk, errors):
    """A Greek gloss line is the opening of the OGIS clause, and each form is that text."""
    import greek_line as GL
    by = {s['section']: s for s in grk['sections']}
    blocks = re.findall(r'<div class="greek-study">(.*?)</div>', html, re.S)
    if path.name == 'opening.html':
        if len(blocks) != 1:
            fail(errors, path.name, f'opening Greek study blocks: {len(blocks)}')
            return
        if 'HYPOTHESIS' in blocks[0]:
            fail(errors, path.name, 'Greek study marks the Smyth citation HYPOTHESIS')
        toks = GL.opening_tokens()
        pres = re.findall(r'<pre class="mono greek-gloss">(.*?)</pre>', blocks[0], re.S)
        expect = GL.opening_pairs()
        if len(pres) != len(expect):
            fail(errors, path.name, f'opening gloss lines {len(pres)} != {len(expect)}')
        for pre, pairs in zip(pres, expect):
            lines = [ln for ln in unescape(pre).splitlines() if ln.strip()]
            if len(lines) != 2:
                fail(errors, path.name, 'Greek gloss line is not two lines')
                continue
            got_t, got_g = lines[0].split(), lines[1].split()
            want_t = [t for t, _g in pairs]
            want_g = [g for _t, g in pairs]
            if got_t != want_t or got_g != want_g:
                fail(errors, path.name, f'opening gloss {got_t} != {want_t}')
            start = None
            for i in range(len(toks) - len(got_t) + 1):
                if toks[i:i + len(got_t)] == got_t:
                    start = i
                    break
            if start is None:
                fail(errors, path.name, f'opening gloss is not a span of lines 1–26: {got_t}')
        return
    sec = section_of(path)
    if not sec:
        if blocks:
            fail(errors, path.name, 'Greek study on a page that is not a section or the opening')
        return
    text = (by.get(sec) or {}).get('text') or ''
    if not text:
        if blocks:
            fail(errors, path.name, 'Greek study is present but OGIS has no clause')
        return
    if len(blocks) != 1:
        fail(errors, path.name, f'Greek study blocks: {len(blocks)}')
        return
    block = blocks[0]
    if 'HYPOTHESIS' in block:
        fail(errors, path.name, 'Greek study marks the Smyth citation HYPOTHESIS')
    for needle in ('句の層', 'Phrase level', 'clause の層', 'Clause level'):
        if needle not in block:
            fail(errors, path.name, f'Greek study is missing {needle}')
    if '[' in text and '角括弧' not in block:
        fail(errors, path.name, 'square-bracket restoration is not marked')
    if '<' in text and '山括弧' not in block:
        fail(errors, path.name, 'angle-bracket restoration is not marked')
    if '{' in text and '波括弧' not in block:
        fail(errors, path.name, 'curly-bracket letters are not marked')
    pres = re.findall(r'<pre class="mono greek-gloss">(.*?)</pre>', block, re.S)
    if len(pres) != 1:
        fail(errors, path.name, f'Greek gloss lines: {len(pres)}')
        return
    lines = [ln for ln in unescape(pres[0]).splitlines() if ln.strip()]
    if len(lines) != 2:
        fail(errors, path.name, 'Greek gloss line is not two lines')
        return
    got_t, got_g = lines[0].split(), lines[1].split()
    pairs, _full = GL.pairs_for(sec)
    want_t = [t for t, _g in pairs]
    want_g = [g for _t, g in pairs]
    clause = GL.tokenize(text)
    if got_t != want_t or got_g != want_g or clause[:len(got_t)] != got_t:
        fail(errors, path.name, f'Greek gloss is not the OGIS opening: {got_t}')


def check_demotic_glosses(path, html, dem, errors):
    """A Demotic gloss line is a prefix of the placed sentence, labelled from the closed gloss table."""
    import demotic_read as DR
    sec = section_of(path)
    if not sec:
        return
    sents = [s for s in dem['sentences'] if s['locatedBesideSection'] == sec]
    blocks = re.findall(r'<div class="demotic-study">(.*?)</div>', html, re.S)
    if not sents:
        if blocks:
            fail(errors, path.name, 'Demotic study is present but no sentence is placed')
        return
    if len(blocks) != 1:
        fail(errors, path.name, f'Demotic study blocks: {len(blocks)}')
        return
    block = blocks[0]
    if 'HYPOTHESIS' in block:
        fail(errors, path.name, 'Demotic study marks the Demotic citation HYPOTHESIS')
    for needle in ('句の層', 'Phrase level', 'clause の層', 'Clause level', 'dem-part'):
        if needle not in block:
            fail(errors, path.name, f'Demotic study is missing {needle}')
    pres = re.findall(r'<pre class="mono dem-gloss">(.*?)</pre>', block, re.S)
    if len(pres) != len(sents):
        fail(errors, path.name, f'Demotic gloss lines {len(pres)} != sentences {len(sents)}')
    used = set()
    for pre in pres:
        lines = [ln for ln in unescape(pre).splitlines() if ln.strip()]
        if len(lines) != 2:
            fail(errors, path.name, 'Demotic gloss line is not two lines')
            continue
        toks, gls = lines[0].split(), lines[1].split()
        if len(toks) != len(gls):
            fail(errors, path.name, 'Demotic gloss line does not match the transliteration token for token')
        matched = None
        for i, s in enumerate(sents):
            sent = s['transliteration'].split()
            if i not in used and sent[:len(toks)] == toks:
                matched = i
                break
        if matched is None:
            fail(errors, path.name, f'Demotic gloss line is not a prefix of a placed sentence: {toks}')
        else:
            used.add(matched)
        for tok, gloss in zip(toks, gls):
            if DR.GLOSS.get(tok) != gloss:
                fail(errors, path.name, f'Demotic gloss {tok!r} -> {gloss!r} is not in the gloss table')
    for s in sents:
        de = (s.get('translation_de') or '').strip()
        if len(de) >= 12 and de in html:
            fail(errors, path.name, 'German translation is copied onto the page')


def check_demotic_counts(errors):
    import demotic_count as DC
    c = DC.counts()
    morph = (SITE / 'morphosyntax.html').read_text(encoding='utf8')
    want = {
        'p3-sec': c['art_sec']['pꜣ'], 'p3-tok': c['art_tok']['pꜣ'],
        't3-sec': c['art_sec']['tꜣ'], 't3-tok': c['art_tok']['tꜣ'],
        'n3-sec': c['art_sec']['nꜣ'], 'n3-tok': c['art_tok']['nꜣ'],
        'noun-sec': c['noun_sec'], 'noun-tok': c['nouns'],
        'prec-sec': c['preceded'], 'prec-tok': c['preceded'],
        'gart-sec': c['g_art_sec'], 'gart-tok': c['g_art_tok'],
        'conj-sec': c['conj_sec'], 'conj-tok': c['conj_tok'],
        'hmtw-sec': c['hiero_mtw_sec'], 'hmtw-tok': c['hiero_mtw_tok'],
        'ginf-sec': c['g_inf_sec'], 'ginf-tok': c['g_inf_tok'],
        'gptc-sec': c['g_ptc_sec'], 'gptc-tok': c['g_ptc_tok'],
    }
    for key, n in want.items():
        m = re.search(rf'data-k="{key}">(\d+)<', morph)
        if not m or int(m.group(1)) != n:
            got = m.group(1) if m else 'missing'
            fail(errors, 'morphosyntax.html', f'{key} is {got}, recomputed {n}')
    plain = visible(morph)
    if str(c['any_art']) not in plain or str(c['g_either']) not in plain:
        fail(errors, 'morphosyntax.html', 'prose does not state the article or infinitive-or-participle count')


def check_frames(align, dem, grk, errors):
    """Every form quoted on /frames is in that section's data, and the counts match the list."""
    import page_frames as F
    path = SITE / 'frames.html'
    if not path.exists():
        fail(errors, 'frames.html', 'page is missing')
        return
    html = path.read_text(encoding='utf8')
    c = F.counts()
    for key, _ja, _en, _rows in F.FRAMES:
        n = c[key]
        needle = 'ギリシア語 %d、ヒエログリフ %d、デモティック %d、合わせて %d' % (n['G'], n['H'], n['D'], n['all'])
        if needle not in html:
            fail(errors, 'frames.html', f'count line missing for {key}: {needle}')
    gk = c['give_kind']
    kind_line = '与える %d のうち、移動は %d、使役は %d、種類を決めないものは %d である。' % (
        c['give']['all'], gk.get('transfer', 0), gk.get('cause', 0), gk.get('open', 0))
    if kind_line not in html:
        fail(errors, 'frames.html', 'giving kinds do not match the list')
    hiero = {}
    for u in align['units']:
        hiero[u['rsoSection']] = {w.get('translit') or '' for w in u['hieroglyphic']['words']}
    dem_tok = {}
    for s in dem['sentences']:
        dem_tok.setdefault(s['locatedBesideSection'], set()).update(s['transliteration'].split())
    greek = {s['section']: s.get('text') or '' for s in grk['sections']}
    for m in re.finditer(r'<li data-sec="([^"]+)" data-script="([^"]+)">(.*?)</li>', html, re.S):
        sec, script, body = m.group(1), m.group(2), m.group(3)
        forms = [unescape(re.sub(r'<[^>]+>', '', q)) for q in re.findall(r'<span class="q">(.*?)</span>', body, re.S)]
        for form in forms:
            if script == 'G':
                if form not in (greek.get(sec) or ''):
                    fail(errors, 'frames.html', f'{sec} Greek {form!r} is not in the OGIS clause')
            elif script == 'H':
                if form not in hiero.get(sec, set()):
                    fail(errors, 'frames.html', f'{sec} hieroglyphic {form!r} is not a word of the section')
            elif script == 'D':
                if form not in dem_tok.get(sec, set()):
                    fail(errors, 'frames.html', f'{sec} Demotic {form!r} is not a token of the placed sentence')
            else:
                fail(errors, 'frames.html', f'unknown script {script}')


def check_causatives(align, dem, grk, errors):
    """Every form quoted on /causatives is in that section, and the counts match."""
    import page_causatives as C
    path = SITE / 'causatives.html'
    if not path.exists():
        fail(errors, 'causatives.html', 'page is missing')
        return
    page = path.read_text(encoding='utf8')
    c = C.counts()
    for key, _ja, _en, _rows in C.STRATS:
        n = c[key]
        needle = 'ギリシア語 %d、ヒエログリフ %d、デモティック %d、合わせて %d' % (n['G'], n['H'], n['D'], n['all'])
        if needle not in page:
            fail(errors, 'causatives.html', f'count line missing for {key}: {needle}')
    if 'HYPOTHESIS' not in page:
        fail(errors, 'causatives.html', 'Allen on the Ptolemaic hieroglyphs is not marked HYPOTHESIS')
    hiero = {u['rsoSection']: {w.get('translit') or '' for w in u['hieroglyphic']['words']} for u in align['units']}
    dem_tok = {}
    for s in dem['sentences']:
        dem_tok.setdefault(s['locatedBesideSection'], set()).update(s['transliteration'].split())
    greek = {s['section']: s.get('text') or '' for s in grk['sections']}
    for m in re.finditer(r'<li data-sec="([^"]+)" data-script="([^"]+)" data-n="(\d+)">(.*?)</li>', page, re.S):
        sec, script, body = m.group(1), m.group(2), m.group(4)
        forms = [unescape(re.sub(r'<[^>]+>', '', q)) for q in re.findall(r'<span class="q">(.*?)</span>', body, re.S)]
        for form in forms:
            if script == 'G' and form not in (greek.get(sec) or '') and form not in LEXICON:
                fail(errors, 'causatives.html', f'{sec} Greek {form!r} is not in the OGIS clause')
            elif script == 'H' and form not in hiero.get(sec, set()):
                fail(errors, 'causatives.html', f'{sec} hieroglyphic {form!r} is not a word of the section')
            elif script == 'D' and form not in dem_tok.get(sec, set()):
                fail(errors, 'causatives.html', f'{sec} Demotic {form!r} is not a token of the placed sentence')


def check_voice(align, dem, grk, errors):
    """Every form quoted on /voice is in that section, and the counts match."""
    import page_voice as V
    path = SITE / 'voice.html'
    if not path.exists():
        fail(errors, 'voice.html', 'page is missing')
        return
    page = path.read_text(encoding='utf8')
    c = V.counts()
    for key, _ja, _en, _rows in V.STRATS:
        n = c[key]
        needle = 'ギリシア語 %d、ヒエログリフ %d、デモティック %d、合わせて %d' % (n['G'], n['H'], n['D'], n['all'])
        if needle not in page:
            fail(errors, 'voice.html', f'count line missing for {key}: {needle}')
    if 'HYPOTHESIS' not in page:
        fail(errors, 'voice.html', 'Allen on the Ptolemaic hieroglyphs is not marked HYPOTHESIS')
    hiero = {u['rsoSection']: {w.get('translit') or '' for w in u['hieroglyphic']['words']} for u in align['units']}
    dem_tok = {}
    for s in dem['sentences']:
        dem_tok.setdefault(s['locatedBesideSection'], set()).update(s['transliteration'].split())
    greek = {s['section']: s.get('text') or '' for s in grk['sections']}
    for m in re.finditer(r'<li data-sec="([^"]+)" data-script="([^"]+)" data-n="(\d+)">(.*?)</li>', page, re.S):
        sec, script, body = m.group(1), m.group(2), m.group(4)
        forms = [unescape(re.sub(r'<[^>]+>', '', q)) for q in re.findall(r'<span class="q">(.*?)</span>', body, re.S)]
        for form in forms:
            if script == 'G' and form not in (greek.get(sec) or '') and form not in LEXICON:
                fail(errors, 'voice.html', f'{sec} Greek {form!r} is not in the OGIS clause')
            elif script == 'H' and form not in hiero.get(sec, set()):
                fail(errors, 'voice.html', f'{sec} hieroglyphic {form!r} is not a word of the section')
            elif script == 'D' and form not in dem_tok.get(sec, set()):
                fail(errors, 'voice.html', f'{sec} Demotic {form!r} is not a token of the placed sentence')


def check_findings(errors):
    """Every number on /findings matches the page that established it."""
    import page_findings as F
    path = SITE / 'findings.html'
    if not path.exists():
        fail(errors, 'findings.html', 'page is missing')
        return
    page = path.read_text(encoding='utf8')
    exp = F.expected()
    found = {}
    for key, value in re.findall(r'data-k="([^"]+)">(\d+)<', page):
        found.setdefault(key, set()).add(int(value))
    for key, value in exp.items():
        got = found.get(key)
        if got != {value}:
            fail(errors, 'findings.html', f'{key} is {got}, source page has {value}')
    body = re.sub(r'<head[\s\S]*?</head>', '', page)
    body = re.sub(r'<header[\s\S]*?</header>', '', body)
    body = re.sub(r'<footer[\s\S]*?</footer>', '', body)
    body = re.sub(r'<p class="tag">.*?</p>', '', body, flags=re.S)
    body = body.split('未決の問い')[0]
    body = re.sub(r'<span data-k="[^"]+">\d+</span>', '', body)
    body = re.sub(r'<[^>]+>', ' ', body)
    leftover = re.findall(r'\d+', body)
    if leftover:
        fail(errors, 'findings.html', f'numbers outside a checked count: {leftover}')


def check_interlinear(errors):
    """Every interlinear token is the next word of its source, and a line joins only a recorded pair."""
    import interlinear as IL
    data = IL.build()
    for sec, got in data.items():
        path = SITE / 'read' / f'{sec}.html'
        if not path.exists():
            fail(errors, sec, 'interlinear page is missing')
            continue
        page = path.read_text(encoding='utf8')
        blocks = re.findall(r'<div class="il-w[^"]*"[^>]*>', page)
        if not blocks:
            fail(errors, sec, 'interlinear words are missing')
            continue

        def attrs(block):
            out = {}
            for key, value in re.findall(r'data-([a-z]+)="([^"]*)"', block):
                out[key] = unescape(value)
            return out

        shown = [attrs(b) for b in blocks]
        flat_d = [tok for row in got['D'] for tok in row]
        expect = (
            [('H', tok) for tok in got['H']]
            + [('D', tok) for tok in flat_d]
            + [('G', tok) for tok in got['G']]
        )
        if len(shown) != len(expect):
            fail(errors, sec, f'interlinear tokens {len(shown)} != {len(expect)}')
            continue
        for i, (script, tok) in enumerate(expect):
            cell = shown[i]
            if cell.get('script') != script or cell.get('form') != tok['form']:
                fail(errors, sec, f'token {i} {cell.get("form")!r} != {tok["form"]!r}')
                break
            if cell.get('gloss') != tok['gloss'] or cell.get('morph') != tok['morph']:
                fail(errors, sec, f'gloss of {tok["form"]!r} is not the interlinear gloss')
                break
            if IL.letters(cell.get('morph') or '') != IL.letters(tok['form']) and script == 'G':
                fail(errors, sec, f'morphemes of {tok["form"]!r} do not keep its letters')
                break
            if script != 'G' and cell.get('morph') != tok['form']:
                fail(errors, sec, f'morphemes of {tok["form"]!r} are not the form')
                break
            want_rest = '1' if 'r' in (tok.get('mark') or '') else '0'
            if cell.get('rest') != want_rest:
                fail(errors, sec, f'restoration mark of {tok["form"]!r} does not match the edition')
                break
            if script == 'H' and cell.get('codes', '') != ','.join(tok.get('codes') or []):
                fail(errors, sec, f'signs of {tok["form"]!r} are not the RSO codes')
                break
        pair_ids = {p['id'] for p in got['pairs']}
        used = set()
        for cell in shown:
            for pid in (cell.get('pair') or '').split():
                used.add(pid)
                if pid not in pair_ids:
                    fail(errors, sec, f'link {pid} is not a form-matched, name-matched, or frame pair')
        for pair in got['pairs']:
            pid = pair['id']
            if pair.get('same_role', True):
                if pid not in used:
                    fail(errors, sec, f'pair {pid} is not drawn')
            elif pid in used:
                fail(errors, sec, f'unlike suffix {pid} is still drawn')
        # A published translation is not copied into the paraphrase.
        align, _pilot, dem, _grk, _ogis = IL._load()
        unit = next(u for u in align['units'] if u['rsoSection'] == sec)
        para = (unit.get('paraphrase_en') or '').strip()
        if len(para) >= 40 and para[:40] in page:
            fail(errors, sec, 'alignment paraphrase is copied onto the page')
        for sent in dem['sentences']:
            if sent['locatedBesideSection'] != sec:
                continue
            de = (sent.get('translation_de') or '').strip()
            if len(de) >= 12 and de in page:
                fail(errors, sec, 'German translation is copied onto the page')


def _pattern_rows(table):
    """Finite and non-finite pattern cells in one table, ignoring the restored column."""
    rows = []
    for key, value in re.findall(r'data-k="([^"]+)">(\d+)<', table):
        match = re.fullmatch(r'(ord|was)-([HDG])-([A-Za-z]+)', key)
        if match:
            rows.append((match.group(1), match.group(2), match.group(3), int(value)))
    return rows


def _sum_rows(found, prefix, script, names):
    total = 0
    for name in names:
        got = found.get(f'{prefix}-{script}-{name}')
        if got is None or len(got) != 1:
            return None
        total += next(iter(got))
    return total


def _check_order_tables(errors, page, data):
    """The order table's rows are the finite clauses, and the before/after table is split the same way."""
    import order_counts as OC
    tables = []
    for raw in re.findall(r'<table>(.*?)</table>', page, re.S):
        grouped = {}
        for kind, script, name, value in _pattern_rows(raw):
            grouped.setdefault((kind, script), {})[name] = value
        if grouped:
            tables.append(grouped)
    finite = set(OC.FINITE)
    nonfinite = set(OC.NONFINITE)
    for script in ('H', 'D', 'G'):
        fin = data['recon'][script]['fin']
        non = data['recon'][script]['nonfin']
        before = data['recon_before'][script]
        order = [item[('ord', script)] for item in tables if ('ord', script) in item and ('was', script) not in item and set(item[('ord', script)]) == finite]
        bare = [item[('ord', script)] for item in tables if ('ord', script) in item and ('was', script) not in item and set(item[('ord', script)]) == nonfinite]
        was_fin = [item for item in tables if ('was', script) in item and set(item[('was', script)]) == finite and set(item.get(('ord', script), {})) == finite]
        was_non = [item for item in tables if ('was', script) in item and set(item[('was', script)]) == nonfinite and set(item.get(('ord', script), {})) == nonfinite]
        if len(order) != 1 or sum(order[0].values()) != fin:
            fail(errors, 'order.html', f'{script} order rows sum to {sum(order[0].values()) if len(order) == 1 else None}, finite count is {fin}')
        if len(bare) != 1 or sum(bare[0].values()) != non:
            fail(errors, 'order.html', f'{script} non-finite rows are not a table of their own')
        if len(was_fin) != 1 or sum(was_fin[0][('was', script)].values()) != before['fin'] or sum(was_fin[0][('ord', script)].values()) != fin:
            fail(errors, 'order.html', f'{script} before/after finite rows do not sum to the finite count')
        if len(was_non) != 1 or sum(was_non[0][('was', script)].values()) != before['nonfin'] or sum(was_non[0][('ord', script)].values()) != non:
            fail(errors, 'order.html', f'{script} before/after non-finite rows do not sum to the non-finite count')


def check_order(errors):
    """Every order count on /order matches a fresh count of the interlinear."""
    import order_counts as OC
    path = SITE / 'order.html'
    if not path.exists():
        fail(errors, 'order.html', 'page is missing')
        return
    page = path.read_text(encoding='utf8')
    data = OC.compute()
    expect = {}
    for script in ('H', 'D', 'G'):
        for name, number in data['counts'][script].items():
            expect[f'ord-{script}-{name}'] = number
            expect[f'ord-{script}-{name}-rest'] = data['rest'][script][name]
        for key in ('dat_after', 'dat_before', 'adv_after', 'adv_before'):
            expect[f'{key}-{script}'] = data['extra'][script][key]
    for script in ('H', 'D', 'G'):
        for name, number in data['before'][script].items():
            expect[f'was-{script}-{name}'] = number
    bag = {}
    for row in data['rows']:
        if row['pattern'] != 'V':
            continue
        bag.setdefault(row['section'], {'H': 0, 'D': 0, 'G': 0})
        bag[row['section']][row['script']] += 1
    for sec, cell in bag.items():
        for script, number in cell.items():
            expect[f'only-{sec}-{script}'] = number
    for script, cell in data['recon'].items():
        expect[f'fin-{script}'] = cell['fin']
        expect[f'nonfin-{script}'] = cell['nonfin']
        expect[f'all-{script}'] = cell['all']
    give = OC.give_clauses()
    give_counts = {script: Counter() for script in ('H', 'D', 'G')}
    for row in give:
        give_counts[row['script']][row['order']] += 1
    for script in ('H', 'D', 'G'):
        for order in OC.GIVE_ORDERS:
            expect[f'gv-{script}-{order}'] = give_counts[script][order]
    prons = OC.pronoun_places()
    pron_counts = {script: {role: {place: 0 for place in OC.PRON_PLACES} for role in OC.PRON_ROLES} for script in ('H', 'D', 'G')}
    for row in prons:
        pron_counts[row['script']][row['role']][row['place']] += 1
    for script in ('H', 'D', 'G'):
        for role in OC.PRON_ROLES:
            for place in OC.PRON_PLACES:
                expect[f'prn-{script}-{role}-{place}'] = pron_counts[script][role][place]
    dat_after = [row for row in prons if row['role'] == 'dat' and row['place'] == 'after']
    expect['gv-dat-after'] = len(dat_after)
    import page_frames as PF
    give_kind = Counter(row[3] for row in PF.give_uses())
    for key in ('transfer', 'cause', 'open'):
        expect[f'gkind-{key}'] = give_kind[key]
    found = {}
    for key, value in re.findall(r'data-k="([^"]+)">(\d+)<', page):
        found.setdefault(key, set()).add(int(value))
    for key, value in expect.items():
        if found.get(key) != {value}:
            fail(errors, 'order.html', f'{key} is {found.get(key)}, count is {value}')
    for key in found:
        if key not in expect:
            fail(errors, 'order.html', f'extra count {key}')
    recon = data['recon']
    for script in ('H', 'D', 'G'):
        cell = recon[script]
        if cell['fin'] + cell['nonfin'] != cell['all']:
            fail(errors, 'order.html', f'{script} finite {cell["fin"]} plus non-finite {cell["nonfin"]} is not the clause total {cell["all"]}')
        shown = [found.get(f'{key}-{script}') for key in ('fin', 'nonfin', 'all')]
        if any(item is None or len(item) != 1 for item in shown):
            fail(errors, 'order.html', f'{script} reconciliation is missing')
            continue
        numbers = [next(iter(item)) for item in shown]
        if numbers[0] + numbers[1] != numbers[2]:
            fail(errors, 'order.html', f'{script} reconciliation on the page does not sum')
        order_sum = _sum_rows(found, 'ord', script, OC.FINITE)
        non_sum = _sum_rows(found, 'ord', script, OC.NONFINITE)
        if order_sum != cell['fin']:
            fail(errors, 'order.html', f'{script} order rows sum to {order_sum}, finite count is {cell["fin"]}')
        if non_sum != cell['nonfin']:
            fail(errors, 'order.html', f'{script} non-finite rows sum to {non_sum}, non-finite count is {cell["nonfin"]}')
        if order_sum + non_sum != cell['all']:
            fail(errors, 'order.html', f'{script} clause is in more than one row')
        before = data['recon_before'][script]
        was_sum = _sum_rows(found, 'was', script, OC.FINITE)
        was_non = _sum_rows(found, 'was', script, OC.NONFINITE)
        if was_sum != before['fin']:
            fail(errors, 'order.html', f'{script} before rows sum to {was_sum}, finite count is {before["fin"]}')
        if was_non != before['nonfin']:
            fail(errors, 'order.html', f'{script} before non-finite rows sum to {was_non}, non-finite count is {before["nonfin"]}')
        if was_sum + was_non != before['all']:
            fail(errors, 'order.html', f'{script} before column counts a clause in more than one row')
    _check_order_tables(errors, page, data)
    if give_kind['transfer'] != 12 or give_kind['cause'] != 18:
        fail(errors, 'order.html', f"frame giving is transfer {give_kind['transfer']}, causation {give_kind['cause']}")
    for script in ('H', 'D', 'G'):
        order_sum = _sum_rows(found, 'gv', script, OC.GIVE_ORDERS)
        total = sum(give_counts[script].values())
        if order_sum != total:
            fail(errors, 'order.html', f'{script} theme and recipient rows sum to {order_sum}, give clauses are {total}')
        for role in OC.PRON_ROLES:
            got = 0
            for place in OC.PRON_PLACES:
                cell = found.get(f'prn-{script}-{role}-{place}')
                if cell is None or len(cell) != 1:
                    fail(errors, 'order.html', f'{script} {role} {place} pronoun count is missing')
                    got = None
                    break
                got += next(iter(cell))
            if got is not None and got != sum(pron_counts[script][role].values()):
                fail(errors, 'order.html', f'{script} {role} pronoun rows sum to {got}')
    rt = [row for row in give if row['order'] == 'RT']
    rt_key = {(row['section'], row['script'], row['verb']) for row in rt}
    if not rt or any((row['section'], row['script'], row['verb']) in rt_key for row in dat_after):
        fail(errors, 'order.html', 'a recipient-then-theme clause is a dative pronoun after a noun')
    if any((row['recip'] not in ('n',) and 'αὐτ' not in row['recip'] and 'αὑτ' not in row['recip']) or not row['theme'] for row in rt):
        fail(errors, 'order.html', 'a recipient-then-theme clause is not a pronoun before a noun')
    if '代名詞の位置と揃う' not in page or 'follows the place of the pronoun' not in page:
        fail(errors, 'order.html', 'the giving section does not say the recipient-first order follows pronoun placement')
    if 'HYPOTHESIS' not in page:
        fail(errors, 'order.html', 'pronoun placement is not marked HYPOTHESIS')
    demotic_sv = [row for row in data['rows'] if row['script'] == 'D' and row['pattern'] == 'SV']
    if demotic_sv:
        fail(errors, 'order.html', 'a Demotic subject-then-verb clause remains')
    conjunctive = [row for row in data['rows'] if row['pattern'] == 'cnj']
    if len(conjunctive) != 1 or conjunctive[0]['section'] != 'section-45' or conjunctive[0]['verb'] != 'ḫpr' or conjunctive[0]['subj'] != 'sḫnt':
        fail(errors, 'order.html', 'the Demotic conjunctive is not §45 ḫpr sḫnt')
    if 'sentence level' in page.lower():
        fail(errors, 'order.html', 'contains "sentence level"')


def check_calque(errors):
    """The calque counts match a fresh reading of the alignments, and the sums add up."""
    import calque as CQ
    path = SITE / 'calque.html'
    if not path.exists():
        fail(errors, 'calque.html', 'page is missing')
        return
    page = path.read_text(encoding='utf8')
    data = CQ.compute()
    expect = {}
    for tier in ('raw', 'narrow', 'wide'):
        got = data[tier]['totals']
        for key in ('word_same_D', 'word_depart_D', 'word_same_G', 'word_depart_G'):
            expect[f'cal-{tier}-{key}'] = got[key]
    wide = data['wide']['totals']
    for kind in CQ.KINDS:
        expect[f'cal-wide-sec_word_{kind}'] = wide[f'sec_word_{kind}']
        expect[f'cal-wide-sec_phrase_{kind}'] = wide[f'sec_phrase_{kind}']
    for kind, cell in wide['by_kind'].items():
        expect[f'cal-wide-links-{kind}'] = wide['links'].get(kind, 0)
        expect[f'cal-wide-kind-{kind}-ds'] = cell['same_D']
        expect[f'cal-wide-kind-{kind}-dd'] = cell['depart_D']
        expect[f'cal-wide-kind-{kind}-gs'] = cell['same_G']
        expect[f'cal-wide-kind-{kind}-gd'] = cell['depart_G']
    for row in data['wide']['sections']:
        if row['word_kind'] is None and row['phrase_kind'] is None:
            continue
        sec = row['section']
        expect[f'cal-wide-{sec}-ds'] = row['word']['D']['same']
        expect[f'cal-wide-{sec}-dd'] = row['word']['D']['depart']
        expect[f'cal-wide-{sec}-gs'] = row['word']['G']['same']
        expect[f'cal-wide-{sec}-gd'] = row['word']['G']['depart']
    found = {}
    for key, value in re.findall(r'data-k="([^"]+)">(\d+)<', page):
        found.setdefault(key, set()).add(int(value))
    for key, value in expect.items():
        if found.get(key) != {value}:
            fail(errors, 'calque.html', f'{key} is {found.get(key)}, count is {value}')
    for key in found:
        if key not in expect:
            fail(errors, 'calque.html', f'extra count {key}')
    for tier in ('raw', 'narrow', 'wide'):
        block = data[tier]
        totals = block['totals']
        if totals['word_same_D'] + totals['word_depart_D'] != sum(1 for pair in block['pairs'] if pair['d']):
            fail(errors, 'calque.html', f'{tier} word pairs do not sum to the Demotic comparisons')
        greek_pairs = [pair for pair in block['pairs'] if pair['g'] is not None]
        if totals['word_same_G'] != sum(pair['g'] for pair in greek_pairs) or totals['word_depart_G'] != sum(pair['g'] is False for pair in greek_pairs):
            fail(errors, 'calque.html', f'{tier} Greek word pairs do not sum')
        kind_pairs = sum(cell['pairs'] for cell in totals['by_kind'].values())
        if kind_pairs != len(block['pairs']):
            fail(errors, 'calque.html', f'{tier} pairs by kind do not sum to the total')
    if data['narrow']['departures']:
        fail(errors, 'calque.html', 'a suffix mis-pairing is still counted as a reversal')
    if {row['section'] for row in data['wide']['departures']} != {'section-53'}:
        fail(errors, 'calque.html', 'the wide Demotic departure is not §53')
    if {row['section'] for row in data['raw']['departures']} != {'section-26', 'section-47'}:
        fail(errors, 'calque.html', 'the uncorrected reversals are not §26 and §47')
    if 'HYPOTHESIS' not in page:
        fail(errors, 'calque.html', 'composition order is not marked HYPOTHESIS')
    if 'sentence level' in page.lower():
        fail(errors, 'calque.html', 'contains "sentence level"')


def check_licence(errors):
    html = (SITE / 'licences.html').read_text(encoding='utf8')
    if '監査' not in html or 'Audit' not in html:
        fail(errors, 'licences.html', 'audit note is missing')
    if '2026-12-02' not in html and '2026年12月2日' not in html:
        fail(errors, 'licences.html', 'audit note has no date')
    if '不一致はなかった' not in html and 'no mismatch' not in html:
        fail(errors, 'licences.html', 'audit note does not state the result')


def check_links(errors):
    """Every internal href points at a page that exists, and at an id when it has a fragment."""
    pages = list(SITE.rglob('*.html'))
    ids = {}
    for path in pages:
        text = path.read_text(encoding='utf8')
        ids[path.resolve()] = set(re.findall(r'\sid="([^"]+)"', text))
    for path in pages:
        text = path.read_text(encoding='utf8')
        for href in re.findall(r'href="([^"]*)"', text):
            if not href or href.startswith(('http://', 'https://', 'mailto:')):
                continue
            url, _, frag = href.partition('#')
            if not url:
                target = path.resolve()
            else:
                base = SITE if url.startswith('/') else path.parent
                rel = url[1:] if url.startswith('/') else url
                if rel == '' or rel.endswith('/'):
                    target = (base / rel / 'index.html').resolve()
                else:
                    candidate = (base / rel).resolve()
                    target = candidate if candidate.suffix else Path(str(candidate) + '.html')
            if not target.is_file():
                fail(errors, path.name, f'link {href} does not resolve')
                continue
            if frag and frag not in ids.get(target, ()):
                fail(errors, path.name, f'link {href} has no id {frag}')


def check_tense(errors):
    """The tense counts match a fresh reading, and a semantic reading stays in the Parallel box."""
    import tense as TN
    path = SITE / 'tense.html'
    if not path.exists():
        fail(errors, 'tense.html', 'page is missing')
        return
    page = path.read_text(encoding='utf8')
    data = TN.compute()
    exp = TN.expect(data)
    found = {}
    for key, value in re.findall(r'data-k="([^"]+)">(\d+)<', page):
        found.setdefault(key, set()).add(int(value))
    for key, value in exp.items():
        if found.get(key) != {value}:
            fail(errors, 'tense.html', f'{key} is {found.get(key)}, count is {value}')
    for key in found:
        if key not in exp:
            fail(errors, 'tense.html', f'extra count {key}')
    h_tokens = sum(len(row['H']) for row in data['sections'])
    d_tokens = sum(len(row['D']) for row in data['sections'])
    g_tokens = sum(1 for row in data['sections'] for verb in row['G'] if verb['stem'])
    if sum(exp[f'h-{label}'] for label in TN.H_FORMS) != h_tokens:
        fail(errors, 'tense.html', 'hieroglyphic forms do not sum to the verbs')
    if sum(exp[f'd-{label}'] for label in TN.D_FORMS) != d_tokens:
        fail(errors, 'tense.html', 'Demotic forms do not sum to the verbs')
    if sum(exp[f'g-{stem}'] for stem in TN.G_STEMS) != g_tokens:
        fail(errors, 'tense.html', 'Greek stems do not sum to the verbs that have a stem')
    if exp['one-h-inf-prs'] + exp['one-h-sdmf-aor'] != exp['one-h']:
        fail(errors, 'tense.html', 'the one-form hieroglyphic sections are not the stated pairs')
    if exp['one-d-pf-aor'] + exp['one-d-cnj-prs'] + exp['one-d-cnj-aor'] + exp['one-d-un-aor'] + exp['one-d-sdmf-aor'] != exp['one-d']:
        fail(errors, 'tense.html', 'the one-form Demotic sections are not the stated pairs')
    identified = exp['d-sdmf'] + exp['d-infprep'] + exp['d-rel'] + exp['d-circ']
    if exp['d-unmarked'] + identified != exp['d-bare']:
        fail(errors, 'tense.html', 'the verbs with no tense in the gloss were not all kept or identified')
    if exp['d-perfect'] + identified + exp['d-unmarked'] + exp['peri'] + exp['d-noun'] != exp['d-was']:
        fail(errors, 'tense.html', 'the old Demotic perfect does not split into the new forms')
    if exp['vp-h'] + exp['vp-d'] != exp['vp']:
        fail(errors, 'tense.html', 'verb pairs do not sum')
    vp_n = sum(value for key, value in exp.items() if key.startswith(('vh-', 'vd-')))
    if vp_n != exp['vp']:
        fail(errors, 'tense.html', 'verb-level cells do not sum to the pairs')
    if '共起' not in page or 'co-occurrence' not in page:
        fail(errors, 'tense.html', 'the section crosstab is not labelled as co-occurrence')
    verb_at = page.find('動詞と動詞')
    co_at = page.find('共起')
    if verb_at < 0 or co_at < 0 or verb_at > co_at:
        fail(errors, 'tense.html', 'the verb-level table is not above the co-occurrence crosstab')
    for label in TN.H_FORMS:
        for stem in TN.G_STEMS:
            for sec in data['cross']['H'][label][stem]:
                if f'href="/read/{sec}#interlinear"' not in page:
                    fail(errors, 'tense.html', f'{sec} is in a cell but not linked')
    outside = re.sub(r'<div class="flag spec">.*?</div>', ' ', page, flags=re.S)
    for word in ('Vendler', 'ヴェンドラー', '事象構造', 'event structure', 'aspectual'):
        if word.lower() in outside.lower():
            fail(errors, 'tense.html', f'{word} is outside the Parallel box')
    if 'HYPOTHESIS' not in page:
        fail(errors, 'tense.html', 'Allen on the Ptolemaic text is not marked HYPOTHESIS')
    if '並行（グラントの承認待ち）' not in page or 'Parallel (for Grant to approve)' not in page:
        fail(errors, 'tense.html', 'the Parallel box is missing')
    if 'sentence level' in page.lower():
        fail(errors, 'tense.html', 'contains "sentence level"')
    if exp['d-fp'] != 0 or exp['second'] != 1 or exp['one-h-sdmf-aor'] != 0:
        fail(errors, 'tense.html', 'the First Present, the second tense, or the sḏm.f/aorist pair moved')


def check_suffix_hosts(dem, errors):
    """A form-matched suffix is drawn or listed only when both hosts give it the same role."""
    import suffix_role as SR
    rep = SR.report()
    if rep['before'] != dem['counts']['formMatchedPairs']:
        fail(errors, 'suffix', 'the citation-form total is not formMatchedPairs')
    if rep['after'] != rep['before'] - rep['dropped'] or rep['dropped'] != len(rep['unlike']):
        fail(errors, 'suffix', 'kept pairs are not the citation-form total minus unlike suffixes')
    if any(row['hieroglyphic'] == row['demotic'] for row in rep['unlike']):
        fail(errors, 'suffix', 'a kept-role suffix is listed as unlike')
    unlike = {(row['section'], row['form']) for row in rep['unlike']}
    listed = set()
    for path in (SITE / 'read').glob('*.html'):
        sec = section_of(path)
        if not sec:
            continue
        html = path.read_text(encoding='utf8')
        cell = rep['per'].get(sec, {'before': 0, 'after': 0})
        if cell['before'] != cell['after']:
            if html.count(f'data-k="form-sec-before">{cell["before"]}<') < 2:
                fail(errors, path.name, 'the before count of form-matched pairs is missing')
            if html.count(f'data-k="form-sec-after">{cell["after"]}<') < 2:
                fail(errors, path.name, 'the after count of form-matched pairs is missing')
        elif 'form-sec-before' in html:
            fail(errors, path.name, 'a before/after note is on a section whose count did not change')
        for m in re.finditer(r'<li>(.*?)</li>', html, re.S):
            item = unescape(re.sub(r'<[^>]+>', '', m.group(1)))
            parts = [p.strip() for p in item.split('·')]
            if 'form-matched' not in item or len(parts) < 3:
                continue
            pair = (parts[-2], parts[-1])
            listed.add((sec, pair))
            hit = next((p for p in dem['formMatched']
                        if p['section'] == sec and p['hieroglyphic']['lemma'] == pair[0]
                        and p['demotic']['lemma'] == pair[1]), None)
            if hit and (sec, hit['form']) in unlike:
                fail(errors, path.name, f'unlike suffix {hit["form"]} is still listed')
    for row in rep['unlike']:
        hit = next((p for p in dem['formMatched'] if p['section'] == row['section'] and p['form'] == row['form']), None)
        if hit and (row['section'], (hit['hieroglyphic']['lemma'], hit['demotic']['lemma'])) in listed:
            fail(errors, row['section'], 'an unlike suffix is still in the lemma list')
    for name in ('read/index.html', 'hieroglyphs/rosetta.html'):
        page = (SITE / name).read_text(encoding='utf8')
        if page.count(f'data-k="form-before">{rep["before"]}<') < 2:
            fail(errors, name, 'the form-matched before count is missing')
        if page.count(f'data-k="form-after">{rep["after"]}<') < 2:
            fail(errors, name, 'the form-matched after count is missing')
    home = (SITE / 'read/index.html').read_text(encoding='utf8')
    for tr in re.findall(r'<tr>(.*?)</tr>', home, re.S):
        sec_m = re.search(r'href="/read/([^"]+)"', tr)
        num = re.search(r'form-matched (\d+)', tr)
        if not sec_m or not num:
            continue
        after = rep['per'].get(sec_m.group(1), {}).get('after', 0)
        if int(num.group(1)) != after:
            fail(errors, 'read/index.html', f'{sec_m.group(1)} form-matched {num.group(1)} is not {after}')
    ros = (SITE / 'hieroglyphs/rosetta.html').read_text(encoding='utf8')
    shown = {}
    for sec, body in re.findall(r'<tr data-sec="([^"]+)">(.*?)</tr>', ros, re.S):
        num = re.search(r'class="num">(\d+)', body)
        if num:
            shown[sec] = int(num.group(1))
    for sec, cell in rep['per'].items():
        if shown.get(sec) != cell['after']:
            fail(errors, 'rosetta.html', f'{sec} table is {shown.get(sec)}, kept pairs are {cell["after"]}')
    if sum(cell['after'] for cell in rep['per'].values()) != rep['after']:
        fail(errors, 'rosetta.html', 'the section counts do not sum to the kept total')


def check_shells(errors):
    """The shell-map page matches a fresh computation, states its counts, and publishes no RSO word data."""
    import operator_shells as OS
    import page_shells as PS
    import html as _h
    fresh = OS.compute()
    saved = json.loads((ROOT / 'data' / 'operator-shells.json').read_text(encoding='utf8'))
    if json.loads(json.dumps(fresh, ensure_ascii=False)) != saved:
        fail(errors, 'shells.html', 'data/operator-shells.json is stale; run python3 tools/operator_shells.py')
    page = (SITE / 'shell-maps.html').read_text(encoding='utf8')
    rows, trans_q, flag_q, multi, mapped, held, singles = PS.counts()
    n_fig = len(re.findall(r'<figure class="shell-card[^"]*" id="q', page))
    if n_fig != len(mapped):
        fail(errors, 'shell-maps.html', f'{n_fig} quadrat figures, expected {len(mapped)}')
    if len(re.findall(r'<figure class="shell-card[^"]*" id="t', page)) != 15:
        fail(errors, 'shell-maps.html', 'expected 15 transposition figures')
    edge = page[page.find('<section id="edge">'):]
    if len(re.findall(r'<article class="edge-card[^"]*" id="e\d+"', edge)) != 15:
        fail(errors, 'shell-maps.html', 'expected 15 side-by-side cards in #edge')
    c = saved['control']['all']
    for needle in (f'{100 * c["shufOK_nonid"] / c["shufN_nonid"]:.1f}%', f'{100 * c["reversed"] / c["quadrats"]:.1f}%',
                   f'{c["onlyReal"]}/{c["quadrats"]}', 'true by construction', 'Parallel (for Grant to approve)', 'CC BY-SA 4.0'):
        if needle not in page and needle not in (SITE / 'hieroglyphs' / 'sources.html').read_text(encoding='utf8'):
            fail(errors, 'shell-maps.html', f'page does not state: {needle}')
    front = (SITE / 'index.html').read_text(encoding='utf8')
    for needle in (f'{100 * c["shufOK_nonid"] / c["shufN_nonid"]:.1f}%', '225/225', '>15<', '31 / 45'):
        if needle not in front:
            fail(errors, 'index.html', f'front door does not state: {needle}')
    qpages = sorted((SITE / 'quadrat').glob('*.html'))
    if len(qpages) != len(multi):
        fail(errors, 'quadrat/', f'{len(qpages)} quadrat pages, expected {len(multi)}')
    # licensing on every public shell, atlas and quadrat page: TEI only, no RSO word data
    align = json.loads((ROOT / 'data' / 'rosetta' / 'alignment.json').read_text(encoding='utf8'))
    spells = {(w.get('spelling') or '').strip() for u in align['units'] for w in u['hieroglyphic']['words']}
    spells = {sp for sp in spells if '–' in sp and len(sp) >= 5}
    for f in [SITE / 'shell-maps.html', SITE / 'index.html', SITE / 'method.html'] + qpages:
        pg = f.read_text(encoding='utf8'); name = str(f.relative_to(SITE))
        text = _h.unescape(re.sub(r'<[^>]+>', ' ', pg))
        if 'sentence level' in pg.lower():
            fail(errors, name, 'says "sentence level"')
        for sp in spells:
            if sp in text:
                fail(errors, name, f'RSO spelling on the page: {sp}')
        if 'tla-lemmas' in pg:
            fail(errors, name, 'mentions tla-lemmas')
        if f.parent.name == 'quadrat' and 'CC BY-SA 4.0' not in pg:
            fail(errors, name, 'no CC BY-SA 4.0 credit')
    for k in ('spelling', 'translit', 'gloss', 'tlaWn'):
        if f'"{k}"' in json.dumps(saved, ensure_ascii=False):
            fail(errors, 'operator-shells.json', f'RSO field {k} in the public data')
    for name in ('_redirects',):
        red = (SITE / name).read_text(encoding='utf8')
        if '/hieroglyphs/shells /shell-maps 301' not in red:
            fail(errors, name, 'no redirect /hieroglyphs/shells -> /shell-maps')


def _tree(n):
    if n[0] == 'N':
        return ('N', n[1], [_tree(k) for k in n[2]])
    if n[0] == 'X':
        return ('X', n[1], _tree(n[2]))
    return tuple(n)


def audit_arity(errors):
    """Port of the kanji audit_arity: strict XP/X′/X⁰ shells with one operator per shell, ternary chains as
    double shells, raised heads paired with traces, leaf count = sign count; on the data and on every svg.lsv."""
    import hiero_shell_svg as HS
    saved = json.loads((ROOT / 'data' / 'operator-shells.json').read_text(encoding='utf8'))
    for r in saved['rows']:
        if r.get('struct'):
            for i in HS.audit(_tree(r['struct']), r['n']):
                fail(errors, 'operator-shells.json', f'quadrat {r["quad"]}: {i}')
    for t in saved['transpositions']:
        for i in HS.audit(_tree(t['writtenStruct']), len(t['codes'])) + HS.audit(_tree(t['candidate'])):
            fail(errors, 'operator-shells.json', f'{t["label"]}: {i}')
    hexre = re.compile(r'(?:fill|stroke|color|stop-color)\s*[:=]\s*"?\s*#[0-9a-fA-F]{3,8}')
    n_svg = n_pages = 0
    for f in sorted(SITE.rglob('*.html')):
        pg = f.read_text(encoding='utf8'); name = str(f.relative_to(SITE))
        svgs = re.findall(r'<svg class="lsv[^"]*"[^>]*>.*?</svg>', pg, flags=re.S)
        if not svgs:
            continue
        n_pages += 1
        for sv in svgs:
            n_svg += 1
            if hexre.search(sv) or 'style="--h' in sv:
                fail(errors, name, 'unthemed colour inside svg.lsv')
            m = re.search(r'data-shell="([^"]*)" data-n="(\d+)"', sv)
            if not m:
                continue
            br = html.unescape(m.group(1))
            toks = re.findall(r'⟨[^⟩]*⟩|[^\s\[\]]+', br)
            leaves_ = [t for t in toks if not t.startswith('⟨') and not t[0] in HS.IDC and t != 'CARTOUCHE' and not t.endswith(('P', '′'))]
            leaves_ = [t for t in leaves_ if not re.match(r'^[⿰-⿻]', t)]
            if len(leaves_) != int(m.group(2)) and 'ᵢ' not in br.replace('⁰ᵢ', ''):
                fail(errors, name, f'leaf count {len(leaves_)} != sign count {m.group(2)} in {br[:60]}')
            for x in set(re.findall(r'(⿰|⿱|⿲|⿳|⿴|⿵|⿶|⿷|⿸|⿹|⿺|⿻|⿼|⿽)⁰ᵢ', br)):
                if f'⟨{x}⁰ᵢ⟩' not in br:
                    fail(errors, name, f'raised head {x}⁰ᵢ without a trace')
            if 'ᵢ⟩' in br.replace('⁰ᵢ⟩', '') and not re.search(r'[^⁰⟨]ᵢ[\s\]]', br):
                fail(errors, name, 'trace without a landing copy')
        for k in ('"spelling"', '"translit"', '"tlaWn"'):
            if k in ''.join(svgs):
                fail(errors, name, f'RSO field {k} inside a figure')
    print(f'audit_arity: {n_svg} themed shell/role figures on {n_pages} pages')


def check_folding(errors):
    """The folding page's counts match a fresh computation and the page says them."""
    import folding as FD
    fresh = FD.compute()
    saved = json.loads((ROOT / 'data' / 'folding.json').read_text(encoding='utf8'))
    if fresh['cases'] != saved['cases'] or fresh['crossing'] != saved['crossing']:
        fail(errors, 'folding.html', 'data/folding.json is stale; run python3 tools/folding.py')
    page = (SITE / 'hieroglyphs' / 'folding.html').read_text(encoding='utf8')
    en = ja_en(page)[1]
    cases, cr = fresh['cases'], fresh['crossing']
    rd = sum(1 for x in cr if x['readable'])
    nh = sum(1 for c in cases if c['kind'] == 'honorific')
    qc = fresh['quadratClasses']['readable']
    for needle in (
        f'{len(cases)} cases ({nh} honorific, {len(cases) - nh} graphic)',
        f'{rd} quadrats cross a word cut',
        f'{qc["crossing"]} of the {qc["oneWord"] + qc["partOfWord"] + qc["crossing"]} quadrats',
        f'That makes {len(cr)} in all',
    ):
        if needle not in en:
            fail(errors, 'folding.html', f'page does not state: {needle}')
    # the crossing count must agree with the layers page count
    if qc['crossing'] != rd:
        fail(errors, 'folding.html', 'readable crossing count differs from the quadrat classes')
    lay = LY.compute()
    if lay['two'] != qc['crossing'] or lay['one'] != qc['oneWord'] or lay['part'] != qc['partOfWord']:
        fail(errors, 'folding.html', 'quadrat classes differ from rosetta_layers')
    if len(cr) != len(page.split('<details>')[1].split('</table>')[0].split('<tr>')) - 2:
        fail(errors, 'folding.html', 'the full list of crossing quadrats has the wrong number of rows')
    # every transposition case is a word of the section
    ids = {w['id'] for u in align_units() for w in u['hieroglyphic']['words']}
    for c in cases:
        if not set(c['wordIds']) <= ids:
            fail(errors, 'folding.html', f'case {c["label"]} {c["sec"]} has an unknown word id')


def align_units():
    return json.loads((DATA / 'alignment.json').read_text(encoding='utf8'))['units']


def main():
    align, pilot, dem, grk = load()
    by_sec, all_forms, _ids = egy_index(align, pilot, dem, grk)
    dem_sec, dem_all = demotic_index(dem)
    corpus = ' '.join((s.get('text') or '') for s in grk['sections'])
    corpus += ' ' + ' '.join(ln['text'] for ln in grk['lines'])
    errors = []
    for path in page_list():
        html = path.read_text(encoding='utf8')
        where = path.name
        check_numbers(path, html, errors)
        check_labels(path, html, errors)
        check_hiero(path, html, by_sec, all_forms, dem_sec, dem_all, errors)
        check_pairs_and_scripts(path, html, dem, grk, errors)
        check_greek_quotes(path, html, grk, corpus, errors)
        check_greek_glosses(path, html, grk, errors)
        check_demotic_glosses(path, html, dem, errors)
    check_counts('', align, dem, grk, errors)
    check_demotic_counts(errors)
    check_frames(align, dem, grk, errors)
    check_causatives(align, dem, grk, errors)
    check_voice(align, dem, grk, errors)
    check_findings(errors)
    check_interlinear(errors)
    check_order(errors)
    check_folding(errors)
    check_shells(errors)
    audit_arity(errors)
    check_calque(errors)
    check_tense(errors)
    check_suffix_hosts(dem, errors)
    check_licence(errors)
    check_links(errors)
    if errors:
        print(f'{len(errors)} mismatch(es):')
        for e in errors:
            print(' -', e)
        return 1
    print(f'audit passed: {len(page_list())} pages, no mismatch (2026-12-02)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
