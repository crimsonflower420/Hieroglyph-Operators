"""Front door (/), /quadrat/<N> (one page per multi-sign Rosetta quadrat), the #edge cards on /shell-maps,
/method, and /jump.json. Data: data/operator-shells.json (RSO TEI v1.1, CC BY-SA 4.0 only).
Mirrors the Kanji in Order shell stage (774b40a8)."""
import html, json
from pathlib import Path
import hiero_shell_svg as HS
import derivations as DV
import page_shells as PSHELL

ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'data/operator-shells.json', encoding='utf8'))
ROWS = [r for r in D['rows'] if r['n'] >= 2]
ROWS.sort(key=lambda r: r['quad'])
BYQ = {r['quad']: r for r in ROWS}
FLAG = {q for f in D['flagged'] for q in f['quads']}
TRQ = {}
for i, t in enumerate(D['transpositions']):
    for q in t['quads']:
        TRQ.setdefault(q, []).append(i)
esc = lambda s: html.escape(str(s), quote=True)


def T(n):
    """JSON lists back to the renderer's tuples."""
    if n[0] == 'N':
        return ('N', n[1], [T(k) for k in n[2]])
    if n[0] == 'X':
        return ('X', n[1], T(n[2]))
    if n[0] == 'T':
        return ('T', n[1], list(n[2]))
    return tuple(n)


def idc(op):
    """tiny inline vector IDC icon (same helper as the tree heads) with the character as its accessible name."""
    return (f'<svg class="idc-i" viewBox="0 0 16 16" role="img" aria-label="{op}"><title>{op}</title>'
            f'{HS.idc_icon(op, 8, 8, 13, "ls-idc-c")}</svg>')


def idcs(ops):
    return ' '.join(idc(o) for o in ops)


def status(q):
    return 'h' if q in TRQ else ('u' if q in FLAG else 'c')


def glyphs(codes):
    return ''.join(DV.GARD.get(c, '') for c in codes)


def secl(sec):
    return '§' + sec.split('-', 1)[1].replace('-', '–')


def ops_of(n, acc=None):
    acc = set() if acc is None else acc
    if n[0] == 'N':
        acc.add(n[1][0]); [ops_of(k, acc) for k in n[2]]
    elif n[0] == 'X':
        ops_of(n[2], acc)
    return acc


def nonuni(r):
    return any(HS.codepoint(c) is None for c in r['codes'])


EDGE = [q for q in ROWS if status(q['quad']) != 'c']
EDGEQ = [r['quad'] for r in EDGE]


def pill(bi, st):
    return {'c': f'<span class="ls-pill">{bi("構成で導出", "derived by construction")}</span>',
            'h': f'<span class="ls-pill is-h">{bi("仮説・読み順の入れ替え", "hypothesis · transposition")}</span>',
            'u': f'<span class="ls-pill is-u">{bi("未解決・再訪", "open · circle back")}</span>'}[st]


def stats():
    c = D['control']['all']
    return {'multi': len(ROWS), 'derived': sum(1 for r in ROWS if r['derives']),
            'nonid': f"{100 * c['shufOK_nonid'] / c['shufN_nonid']:.1f}%", 'trans': len(D['transpositions']),
            'move': sum(1 for t in D['transpositions'] if t['kind'] in ('move', 'nonconst')),
            'none': sum(1 for t in D['transpositions'] if t['kind'] == 'none'),
            'flagq': len(FLAG), 'flagw': len(D['flagged'])}


def shell_svg(r, cls=''):
    svg, W, H = HS.render(T(r['struct']), title=f"quadrat {r['quad']}: {r['bracket']}", n_signs=r['n'], status=status(r['quad']), cls=cls)
    return svg, W


