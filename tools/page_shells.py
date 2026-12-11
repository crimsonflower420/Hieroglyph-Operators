"""Page 'shells': strict operator-headed shells over every readable Rosetta quadrat (data/operator-shells.json,
tools/operator_shells.py). Public content is TEI-derived only (RSO TEI v1.1, CC BY-SA 4.0)."""
import html
import json
from pathlib import Path

from quadrat_word_align import gardiner_to_char

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / 'data/operator-shells.json').read_text(encoding='utf8'))
KANJI = 'https://kanji-morphology.pages.dev/'
FONT = ROOT / 'site/fonts/NotoSansEgyptianHieroglyphs-Regular.woff2'


def _font_cmap():
    from fontTools.ttLib import TTFont
    return set(TTFont(str(FONT)).getBestCmap())


CMAP = _font_cmap()


def has_glyph(c):
    """True when the code has a Unicode sign AND the site font has a glyph for it (checked in the cmap)."""
    ch = gardiner_to_char(c)
    return bool(ch) and ord(ch) in CMAP


def missing_codes():
    codes = {c for r in D['rows'] for c in r['codes']} | {c for t in D['transpositions'] for c in t['codes']}
    return sorted(c for c in codes if not has_glyph(c))

SOURCES = [
    ('Werning, D. A., Lincke, E.-S., Georgakopoulos, Th. et al. <i>The Rosetta Stone</i>, TEI/EpiDoc v1.1 (Humboldt-Universität zu Berlin; Rosetta Stone Online, RSO). CC BY-SA 4.0. Every quadrat, sign code, layout bracket and line number on the shell-map page comes from the hieroglyphic_version zone of this file; the shells, figures and counts are derived from it and are shared under CC BY-SA 4.0.', 'https://creativecommons.org/licenses/by-sa/4.0/'),
    ('Honorific transposition: Gardiner, <i>Egyptian Grammar</i>, 3rd ed. (1957), §57, p. 51. The short names of the transposed groups (ḥm-nṯr, pr-nsw, mr.y Ptḥ …) are the conventional Egyptological names, as on the folding page.', 'folding'),
]


def secl(s):
    return '§' + s.removeprefix('sections-').removeprefix('section-').replace('-', '–')


def g(c):
    return gardiner_to_char(c) or c


def glyphs(codes):
    return ' '.join(f'<span class="h" title="{html.escape(c)}">{gardiner_to_char(c)}</span>' if has_glyph(c)
                    else f'<span class="mono missing" title="{html.escape(c)}">{html.escape(c)}</span>' for c in codes)


OPNAME = {'⿰': 'left–right', '⿱': 'top–bottom', '⿲': 'left–middle–right', '⿳': 'top–middle–bottom',
          '⿴': 'full surround', '⿸': 'surround from upper left', '⿹': 'surround from upper right',
          '⿺': 'surround from lower left', '⿻': 'overlay'}


def _leaves(n):
    if n[0] == 'L':
        return [n[2]]
    if n[0] == 'H':
        return []
    return [x for c in n[2] for x in _leaves(c)]


def tree_html(st, uid):
    """nested <ul> with <details>; operator heads as chips with a visually hidden name; signs selectable."""
    def node(n):
        if n[0] == 'L':
            c, i = n[1], n[2]
            ch = gardiner_to_char(c)
            glyph = f'<span class="st-g">{ch}</span>' if has_glyph(c) else ''
            return f'<li class="st-leaf" data-s="{i}"><span class="st-sign" tabindex="0" role="button" aria-pressed="false">{glyph}<span class="st-code">{html.escape(c)}</span></span></li>'
        if n[0] == 'H':
            lab = n[1]
            trace = lab.startswith('⟨')
            op = lab[1] if trace else lab[0]
            idx = 'ᵢ' if 'ᵢ' in lab else ''
            name = OPNAME.get(op, op)
            hidden = f'{name} {op} head' + (', trace of the raised head' if trace else (', raised' if idx else ''))
            return (f'<li class="st-head"><span class="st-chip{" st-trace" if trace else ""}" title="{html.escape(hidden)}">'
                    f'<span aria-hidden="true">{op}</span><span class="vh">{html.escape(hidden)}</span></span>'
                    f'<span class="st-mark" aria-hidden="true">⁰{idx}</span></li>')
        sig = ' '.join(map(str, _leaves(n)))
        kids = ''.join(node(k) for k in n[2])
        return (f'<li class="st-node" data-s="{sig}"><details open><summary><span class="st-lab">{html.escape(n[1])}</span></summary>'
                f'<ul>{kids}</ul></details></li>')
    return f'<ul class="st">{node(st)}</ul>'


