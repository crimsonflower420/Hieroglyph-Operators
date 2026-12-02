"""Page 'variation' (backlog item 8: the same word laid out differently by period, material and copy).
Imported by build_pages.py; numbers from data/variation.json (tools/variation.py)."""
import json
from pathlib import Path
import running_layout as RL
ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'data/variation.json', encoding='utf8'))
G, W, T, WC = D['groups'], D['words'], D['texts'], D['westcar']
TLA = D['tlaCheck']

SOURCES = [
 ('Nederhof, M.-J. HieroJax, “Ancient Egyptian texts in Unicode” (text pages; repository nederhof/hierojax, commit da318801, GPL-3.0). The index separates Nederhof’s own encodings from texts “converted from original JSesh files, with kind permission from S. Rosmorduc” and texts “converted from original files in the St Andrews Corpus, originally encoded in RES”; “Automatic conversion is not a guarantee of correctness.” Read 1 Dec 2026.', 'https://nederhof.github.io/hierojax/texts/'),
 ('Nederhof, M.-J. St Andrews Corpus, PDF headers naming the printed transcription each RES text follows (read 1 Dec 2026): Westcar (Blackman 1988), Eloquent peasant (Parkinson 1991; B1 from line 33, B2 from line 91), Dispute of a man with his ba (photographs in Erman 1896, on the basis of Faulkner 1956 and Allen 2011), Shipwrecked Sailor (Blackman 1932, pp. 41–48: “For the relative positioning of signs, the encoding requires further checking against a facsimile”), Ptahhotep (Zába 1956, version of Papyrus Prisse), Ebers (Möller 1927, pp. 23–25), Second Semneh stela (Berlin 1157, Lepsius), Urkunden IV nos. 1–45 (Sethe 1927; no. 39 layout after Mariette 1880 pl. 31, no. 40 after Naville 1898 pl. 80; no. 13 is the Ebers calendar).', 'https://mjn.host.cs.st-andrews.ac.uk/egyptian/texts/corpus/pdf/'),
 ('Rosmorduc, S. JSesh files on HieroJax: “P. Berlin 3033” and “P. Prisse: Teaching of Kagemni” (subtitle “Teaching of Kagemni; Sethe, Lesestücke”), “Typed by S. Rosmorduc in JSesh, licence: Creative commons CC-BY”.', 'https://nederhof.github.io/hierojax/texts/PBerlin3033.html'),
 ('British Museum collection records, read 1 Dec 2026: EA 614 (11th Dynasty, limestone), EA 101, 162, 562, 567, 574, 581, 586 (12th Dynasty, limestone).', 'https://www.britishmuseum.org/collection/object/Y_EA101'),
 ('Allen, J. P. <i>Middle Egyptian</i>, 2nd ed., Cambridge University Press, 2010, p. 10 (checked on the page image): Middle Kingdom = Dynasties 11–13; New Kingdom begins with Dynasty 18; Tutankhamun among Akhenaten’s successors at the end of Dynasty 18.', ''),
 ('Poe, W. C. <i>The Writing of a Skillful Scribe</i>, Santa Rosa, CA, 2010, Preface pp. [iii]–iv (checked on the page images): his hieroglyphic transcription “follows the arrangement of the hieratic glyphs. Sometimes this results in an arrangement of hieroglyphs that does not conform to the usual hieroglyphic practice”; P. Hermitage 1115 is in columns in lines 1–123 and 177–189 and in horizontal lines in 124–176; Golénischeff dates it no later than Senusret II.', 'https://egyptologyforum.org/bbs/Stableford/Poe%2C%20The_Writing_of_a_Skillful_Scribe_An_intr.pdf'),
 ('Thesaurus Linguae Aegyptiae on Hugging Face (CC BY-SA 4.0): Earlier Egyptian v18 and Late Egyptian v19 (revision 8af85941). Neither has format controls (counts on the page). AES (Schweitzer), commit 35276d25: sign lists without layout.', 'https://huggingface.co/thesaurus-linguae-aegyptiae'),
]

ORDER = ['stelaeMK', 'stelaMKres', 'hieraticRES', 'tutNK', 'urkNK', 'ebersNK', 'controlJSesh']
SHORT = {'stelaeMK': ('中王国の石碑', 'MK stelae'), 'stelaMKres': ('Berlin 1157', 'Berlin 1157'), 'hieraticRES': ('ヒエラティック転写', 'hieratic transcr.'),
         'tutNK': ('ツタンカーメン', 'Tutankhamun'), 'urkNK': ('Urk. IV', 'Urk. IV'), 'ebersNK': ('エーベルス', 'Ebers'), 'controlJSesh': ('JSesh 対照', 'JSesh control')}
ENC = {'manual': ('Nederhof 手入力', 'Nederhof, manual'), 'RES': ('RES（St Andrews）', 'RES (St Andrews)'), 'JSesh': ('JSesh（Rosmorduc）', 'JSesh (Rosmorduc)')}
PER = {'MK': ('中王国', 'Middle Kingdom'), 'NK': ('新王国', 'New Kingdom'), 'NK (early 18th Dynasty)': ('新王国（第18王朝前半）', 'New Kingdom (early 18th Dynasty)'),
       'MK (texts; manuscript dates not checked except P. Hermitage 1115)': ('中王国の作品（写本の年代は P. Hermitage 1115 以外未確認）', 'Middle Kingdom texts (manuscript dates not checked except P. Hermitage 1115)'), '-': ('—', '—')}
