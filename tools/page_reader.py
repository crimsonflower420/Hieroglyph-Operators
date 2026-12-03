"""One page per RSO section: three scripts, and the writing layer beside the word.

Layer A is the TLA edition layout, and only where one edition word in the
section has the same transliteration. It is not the stone. Layer B is the
function-tree pilot and stays HYPOTHESIS. Where a Demotic sentence is placed,
the Demotic word line, phrase note and clause note are written from that
sentence. Simpson is paraphrased for that Demotic spelling.
"""
import html
import json
import re
import unicodedata
from pathlib import Path

import quadrat_word_align as QW
import running_layout as RL

ROOT = Path(__file__).resolve().parent.parent

# Title from the Griffith Institute’s own list (griffith.ox.ac.uk/gri/5simpson.html, 1996).
# Place and publisher from the library imprint (BYU MARC 260: Oxford : Griffith Institute, 1996).
# That catalog’s title line misspells “sacerdoral”; the publisher’s page spells “Sacerdotal”.
SIMPSON = ('R. S. Simpson, <cite>Demotic Grammar in the Ptolemaic Sacerdotal Decrees</cite> '
           '(Oxford: Griffith Institute, 1996)')


def _label(sec):
    return '§' + sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')


def _norm(s):
    s = (s or '').lower()
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c))
    return re.sub(r'[^0-9a-zꜣꜥḥḫẖšṯḏj]+', '', s)


def _glyphs(codes, bi):
    out = []
    for c in codes:
        ch = QW.gardiner_to_char(c) or ''
        if ch:
            out.append(f'<span class="h" title="{html.escape(c)}">{ch}</span>')
        else:
            out.append('<span class="mono">' + html.escape(c) + '</span> '
                       + bi('符号点なし', 'no code point'))
    return ' '.join(out)


def _b_svg(bracket):
    tree, signs = RL.parse_b(bracket)
    for s in signs:
        s['glyph'] = QW.gardiner_to_char(s['code']) or ''
        s['head'] = False
    return RL.draw(tree, signs, 'B', bracket)


def _a_svg(expr):
    tree, signs = RL.parse_layout_expr(expr)
    return RL.draw(tree, signs, 'A', expr)


def _load():
    align = json.load(open(ROOT / 'data/rosetta/alignment.json', encoding='utf8'))
    pilot = json.load(open(ROOT / 'data/rosetta/pilot-mdc.json', encoding='utf8'))
    layer = json.load(open(ROOT / 'data/rosetta/layer-a.json', encoding='utf8'))
    tmap = json.load(open(ROOT / 'data/rosetta/tla-map.json', encoding='utf8'))
    dem = json.load(open(ROOT / 'data/rosetta/demotic-map.json', encoding='utf8'))
    grk = json.load(open(ROOT / 'data/rosetta/greek-map.json', encoding='utf8'))
    return align, pilot, layer, tmap, dem, grk


def _edition_layouts(layer, tmap):
    """section -> norm transliteration -> list of layout expressions."""
    sent_sec = {}
    sent_tr = {}
    for sent in tmap['sentences']:
        sent_sec[sent['sentenceId']] = sent.get('sections') or []
        words = []
        for w in sent.get('words') or []:
            tla = w.get('tla')
            if isinstance(tla, list):
                tla = tla[0] if tla else None
            if isinstance(tla, dict):
                words.append(tla.get('translit') or '')
        sent_tr[sent['sentenceId']] = words
    by = {}
    for w in layer.get('words') or []:
        if w.get('kind') != 'word' or not w.get('encoded'):
            continue
        secs = sent_sec.get(w.get('sentenceId')) or []
        forms = sent_tr.get(w.get('sentenceId')) or []
        pos = w.get('pos')
        tr = forms[pos] if isinstance(pos, int) and pos < len(forms) else ''
        key = _norm(tr)
        if not key:
            continue
        for sec in secs:
            by.setdefault(sec, {}).setdefault(key, []).append(w['encoded'])
    return by


def section_pages(bi):
    align, pilot, layer, tmap, dem, grk = _load()
    order = [u['rsoSection'] for u in align['units']]
    words = {}
    for w in pilot['wordsOut']:
        words.setdefault(w['section'], []).append(w)
    layouts = _edition_layouts(layer, tmap)
    dem_s = {}
    for s in dem['sentences']:
        dem_s.setdefault(s['locatedBesideSection'], []).append(s)
    grk_s = {s['section']: s for s in grk['sections']}
    form_by = {}
    for p in dem['formMatched']:
        form_by.setdefault(p['section'], []).append(p)
    name_by = {}
    for p in grk['nameMatched']:
        name_by.setdefault(p['section'], []).append(p)
    out = []
    for i, sec in enumerate(order):
        prev = order[i - 1] if i else None
        nxt = order[i + 1] if i + 1 < len(order) else None
        out.append((sec, _label(sec), _label(sec),
                    _body(bi, sec, prev, nxt, words.get(sec, []), layouts.get(sec, {}),
                          dem_s.get(sec, []), grk_s.get(sec), form_by.get(sec, []),
                          name_by.get(sec, []))))
    return out