def layout_html(codes, boxes):
    """the inferred sign layout (reading direction normalised to left to right)."""
    out = []
    for i, (c, b) in enumerate(zip(codes, boxes)):
        x0, x1, y0, y1 = b
        size = max(0.3, min(x1 - x0, y1 - y0))
        ok = has_glyph(c)
        ch = gardiner_to_char(c) if ok else f'<span class="missing">{html.escape(c)}</span>'
        out.append(f'<span class="ql-s{"" if ok else " ql-missing"}" data-i="{i}" style="left:{x0 * 100:.1f}%;top:{y0 * 100:.1f}%;width:{(x1 - x0) * 100:.1f}%;height:{(y1 - y0) * 100:.1f}%;font-size:min({(x1 - x0) * 150:.1f}cqw,{(y1 - y0) * 120:.1f}cqh)">{ch}</span>')
    return f'<div class="ql" aria-hidden="true">{"".join(out)}</div>'


ASSETS = '<link rel="stylesheet" href="/css/shells.css"><script src="/js/shells.js" defer></script>'


def brk(code_html, label=None):
    """bracket string: always shown on wide screens; folded into a closed <details> below 40rem (forced open from 40rem up, see shells.css)."""
    return f'<details class="brk" open><summary>{label or BK}</summary>{code_html}</details>'


BK = '<span class="ja" lang="ja">括弧表記</span><span class="en" lang="en">Bracket notation</span>'


def tree_metrics(st):
    """(estimated tree width in px, depth in levels) of the rendered tree view."""
    def walk(n):
        if n[0] in ('L', 'H'):
            return (44 if n[0] == 'L' else 40), 1
        ws = [walk(c) for c in n[2]]
        return sum(w for w, _ in ws), 1 + max(d for _, d in ws)
    return walk(st)


def grid_dims(boxes):
    """rows and columns of the inferred grid: distinct y-bands and x-bands (bands closer than 0.08 count as one)."""
    def bands(vals):
        out = []
        for v in sorted(vals):
            if not out or v - out[-1] > 0.08:
                out.append(v)
        return max(1, len(out))
    return bands([(b[2] + b[3]) / 2 for b in boxes]), bands([(b[0] + b[1]) / 2 for b in boxes])


def card(uid, st, codes, boxes, meta, extra=''):
    w, d = tree_metrics(st)
    rows, cols = grid_dims(boxes)
    cls = 'shell-card' + (' wide' if w > 380 else '') + (' deep' if d >= 8 else '')
    return (f'<figure class="{cls}" id="{uid}" data-tw="{w}" data-depth="{d}" style="--rows:{rows};--cols:{cols}"><div class="shell-body">{layout_html(codes, boxes)}{tree_html(st, uid)}</div>'
            f'<figcaption>{meta}{extra}</figcaption></figure>')


def counts():
    rows = D['rows']
    trans_q = {q for t in D['transpositions'] for q in t['quads']}
    flag_q = {q for f in D['flagged'] for q in f['quads']}
    multi = [r for r in rows if r['n'] >= 2 and r['derives']]
    mapped = [r for r in multi if r['quad'] not in trans_q and r['quad'] not in flag_q]
    held = [r for r in multi if r not in mapped]
    singles = [r for r in rows if r['n'] == 1]
    return rows, trans_q, flag_q, multi, mapped, held, singles