U = {'D2': '\U00013077', 'Z1': '\U000133E4', 'R4': '\U000132B5', 'X1': '\U000133CF', 'Q3': '\U000132AA'}
VJ, HJ = '\U00013430', '\U00013431'


def pc(a, b): return f'{100 * a / b:.0f}%' if b else '—'


def cls(w, g):
    return W[w]['byGroup'][g]['classes'] or {}


def pages(bi):
    hr = {g: cls('hr', g) for g in ORDER}; hrn = {g: W['hr']['byGroup'][g]['n'] for g in ORDER}
    ht = {g: W['Htp']['byGroup'][g]['signatures'] for g in ORDER}; htn = {g: W['Htp']['byGroup'][g]['n'] for g in ORDER}
    MON = '[⿱ R4 [⿰ X1 Q3]]'; HIE = '[⿱ R4 X1] | Q3'
    def htmon(g): return ht[g].get(MON, 0) + ht[g].get('[enc ' + MON + ']', 0)
    hier_hr_n = hrn['hieraticRES'] + hrn['ebersNK']; hier_hr_st = hr['hieraticRES'].get('⿱', 0) + hr['ebersNK'].get('⿱', 0)
    hier_hr_side = hr['hieraticRES'].get('⿰', 0) + hr['ebersNK'].get('⿰', 0)
    pt = {p: W['hr']['byGroup'][T[p]['group']]['perText'].get(p, {}) for p in T}
    herm = W['hr']['byOrientation']
    wc = WC; mr = wc['marginRES']
    cm = {(r['RES'], r['JSesh']): r['n'] for r in wc['confusion']}
    st_keep = cm.get(('⿱', '⿱'), 0); side_keep = cm.get(('⿰', '⿰'), 0); side_apart = cm.get(('⿰', 'apart'), 0)
    pr = D['prisse']

    # group table
    def grow(g):
        x = G[g]; sh = x['share']
        return (f'<tr><td>{bi(x["ja"], x["en"])}</td><td>{bi(*ENC[x["enc"]])}</td><td>{bi(*PER[x["period"]])}</td>'
                f'<td class="num">{x["texts"]}</td><td class="num">{x["signs"]:,}</td><td class="num">{x["signsPerGroup"]}</td>'
                f'<td class="num">{pc(x["relations"].get("⿱", 0), x["pairs"])}</td><td class="num">{pc(x["relations"].get("⿰", 0), x["pairs"])}</td>'
                f'<td class="num">{pc(x["relations"].get("apart", 0), x["pairs"])}</td></tr>')
    gtable = ('<div class="table-scroll"><table><tr><th>' + bi('群', 'group') + '</th><th>' + bi('符号化', 'encoding') + '</th><th>' + bi('時代', 'period') +
              '</th><th class="num">' + bi('テキスト', 'texts') + '</th><th class="num">' + bi('記号', 'signs') + '</th><th class="num">' + bi('記号／群', 'signs/group') +
              '</th><th class="num">⿱</th><th class="num">⿰</th><th class="num">' + bi('別の群', 'apart') + '</th></tr>' + ''.join(grow(g) for g in ORDER) + '</table></div>')

    # word table (pairs)
    PAIRS = ['hr', 'ib', 'rn', 'pr', 'hm', 'mAa-xrw']
    def wcell(w, g):
        c = cls(w, g); n = W[w]['byGroup'][g]['n']
        if not n: return '<td class="num">—</td>'
        return f'<td class="num">{c.get("⿱", 0)} / {c.get("⿰", 0)} / {c.get("apart", 0)}' + (f' / {c["other"]}' if c.get('other') else '') + '</td>'
    wtable = ('<div class="table-scroll"><table><tr><th>' + bi('語（記号）', 'word (signs)') + '</th>' + ''.join(f'<th class="num">{bi(*SHORT[g])}</th>' for g in ORDER) + '</tr>' +
              ''.join(f'<tr><td>{W[w]["tr"]} <small>{" ".join(W[w]["signs"])}</small></td>' + ''.join(wcell(w, g) for g in ORDER) + '</tr>' for w in PAIRS) + '</table></div>')
    TRI = ['Htp', 'nswt', 'anx', 'imn', 'Dt', 'it', 'wsir', 'wsir2']
    def tcell(w, g):
        s = W[w]['byGroup'][g]['signatures']; n = W[w]['byGroup'][g]['n']
        if not n: return '<td>—</td>'
        return '<td><small>' + '<br>'.join(f'{k} <b>{v}</b>' for k, v in list(s.items())[:3]) + (' …' if len(s) > 3 else '') + '</small></td>'
    ttable = ('<div class="table-scroll"><table><tr><th>' + bi('語', 'word') + '</th>' + ''.join(f'<th>{bi(*SHORT[g])}</th>' for g in ORDER) + '</tr>' +
              ''.join(f'<tr><td>{W[w]["tr"]}<br><small>{" ".join(W[w]["signs"])}</small></td>' + ''.join(tcell(w, g) for g in ORDER) + '</tr>' for w in TRI) + '</table></div>')

    # per-text hr table for the RES hieratic group, Ebers, Urk IV sum, controls
    def prow(p):
        c = pt[p]; s = sum(c.values())
        st = sum(v for k, v in c.items() if k.startswith('[⿱')); sd = sum(v for k, v in c.items() if k.startswith('[⿰')); ap = sum(v for k, v in c.items() if '|' in k)
        return f'<tr><td>{T[p]["label"]}</td><td><small>{T[p]["follows"] or "—"}</small></td><td class="num">{st}</td><td class="num">{sd}</td><td class="num">{ap}</td><td class="num">{s}</td></tr>'
    plist = ['PWestcar', 'PBerlin3023', 'PBerlin3025', 'PBerlin3024', 'PHermitage1115', 'PPrisseTeachingPtahhotep', 'PBerlin10499', 'PEbers', 'PBerlin3033', 'PPrisseTeachingKagemni', 'StelaBerlin1157']
    urk_texts = [p for p in T if T[p]['group'] == 'urkNK' and pt[p]]
    ptable = ('<div class="table-scroll"><table><tr><th>' + bi('テキスト', 'text') + '</th><th>' + bi('符号化が従う転写', 'transcription followed') + '</th><th class="num">⿱</th><th class="num">⿰</th><th class="num">' +
              bi('別の群', 'apart') + '</th><th class="num">n</th></tr>' + ''.join(prow(p) for p in plist) +
              f'<tr><td>{bi(f"Urk. IV（{len(urk_texts)}）", f"Urk. IV ({len(urk_texts)})")}</td><td><small>Sethe 1927</small></td><td class="num">{hr["urkNK"].get("⿱", 0)}</td><td class="num">{hr["urkNK"].get("⿰", 0)}</td><td class="num">{hr["urkNK"].get("apart", 0)}</td><td class="num">{hrn["urkNK"]}</td></tr>'
              f'<tr><td>{bi("中王国の石碑（8）", "MK stelae (8)")}</td><td><small>{bi("Nederhof（自身の入力）", "Nederhof (own encoding)")}</small></td><td class="num">{hr["stelaeMK"].get("⿱", 0)}</td><td class="num">{hr["stelaeMK"].get("⿰", 0)}</td><td class="num">{hr["stelaeMK"].get("apart", 0)}</td><td class="num">{hrn["stelaeMK"]}</td></tr>'
              f'<tr><td>{bi("ツタンカーメン（2）", "Tutankhamun (2)")}</td><td><small>Nederhof</small></td><td class="num">{hr["tutNK"].get("⿱", 0)}</td><td class="num">{hr["tutNK"].get("⿰", 0)}</td><td class="num">{hr["tutNK"].get("apart", 0)}</td><td class="num">{hrn["tutNK"]}</td></tr></table></div>')

    ctable = ('<div class="table-scroll"><table><tr><th>RES ＼ JSesh</th>' + ''.join(f'<th class="num">{k}</th>' for k in ['⿱', '⿰', 'ins', 'apart', 'enc']) + '</tr>' +
              ''.join(f'<tr><td>{a if a != "apart" else bi("別の群", "apart")}</td>' + ''.join(f'<td class="num">{cm.get((a, b), 0) or ""}</td>' for b in ['⿱', '⿰', 'ins', 'apart', 'enc']) + '</tr>' for a in ['⿱', '⿰', 'ins', 'apart']) + '</table></div>')

    hc = herm.get('PHermitage1115|col', {}); hrw = herm.get('PHermitage1115|row', {})
    t_e = TLA['tlaEarlierEgyptianV18']; t_l = TLA['tlaLateEgyptianV19']

    def joined(w, g):
        sg = W[w]['byGroup'][g]['signatures']; n = W[w]['byGroup'][g]['n']
        return sum(v for k, v in sg.items() if k.startswith('[⿰') or k.startswith('[enc [⿰')), n
    jn = {w: {g: joined(w, g) for g in ORDER} for w in ('nswt', 'anx', 'it')}
    man = [sum(jn['nswt'][g][i] for g in ('stelaeMK', 'tutNK')) for i in (0, 1)]
    nj_ja = (f"nswt・ꜥnḫ・jt では、後ろの二記号を重ねることはどの群でも同じである。違うのは、最初の記号をその横に並べて一つの群にするか（⿰）であり、nswt ではヒエラティックの転写で{jn['nswt']['hieraticRES'][0]}/{jn['nswt']['hieraticRES'][1]}、Urk. IV で{jn['nswt']['urkNK'][0]}/{jn['nswt']['urkNK'][1]}、Nederhof 自身の記念物の入力で{man[0]}/{man[1]}、jt では転写で{jn['it']['hieraticRES'][0]}/{jn['it']['hieraticRES'][1]}、Urk. IV で{jn['it']['urkNK'][0]}/{jn['it']['urkNK'][1]}である。ここでも揺れるのは⿰である。")
    nj_en = (f"In nswt, ꜥnḫ and jt, stacking the last two signs is the same in every group. What differs is whether the first sign joins them side by side in one group (⿰): for nswt {jn['nswt']['hieraticRES'][0]}/{jn['nswt']['hieraticRES'][1]} in the hieratic transcriptions, {jn['nswt']['urkNK'][0]}/{jn['nswt']['urkNK'][1]} in Urk. IV and {man[0]}/{man[1]} in Nederhof's own encodings of monuments; for jt {jn['it']['hieraticRES'][0]}/{jn['it']['hieraticRES'][1]} in the transcriptions and {jn['it']['urkNK'][0]}/{jn['it']['urkNK'][1]} in Urk. IV. Here too it is ⿰ that varies.")
    q_st = U['D2'] + VJ + U['Z1']; q_sd = U['D2'] + HJ + U['Z1']
    q_hm = U['R4'] + VJ + U['X1'] + HJ + U['Q3']; q_hh = U['R4'] + VJ + U['X1']
    ex_trees = RL.legend_html(bi)
    for ja, en, expr in (
        ('ḥr・上下', 'ḥr, one above the other', '[⿱ D2 Z1]'),
        ('ḥr・左右', 'ḥr, side by side', '[⿰ D2 Z1]'),
        ('ḥtp・一つの方形', 'ḥtp, one quadrat', '[⿱ R4 [⿰ X1 Q3]]'),
        ('ḥtp・二つの群', 'ḥtp, two groups', '[⿱ R4 X1] | Q3'),
    ):
        tree, signs = RL.parse_layout_expr(expr)
        ex_trees += f'<h3>{bi(ja, en)}</h3>' + RL.layers_html(bi, signs, tree, expr, None, None)

    body = f'''
<p class="tag">{bi("探索・2026年12月1日", "Exploration · 1 Dec 2026")}</p>
<h1>{bi("同じ語、違う配置", "Same word, different layout")}</h1>
<p class="lede">{bi(
 f"同じ記号列で書かれた語が、時代・素材・写しの種類によって方形の中でどう違って並べられるかを、配置の木（層 A）で数えた。使ったのは、配置が符号化されている唯一の手元のコーパス、Nederhof の HieroJax のテキスト群である。結論を先に書く。この符号化のなかでは、配置の違いは時代よりも<b>写しの種類</b>に沿う。記念物の写しでは ḥr（D2 Z1）を上下に重ねる（Urk. IV で{hr['urkNK'].get('⿱',0)}/{hrn['urkNK']}）のに対し、ヒエラティック写本の翻字転写ではほとんど重ねない（{hier_hr_st}/{hier_hr_n}）。新王国どうしのエーベルス・パピルスと Urk. IV でも、この差は同じ向きに出る。",
 f"How a word written with the same signs is arranged differently in the quadrat by period, material and kind of copy, counted on layout trees (layer A). The only corpus at hand that encodes layout is Nederhof's set of HieroJax texts. The result first: within these encodings, layout differences follow <b>the kind of copy</b> more than the period. Copies of monuments stack ḥr (D2 Z1) one sign above the other ({hr['urkNK'].get('⿱',0)}/{hrn['urkNK']} in Urk. IV), while hieroglyphic transcriptions of hieratic manuscripts almost never do ({hier_hr_st}/{hier_hr_n}). The difference points the same way between Papyrus Ebers and Urk. IV, which are both New Kingdom.")}</p>

<h2>{bi("1. 配置の情報をもつデータ", "1. Which data carry layout")}</h2>
<p>{bi(
 f"年代つきの大きなコーパスである TLA には、配置がない。Hugging Face の TLA 初期エジプト語 v18 では {t_e['sentences']:,} 文のうち、Late Egyptian v19 では {t_l['sentences']:,} 文のうち、書式制御文字（U+13430–U+1345F）を含む文は {t_e['withFormatControls']} と {t_l['withFormatControls']} である。AES の記号欄も、配置の演算子のないハイフン区切りの記号列である。したがって TLA の年代情報を、そのまま配置の比較に使うことはできない。",
 f"The large dated corpus, the TLA, has no layout. In TLA Earlier Egyptian v18 on Hugging Face, {t_e['withFormatControls']} of {t_e['sentences']:,} sentences contain a format control (U+13430–U+1345F); in Late Egyptian v19, {t_l['withFormatControls']} of {t_l['sentences']:,}. The AES sign field is likewise a hyphen-separated sign list without layout operators. So the TLA dates cannot be used directly for a layout comparison.")}</p>
<p>{bi(
 "配置をもつのは HieroJax の122ページである。符号化は三系統に分かれ、各ページがどれかを書いている。(1) Nederhof 自身の Unicode 入力（大英博物館の石碑、ツタンカーメン）、(2) St Andrews コーパスの RES からの自動変換（Nederhof。PDF の見出しが、従った印刷の転写を名指す）、(3) Rosmorduc が JSesh で入力したファイルの自動変換（CC BY）。HieroJax 自身が「自動変換は正しさの保証ではない」と書いている。比較は、同じ符号化系統の中で、時代・素材の根拠を確かめられたテキストだけで行う。",
 "Layout is on the 122 HieroJax text pages. Their encodings fall into three lines, and each page says which: (1) Nederhof's own Unicode encodings (British Museum stelae, Tutankhamun); (2) automatic conversions of his RES files in the St Andrews corpus, whose PDF headers name the printed transcription followed; (3) automatic conversions of files typed in JSesh by S. Rosmorduc (CC BY). HieroJax itself says that automatic conversion is not a guarantee of correctness. Comparisons are made inside one encoding line, and only with texts whose period and material could be checked.")}</p>
{gtable}
<p><small>{bi(
 "記号／群 = 上位の群（方形、または単独の記号）あたりの記号数。⿱・⿰・別の群 = 隣り合う二記号の関係（最も近い共通の節点の演算子）。差し込みと囲み（カルトゥーシュ）は表から省いた。根拠：中王国の石碑は大英博物館の記録（EA 614 は第11王朝、ほかは第12王朝、すべて石灰岩）、時代区分は Allen 2010, p. 10。Urk. IV は Sethe 1927（Urkunden der 18. Dynastie）の写し。",
 "signs/group = signs per top-level group (a quadrat or a lone sign). ⿱, ⿰, apart = the relation of two adjacent signs (operator at their nearest common node). Insertions and enclosures (cartouches) are left out of the table. Basis: British Museum records for the stelae (EA 614 11th Dynasty, the others 12th, all limestone); periods from Allen 2010, p. 10. Urk. IV is Sethe's 1927 copy (Urkunden der 18. Dynastie).")}</small></p>

<h2>{bi("2. 数え方", "2. How it was counted")}</h2>
<ul>
<li>{bi("「同じ語」は、決まった記号列（例：ḥr = D2 Z1）が読みの順に続けて現れる箇所である。見出し語は付けていない。したがって一致は同じ綴りであり、同じ綴りの別の語（「顔」と前置詞の ḥr）を含む。", "A “same word” is a fixed sign sequence (e.g. ḥr = D2 Z1) occurring consecutively in reading order. No lemmas are attached, so a match is the same spelling, and it includes different words with that spelling (ḥr “face” and the preposition ḥr).")}</li>
<li>{bi("各一致について、それがかかる群の配置の木を、一致した記号だけに切り詰めて書く。[⿱ a b] は一つの群で上下、[⿰ a b] は一つの群で左右、a | b は別々の群である。", "For each match, the layout tree of the groups it touches is written cut down to the matched signs: [⿱ a b] one above the other in one group, [⿰ a b] side by side in one group, a | b in different groups.")}</li>
<li>{bi("配置はすべて符号化した人のもの（RES と JSesh では、従った印刷の転写のもの）であり、原資料の模写ではない。原資料の配置が符号化に写っているかは、別に確かめるべき問いとして OPEN に置く。", "Every layout is the encoder's (for RES and JSesh, that of the printed transcription followed). None is a facsimile of the source. Whether the source's own layout is captured is a separate question and stays OPEN.")}</li>
</ul>
<div class="qrow"><span data-q="{q_st}" data-size="2.6em"></span><span data-q="{q_sd}" data-size="2.6em"></span><span data-q="{q_hm}" data-size="2.6em"></span><span data-q="{q_hh}" data-size="2.6em"></span><span data-q="{U['Q3']}" data-size="2.6em"></span></div>
<p><small>{bi("左から：ḥr [⿱ D2 Z1]、ḥr [⿰ D2 Z1]、ḥtp [⿱ R4 [⿰ X1 Q3]]、ḥtp [⿱ R4 X1] | Q3（二つの群）。このサイトの簡易レイアウトで描いた説明図である。", "From left: ḥr [⿱ D2 Z1], ḥr [⿰ D2 Z1], ḥtp [⿱ R4 [⿰ X1 Q3]], ḥtp [⿱ R4 X1] | Q3 (two groups). Explanatory drawings in this site's schematic layout.")}</small></p>
<p>{bi(
 "下の四つの木は、いま挙げた配置の括弧そのものである。群の境「|」は、結合子のない列として LINE と描く。このページは配置だけを数えるので、層 B は OPEN であり、はたらきは作らない。層 A に主要部はない。数は変えていない。どの木も HYPOTHESIS である。",
 "The four trees below are those layout brackets. The group boundary “|” is drawn as LINE, a row with no joiner. This page counts layout only, so layer B is OPEN and no function is made up. Layer A is headless. The counts are unchanged. Every tree is HYPOTHESIS.")}</p>
{ex_trees}

<h2>{bi("3. 二記号の語：⿱ / ⿰ / 別の群", "3. Two-sign words: ⿱ / ⿰ / apart")}</h2>
{wtable}
<p>{bi(
 f"ḥr と jb がいちばんはっきりしている。ヒエラティックの転写（RES）では ḥr は⿰が{hr['hieraticRES'].get('⿰',0)}、⿱が{hr['hieraticRES'].get('⿱',0)}、別の群が{hr['hieraticRES'].get('apart',0)}であり、Urk. IV では⿱が{hr['urkNK'].get('⿱',0)}、⿰が{hr['urkNK'].get('⿰',0)}である。jb（F34 Z1）も、転写では⿰が{cls('ib','hieraticRES').get('⿰',0)}/{W['ib']['byGroup']['hieraticRES']['n']}、Urk. IV では⿱が{cls('ib','urkNK').get('⿱',0)}/{W['ib']['byGroup']['urkNK']['n']}である。rn（D21 N35）はほとんどの群で⿱が多く、ḥm（U36 Z1）はどの群でも⿱がない。つまり、写しの種類で配置が分かれる語と、分かれない語がある。",
 f"ḥr and jb are the clearest. In the hieratic transcriptions (RES), ḥr is ⿰ {hr['hieraticRES'].get('⿰',0)} times, ⿱ {hr['hieraticRES'].get('⿱',0)}, apart {hr['hieraticRES'].get('apart',0)}; in Urk. IV it is ⿱ {hr['urkNK'].get('⿱',0)} and ⿰ {hr['urkNK'].get('⿰',0)}. jb (F34 Z1) is ⿰ in {cls('ib','hieraticRES').get('⿰',0)}/{W['ib']['byGroup']['hieraticRES']['n']} in the transcriptions and ⿱ in {cls('ib','urkNK').get('⿱',0)}/{W['ib']['byGroup']['urkNK']['n']} in Urk. IV. rn (D21 N35) is mostly ⿱ in most groups, and ḥm (U36 Z1) is never ⿱ in any group. So some words split by kind of copy and others do not.")}</p>

<h2>{bi("4. 三記号の語", "4. Three-sign words")}</h2>
{ttable}
<p>{bi(
 f"ḥtp（R4 X1 Q3）は二つの形に分かれる。記念物の写しでは R4 の下に X1 と Q3 を左右に並べて一つの方形にする（中王国の石碑で{htmon('stelaeMK')}/{htn['stelaeMK']}、Urk. IV で{htmon('urkNK')}/{htn['urkNK']}、カルトゥーシュの中を含む）。ヒエラティックの転写では R4 の下に X1 だけを置き、Q3 を次の群に出す（{ht['hieraticRES'].get(HIE,0)}/{htn['hieraticRES']}）。中王国の石碑と新王国の Urk. IV が同じ形をとるので、この分かれ目は時代ではなく写しの種類にある。{nj_ja}",
 f"ḥtp (R4 X1 Q3) splits into two forms. Copies of monuments put X1 and Q3 side by side under R4 in one quadrat ({htmon('stelaeMK')}/{htn['stelaeMK']} on the Middle Kingdom stelae, {htmon('urkNK')}/{htn['urkNK']} in Urk. IV, counting those inside cartouches). The hieratic transcriptions put only X1 under R4 and move Q3 to the next group ({ht['hieraticRES'].get(HIE,0)}/{htn['hieraticRES']}). Since the Middle Kingdom stelae and the New Kingdom Urk. IV take the same form, the split lies in the kind of copy, not in the period. {nj_en}")}</p>
<p>{bi(
 f"Wsjr は配置より先に記号の順が揺れる。中王国の石碑では Q1 D4 が{W['wsir']['byGroup']['stelaeMK']['n']}、D4 Q1 が{W['wsir2']['byGroup']['stelaeMK']['n']}、ツタンカーメンでは D4 Q1 が{W['wsir2']['byGroup']['tutNK']['n']}で Q1 D4 は{W['wsir']['byGroup']['tutNK']['n']}である。数が少なく、二つの物しかないので、時代の傾向かどうかは OPEN である。",
 f"For Wsjr the sign order varies before the layout does. The Middle Kingdom stelae have Q1 D4 {W['wsir']['byGroup']['stelaeMK']['n']} times and D4 Q1 {W['wsir2']['byGroup']['stelaeMK']['n']}; Tutankhamun has D4 Q1 {W['wsir2']['byGroup']['tutNK']['n']} times and Q1 D4 {W['wsir']['byGroup']['tutNK']['n']}. The counts are small and come from two objects, so whether this is a period trend is OPEN.")}</p>

<h2>{bi("5. 時代か、写しの種類か：ḥr をテキストごとに", "5. Period or kind of copy: ḥr text by text")}</h2>
{ptable}
<p>{bi(
 f"エーベルス・パピルスは、Sethe が第18王朝の文書に数えている（その暦が Urkunden der 18. Dynastie の第13番である）新王国の写本であり、Möller の転写に従う符号化では ḥr が{pt['PEbers'].get('[⿰ D2 Z1]',0)}回とも⿰である。同じ RES 系統、同じ時代の Urk. IV は{hr['urkNK'].get('⿱',0)}/{hrn['urkNK']}が⿱である。中王国の側でも、転写されたパピルスは⿰か別の群、石碑 Berlin 1157 は⿱である。時代をそろえても差が残り、写しの種類をそろえると時代による差は見えない。この符号化のなかでは、ḥr の配置を決めているのは写しの種類である。",
 f"Papyrus Ebers is a New Kingdom manuscript that Sethe counts among the documents of the 18th Dynasty (its calendar is no. 13 of Urkunden der 18. Dynastie), and in the encoding that follows Möller's transcription ḥr is ⿰ all {pt['PEbers'].get('[⿰ D2 Z1]',0)} times. Urk. IV, in the same RES line and of the same period, has ⿱ in {hr['urkNK'].get('⿱',0)}/{hrn['urkNK']}. On the Middle Kingdom side too, the transcribed papyri have ⿰ or apart and the stela Berlin 1157 has ⿱. Holding period fixed the difference stays, and holding the kind of copy fixed no period difference shows. Within these encodings, what decides the layout of ḥr is the kind of copy.")}</p>
<p>{bi(
 f"ただし、記念物を Nederhof 自身が入力した群では、⿱ と ⿰ が半々に近い（中王国の石碑 ⿱{hr['stelaeMK'].get('⿱',0)}・⿰{hr['stelaeMK'].get('⿰',0)}、ツタンカーメン ⿱{hr['tutNK'].get('⿱',0)}・⿰{hr['tutNK'].get('⿰',0)}）。Urk. IV のほぼ一様な⿱は、記念物そのものの性質というより、Sethe の印刷の写しの慣習である可能性がある（HYPOTHESIS）。",
 f"But where Nederhof encoded monuments himself, ⿱ and ⿰ are close to even (Middle Kingdom stelae ⿱ {hr['stelaeMK'].get('⿱',0)}, ⿰ {hr['stelaeMK'].get('⿰',0)}; Tutankhamun ⿱ {hr['tutNK'].get('⿱',0)}, ⿰ {hr['tutNK'].get('⿰',0)}). The nearly uniform ⿱ of Urk. IV may be a habit of Sethe's printed copy rather than a property of the monuments themselves (HYPOTHESIS).")}</p>
<p>{bi(
 f"P. Hermitage 1115（難破した水夫）は、Poe 2010 によれば1–123行と177–189行が縦の列、124–176行が横の行で書かれている。符号化では ḥr が列で ⿱{hc.get('⿱',0)}・⿰{hc.get('⿰',0)}・別の群{hc.get('apart',0)}、行で別の群{hrw.get('apart',0)}である。転写側でも重ねるのは列の中だけであるが、数は小さく、St Andrews の見出しはこの符号化の記号の相対位置を「模写と照らしてさらに確かめる必要がある」と書いている。",
 f"P. Hermitage 1115 (the Shipwrecked Sailor) is written in vertical columns in lines 1–123 and 177–189 and in horizontal lines in 124–176 (Poe 2010). In the encoding, ḥr is ⿱ {hc.get('⿱',0)}, ⿰ {hc.get('⿰',0)}, apart {hc.get('apart',0)} in the columns and apart {hrw.get('apart',0)} in the lines. Even in the transcription the stacking happens only in columns, but the numbers are small, and the St Andrews header says the relative positioning of signs in this encoding “requires further checking against a facsimile”.")}</p>

<h2>{bi("6. 符号化する人の差：同じパピルス、二つの符号化", "6. Encoder practice: one papyrus, two encodings")}</h2>
<p>{bi(
 f"パピルス・ウェストカー（Berlin 3033）には、RES 版（Nederhof、Blackman 1988 に従う）と JSesh 版（Rosmorduc、従った転写は書かれていない）の二つがある。同じ行番号をもつ{wc['labelsShared']}行を行ごとに並べ合わせ、両方で続いている隣り合う二記号 {wc['pairs']:,} 組の関係を比べた。一致は {wc['agree']:,} 組（{pc(wc['agree'], wc['pairs'])}）である。",
 f"Papyrus Westcar (Berlin 3033) exists in two encodings: RES (Nederhof, following Blackman 1988) and JSesh (Rosmorduc; the transcription followed is not stated). The {wc['labelsShared']} lines with the same line number were aligned line by line, and the relation of {wc['pairs']:,} adjacent sign pairs present in both was compared. They agree in {wc['agree']:,} pairs ({pc(wc['agree'], wc['pairs'])}).")}</p>
{ctable}
<p>{bi(
 f"不一致はほぼ一か所に集まる。RES の⿱ {mr.get('⿱',0)} 組のうち JSesh でも⿱なのは {st_keep}（{pc(st_keep, mr.get('⿱',0))}）であるのに対し、RES の⿰ {mr.get('⿰',0)} 組のうち JSesh でも⿰なのは {side_keep}（{pc(side_keep, mr.get('⿰',0))}）で、{side_apart} 組は JSesh で別の群になる。ḥr はこの不一致の典型で、並べ合わせた箇所の RES の⿰ {sum(r['n'] for r in wc['hr'])} 回がすべて JSesh では別の群である。上下に重ねることは符号化する人が変わっても保たれ、左右に並べて一つの群にするかどうかは人によって変わる。",
 f"The disagreement sits almost in one place. Of the {mr.get('⿱',0)} pairs RES stacks (⿱), JSesh stacks {st_keep} ({pc(st_keep, mr.get('⿱',0))}); of the {mr.get('⿰',0)} pairs RES joins side by side (⿰), JSesh does so for {side_keep} ({pc(side_keep, mr.get('⿰',0))}) and leaves {side_apart} as separate groups. ḥr is the typical case: all {sum(r['n'] for r in wc['hr'])} aligned RES ⿰ become separate groups in JSesh. Stacking survives a change of encoder; whether two side-by-side signs form one group depends on who encodes.")}</p>
<p>{bi(
 f"従った転写による違いは、パピルス・プリスの二つの作品にも見える。プタハヘテプ（RES、Zába 1956 に従う）では ḥr は⿰{pr['PPrisseTeachingPtahhotep'].get('[⿰ D2 Z1]',0)}・別の群{pr['PPrisseTeachingPtahhotep'].get('D2 | Z1',0)}、カゲムニ（JSesh、Sethe『Lesestücke』に従う）では⿱{pr['PPrisseTeachingKagemni'].get('[⿱ D2 Z1]',0)}である。一つの写本の中で、ḥr の⿰と⿱は、どの現代の転写に従ったかで入れ替わる。",
 f"A difference by transcription followed also shows on Papyrus Prisse, which carries two works. In Ptahhotep (RES, following Zába 1956) ḥr is ⿰ {pr['PPrisseTeachingPtahhotep'].get('[⿰ D2 Z1]',0)} and apart {pr['PPrisseTeachingPtahhotep'].get('D2 | Z1',0)}; in Kagemni (JSesh, following Sethe's Lesestücke) it is ⿱ {pr['PPrisseTeachingKagemni'].get('[⿱ D2 Z1]',0)}. Within one manuscript, ⿰ and ⿱ for ḥr swap with the modern transcription followed.")}</p>

<h2>{bi("7. 何が言え、何が言えないか", "7. What can and cannot be said")}</h2>
<ul>
<li>{bi("<b>言えること。</b>この符号化のなかで、同じ綴りの配置は、時代よりも写しの種類（記念物の写しか、ヒエラティックの翻字転写か）と、従った転写・符号化する人によって変わる。⿱ は符号化をまたいで安定し、⿰ は不安定である。", "<b>What can be said.</b> Within these encodings the layout of one spelling changes more with the kind of copy (copy of a monument, or hieroglyphic transcription of hieratic) and with the transcription or encoder followed than with period. ⿱ is stable across encodings; ⿰ is not.")}</li>
<li>{bi("<b>HYPOTHESIS。</b>転写の⿰（ḥr・jb）と ḥtp の Q3 の切り離しは、ヒエラティックの書き方を写している。Poe 2010 は自分の転写について、ヒエラティックの記号の並びに従い、そのため通常のヒエログリフの慣習に合わない並びになることがあると書いている（Preface, p. [iii]）。またウェストカーの二つの符号化が⿰でだけ食い違うことは、⿰が原資料の情報としては弱いことを示す。", "<b>HYPOTHESIS.</b> The transcriptions' ⿰ (ḥr, jb) and the detached Q3 of ḥtp copy the way hieratic was written. Poe 2010 says of his own transcription that it follows the arrangement of the hieratic signs and so sometimes departs from usual hieroglyphic practice (Preface, p. [iii]). And the two Westcar encodings disagree only on ⿰, which marks ⿰ as weak evidence about the source.")}</li>
<li>{bi("<b>OPEN。</b>原資料の配置そのもの。パピルスの写真やヒエラティックの模写と照らすまでは、どの差が写本にあり、どの差が転写にあるかは決められない。", "<b>OPEN.</b> The layout of the sources themselves. Until the papyri are checked against photographs or hieratic facsimiles, which differences are in the manuscripts and which in the transcriptions cannot be decided.")}</li>
<li>{bi("<b>OPEN。</b>時代だけの効果。配置つきで手元にあるのは中王国と第18王朝が中心で、末期王朝・プトレマイオス朝のテキストは配置つきでは見つからなかった（TLA には配置がない）。時代と写しの種類を別々に動かせるのは、ここで示した数組だけである。", "<b>OPEN.</b> The effect of period alone. What is at hand with layout is mostly Middle Kingdom and 18th Dynasty; no Late Period or Ptolemaic text with layout was found (the TLA has none). Period and kind of copy can be moved separately only in the few pairs shown here.")}</li>
<li>{bi("見出し語は付けていない。行の向き（行か列か）は大英博物館の石碑と P. Hermitage 1115 でしか分からず、それ以外では向きの影響を除けていない。", "No lemmas are attached. Line orientation (row or column) is known only for the British Museum stelae and P. Hermitage 1115; elsewhere its effect is not removed.")}</li>
</ul>

<div class="flag spec">{bi(
 "<strong>並行関係（グラントの承認待ち）。</strong>漢字にも、同じ部品を左右に並べるか上下に重ねるかだけが違う異体字がある（峰と峯、群と羣）。ここで見た ḥr の⿰と⿱は、それと同じく配置の層だけの違いで、はたらきの層（層 B）は変わらない。また、ヒエラティックの転写が通常のヒエログリフと違う並びをとることは、草書を楷書に起こすときに起こし方が分かれることに似ている。HYPOTHESIS。漢字側は数えておらず、どちらも統語の主張ではない。",
 "<strong>Parallel (for Grant to approve).</strong> Kanji too have variant forms that differ only in whether the same components sit side by side or one above the other (峰 and 峯, 群 and 羣). The ⿰ and ⿱ of ḥr seen here are likewise a difference in the layout layer only; the function layer (layer B) does not change. And a hieratic transcription departing from usual hieroglyphic arrangement resembles the way renderings diverge when cursive script is transcribed into regular script. HYPOTHESIS. The kanji side was not counted, and neither is a claim about syntax.")}</div>

<h2>{bi("未決の問い", "Open questions")}</h2>
<ul>
<li>{bi("ḥr・jb・ḥtp を、ウェストカーやプリスの写真、AKU-PAL のヒエラティックの模写と照らし、⿰と Q3 の切り離しが写本にあるかを確かめる。", "Check ḥr, jb and ḥtp against photographs of Westcar and Prisse and against AKU-PAL hieratic facsimiles, to see whether the ⿰ and the detached Q3 are in the manuscripts.")}</li>
<li>{bi("末期王朝・プトレマイオス朝の、配置つきで公開された符号化を探す。", "Find published encodings with layout for Late Period and Ptolemaic texts.")}</li>
<li>{bi("Nederhof 自身が石碑を入力したときの⿱と⿰を、写真と照らす（EA 614 などは向きが分かる）。", "Check Nederhof's own ⿱ and ⿰ on the stelae against photographs (orientation is known for EA 614 and others).")}</li>
</ul>

<h2>{bi("主張しないこと", "What is not claimed")}</h2>
<div class="flag">{bi(
 "ここでの木は配置の記述であり、統語・Merge・X バー・θ役割の主張ではない。数えたのは符号化された配置であり、原資料の配置ではない。時代・素材の根拠は、表の下と出典に書いたものだけである。",
 "The trees here describe arrangement. Nothing is claimed as syntax, Merge, X-bar or θ-roles. What was counted is the encoded layout, not the layout of the sources. The basis for each period and material is only what is written under the table and in the sources.")}</div>

<h2>{bi("出典", "Sources")}</h2>
<ul>{''.join(f'<li>{t}' + (f' <a href="{u}">{u}</a>' if u else '') + '</li>' for t, u in SOURCES)}</ul>
<p><small>{bi("再現：<code>python3 tools/variation.py --fetch</code>（ページを固定コミットから取得）→ data/variation.json。", "Reproduce: <code>python3 tools/variation.py --fetch</code> (fetches the pages at the pinned commit) → data/variation.json.")}</small></p>
'''
    return body