def _body(bi, sec, prev, nxt, words, layouts, dem_sents, greek, forms, names):
    lab = _label(sec)
    nav = ''
    if prev:
        nav += f'<a href="/read/{prev}">{_label(prev)}</a> '
    nav += lab + ' '
    if nxt:
        nav += f'<a href="/read/{nxt}">{_label(nxt)}</a>'
    cards = ''
    for w in words:
        key = _norm(w.get('translit') or '')
        lay = layouts.get(key) or []
        if len(lay) == 1:
            try:
                a = '<div class="svgscroll">' + _a_svg(lay[0]) + '</div>'
                a += '<p class="meta">' + bi('層 A。TLA の版の配置であり、石ではない。',
                                            'Layer A. The TLA edition layout, not the stone.') + '</p>'
            except Exception:
                a = '<p class="meta"><b>OPEN</b></p>'
        else:
            a = '<p class="meta">' + bi('この語の方形の木は、版の転写と一意に揃わない。記号は並べるだけで、配置は作らない。',
                                        'This word’s quadrat tree does not line up with one edition transliteration. The signs are listed, and no layout is made.') + '</p>'
        bracket = (w.get('b') or {}).get('B') or ''
        roles = (w.get('b') or {}).get('roles') or []
        try:
            bsvg = '<div class="svgscroll">' + _b_svg(bracket) + '</div>' if bracket else ''
        except Exception:
            bsvg = ''
        role_txt = ' '.join(html.escape(r) for r in roles)
        import page_study as PS
        layers = PS.word_layers(bi, sec, w.get('id'))
        gloss = PS.word_gloss(w.get('id'))
        if layers:
            phrase_cell, clause_cell = layers
            phrase_cls = ''
        else:
            phrase_cell = bi('この節のページではまだ書かない。', 'Not written on this section page.')
            clause_cell = phrase_cell
            phrase_cls = ' class="meta"'
        cards += f'''<article class="word">
<p><b>{html.escape(w.get("translit") or "")}</b> <span class="mono">{html.escape("-".join(w.get("codes") or []))}</span></p>
<div class="layers4">
<div><h3>{bi("書く層", "Writing layer")}</h3><p class="signs">{_glyphs(w.get("codes") or [], bi)}</p>{a}{bsvg}</div>
<div><h3>{bi("語の層", "Word level")}</h3><p>{role_txt}</p>{gloss}<p class="meta">HYPOTHESIS</p></div>
<div><h3>{bi("句の層", "Phrase level")}</h3><p{phrase_cls}>{phrase_cell}</p></div>
<div><h3>{bi("clause の層", "Clause level")}</h3><p{phrase_cls}>{clause_cell}</p></div>
</div></article>'''
    dem_html = ''
    if dem_sents:
        for s in dem_sents:
            lemmas = ' '.join(html.escape(t.get('lemma') or '') for t in s.get('lemmatization') or [])
            dem_html += '<p class="mono">' + html.escape(s.get('transliteration') or '') + '</p>'
            dem_html += '<p class="meta">' + lemmas + '</p>'
        import demotic_pages as DP
        dem_html += DP.section_html(bi, sec, dem_sents)
    else:
        dem_html = '<p>' + bi('この節に置いたデモティックの文はない。', 'No Demotic sentence is placed on this section.') + '</p>'
    if greek and greek.get('text'):
        g_html = '<p class="mono">' + html.escape(greek['text']) + '</p>'
        g_html += '<p class="meta">' + bi(
            f"OGIS 90 の{greek.get('lineFrom')}–{greek.get('lineTo')}行。パブリックドメイン。",
            f"OGIS 90, lines {greek.get('lineFrom')}–{greek.get('lineTo')}. Public domain.") + '</p>'
        import greek_line as GL
        g_html += GL.section_html(bi, sec)
    else:
        g_html = '<p>' + bi('この節には、分かれたギリシア語の節がない。', 'This section has no Greek clause of its own.') + '</p>'
    import suffix_role as SR
    unlike = {(row['section'], row['form']) for row in SR.report()['unlike']}
    cell = SR.report()['per'].get(sec, {'before': len(forms), 'after': len(forms)})
    kept = [p for p in forms if (sec, p['form']) not in unlike]
    pairs = ''
    for p in kept:
        pairs += '<li>form-matched · HYPOTHESIS · ' + html.escape(p['hieroglyphic']['lemma']) + ' · ' + html.escape(p['demotic']['lemma']) + '</li>'
    for p in names:
        pairs += '<li>name-matched · HYPOTHESIS · ' + html.escape(p['greek']) + ' · ' + html.escape(p['hieroglyphic']['lemma']) + '</li>'
    if not pairs:
        pairs = '<li>' + bi('この節の form-matched と name-matched はない。', 'This section has no form-matched or name-matched pair.') + '</li>'
    pair_note = ''
    if cell['before'] != cell['after']:
        pair_note = '<p>' + bi(
            'この節の form-matched は、接尾の役割が違う組を外す前は <span data-k="form-sec-before">' + str(cell['before']) + '</span>、外したあとは <span data-k="form-sec-after">' + str(cell['after']) + '</span> である。線も一覧も、外したあとの組だけを使う。',
            'On this section there are <span data-k="form-sec-before">' + str(cell['before']) + '</span> form-matched pairs before unlike suffix roles are left out, and <span data-k="form-sec-after">' + str(cell['after']) + '</span> after. The lines and the list use only the pairs that remain.') + '</p>'
    import page_study as PS
    block = PS.reader_block(bi, sec)
    if block:
        phrase, clause, table, gloss = block
        if gloss == '':
            if '表は作らない' in (table or ''):
                analysis = ''
                lead = phrase
            else:
                analysis = ('\n<h2>' + bi('三つの文字', 'The three scripts') + '</h2>' + table
                            + '<p class="meta">' + bi(
                                '表は綴りに現れている事実だけである。' + SIMPSON + ' は言い換えである。この書はデモティックの文法である。ヒエログリフに当てることは HYPOTHESIS である。書物の頁は開いて確かめていない。',
                                'The table holds only what is written in the spelling. ' + SIMPSON + ' is paraphrased. The book is a grammar of Demotic. Applying it to the hieroglyphs is HYPOTHESIS. Pages inside the book were not checked.') + '</p>')
                lead = phrase
        else:
            analysis = ('\n<h2>' + bi('句の層', 'Phrase level') + '</h2><p>' + phrase + '</p>'
                        + '<h2>' + bi('clause の層', 'Clause level') + '</h2><p>' + clause + '</p>'
                        + gloss
                        + '<h2>' + bi('三つの文字', 'The three scripts') + '</h2>' + table
                        + '<p class="meta">' + bi(
                            '表は綴りに現れている事実だけである。Allen、Smyth、および ' + SIMPSON + ' は言い換えである。この書はデモティックの文法である。ヒエログリフに当てることは HYPOTHESIS である。書物の頁は開いて確かめていない。',
                            'The table holds only what is written in the spelling. Allen, Smyth, and ' + SIMPSON + ' are paraphrased. The book is a grammar of Demotic. Applying it to the hieroglyphs is HYPOTHESIS. Pages inside the book were not checked.') + '</p>')
            lead = bi(
                '三つの文字を並べる。この節では句の層と clause の層も書く。記号の並びは clause の順ではない。層 B は HYPOTHESIS である。',
                'The three scripts are set side by side. This section also writes the phrase level and the clause level. The order of the signs is not the order of a clause. Layer B is HYPOTHESIS.')
    else:
        analysis = ''
        lead = bi(
            '三つの文字を並べる。語の中では、書く層と語の層を並べる。句の層と clause の層は、このページでは書かない。記号の並びは clause の順ではない。層 B は HYPOTHESIS である。',
            'The three scripts are set side by side. Inside a word, the writing layer and the word level sit side by side. Phrase level and clause level are not written on this page. The order of the signs is not the order of a clause. Layer B is HYPOTHESIS.')
    import interlinear as IL
    inter = IL.html_for(bi, sec)
    if inter:
        inter = '\n' + inter
    return f'''
<p class="meta">{nav}</p>
<h1>{lab}</h1>
<p>{lead}</p>{analysis}{inter}
<h2>{bi("ヒエログリフ", "Hieroglyphic")}</h2>
<p class="meta">{bi(
 "転写と符号は、機能の木の試し（RSO の語分け、TLA の符号で直した同一性）から取る。RSO のグロスは載せない。層 A は、同じ転写が節の中で一つだけ版にあるときだけ描く。それは版の配置であり、石ではない。",
 "Transliteration and codes come from the function-tree pilot (RSO word division, sign identity adjusted from the TLA codes). The RSO glosses are not given. Layer A is drawn only when one edition word in the section has the same transliteration. That layout is the edition’s, not the stone’s.")}</p>
{cards}
<h2>{bi("デモティック", "Demotic")}</h2>
<p class="meta">{bi(
 "TLA Demotic v18（CC BY-SA 4.0、Daniel A. Werning / BBAW）。ドイツ語訳は載せない。",
 "TLA Demotic v18 (CC BY-SA 4.0, Daniel A. Werning / BBAW). The German translation is not given.")}</p>
{dem_html}
<h2>{bi("ギリシア語", "Greek")}</h2>
{g_html}
<h2>{bi("見出しの対応", "Lemma pairs")}</h2>
{pair_note}<ul>{pairs}</ul>
'''