def edge_card(bi, i, t, small=False):
    """written tree beside its candidate tree; HYPOTHESIS, dashed amber."""
    wsvg, wW, _ = HS.render(T(t['writtenStruct']), title='written ' + t['label'], n_signs=len(t['codes']), status='h')
    cands = []
    if t['kind'] == 'nonconst':
        c = t['candidate']
        steps = c if isinstance(c, dict) else {'step1': c}
        for k, v in (steps.items() if isinstance(steps, dict) else []):
            s, W, _ = HS.render(T(v), title=f'candidate {k} ' + t['label'], status='h')
            cands.append((bi(f'候補 {k[-1]}', f'candidate step {k[-1]}'), s, W))
    else:
        s, W, _ = HS.render(T(t['candidate']), title='candidate ' + t['label'], status='h')
        lab = bi('候補（移動）', 'candidate (movement)') if t['kind'] == 'move' else bi('別の括り（移動なし）', 'alternative bracketing (no movement)')
        cands.append((lab, s, W))
    order = ' '.join(t['readingCodes'])
    quads = ', '.join(f'<a href="/quadrat/{q}">#{q}</a>' for q in t['quads'] if q in BYQ)
    note = PSHELL.CAND.get(t['label']) if hasattr(PSHELL, 'CAND') else None
    nt = ''
    if isinstance(note, dict) and 'ja' in note:
        nt = '<p>' + bi(note['ja'], note['en']) + '</p>'
    elif isinstance(note, (tuple, list)) and len(note) >= 2 and all(isinstance(x, str) for x in note[:2]):
        nt = '<p>' + bi(note[0], note[1]) + '</p>'
    kind = {'move': bi('移動 1 回', 'one movement'), 'nonconst': bi('二段の移動', 'two-step movement'), 'none': bi('移動なし', 'no movement')}[t['kind']]
    panes = (f'<div><h4>{bi("書かれた木", "written tree")}</h4>{HS.frame(wsvg, wW, bi, tools=not small, status="h")}</div>'
             + ''.join(f'<div><h4>{lab}</h4>{HS.frame(s, W, bi, tools=not small, status="h")}</div>' for lab, s, W in cands))
    return (f'<article class="edge-card{" is-none" if t["kind"] == "none" else ""}" id="e{i + 1}">'
            f'<h3><span class="ls-badge">HYPOTHESIS</span> {esc(t["label"])} · {secl(t["sec"])} · {kind}</h3>'
            f'<p class="meta">{bi("書かれた順", "written")}: <code>{" ".join(t["codes"])}</code> → {bi("読む順", "read")}: <code>{order}</code> · {bi("方形", "quadrats")} {quads}</p>'
            f'<div class="qp-pair">{panes}</div>{nt}</article>')


def edge_section(bi):
    s = stats()
    head = (f'<section id="edge"><h2>{bi("十五の読み順の入れ替え：書かれた木と候補の木", "The fifteen transpositions: written tree beside candidate tree")}</h2>'
            '<p>' + bi(f'石に書かれた順と読む順が違う所は {s["trans"]} ある。うち {s["move"]} は移動として描ける（添字つきの写しが着地点に立ち、もとの位置に痕跡 ⟨ ⟩ が残る。pr-nsw は二段）。{s["none"]} は移動がなく、別の括りで読む順が出る。どれも仮説であり、点線の琥珀色で囲う。字形は統語ではない。ここでの「移動」は方形の中の配置を語る比喩の道具である。',
                       f'There are {s["trans"]} places where the order written on the stone differs from the reading order. {s["move"]} can be drawn as movement: an indexed copy at the landing site and a trace ⟨ ⟩ where it started (pr-nsw takes two steps). {s["none"]} involve no movement; an alternative bracketing yields the reading order. All are hypotheses, framed in dashed amber. Glyphs are not syntax: "movement" here is a tool for describing layout inside the quadrat.') + '</p>'
            + HS.legend(bi))
    return head + ''.join(edge_card(bi, i, t) for i, t in enumerate(D['transpositions'])) + '</section>'