CAND = {
    'jdb.w-Ḥr': ('Ḥr は外側の spec に書かれ、いちばん低い補部から読まれる。', 'Ḥr is written in the outermost spec and read from the lowest complement.',
                 '[⿰P 𓅃ᵢ [⿰′ ⿰⁰ [⿰P 𓈇 [⿰′ ⿰⁰ [⿰P 𓈇 [⿰′ ⿰⁰ [⿰P 𓈇 [⿰′ ⿰⁰ ⟨𓅃ᵢ⟩]]]]]]]]'),
    'ḥw.t-nṯr': ('nṯr が下の spec から新しい外側の spec へ、spec から spec へ動く。限定符 O1 は語末に残る。', 'nṯr moves spec to spec, from the lower spec to a new outer spec; the determinative O1 stays word-final.',
                 '[⿰P 𓊹ᵢ [⿰′ ⿰⁰ [⿲P 𓉗 [⿲′ ⿲⁰ᵢ [⿲P ⟨𓊹ᵢ⟩ [⿲′ ⟨⿲⁰ᵢ⟩ 𓉐]]]]]]'),
    'md(w)-nṯr': ('一つの殻の中で、nṯr が補部から spec へ動く（殻を一つ足す）。前の N35 は前の語のもの。', 'Inside one shell, nṯr moves from complement to spec (one shell added). The N35 before it belongs to the preceding word.',
                  '[⿰P 𓊹ᵢ [⿰′ ⿰⁰ [⿰P 𓌃 [⿰′ ⿰⁰ ⟨𓊹ᵢ⟩]]]]'),
    'mr.y Ptḥ': ('Ptḥ（𓊪𓏏 の重ねと 𓎛）は ⿰ の鎖の構成素であり、mr.y のあとの最も低い補部から、mr.y の上の spec へ動く。', 'Ptḥ (the 𓊪𓏏 stack and 𓎛) is a constituent of the ⿰ chain and moves from the lowest complement, after mr.y, to the spec above mr.y.',
                 '[⿰P [⿰P [⿱P 𓊪 [⿱′ ⿱⁰ 𓏏]] [⿰′ ⿰⁰ 𓎛]]ᵢ [⿰′ ⿰⁰ [⿰P 𓌸 … 𓇋𓇋 [⿰′ ⿰⁰ ⟨Ptḥᵢ⟩]]]]'),
    'ꜥnḫ ḏ.t': ('宿主の 𓆓 は、挿し込まれた群の最初の 𓋹 と残りの間で読まれる。一つの記号 ḏ が、ꜥnḫ と .t の間から ⿹ の殻の宿主（spec）の位置へ上がる。敬意ではなく書記上の動き。', 'The host 𓆓 is read between the first inserted sign 𓋹 and the rest. One sign, ḏ, raises from between ꜥnḫ and .t into the host (spec) position of the ⿹ shell. A graphic move, not an honorific one.',
                '[⿹P 𓆓ᵢ [⿹′ ⿹⁰ [⿰P 𓋹 [⿰′ ⿰⁰ [⿰P ⟨𓆓ᵢ⟩ [⿰′ ⿰⁰ [⿱P 𓏸 [⿱′ ⿱⁰ 𓏏]]]]]]]]'),
    'pr-nsw': ('例外。敬意の nsw（𓇓 と 𓏏）は方形の境目をまたぐので構成素ではない。二段の候補：nsw の敬意の繰り上げのあと、その 𓏏 を pr の方形へ詰める。つまり、動きのあとに折りたたむ。', 'The exception. The honorific nsw (𓇓 plus 𓏏) spans a quadrat boundary, so it is not a constituent. A two-step candidate: honorific raising of nsw, then packing its 𓏏 into the pr quadrat. That is, the fold applies after the movement.',
               'nsw raising → fold 𓏏 into [⿱P 𓏏 [⿱′ ⿱⁰ 𓉔]]'),
    'ḥm-nṯr': ('動きはいらない。𓍛 は 𓊹 の下に挿し込まれ、囲みの主要部はどちらの項も spec にとれる。漢字の 道／起 と同じく、項の選択である。', 'No movement needed. 𓍛 is inserted under 𓊹, and an enclosure head takes either argument in spec. As with 道 and 起 in kanji, this is a choice of argument.', None),
    'mtw=tw': ('動きはいらない。同じ配置が列ごとにも導出できる（m-w-t、そのあと w-t）。ただし等幅の格子を仮定しており、写真での確認がまだである。', 'No movement needed. The same layout also derives column by column (m-w-t, then w-t). This rests on the equal-width grid assumption and has not been checked against a photograph.', None),
}


def pages(bi):
    rows, trans_q, flag_q, multi, mapped, held, singles = counts()
    m, c = D['meta'], D['control']['all']
    hf = D['control']['hostFirstOnly']
    pct = lambda a, b: f'{100 * a / b:.1f}%'
    nonid = pct(c['shufOK_nonid'], c['shufN_nonid'])
    rev = pct(c['reversed'], c['quadrats'])
    swp = pct(c['swapOK'], c['swapN'])
    heads = m['operatorHeads']
    hs = ', '.join(f'{k} {v}' for k, v in sorted(heads.items(), key=lambda kv: -kv[1]))
    b = ASSETS
    b += f'<h1>{bi("演算子の殻：ロゼッタの方形すべて", "Operator shells: every Rosetta quadrat")}</h1>'
    b += '<!--JUMP-->'
    b += '<p class="tag">' + bi('グラントの依頼で公開・2026 年 12 月 10 日', 'Published at Grant’s request, 10 Dec 2026') + '</p>'
    b += '<p>' + bi(
        f'厳密なラーソンの殻で、ロゼッタのヒエログリフの方形を記号の単位まで組んだ。すべての句は、記号二つの組でも、折りたたみ演算子を主要部にもつ：[XP Spec [X′ X⁰ Comp]]。線形化は spec が先、補部があとである。読める節の方形 {m["readableQuadrats"]} のうち、記号が二つ以上の {m["multi"]} はすべて殻に組める。主要部は {len(D["rows"]) and sum(heads.values())}（{hs}）である。',
        f'With strict Larson shells, the Rosetta hieroglyphic quadrats were built down to the single sign. Every phrase, even a pair of signs, has a folding operator as its head: [XP Spec [X′ X⁰ Comp]]. Spec is linearized before the complement. Of the {m["readableQuadrats"]} quadrats in the readable sections, all {m["multi"]} with two or more signs can be built as shells, with {sum(heads.values())} operator heads ({hs}).') + '</p>'
    b += '<p>' + bi(
        f'記法は漢字の側とまったく同じである（<a href="{KANJI}">順序の漢字</a>）。漢字の 国 では、箱が開き、玉が入り、下の ㇐ が閉じる：[⿶P [⿵P [⿹P ㇑ [⿹′ ⿹⁰ ㇕]] [⿵′ ⿵⁰ 玉]] [⿶′ ⿶⁰ ㇐]]。ロゼッタの方形 #150（§37、𓂘𓏌𓏛）も同じ形で、囲みが先に来て、限定符が下から閉じる：[⿱P [⿴P 𓂘 [⿴′ ⿴⁰ 𓏌]] [⿱′ ⿱⁰ 𓏛]]。',
        f'The notation is exactly the one used for kanji (<a href="{KANJI}">Kanji in Order</a>). In kanji 国, the box opens, 玉 goes in, and the bottom ㇐ closes it: [⿶P [⿵P [⿹P ㇑ [⿹′ ⿹⁰ ㇕]] [⿵′ ⿵⁰ 玉]] [⿶′ ⿶⁰ ㇐]]. Rosetta quadrat #150 (§37, 𓂘𓏌𓏛) has the same shape: the surround comes first and the determinative closes it from below: [⿱P [⿴P 𓂘 [⿴′ ⿴⁰ 𓏌]] [⿱′ ⿱⁰ 𓏛]].') + '</p>'

    b += f'<h2>{bi("所見", "Findings")}</h2><ul>'
    b += '<li>' + bi(
        f'書かれた順は {m["writtenOrderDerives"][0]}/{m["writtenOrderDerives"][1]} で導出できる。<b>これは作り方からして成り立つ</b>。幾何は、記号の順を決める同じ TEI の配置の木から推定しているからである。情報を運ぶのは、次の対照と転置である。',
        f'The written order derives {m["writtenOrderDerives"][0]}/{m["writtenOrderDerives"][1]} times. <b>This is true by construction</b>, because the geometry is inferred from the same TEI layout tree that fixes the sign order. The information is in the control and the transpositions below.') + '</li>'
    b += '<li>' + bi(
        f'<b>対照は鋭い。</b>カルトゥーシュを除く {c["quadrats"]} 方形で、恒等でない入れ替えが導出できるのは {nonid}、逆順は {rev}、隣どうしの入れ替えは {swp} である。全順列を数えると、{c["onlyReal"]}/{c["quadrats"]} の方形は書かれた順しか許さない。漢字の部品の中の順より、ずっと強く決まっている。',
        f'<b>The control is sharp.</b> Across {c["quadrats"]} non-cartouche quadrats, a non-identity shuffle derives {nonid} of the time, the reversed order {rev}, and an adjacent swap {swp}. Counting every permutation, {c["onlyReal"]}/{c["quadrats"]} quadrats allow only their written order. That is far tighter than the order inside kanji components.') + '</li>'
    b += '<li>' + bi(
        f'残る自由は、囲みと重ねの主要部だけである。宿主と挿し込みの群をどちらの順にもとれる（漢字の 道／起 と同じ）。宿主を spec に限ると、入れ替えは {pct(hf["shufOK_nonid"], hf["shufN_nonid"])}、逆順は {hf["reversed"]}/{hf["quadrats"]} に下がる。',
        f'The remaining freedom belongs only to the enclosure and overlay heads, which take host and inserted group in either order (as 道 and 起 do in kanji). Allowing the host only in spec brings shuffles down to {pct(hf["shufOK_nonid"], hf["shufN_nonid"])} and reversal to {hf["reversed"]}/{hf["quadrats"]}.') + '</li>'
    b += '<li>' + bi(
        '<b>敬意の転置の形。</b>動きのいる敬意の 8 例すべてで、敬意の要素（Ḥr、nṯr、Ptḥ、nsw）は、その領域のいちばん外の spec に書かれ、いちばん低い位置から読まれる。動きはグラントがまだ精査していないので、すべて候補として示す。',
        '<b>The honorific pattern.</b> In all 8 honorific cases that need movement, the honorific element (Ḥr, nṯr, Ptḥ, nsw) is written in the outermost spec of its domain and read from the lowest position. Movement has not yet been examined closely by Grant, so every movement is shown as a candidate.') + '</li>'
    b += '<li>' + bi('<b>ḥm-nṯr は項の選択である</b>（§53）。動きはいらない。', '<b>ḥm-nṯr is a choice of argument</b> (§53). No movement is needed.') + '</li>'
    b += '<li>' + bi('<b>pr-nsw は例外であり</b>、「動きのあとに折りたたむ」候補を立てる（下の表）。仮説である。', '<b>pr-nsw is the exception</b>, with a “fold after movement” candidate (table below). HYPOTHESIS.') + '</li>'
    b += '</ul>'
    b += ('<div class="flag spec"><h3>' + bi('並行（グラントの承認待ち）', 'Parallel (for Grant to approve)') + '</h3><p>' + bi(
        '敬意の転置は、領域（語や複合語）のいちばん外の spec への繰り上げに似ており、読むときは痕跡の位置で読まれる（再構築）。ḥw.t-nṯr §28–30 では spec から spec へ、jdb.w-Ḥr、md-nṯr、mr.y Ptḥ では殻の鎖をこえて補部から spec へ動く。pr-nsw では、動きのあとに方形への詰め込み（折りたたみ）が来る。ヒエログリフは統語ではない。これは並行としてだけ示す。',
        'Honorific transposition looks like raising to the outermost spec of a domain (a word or compound), read at the trace (reconstruction). In ḥw.t-nṯr §28–30 the move is spec to spec; in jdb.w-Ḥr, md-nṯr and mr.y Ptḥ it is complement to spec across a chain of shells. In pr-nsw, packing into a quadrat (the fold) follows the movement. Glyphs are not syntax: this is offered as a parallel only.') + '</p></div>')

    b += f'<h2>{bi("方法", "Method")}</h2><ul>'
    b += '<li>' + bi('座標はないので、幾何は TEI の配置の木から推定した。vert は同じ高さで縦に重ね、hori は同じ幅で横に並べ、先の子が読む向きで先である（右から左の石を、左から右へそろえる）。insert_〈角〉では宿主が箱全体、挿し込みの群が名指しの角の四分の一をとる（TEI の角の名をそのまま使う）。insert_center は中央の半分、stacking は両方が箱全体である。',
                     'There are no coordinates, so the geometry is inferred from the TEI layout tree. vert stacks the kids at equal heights; hori sets them side by side at equal widths, with the first kid first in reading direction (the right-to-left stone is normalized to left-to-right). In insert_<corner> the host takes the whole box and the inserted group a quarter box in the named corner (the TEI corner names taken literally). insert_center gives a centred half box; with stacking both signs take the whole box.') + '</li>'
    b += '<li>' + bi('⿱ は spec が補部のすべてより上、⿰ は spec が読む向きですべて先。挿し込みは ⿹（左下）⿸（右下）⿺（右上）⿴（中央）で、二つの項は宿主と挿し込みの群そのもの、順はどちらでもよい。⿻ は TEI の stacking（本当の重ね）だけで、ただ接することには使わない。',
                     '⿱: the spec lies wholly above the complement. ⿰: the spec lies wholly before it in reading direction. Insertion uses ⿹ (bottom-left), ⿸ (bottom-right), ⿺ (top-right) or ⿴ (center); its two arguments must be exactly the host and the inserted group, in either order. ⿻ is used only for TEI stacking (true overlay), never for mere adjacency.') + '</li>'
    b += '<li>' + bi('各図の左の四角は、推定した記号の配置である（読む向きを左から右にそろえた）。木の節にカーソルを置くか、タブで移ると、その句の記号が四角の中で光る。', 'The square at the left of each figure is the inferred sign layout (reading direction normalised to left to right). Hovering over or tabbing to a node of the tree highlights the signs of that phrase in the square.') + '</li>'
    b += '<li>' + bi('同じ演算子の鎖は、主要部の繰り上げをもつ多項の主要部として書く：[XP a [X′ X⁰ᵢ [XP b [X′ ⟨X⁰ᵢ⟩ c]]]]（三項は ⿲／⿳）。', 'A chain with one operator is written as a multi-argument head with head raising: [XP a [X′ X⁰ᵢ [XP b [X′ ⟨X⁰ᵢ⟩ c]]]] (⿲ or ⿳ for three arguments).') + '</li>'
    b += '<li>' + bi('対照：各方形で種を固定した入れ替え 20、逆順、隣どうしの入れ替え、記号 8 以下では全順列。', 'Control: 20 seeded shuffles per quadrat, the reversed order, every adjacent swap, and every permutation for quadrats of up to 8 signs.') + '</li></ul>'

    bys = {}
    for k, v in sorted(D['control']['bySize'].items(), key=lambda kv: int(kv[0])):
        bys[k] = v
    trs = ''.join(f'<tr><td class="num">{k}</td><td class="num">{v["quadrats"]}</td><td class="num">{v["reversed"]}</td><td class="num">{v["shufOK_nonid"]}/{v["shufN_nonid"]}</td><td class="num">{v["swapOK"]}/{v["swapN"]}</td><td class="num">{v["onlyReal"]}</td></tr>' for k, v in bys.items())
    b += (f'<h2>{bi("対照", "Control")}</h2><div class="table-scroll"><table><tr><th class="num">{bi("記号数", "signs")}</th><th class="num">{bi("方形", "quadrats")}</th><th class="num">{bi("逆順が導出", "reversed derives")}</th>'
          f'<th class="num">{bi("恒等でない入れ替え", "non-identity shuffles")}</th><th class="num">{bi("隣の入れ替え", "adjacent swaps")}</th><th class="num">{bi("書かれた順だけ", "only the written order")}</th></tr>{trs}'
          f'<tr><td><b>{bi("合計", "all")}</b></td><td class="num">{c["quadrats"]}</td><td class="num">{c["reversed"]} ({rev})</td><td class="num">{c["shufOK_nonid"]}/{c["shufN_nonid"]} ({nonid})</td><td class="num">{c["swapOK"]}/{c["swapN"]} ({swp})</td><td class="num">{c["onlyReal"]}</td></tr></table></div>')

    b += f'<h2 id="maps">{bi("殻の地図", "Shell maps")}</h2><p>' + bi(
        f'表で導出できる、読める節の二記号以上の方形 {len(mapped)} を節ごとに描く（あとで戻る {len(held)} を除く）。番号は TEI の方形の通し番号、行は TEI の行である。一記号の方形 {len(singles)} は節ごとにまとめて挙げる。',
        f'The {len(mapped)} multi-sign quadrats in the readable sections that derive on the surface are drawn section by section (the {len(held)} held back for later are left out). The number is the running TEI quadrat index; the line is the TEI line. The {len(singles)} single-sign quadrats are listed compactly per section.') + '</p>'
    order = []
    for r in rows:
        if r['sec'] not in order:
            order.append(r['sec'])
    opts = ''.join(f'<option value="#{x}">{secl(x)}</option>' for x in order)
    tops = ''.join(f'<option value="#t{k}">{html.escape(t["label"])} ({secl(t["sec"])}) #t{k}</option>' for k, t in enumerate(D['transpositions'], 1))
    jump = ('<nav class="jump" aria-label="Jump / 移動"><label for="jump-sec">' + bi('移動', 'Jump to') + '</label> '
            f'<select id="jump-sec"><option value="">§ / #t</option>'
            f'<optgroup label="殻の地図 / Shell maps">{opts}</optgroup>'
            f'<optgroup label="転置 / Transpositions">{tops}</optgroup>'
            '<option value="#later">' + bi('あとで戻るもの', 'To circle back to') + '</option></select>'
            ' <a href="#maps">' + bi('殻の地図', 'Shell maps') + '</a> · <a href="#t1">' + bi('転置', 'Transpositions') + '</a></nav>')
    b = b.replace('<!--JUMP-->', jump)
    for s in order:
        ms = [r for r in mapped if r['sec'] == s]
        ss = [r for r in singles if r['sec'] == s]
        b += f'<h3 id="{s}">{secl(s)} <small><a href="/read/{s}">{bi("節を読む", "read the section")}</a> · {bi(f"殻 {len(ms)}", f"{len(ms)} shells")}</small></h3><div class="shell-grid">'
        for r in ms:
            uid = f'q{r["quad"]}'
            b += card(uid, r['struct'], r['codes'], r['boxes'],
                      f'<span class="meta"><a href="#{uid}">#{r["quad"]}</a> · {bi("行", "line")} {html.escape(r["line"])} · {glyphs(r["codes"])}</span>',
                      brk(f'<code>{html.escape(r["shell"])}</code>'))
        b += '</div>'
        if ss:
            b += '<p class="singles"><small>' + bi('一記号：', 'single signs: ') + '</small>' + ' '.join(glyphs(r['codes']) for r in ss) + '</p>'

    b += f'<h2 id="later">{bi("あとで戻るもの", "To circle back to")}</h2>'
    b += f'<h3>{bi("転置 15（書いた順の木と、候補）", "The 15 transpositions (written-order tree and candidate)")}</h3><p>' + bi(
        '書いた順の木は表で導出できる。読む順は、4 例では別の括り方か項の選択で導出でき、11 例では一つの移動がいる。移動はすべて候補であり、主張ではない。',
        'The written-order trees derive on the surface. For the reading order, 4 cases derive by another bracketing or another argument choice, and 11 need one displacement. Every movement is a candidate, not a claim.') + '</p>'
    for i, t in enumerate(D['transpositions'], 1):
        cj, ce, cs = CAND[t['label']]
        uid = f't{i}'
        extra = ''
        if t['readingDerives']:
            extra = brk(f'<code>{html.escape(t["reading"])}</code>', bi('読む順の殻', 'Reading-order shell'))
        elif cs:
            extra = brk(f'<code>{html.escape(cs)}</code>', bi('候補', 'Candidate'))
        b += card(uid, t['writtenStruct'], t['codes'], t['boxes'],
              f'<span class="meta"><b>{html.escape(t["label"])}</b> · <a href="/read/{t["sec"]}">{secl(t["sec"])}</a> · {bi("行", "line")} {html.escape(t["line"])} · #{", ".join(map(str, t["quads"]))}</span>'
              f'<span class="meta">{bi("書く順", "written")}: {glyphs(t["codes"])} — {bi("読む順", "read")}: {glyphs(t["readingCodes"])}</span>'
              + brk('<code>' + html.escape(t['written']) + '</code>', bi('書いた順の殻', 'Written-order shell')) + extra + f'<p><small>{bi(cj, ce)}</small></p>')
    b += f'<h3>{bi("書いた記号の順が転写の順と違う語 " + str(len(D["flagged"])), str(len(D["flagged"])) + " words whose written sign order differs from transliteration order")}</h3><p>' + bi(
        f'読める節の {m["checkedWords"]} 語で、書いた順の記号の音価と転写の順を比べた。その比較に使った語の資料は公開しないので、ここには方形の記号、行、節だけを挙げる。一部はこの検査の作り物であり、一部は本当の書記上の転置かもしれない。まだ分析していない。',
        f'For {m["checkedWords"]} words in the readable sections, the sign values in written order were compared with the order of the transliteration. The word data used for that comparison is not published, so only the signs of the quadrats, the line and the section are listed here. Some are artefacts of the check, and some may be real graphic transpositions. Not yet analysed.') + '</p><ul>'
    for f in D['flagged']:
        b += f'<li><a href="/read/{f["sec"]}">{secl(f["sec"])}</a> · {bi("行", "line")} {html.escape(f["line"] or "")} · #{", ".join(map(str, f["quads"]))} · {glyphs(f["codes"])}</li>'
    b += '</ul>'
    b += f'<h3>{bi("傷んだ節", "Damaged sections")}</h3><p>' + bi('傷んだ節の方形は、転置の例のほかには地図にしない。', 'Quadrats in damaged sections are not mapped, except for the transposition cases.') + '</p><ul>'
    for s, n in D['damagedSections'].items():
        b += f'<li><a href="/read/{s}">{secl(s)}</a>: {bi(f"方形 {n}", f"{n} quadrats")}</li>'
    b += '</ul>'
    b += f'<h2>{bi("限界", "Limitations")}</h2><ul>'
    b += '<li>' + bi('幾何は測ったものではなく推定である（同じ幅・同じ高さ、TEI の角の名をそのまま）。だから書いた順の結果は循環しており、情報は対照と転置にある。', 'The geometry is inferred, not measured (equal widths and heights, TEI corner names taken literally). So the written-order result is circular, and the information is in the control and the transpositions.') + '</li>'
    b += '<li>' + bi('mtw=tw の「動きはいらない」は、等幅の格子の仮定による。写真での確認はまだである。', 'The “no movement” result for mtw=tw rests on the equal-width grid assumption. It has not been checked against a photograph.') + '</li>'
    b += '<li>' + bi('TEI には Unicode のエジプト書式制御（U+13430–U+13438）がない。方形の構造は &lt;seg&gt; の rendition と rend だけから来る。', 'The TEI has no Unicode Egyptian format controls (U+13430–U+13438). The quadrat structure comes only from the rendition and rend of &lt;seg&gt;.') + '</li>'
    b += '<li>' + bi('転置 15 の外では、読む順は TEI の順と同じとみなした。上の 31 語は、それが近似でしかないことを示す。', 'Outside the 15 transpositions, reading order was taken to equal the TEI order. The 31 words above show that this is only approximately true.') + '</li></ul>'
    return b