def quadrat_page(bi, r):
    q = r['quad']; st = status(q)
    i = ROWS.index(r)
    prev = ROWS[i - 1]['quad'] if i else None
    nxt = ROWS[i + 1]['quad'] if i + 1 < len(ROWS) else None
    if q in EDGEQ:
        j = EDGEQ.index(q); en = EDGEQ[(j + 1) % len(EDGEQ)]
    else:
        en = next((e for e in EDGEQ if e > q), EDGEQ[0])
    svg, W = shell_svg(r)
    hyp = '<span class="ls-badge">HYPOTHESIS</span>' if st == 'h' else ''
    ops = idcs(sorted(ops_of(T(r['struct']))))
    body = (f'<p class="meta"><a href="/#atlas">{bi("← 地図", "← Atlas")}</a> · <a href="/read/{r["sec"]}">{secl(r["sec"])}</a></p>'
            f'<div class="qp-hero"><span class="qp-glyph" aria-hidden="true">{glyphs(r["codes"])}</span>'
            f'<div><h1>{bi(f"方形 {q}", f"Quadrat {q}")}</h1><p class="meta">{" ".join(r["codes"])}</p></div></div>'
            f'<dl class="qp-facts"><div><dt>{bi("節", "section")}</dt><dd>{secl(r["sec"])}</dd></div><div><dt>{bi("行", "line")}</dt><dd>{esc(r["line"])}</dd></div>'
            f'<div><dt>{bi("記号", "signs")}</dt><dd>{r["n"]}</dd></div><div><dt>{bi("演算子", "operators")}</dt><dd>{ops}</dd></div></dl>'
            f'<div class="ls-wide"><div class="qp-head"><h2>{bi("殻の図", "Shell figure")}</h2>{pill(bi, st)}{hyp}</div>'
            + HS.frame(svg, W, bi, status=st)
            + HS.legend(bi) + '</div>')
    if r.get('cart'):
        body += '<p>' + bi('カルトゥーシュは ⿴ 主要部の Spec に置いて描く。枠が囲む全体を補部とする。', 'The cartouche is drawn as the Spec of a ⿴ head, with everything it encloses as the complement.') + '</p>'
    for k in TRQ.get(q, []):
        body += edge_card(bi, k, D['transpositions'][k])
    if q in FLAG:
        body += '<p>' + bi('この方形は語の境と方形の境がずれる（語が方形をまたぐ）。再訪する。', 'In this quadrat the word boundary and the quadrat boundary diverge (a word crosses the quadrat). To circle back to.') + '</p>'
    body += (f'<details><summary>{bi("括弧表記と折りたたみの木", "Bracket and fold tree")}</summary>'
             f'<p>{bi("配置", "layout")}: <code>{esc(r["bracket"])}</code></p><pre class="bracket">{esc(HS.bracket(T(r["struct"])))}</pre></details>'
             f'<nav class="qp-nav" aria-label="quadrats">'
             + (f'<a href="/quadrat/{prev}" rel="prev">← #{prev}</a>' if prev else '')
             + (f'<a href="/quadrat/{nxt}" rel="next">#{nxt} →</a>' if nxt else '')
             + f'<a href="/quadrat/{en}">{bi("次の仮説・未解決 →", "Next hypothesis / open case →")} #{en}</a></nav>'
             + '<p class="meta">' + bi('データ：Rosetta Stone Online TEI v1.1（CC BY-SA 4.0）。', 'Data: Rosetta Stone Online TEI v1.1 (CC BY-SA 4.0).') + '</p>')
    return body


def atlas(bi):
    ops = {}
    for r in ROWS:
        for o in ops_of(T(r['struct'])):
            ops[o] = ops.get(o, 0) + 1
    chips = ''.join(f'<button type="button" data-f="op" data-v="{o}" aria-pressed="false">{idc(o)} <span class="n">{n}</span></button>' for o, n in sorted(ops.items(), key=lambda x: -x[1]))
    sts = ''.join(f'<button type="button" data-f="st" data-v="{k}" aria-pressed="false">{bi(j, e)}</button>' for k, j, e in (('c', '導出', 'derived'), ('h', '仮説', 'hypothesis'), ('u', '再訪', 'circle back')))
    items = ''.join(
        f'<li class="is-{status(r["quad"])}" data-q="{r["quad"]}" data-sec="{r["sec"].split("-", 1)[1]}" data-codes="{" ".join(r["codes"])}" data-op="{" ".join(sorted(ops_of(T(r["struct"]))))}" data-st="{status(r["quad"])}" data-nu="{1 if nonuni(r) else 0}">'
        f'<a href="/quadrat/{r["quad"]}"><span class="at-g">{glyphs(r["codes"])}</span><span class="at-m">#{r["quad"]} · {secl(r["sec"])}</span><span class="at-m">{" ".join(r["codes"])}</span></a></li>'
        for r in ROWS)
    return (f'<section id="atlas" class="ls-wide"><h2>{bi("方形の地図", "Atlas of quadrats")}</h2>'
            f'<div class="at-tools"><input type="search" id="at-q" placeholder="A1 · §37 · #186" aria-label="filter">'
            f'<div class="at-chips">{chips}</div><div class="at-chips">{sts}<button type="button" data-f="nu" data-v="1" aria-pressed="false">{bi("Unicode 外", "non-Unicode")}</button></div>'
            f'<span class="at-count" aria-live="polite"></span></div><ul class="at-grid">{items}</ul></section>')


SPECIMENS = [(13, 'jdb.w-Ḥr'), None, None]


def front(bi):
    s = stats()
    def find(lbl):
        for t in D['transpositions']:
            if t['label'] == lbl:
                return t['quads'][0]
    spec = []
    for code_q, ja, en in ((None, 'ẖrd.w', 'ẖrd.w'), (None, 'ḏꜥr', 'ḏꜥr'), (find('jdb.w-Ḥr'), 'jdb.w-Ḥr', 'jdb.w-Ḥr')):
        spec.append((code_q, ja, en))
    # ẖrd.w (child + plural) and ḏꜥr (seek): pick the first quadrat whose codes match
    def by_codes(pred):
        return next((r['quad'] for r in ROWS if pred(r['codes'])), ROWS[0]['quad'])
    q1 = by_codes(lambda c: c[:1] == ['A17'] or ('A17' in c))
    q2 = by_codes(lambda c: c == ['I10', 'D36', 'D21'])
    q3 = find('jdb.w-Ḥr')
    cards = []
    for q, lab, txt in ((q1, 'ẖrd.w', ('子ら。左右・上下の殻が重なる。', 'children: side-by-side and stacked shells nest.')),
                        (q2, 'ḏꜥr', ('探す。主要部が繰り上がる鎖。', 'seek: a chain whose head re-raises.')),
                        (q3, 'jdb.w-Ḥr', ('書く順と読む順が違う。候補の木は /shell-maps#edge。', 'written order differs from reading order; candidate trees on /shell-maps#edge.'))):
        if q in BYQ:
            r = BYQ[q]; svg, W = shell_svg(r); href, codes, st, tag = f'/quadrat/{q}', r['codes'], status(q), f'#{q}'
        else:
            t = next(t for t in D['transpositions'] if t['label'] == lab)
            svg, W, _ = HS.render(T(t['candidate']), title='candidate ' + lab, status='h')
            href, codes, st, tag = '/shell-maps#e1', t['codes'], 'h', 'HYPOTHESIS'
        cards.append(f'<li class="is-{st}"><a href="{href}"><span class="kx-sg" aria-hidden="true">{glyphs(codes)}</span>'
                     f'<b>{esc(lab)} · {tag}</b><div class="ls-scroll">{svg}</div><span class="kx-sp">{bi(*txt)}</span></a></li>')
    ledger = (f'<ul class="kx-ledger">'
              f'<li><a href="/shell-maps"><b>{s["derived"]}/{s["multi"]}</b><span>{bi("構成で導出", "derived by construction")}</span><small>{bi(f"対照：ランダムな並べ替えは {s[chr(110)+chr(111)+chr(110)+chr(105)+chr(100)]} しか導けない", f"control: a random shuffle derives only {s[chr(110)+chr(111)+chr(110)+chr(105)+chr(100)]}")}</small></a></li>'
              f'<li class="is-h"><a href="/shell-maps#edge"><b>{s["trans"]}</b><span>{bi("読み順の入れ替え", "transpositions")}</span><small>{bi(f"移動 {s[chr(109)+chr(111)+chr(118)+chr(101)]} ／ 移動なし {s[chr(110)+chr(111)+chr(110)+chr(101)]}", f"{s[chr(109)+chr(111)+chr(118)+chr(101)]} movement / {s[chr(110)+chr(111)+chr(110)+chr(101)]} none")}</small></a></li>'
              f'<li class="is-u"><a href="/#atlas" data-f="st" data-v="u"><b>{s["flagw"]} / {s["flagq"]}</b><span>{bi("語 ／ 方形：再訪", "words / quadrats: circle back")}</span><small>{bi("語が方形をまたぐ所", "where a word crosses a quadrat")}</small></a></li></ul>')
    hero = (f'<section class="kx-hero"><h1>{bi("ロゼッタ・ストーンのヒエログリフを演算子の殻で読む", "Reading the Rosetta Stone hieroglyphs as operator shells")}</h1>'
            '<p>' + bi('方形ひとつは、記号を 2 次元に折りたたんだ演算子の木である。ここでは各方形を厳密な殻 [XP Spec [X′ X⁰ Comp]] で描き、主要部に IDC の演算子を置く。書くことと読むことは、その木を順に開くことである。',
                       'Each quadrat is an operator tree folded into two dimensions. Here every quadrat is drawn as a strict shell [XP Spec [X′ X⁰ Comp]] with an IDC operator as its head. Writing and reading unfold that tree in sequence.') + '</p>'
            f'<p class="meta"><a href="/read/">{bi("ロゼッタの研究（節ごとの読み）→", "The Rosetta study, section by section →")}</a> · <a href="/method">{bi("方法", "Method")}</a></p></section>')
    return hero + ledger + f'<ul class="kx-spec">{"".join(cards)}</ul>' + HS.legend(bi) + atlas(bi)


def method(bi):
    s = stats()
    return (f'<h1>{bi("方法", "Method")}</h1>'
            '<p>' + bi('データはロゼッタ・ストーン・オンラインの TEI v1.1（CC BY-SA 4.0）の hieroglyphic_version だけを使う。方形ごとの配置（⿰ ⿱ ⿲ ⿳ と囲み）を、厳密な殻に書きかえる。',
                       'The only data is the hieroglyphic_version zone of Rosetta Stone Online TEI v1.1 (CC BY-SA 4.0). The layout of each quadrat (⿰ ⿱ ⿲ ⿳ and enclosures) is rewritten as strict shells.') + '</p>'
            '<ul><li>' + bi('二項の演算子は [XP Spec [X′ X⁰ Comp]]。三項の ⿲ ⿳ は二重の殻で、主要部が繰り上がり（X⁰ᵢ … ⟨X⁰ᵢ⟩）、点線で痕跡とつなぐ。四つ以上の項は二項の主要部を繰り返し繰り上げる。',
                            'A binary operator is [XP Spec [X′ X⁰ Comp]]. Ternary ⿲ ⿳ are double shells: the head raises (X⁰ᵢ … ⟨X⁰ᵢ⟩), linked to its trace by a dashed line. Four or more arguments re-raise a binary head.') + '</li>'
            '<li>' + bi('カルトゥーシュは ⿴ の Spec として描く。', 'A cartouche is drawn as the Spec of ⿴.') + '</li>'
            '<li>' + bi('Unicode にない 18 の記号は点線の角丸の枠にガーディナー番号で示す。', 'The 18 signs without Unicode are dashed rounded boxes showing the Gardiner code.') + '</li>'
            '<li>' + bi(f'対照：書かれた順を崩すと、恒等でない並べ替えは {s["nonid"]} しか導けない。', f'Control: with the written order scrambled, a non-identity shuffle derives only {s["nonid"]}.') + '</li>'
            '<li>' + bi('読み順の入れ替えの候補の木は仮説であり、点線の琥珀色で囲む。字形は統語ではない。', 'Candidate trees for transpositions are hypotheses, framed in dashed amber. Glyphs are not syntax.') + '</li></ul>'
            + HS.legend(bi) + HS.legend_b(bi)
            + f'<p><a href="/shell-maps">{bi("殻の地図 →", "Shell maps →")}</a> · <a href="/hieroglyphs/notation">{bi("記法 →", "Notation →")}</a></p>')


def jump():
    out = []
    for r in ROWS:
        out.append({'u': f'/quadrat/{r["quad"]}', 'g': glyphs(r['codes']), 't': f'#{r["quad"]} {" ".join(r["codes"])} {secl(r["sec"])}',
                    'k': f'{r["quad"]} #{r["quad"]} {" ".join(r["codes"]).lower()} §{r["sec"].split("-", 1)[1]}'})
    for i, t in enumerate(D['transpositions']):
        out.append({'u': f'/shell-maps#e{i + 1}', 'g': glyphs(t['codes']), 't': f'{t["label"]} (HYPOTHESIS)', 'k': t['label'].lower() + ' ' + ' '.join(t['codes']).lower()})
    return json.dumps(out, ensure_ascii=False, separators=(',', ':'))
