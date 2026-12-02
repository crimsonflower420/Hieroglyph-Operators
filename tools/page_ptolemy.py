"""Page 'ptolemy': d20 studied against the Rosetta Stone itself (BM EA 24).
Japanese first (である調), English fitted to it. Trees: shared syntax-trees template via tools/d20_trees.py.
Imported by build_pages.py."""
import html, json, re
from pathlib import Path
import derivations as DV
import page_xbar as XB
ROOT = Path(__file__).resolve().parent.parent
KANJI = 'https://kanji-morphology.pages.dev/'
REPO = 'https://github.com/crimsonflower420/Hieroglyph-Operators'
D = {d['id']: d for d in DV.load(ROOT / 'data/derivations/rahman.drv')}['d20']
BR = json.loads((ROOT / 'data/trees/d20-brackets.json').read_text(encoding='utf8'))

# Reference list (author year, locus) — keys are what the prose cites; ready to move to Zotero.
REFS = [
 ('Allen 2010', 'Allen, J. P. <i>Middle Egyptian: An Introduction to the Language and Culture of Hieroglyphs</i>. 2nd ed., revised. Cambridge University Press, 2010. Loci: §4.15 (p. 44); §24.10 (p. 365).', ''),
 ('Budge 1913', 'Budge, E. A. W. <i>The Rosetta Stone</i>. London: British Museum, 1913 (“Method of decipherment”).', 'https://archive.org/details/rosettastone00budguoft'),
 ('Davidson 1967', 'Davidson, D. “The logical form of action sentences.” In N. Rescher (ed.), <i>The Logic of Decision and Action</i>, 81–95. Pittsburgh: University of Pittsburgh Press, 1967.', ''),
 ('DE V pl. 52', '<i>Description de l’Égypte</i>, Antiquités, vol. V, pl. 52: “Pierre trouvée à Rosette (partie supérieure, en écriture hiéroglyphique)”, life size (“grandeur naturelle”). Paris: Imprimerie impériale (NYPL dates the print 1809). NYPL Digital Collections b14212718-1268220; public domain, via Wikimedia Commons.', 'https://commons.wikimedia.org/wiki/File:Papyrus,_hi%C3%A9roglyphes,_inscriptions_et_m%C3%A9dailles._Pierre_trouv%C3%A9e_%C3%A0_Rosette,_(partie_sup%C3%A9rieure,_en_%C3%A9criture_hi%C3%A9roglyphique)_(NYPL_b14212718-1268220).tiff'),
 ('Gardiner 1957', 'Gardiner, A. H. <i>Egyptian Grammar</i>. 3rd ed., revised. Oxford: Griffith Institute, 1957. Loci: §16 (p. 25); §§56–57 (p. 51); §379, 2 (p. 295); sign list N16–N17 (p. 486); vocabulary, ḏt (p. 602).', ''),
 ('Heim & Kratzer 1998', 'Heim, I., and A. Kratzer. <i>Semantics in Generative Grammar</i>. Oxford: Blackwell, 1998. Functional Application: ch. 3, p. 44; Predicate Modification: ch. 4, p. 65; Predicate Abstraction: ch. 5, p. 114.', ''),
 ('Kratzer 1996', 'Kratzer, A. “Severing the external argument from its verb.” In J. Rooryck and L. Zaring (eds.), <i>Phrase Structure and the Lexicon</i>, 109–137. Dordrecht: Kluwer, 1996 (Voice, Event Identification, and the Holder role for states).', ''),
 ('Larson 1988', 'Larson, R. K. “On the double object construction.” <i>Linguistic Inquiry</i> 19 (1988): 335–391 (VP shells).', ''),
 ('Nederhof, Polis & Rosmorduc 2023', 'Nederhof, M.-J., S. Polis and S. Rosmorduc. “Unicode Control Characters for Ancient Egyptian.” Proof preprint, January 2023 (ORBi 2268/254893). Locus: §4. Final venue and page numbers not checked.', 'https://hdl.handle.net/2268/254893'),
 ('HieroJax', 'Nederhof, M.-J. HieroJax: texts in Unicode Egyptian with format controls (122 texts; GPL-3.0), repository nederhof/hierojax at commit 0f75507 (23 Nov 2026). Counts for the X-bar box.', 'https://github.com/nederhof/hierojax'),
 ('Nolde16 2016', 'Nolde16. “Cartouche 2.jpg” (photograph of a long cartouche of Ptolemy V on BM EA 24), 14 Dec 2016. CC BY-SA 4.0, Wikimedia Commons.', 'https://commons.wikimedia.org/wiki/File:Cartouche_2.jpg'),
 ('OGIS 90', 'Dittenberger, W. <i>Orientis Graeci Inscriptiones Selectae</i> I. Leipzig, 1903, no. 90 (the Greek text of the Rosetta Stone). Loci: ll. 3–4, 8, 9. Text via PHI Greek Inscriptions.', 'https://epigraphy.packhum.org/text/219956'),
 ('Parsons 1990', 'Parsons, T. <i>Events in the Semantics of English: A Study in Subatomic Semantics</i>. Cambridge, MA: MIT Press, 1990 (thematic roles as relations between eventualities and participants; states that hold at times).', ''),
 ('Peust 2007', 'Peust, C. “Die honorative Transposition in der ägyptischen Schrift.” <i>Lingua Aegyptia</i> 15 (2007): 93–135. Locus: pp. 93–94.', 'https://doi.org/10.11588/propylaeumdok.00003221'),
 ('Rahman 2023', 'Rahman, Md. R. <i>Ancient Egyptian Hieroglyph as the Pictorial Scrutiny of Modern Linguistics</i>. Dhaka: ILIM Press, 2023. Loci: pp. 65–66, 84 (paraphrased; figures not reproduced). The book cites Loy 2000 for the reading.', ''),
 ('Sproat 2000', 'Sproat, R. <i>A Computational Theory of Writing Systems</i>. Cambridge University Press, 2000. Locus: §2.1, pp. 35–36 (planar catenation is associative within one operator).', ''),
 ('BM EA 24', 'British Museum, EA 24, the Rosetta Stone (collection record): hieroglyphic text of 14 lines; facsimile Quirke & Andrews 1988 listed.', 'https://www.britishmuseum.org/collection/object/Y_EA24'),
 ('Todd 2017', 'Todd, G. “Egyptian Hieroglyphics with Royal Cartouche from Rosetta Stone” (photograph), 2017. CC0, Wikimedia Commons.', 'https://commons.wikimedia.org/wiki/File:Egyptian_Hieroglyphics_with_Royal_Cartouche_from_Rosetta_Stone_(35483685014).jpg'),
 ('Unicode 16.0', 'The Unicode Consortium. <i>The Unicode Standard, Version 16.0 – Core Specification</i>, ch. 11, §11.4 Egyptian Hieroglyphs (Directionality; Mirroring).', 'https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-11/'),
 ('Unicode 17.0', 'The Unicode Consortium. <i>The Unicode Standard, Version 17.0 – Core Specification</i>, §11.4.3 (Egyptian quadrat format controls: container and contained).', 'https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-11/'),
 ('Digital Rosetta Stone', 'Digital Rosetta Stone (Leipzig), alignment of the hieroglyphic, Demotic and Greek texts on Ugarit, synopsis HDG 6 (used as a pointer).', 'https://ugarit.ialigner.com/text.php?id=25690'),
]
SOURCES = [(t, u) for _, t, u in REFS]

def svgfile(name): return (ROOT / f'data/trees/{name}.svg').read_text(encoding='utf8').strip()

FULL = {'d20-a', 'd20-a-book', 'd20-b-name', 'd20-b-mry-ptah', 'd20-shell', 'd20-a-mry-ptah'}   # trees wider than a phone

def enlarge(bi, slug):
    return f'<a class="enlarge" href="fig-{slug}">{bi("⤢ 原寸で見る", "⤢ View full size")}</a>'

def tree_fig(bi, name, cap_ja, cap_en, extra_cls='', uid=None):
    svg = svgfile(name); fid = uid or name
    if uid: svg = svg.replace(f'"{name}-', f'"{uid}-').replace(f' {name}-desc', f' {uid}-desc').replace(f'#{name}-', f'#{uid}-')
    return (f'<figure class="tree-figure{extra_cls}" id="fig-{fid}"><div class="tree-scroll" role="region" tabindex="0" aria-labelledby="cap-{fid}">{svg}</div>'
            f'<figcaption id="cap-{fid}">{bi(cap_ja, cap_en)}{(" " + enlarge(bi, name)) if name in FULL else ""}</figcaption>'
            f'<details class="tree-alt"><summary>{bi("括弧表記", "Bracket notation")}</summary><p class="tree-bracket" translate="no">{html.escape(BR[name])}</p></details></figure>')

def qrow(qs, cart=True):
    return f'<div class="qrow{" cart" if cart else ""}">' + ''.join(f'<span data-q="{q}" data-size="2.6em"></span>' for q in qs) + '</div>'

def plate(bi, src, alt, cap_ja, cap_en, cls='plate'):
    return f'<figure class="{cls}"><img src="/img/d20/{src}" alt="{html.escape(alt)}" loading="lazy"><figcaption>{bi(cap_ja, cap_en)}</figcaption></figure>'

def F(s): return f'<div class="formula">{s}</div>'

def pages(bi):
    g = {s['id']: s['glyph'] for s in D['signs_list']}
    _, book_q = DV.quadrats(D['A_book_tree'], g)
    stone_q = D['quadrats']
    refs = ''.join(f'<li id="ref-{re.sub(r"[^a-z0-9]+", "-", k.lower())}"><b>{html.escape(k)}</b>. {t}' + (f' <a href="{u}">{u}</a>' if u else '') + '</li>' for k, t, u in REFS)
    walk = DV.svg_walk(D, ('WALK(tree, LINE)', 'WALK_read'))
    ptah = '<b class="c">ptah</b>'; ptol = '<b class="c">p</b>'
    sg = {x['id']: x for x in D['signs_list']}
    def st(L):
        head, _, rest = D[L + '.status'].partition(' ')
        return f'{L}: <b>{head}</b> {html.escape(rest)}'
    status = (f'<p class="status-line">{st("A")} · {st("B")} <span class="cite">({bi("規格 §6", "standard §6")})</span><br>'
              + bi('「並行」の囲み（§7）は HYPOTHESIS のままである。', 'The Parallel box (§7) stays HYPOTHESIS.') + '</p>')
    bdiff = ''.join(f'<li><code>BOOK≠STONE</code> {html.escape(m["op"])} [{" ".join(sg[i]["code"] for i in m["leaves"])}] — '
                    + (bi('本書の図だけ', 'only in A.book') if m['only_in'] == 'A.book' else bi('石だけ', 'only in A (the stone)')) + '</li>'
                    for m in D['mismatch_A_book'])
    sem_rows = [
     ('V⁰ mr', 'λx λe. <i>love</i>(e) ∧ <i>Theme</i>(e, x)', '⟨e,⟨v,t⟩⟩', '語彙', 'lexicon'),
     ('VP [Op<sub>1</sub> mr]', 'λe. <i>love</i>(e) ∧ <i>Theme</i>(e, x<sub>1</sub>)', '⟨v,t⟩', '関数適用（FA）。Op は変項 x₁ を残す', 'Functional Application; Op leaves the variable x₁'),
     ('v⁰ (Voice)', 'λy λe. <i>Agent</i>(e, y)', '⟨e,⟨v,t⟩⟩', 'Kratzer 1996', 'Kratzer 1996'),
     ('v′', 'λy λe. <i>Agent</i>(e, y) ∧ <i>love</i>(e) ∧ <i>Theme</i>(e, x<sub>1</sub>)', '⟨e,⟨v,t⟩⟩', '事象の同定（Event Identification）', 'Event Identification'),
     ('vP [Ptḥ v′]', f'λe. <i>Agent</i>(e, {ptah}) ∧ <i>love</i>(e) ∧ <i>Theme</i>(e, x<sub>1</sub>)', '⟨v,t⟩', 'FA。Ptḥ が動作主', 'FA; Ptḥ is the agent'),
     ('Part⁰ -y', 'λP. ∃e [P(e)]', '⟨⟨v,t⟩,t⟩', '受動分詞の主要部：事象を存在で閉じる（完了の時の情報は省く）', 'passive-participle head: closes the event existentially (the perfective time is left out)'),
     ('Part′', f'∃e [<i>love</i>(e) ∧ <i>Agent</i>(e, {ptah}) ∧ <i>Theme</i>(e, x<sub>1</sub>)]', 't', 'FA', 'FA'),
     ('PartP mry Ptḥ', f'λx<sub>1</sub>. ∃e [<i>love</i>(e) ∧ <i>Agent</i>(e, {ptah}) ∧ <i>Theme</i>(e, x<sub>1</sub>)]', '⟨e,t⟩', '述語抽象：Op₁ を PartP で束ねる（Op の移動は図4 では描かない）。「プタハに愛された」', 'predicate abstraction: Op₁ is bound at PartP (Op’s movement is not drawn in Fig. 4); ‘beloved of Ptah’'),
     ('ꜥnḫ', 'λx λs. <i>live</i>(s) ∧ <i>Holder</i>(s, x)', '⟨e,⟨v,t⟩⟩', '状態（Parsons 1990）。Holder の役割は Kratzer 1996', 'state (Parsons 1990); the Holder role as in Kratzer 1996'),
     ('ḏt', 'λR λx. ∀t [t ⪰ t<sub>0</sub> → ∃s [R(x)(s) ∧ t ⊆ τ(s)]]', '⟨⟨e,⟨v,t⟩⟩,⟨e,t⟩⟩', '時の全称：t₀ 以後のどの時にも、その状態が続いている', 'temporal universal: at every time from t₀ on, a state of that kind holds'),
     ('ꜥnḫ ḏt', 'λx. ∀t [t ⪰ t<sub>0</sub> → ∃s [<i>live</i>(s) ∧ <i>Holder</i>(s, x) ∧ t ⊆ τ(s)]]', '⟨e,t⟩', '「永遠に生きる」', '‘living forever’'),
     ('ptwlmys', f'{ptol}　→　λx. x = {ptol}', 'e → ⟨e,t⟩', '名（型の持ち上げ IDENT）', 'name (type shift IDENT)'),
     (bi('名＋二つの称号', 'name + two epithets'), f'λx. x = {ptol} ∧ [ꜥnḫ ḏt](x) ∧ [mry Ptḥ](x)', '⟨e,t⟩', '述語修飾（PM）：交差的な修飾', 'Predicate Modification: intersective'),
    ]
    sl = lambda j, e: f'<span class="sl">{bi(j, e)}</span>'
    sem_tbl = ''.join(f'<tr><td class="n">{a}</td><td class="f">{sl("⟦·⟧", "⟦·⟧")}{b}</td><td class="f ty">{sl("型", "type")}{c}</td><td class="r">{sl("規則", "rule")}{bi(dj, de)}</td></tr>' for a, b, c, dj, de in sem_rows)
    fl = lambda t, ind=0: f'<span class="fl i{ind}">{t}</span>'
    final = (fl('∀t [t ⪰ t<sub>0</sub> →') + ' ' + fl(f'∃s [<i>live</i>(s) ∧ <i>Holder</i>(s, {ptol}) ∧ t ⊆ τ(s)]]', 1) + '<br>'
             + fl('∧ ∃e [<i>love</i>(e) ∧') + ' ' + fl(f'<i>Agent</i>(e, {ptah}) ∧ <i>Theme</i>(e, {ptol})]', 1))

    return f'''<div class="study">
<p class="meta"><a href="rahman#d20">{bi("ラフマン再読", "Rahman re-read")}</a> › d20</p>
<h1>{bi("d20 プトレマイオスの称号：石で確かめる二つの転置", "d20 Ptolemy's epithet: two transpositions, checked on the stone")}</h1>
<p class="lede">{bi(
 "ロゼッタ・ストーンのカルトゥーシュ ptwlmys ꜥnḫ ḏt mry Ptḥ「プトレマイオス、永遠に生きる、プタハに愛された」を、本書の小さな図ではなく石そのもので読み直す。同じ文字の列に、書き順と読み順の食い違いが二種類ある。一つの木と二つの歩きで、どちらも移動なしに書けることを示す。",
 "This page re-reads the Rosetta Stone cartouche ptwlmys ꜥnḫ ḏt mry Ptḥ, 'Ptolemy, living forever, beloved of Ptah', from the stone itself rather than from the book's small figure. The one string of signs holds two kinds of mismatch between written and read order. One tree and two walks state both, without movement.")}</p>

<ul class="keys">
<li>{bi("<b>配置は本書の図と違う。</b>石では ꜥnḫ ḏt が一つの方形である。コブラ I10 が上を覆い、頭の下に ꜥnḫ、尾の下に t と土地の記号が入る。三つのカルトゥーシュ（第6・12・14行）が同じである。", "<b>The layout differs from the book's figure.</b> On the stone ꜥnḫ ḏt is one quadrat: the cobra I10 runs across the top, with ꜥnḫ under its head and t over the land sign under its tail. All three long cartouches (lines 6, 12, 14) agree.")}</li>
<li>{bi("<b>ḏt の土地の記号は N17 である。</b>粒のない平らな帯で、Gardiner の語彙も ḏt をこの形で書く。", "<b>The land sign in ḏt is N17,</b> a plain strip without grains; Gardiner's vocabulary writes ḏt with this form too.")}</li>
<li>{bi("<b>転置は二つある。</b>ꜥnḫ をコブラの下に置く書記上の転置と、Ptḥ を mry より前に書く敬意の転置である。どちらも木を変えず、歩きの上の区切られた入れ替えとして記す。", "<b>There are two transpositions:</b> graphic, with ꜥnḫ set under the cobra, and honorific, with Ptḥ written before mry. Neither changes the tree; each is a scoped swap on the walk.")}</li>
<li>{bi("<b>読みの順は石が自分で示す。</b>同じ石のギリシア語は Πτολεμαίου αἰωνοβίου, ἠγαπημένου ὑπὸ τοῦ Φθᾶ と、話し言葉の順で書く。", "<b>The stone gives its own reading order:</b> its Greek text has Πτολεμαίου αἰωνοβίου, ἠγαπημένου ὑπὸ τοῦ Φθᾶ, in spoken order.")}</li>
<li>{bi("<b>記号はすべて右、行の始まりを向く。</b>行は右から左に読む。", "<b>Every sign faces right, towards the start of the line;</b> the line reads right to left.")}</li>
</ul>

{status}

<h2 id="book">{bi("1. 本書の主張", "1. What the book claims")}</h2>
<p>{bi(
 "本書は Loy（2000）を引き、このカルトゥーシュを /ptwlmjs-ɑnx-ʤttɑ:-pth-mrj/ と音写し、「プトレマイオス、永遠に生きる、プタハに愛された」と訳す <span class=\"cite\">(Rahman 2023, pp. 65–66, 84)</span>。音写は書かれた順を保ち、訳は話し言葉の順になっている。本書はこの「時を経た定型句」をカリオンの刻文の読みにも当てはめる <span class=\"cite\">(Rahman 2023, p. 66)</span>。図は 265×49 px の画像一つで、p. 65 と p. 84 に同じものが使われている。下の列は、その図の方形の組み方をこのサイトの描画で描き直したもので（左から右、論理順）、図そのものではない。",
 "Citing Loy (2000), the book transcribes the cartouche as /ptwlmjs-ɑnx-ʤttɑ:-pth-mrj/ and translates it 'Ptolemy, the ever-living, beloved of Ptah' <span class=\"cite\">(Rahman 2023, pp. 65–66, 84)</span>. The transcription keeps written order; the translation follows spoken order. The book then applies this 'time-honoured formula' to the Kariong carvings <span class=\"cite\">(Rahman 2023, p. 66)</span>. The figure is a single 265×49 px image, used on both p. 65 and p. 84. The row below redraws the figure's quadrat grouping with this site's renderer (left to right, logical order); it is not the figure itself.")}</p>
<div class="qcompare wide"><span>{bi("本書の図の配置", "book's figure")}</span>{qrow(book_q)}<span>{bi("石の配置", "the stone")}</span>{qrow(stone_q)}</div>

<h2 id="stone">{bi("2. 石が示すもの", "2. What the stone shows")}</h2>
<p>{bi(
 "大英博物館の記録によれば、ヒエログリフの部分は14行が残る <span class=\"cite\">(BM EA 24)</span>。石の像は三つ使った。『エジプト誌』の原寸の版画（図版 52）と、一つの長いカルトゥーシュを撮った二枚の写真である <span class=\"cite\">(DE V pl. 52; Todd 2017; Nolde16 2016)</span>。版画では、長いカルトゥーシュが第6・12・14行にあり、第6行には名だけの短いものもある。Budge は、カルトゥーシュは一つで「少しずつ変えて五度」くり返されると書く <span class=\"cite\">(Budge 1913)</span>。",
 "The British Museum record gives 14 surviving lines of hieroglyphs <span class=\"cite\">(BM EA 24)</span>. Three images of the stone were used: the life-size engraving of the Description de l'Égypte (pl. 52) and two photographs of one long cartouche <span class=\"cite\">(DE V pl. 52; Todd 2017; Nolde16 2016)</span>. In the engraving the long cartouche stands in lines 6, 12 and 14, and line 6 also has a short one with the name alone. Budge writes that there is one cartouche, 'five times repeated with slight modifications' <span class=\"cite\">(Budge 1913)</span>.")}</p>
{plate(bi, "descr-l6-long.jpg", "Engraving of the long cartouche of Ptolemy V, line 6 of the hieroglyphic text of the Rosetta Stone", "第6行の長いカルトゥーシュ（版画、原寸の図版から切り出し）。右端が行の始まりで、左端に結びの縦線がある。<span class=\"cite\">DE V pl. 52、パブリックドメイン（NYPL）。</span>", "The long cartouche in line 6 (engraving, cropped from the life-size plate). The line starts at the right; the tie bar closes it on the left. <span class=\"cite\">DE V pl. 52, public domain (NYPL).</span>")}
<div class="plates2">
{plate(bi, "descr-l6-ankh-djet.jpg", "Detail of the engraving: cobra over ankh, t and a flat land sign", "ꜥnḫ ḏt の方形（第6行、拡大）。コブラの頭の下に ꜥnḫ、尾の下に t と粒のない土地の記号。<span class=\"cite\">DE V pl. 52。</span>", "The ꜥnḫ ḏt quadrat (line 6, enlarged): ꜥnḫ under the cobra's head, t and a grainless land sign under its tail. <span class=\"cite\">DE V pl. 52.</span>", '')}
{plate(bi, "photo-todd-long.jpg", "Photograph of a long cartouche of Ptolemy V on the Rosetta Stone", "石の写真（同じ形の長いカルトゥーシュ）。コブラの弧と、その下の ꜥnḫ・t・平らな記号が見える。<span class=\"cite\">Gary Todd 2017、CC0。</span>", "Photograph of the stone (a long cartouche of the same form): the cobra's arch, with ꜥnḫ, t and the flat sign beneath. <span class=\"cite\">Gary Todd 2017, CC0.</span>", '')}
</div>
<div class="plates2">
{plate(bi, "descr-l12-long.jpg", "Engraving of the long cartouche in line 12", "第12行（右端は石の欠け）。<span class=\"cite\">DE V pl. 52。</span>", "Line 12 (the right end is at the broken edge). <span class=\"cite\">DE V pl. 52.</span>", '')}
{plate(bi, "descr-l14-long.jpg", "Engraving of the long cartouche in line 14", "第14行。<span class=\"cite\">DE V pl. 52。</span>", "Line 14. <span class=\"cite\">DE V pl. 52.</span>", '')}
{plate(bi, "photo-nolde-long.jpg", "Second photograph of the same long cartouche", "同じカルトゥーシュの別の写真。<span class=\"cite\">Nolde16 2016、CC BY-SA 4.0。</span>", "A second photograph of the same cartouche. <span class=\"cite\">Nolde16 2016, CC BY-SA 4.0.</span>", '')}
</div>
<p>{bi(
 "石で読み取れることは次のとおりである。",
 "This is what the stone shows.")}</p>
<table class="cmp">
<tr><th></th><th>{bi("本書の図", "Book's figure")}</th><th>{bi("石（版画三か所・写真二枚）", "Stone (engraving ×3, photographs ×2)")}</th></tr>
<tr><td>{bi("向き", "Direction")}</td><td>{bi("右から左、記号は右向き", "right to left, signs face right")}</td><td>{bi("同じ。結びの縦線は左端", "the same; tie bar at the left end")}</td></tr>
<tr><td>ꜥnḫ ḏt</td><td>{bi("ꜥnḫ が独立し、I10・t・土地を三段に積む（⿳）", "ꜥnḫ alone, then I10, t and land stacked three high (⿳)")}</td><td>{bi("一つの方形：I10 が上、その下に ꜥnḫ と（t の下に土地）が並ぶ", "one quadrat: I10 on top, below it ꜥnḫ beside (t over land)")}</td></tr>
<tr><td>{bi("ḏt の土地の記号", "Land sign in ḏt")}</td><td>{bi("図からは N16 と N17 を区別できない", "N16 and N17 cannot be told apart in the figure")}</td><td>{bi("粒のない平らな帯：N17", "a plain strip without grains: N17")}</td></tr>
<tr><td>{bi("名の i i と s", "i i and s of the name")}</td><td>{bi("二本の葦を組にする（⿰）", "the two reeds paired (⿰)")}</td><td>{bi("三つの縦長の記号が同じ間隔で立つ", "three tall signs at even spacing")}</td></tr>
<tr><td>mry {bi("の i i", "i i")}</td><td>{bi("組にする（⿰）", "paired (⿰)")}</td><td>{bi("二つの縦長の記号", "two tall signs")}</td></tr>
<tr><td>{bi("名だけの短いカルトゥーシュ", "Short cartouche (name only)")}</td><td>{bi("p. 84 の別の図は左から右、ライオンは左向き", "the separate p. 84 figure runs left to right, lion facing left")}</td><td>{bi("第6行では右から左、ライオンは右向き。本書の図は左右を反転した描き直しである", "in line 6 it runs right to left, lion facing right; the book's figure is a mirrored redrawing")}</td></tr>
</table>
<p>{bi(
 "N17 について。Gardiner は N17 を N16（粒のある平らな土地）の別の形とし、N16 は「土地」の限定符として ḏt「所領」に、そこから ḏt「永遠」にも使われると書く <span class=\"cite\">(Gardiner 1957, sign list N16–N17, p. 486)</span>。その語彙は ḏt「永遠」を N17 で書く <span class=\"cite\">(Gardiner 1957, vocabulary, p. 602)</span>。石の形は、この語の標準の綴りと合っている。",
 "On N17: Gardiner treats N17 as an alternative form of N16 (flat land with grains), and says N16 is the land determinative in ḏt 'estate', whence also in ḏt 'eternity' <span class=\"cite\">(Gardiner 1957, sign list N16–N17, p. 486)</span>. His vocabulary writes ḏt 'eternity' with N17 <span class=\"cite\">(Gardiner 1957, vocabulary, p. 602)</span>. The stone's form matches the standard spelling of the word.")}</p>

<h2 id="layerA">{bi("3. 層 A：配置の木", "3. Layer A: the layout tree")}</h2>
<p>{bi(
 "層 A は石の配置をそのまま記す。主要部はなく、演算子はカルトゥーシュ（一項）、行（12の方形）、方形の中の ⿱ と ⿰ だけである。⿰ では行の始まりに近い記号を先に置く。行は右から左なので、ꜥnḫ が ⿰ の最初の娘になる。木の左から右は論理順（行の始まりが左）で、字形は Unicode の符号表の向き（左向き）で描く。石の上では、すべてが左右反転して右を向く <span class=\"cite\">(Unicode 16.0, §11.4)</span>。色を付けた方形が ꜥnḫ ḏt である。",
 "Layer A records the stone's layout as it is. It is headless; its operators are the cartouche (unary), the line (12 quadrats) and ⿱ and ⿰ inside quadrats. Under ⿰ the sign nearer the line start comes first; the line runs right to left, so ꜥnḫ is the first daughter of ⿰. Left to right in the tree is logical order (line start on the left), and the glyphs are drawn as in the Unicode code charts, facing left; on the stone everything is mirrored and faces right <span class=\"cite\">(Unicode 16.0, §11.4)</span>. The highlighted quadrat is ꜥnḫ ḏt.")}</p>
{tree_fig(bi, "d20-a", "図1 層 A（石の配置）。根拠は石であって、読みの順ではない：DE V pl. 52 の第6・12・14行、写真二枚。", "Fig. 1 Layer A (the stone's layout). Its basis is the stone, not the reading order: DE V pl. 52, lines 6, 12 and 14, and two photographs.", " wide")}
<details class="wide"><summary>{bi("A.book：本書の図の配置の木（Rahman 2023, pp. 65, 84；Loy 2000 による）", "A.book: the book's layout as a tree (Rahman 2023, pp. 65, 84, after Loy 2000)")}</summary>
{tree_fig(bi, "d20-a-book", "図1b 本書の図の配置。ꜥnḫ を独立させ、ḏt の三つの記号を ⿳ で積む。名と mry の葦を組にする。", "Fig. 1b The book's layout: ꜥnḫ apart, the three signs of ḏt stacked with ⿳, and the reeds of the name and of mry paired.", ' wide')}
<p>{bi("A と A.book の違い（規格 §9。§3 の層の食い違いと同じ形で記す）：", "A vs A.book (standard §9, recorded like the §3 layer mismatches):")}</p>
<ul class="mm">{bdiff}</ul>
</details>
{XB.box(bi)}

<h2 id="layerB">{bi("4. 層 B：記号のはたらきの木", "4. Layer B: the sign-function tree")}</h2>
<p>{bi(
 "層 B は読みの順に記号のはたらきを組む。句は三つの部分からなる。名（八つの音の記号）、ꜥnḫ に ḏt が付いたもの（ḏt は二つの音の記号を土地の限定符 N17 が主要部として閉じる）、そして mry Ptḥ（mr に語尾 i i が付いた mry と、神名 Ptḥ の直接属格）である。",
 "Layer B builds the signs' functions in reading order. The phrase has three parts: the name (eight sound signs); ꜥnḫ with ḏt attached (ḏt is two sound signs closed by the land determinative N17 as head); and mry Ptḥ (mr with the ending i i, and the god's name, as a direct genitive).")}</p>
<div class="tree-row pair">
{tree_fig(bi, "d20-b", "図2 層 B の全体。三角形は下の図で開く。", "Fig. 2 Layer B, overview; the triangles open in the figures below.")}
{tree_fig(bi, "d20-b-ankh-djet", "図2b ꜥnḫ ḏt。DET_H は主要部。", "Fig. 2b ꜥnḫ ḏt; DET_H is the head.")}
</div>
{tree_fig(bi, "d20-b-name", "図2a 名 ptwlmys。", "Fig. 2a The name ptwlmys.")}
{tree_fig(bi, "d20-b-mry-ptah", "図2c mry Ptḥ（読みの順）。", "Fig. 2c mry Ptḥ (in reading order).")}
<p>{bi(
 "<b>二つの層は ḏt で食い違う。</b>層 B の語 ḏt（I10・t・N17）は、石の配置ではひとまとまりにならない。コブラが上を覆い、t と N17 は ꜥnḫ と並んで下の段にある。句の部分 ꜥnḫ ḏt はちょうど一つの方形に重なるが、その中の語は方形の中で割れている。本書の図の ⿳ では ḏt がまとまっていたので、この食い違いは図からは見えなかった。配置の木と機能の木は別のものであり、どこで食い違うかを記すことがこのサイトの規格の中心である <span class=\"cite\">(規格 v1 §3)</span>。",
 "<b>The two layers part ways at ḏt.</b> The layer-B word ḏt (I10, t, N17) is not a single unit in the stone's layout: the cobra runs across the top, while t and N17 sit in the lower tier beside ꜥnḫ. The phrase part ꜥnḫ ḏt coincides exactly with one quadrat, but the word inside it is split. With the book's ⿳, ḏt was a unit, so the figure hid this. The layout tree and the function tree are different things, and stating where they diverge is the core of this site's standard <span class=\"cite\">(standard v1 §3)</span>.")}</p>

<h2 id="walks">{bi("5. 二つの歩きと二つの転置", "5. Two walks and two transpositions")}</h2>
<p>{bi(
 "上の段は、層 A の木の既定の歩き WALK(tree, LINE) である。深さ優先で、⿱ では上を先に、⿰ では行の始まりに近いほうを先に取る <span class=\"cite\">(Gardiner 1957, §16, p. 25)</span>。下の段は読みの順 WALK_read で、ギリシア語と文法書が与える <span class=\"cite\">(OGIS 90, ll. 3–4; Gardiner 1957, §57, p. 51; Allen 2010, §4.15, p. 44)</span>。二つの段の違いは、ちょうど二つの入れ替えに分かれる。",
 "The top row is the default walk over the layer-A tree, WALK(tree, LINE): depth first, top before bottom under ⿱, and under ⿰ the daughter nearer the line start first <span class=\"cite\">(Gardiner 1957, §16, p. 25)</span>. The bottom row is the reading, WALK_read, given by the Greek and the grammars <span class=\"cite\">(OGIS 90, ll. 3–4; Gardiner 1957, §57, p. 51; Allen 2010, §4.15, p. 44)</span>. The difference between the rows splits into exactly two swaps.")}</p>
<figure class="wide walkfig"><div class="svgscroll" role="region" tabindex="0" aria-label="walks">{walk}</div>
<figcaption>{enlarge(bi, "d20-walks")} {bi("図3 歩き。TRANSPOSE(graphic) [I10] [ꜥnḫ]、TRANSPOSE(honorific) [p t ḥ] [mr i i]。左から順に、その時点で隣り合うかたまりの間で当てると、上の段が下の段になる。どちらか一方を欠いても、余計な入れ替えを足しても、検査器は止まる（規格 §9；tools/derivations.py）。", "Fig. 3 The walks. TRANSPOSE(graphic) [I10] [ꜥnḫ]; TRANSPOSE(honorific) [p t ḥ] [mr i i]. Applied in sequence, left to right, each between blocks adjacent at that point, they turn the top row into the bottom row; the checker fails if either is missing or if a swap that changes nothing is added (standard §9; tools/derivations.py).")}</figcaption></figure>
<p>{bi(
 "<b>敬意による転置。</b>Ptḥ は mry の前に書かれ、後に読まれる。神や王を表す語を前に書く規則で、Gardiner は mry Imn、Allen は mry-jmn を例に挙げる <span class=\"cite\">(Gardiner 1957, §57, p. 51; Allen 2010, §4.15, p. 44)</span>。同じ石のギリシア語は ἠγαπημένου ὑπὸ τοῦ Φθᾶ「プタハに愛された」と、話し言葉の順で書く <span class=\"cite\">(OGIS 90, ll. 3–4, 8, 9)</span>。",
 "<b>Honorific transposition.</b> Ptḥ is written before mry and read after it, by the rule that writes a word for a god or king first; Gardiner gives mry Imn and Allen mry-jmn <span class=\"cite\">(Gardiner 1957, §57, p. 51; Allen 2010, §4.15, p. 44)</span>. The Greek on the same stone has ἠγαπημένου ὑπὸ τοῦ Φθᾶ, 'beloved by Ptah', in spoken order <span class=\"cite\">(OGIS 90, ll. 3–4, 8, 9)</span>.")}</p>
<p>{bi(
 "<b>書記上の転置。</b>ꜥnḫ は ḏt より先に読まれるが、配置では ḏt のコブラの下にある。長いコブラの体が下に作る空きを、背の高い ꜥnḫ が埋める。場所を節約し見た目を整えるための並べ替えで、Gardiner のいう書記上の転置にあたる <span class=\"cite\">(Gardiner 1957, §56, p. 51)</span>。Peust は、敬意による転置をこうした書法上の転置と区別すべきだとする <span class=\"cite\">(Peust 2007, pp. 93–94)</span>。この石の一つの輪の中に、二つの種類がそろって現れる。",
 "<b>Graphic transposition.</b> ꜥnḫ is read before ḏt but sits under ḏt's cobra in the layout: the tall ankh fills the space the cobra's long body leaves below it. This is a reordering for economy of space and appearance, Gardiner's graphic transposition <span class=\"cite\">(Gardiner 1957, §56, p. 51)</span>; Peust keeps honorific transposition apart from such calligraphic ones <span class=\"cite\">(Peust 2007, pp. 93–94)</span>. Both kinds occur inside this one ring.")}</p>
<p>{bi(
 "どちらも移動ではない。規格は、層 B が二つの位置を論じるときにだけ移動（§5 (a)）を許す。ここで層 B は一つの位置しか必要としない。だから木は一つのまま、入れ替えは歩きの上に記す（§5 (b)）。食い違いを書く前に二つのことを分けておいた。層 A の木は石の像から決め、読みはギリシア語と文法書から決めた。入れ替えはその差として残ったものであり、入れ替えを消すために木を選んだのではない。なお、WALK(tree, LINE) は配置の上の歩きであって、刻んだ人の手の順ではない。手の順は石からは分からない。",
 "Neither is movement. The standard allows movement (§5 (a)) only when layer B argues for two positions; here layer B needs one. So the tree stays single and the swaps are marked on the walk (§5 (b)). Two things were kept apart before the mismatch was stated: the layer-A tree was fixed from the images of the stone, and the reading from the Greek and the grammars. The swaps are what is left between them; the tree was not chosen to make them go away. WALK(tree, LINE) is a walk over the layout, not the carver's sequence of cuts, which the stone does not record.")}</p>

<h2 id="orientation">{bi("6. 文字の向き", "6. Sign orientation")}</h2>
<p>{bi(
 "版画の三つのカルトゥーシュでも写真でも、ライオン E23 とコブラ I10 は右を向き、カルトゥーシュの結びの縦線は左端にある。行は右から左に読む。人や動物の記号は銘文の始まりを向くという規則のとおりである <span class=\"cite\">(Gardiner 1957, §16, p. 25)</span>。Unicode も、顔に向かって読むとし、右から左の行では符号表の字形を左右反転して示すとする <span class=\"cite\">(Unicode 16.0, §11.4)</span>。本書の長いカルトゥーシュの図も同じ向きである。名だけの短いカルトゥーシュの図（p. 84）は左から右に描かれ、ライオンが左を向くが、石の第6行の短いカルトゥーシュは右から左で、ライオンは右を向く。本書のその図は、左右を反転した描き直しである。",
 "In all three cartouches of the engraving and in the photographs, the lion E23 and the cobra I10 face right and the tie bar closes the cartouche on the left: the line reads right to left, as the rule that signs of people and animals face the beginning of the inscription requires <span class=\"cite\">(Gardiner 1957, §16, p. 25)</span>. Unicode likewise has the reader face into the glyphs, and mirrors the code-chart glyphs for right-to-left display <span class=\"cite\">(Unicode 16.0, §11.4)</span>. The book's long-cartouche figure has the same orientation. Its short-cartouche figure (p. 84) runs left to right with the lion facing left, while the short cartouche in line 6 of the stone runs right to left with the lion facing right: that figure of the book is a mirrored redrawing.")}</p>

<div class="flag spec wide" id="parallel">
<h3>{bi("並行（グラントの承認待ち）：話し言葉の木と、その真理条件", "Parallel (for Grant to approve): the spoken grammar and its truth conditions")}</h3>
<p>{bi(
 "ここからは文字ではなく言語の話である。配置の木（図1）は統語ではなく、ここでもそう主張しない。比べるのは二つの別のもの、書かれた配置と、話される句の組み立てである。",
 "From here on the subject is the language, not the writing. The layout tree (Fig. 1) is not syntax, and nothing here claims it is. Two different things are compared: the written layout and the build of the spoken phrase.")}</p>
<p>{bi(
 "<b>文法の確認。</b>mry Ptḥ の mry は「愛する」mrj の完了受動分詞で、愛する者（意味上の主語）は直接属格として後に続く。Gardiner は受動分詞の後の意味上の主語を jn で示すほか、直接属格でも表せるとし、mry nbt.f「その女主人に愛された者」を挙げる <span class=\"cite\">(Gardiner 1957, §379, 2, p. 295)</span>。Allen は王が神に「愛された」と言う mry X を、神名を主語とする完了関係形として読み、多くは敬意の転置で書かれるとする。受動分詞と属格で読む余地も認める <span class=\"cite\">(Allen 2010, §24.10, p. 365)</span>。どちらの読みでも、プタハが愛する者、プトレマイオスが愛される者であることは変わらない。ギリシア語も受動と動作主で訳す（ἠγαπημένου ὑπὸ τοῦ Φθᾶ）。以下は受動分詞の読みで組む。",
 "<b>Checking the grammar.</b> mry in mry Ptḥ is the perfective passive participle of mrj 'love', with the lover (the semantic subject) following as a direct genitive. Gardiner says the semantic subject after a passive participle can be given with jn, or by the direct genitive, citing mry nbt.f 'one beloved of his mistress' <span class=\"cite\">(Gardiner 1957, §379, 2, p. 295)</span>. Allen reads royal mry X 'beloved of X' as the perfective relative form with the god as subject, usually in honorific transposition, and allows a reading as passive participle plus genitive <span class=\"cite\">(Allen 2010, §24.10, p. 365)</span>. On either reading Ptah is the one who loves and Ptolemy the one loved; the Greek, too, uses a passive with an agent (ἠγαπημένου ὑπὸ τοῦ Φθᾶ). The tree below takes the passive-participle reading.")}</p>
<div class="tree-row pair">
{tree_fig(bi, "d20-shell", "図4 話し言葉の mry Ptḥ：Larson の殻（VP shell）。Ptḥ は vP の指定部の動作主、Op は愛される者の位置。V は v へ、v は Part へ主要部移動し、話される順 mry Ptḥ になる <span class=\"cite\">(Larson 1988; Kratzer 1996)</span>。HYPOTHESIS。", "Fig. 4 Spoken mry Ptḥ as a Larson shell (VP shell). Ptḥ is the agent in the specifier of vP; Op holds the place of the one loved. V moves to v and v to Part, giving the spoken order mry Ptḥ <span class=\"cite\">(Larson 1988; Kratzer 1996)</span>. HYPOTHESIS.")}
{tree_fig(bi, "d20-a-mry-ptah", "図5 書かれた配置（層 A の最後の五つの方形、図1から）。Ptḥ の [p t] と ḥ が mr より前にある。統語の木ではない。", "Fig. 5 The written layout (the last five quadrats of layer A, from Fig. 1): Ptḥ's [p t] and ḥ come before mr. Not a syntax tree.")}
</div>
<p>{bi(
 "<b>食い違いが発見である。</b>話し言葉の木では、分詞の主要部が動作主より先に来て mry Ptḥ となる。書かれた配置では Ptḥ が先に来る。敬意の転置は書くときの歩き WALK_write だけにあり、話し言葉の組み立ては文法が作るとおりのままである。二つの木を並べると、その差が一か所にまとまって見える。",
 "<b>The gap is the finding.</b> In the spoken tree the participle head precedes the agent: mry Ptḥ. In the written layout Ptḥ comes first. Honorific transposition lives only in the writing walk, WALK_write; the spoken phrase stays as the grammar builds it. Side by side, the two trees show the difference in one place.")}</p>
<p>{bi(
 "<b>合成の意味論。</b>型は e（個体）、v（事象・状態）、t（真理値）。規則は関数適用・述語修飾・述語抽象 <span class=\"cite\">(Heim &amp; Kratzer 1998, ch. 3, p. 44; ch. 4, p. 65; ch. 5, p. 114)</span>、事象の同定 <span class=\"cite\">(Kratzer 1996)</span>、新デイヴィドソン流の役割 <span class=\"cite\">(Davidson 1967; Parsons 1990)</span> である。",
 "<b>Compositional semantics.</b> Types: e (individuals), v (events and states), t (truth values). Rules: Functional Application, Predicate Modification and predicate abstraction <span class=\"cite\">(Heim &amp; Kratzer 1998, ch. 3, p. 44; ch. 4, p. 65; ch. 5, p. 114)</span>, Event Identification <span class=\"cite\">(Kratzer 1996)</span>, and neo-Davidsonian roles <span class=\"cite\">(Davidson 1967; Parsons 1990)</span>.")}</p>
<div class="table-scroll"><table class="sem"><tr><th>{bi("節", "Node")}</th><th>⟦·⟧</th><th>{bi("型", "Type")}</th><th>{bi("規則・注", "Rule / note")}</th></tr>{sem_tbl}</table></div>
<p>{bi("プトレマイオス（p）について述べた全体の論理式（t₀ は布告の時）：", "The whole, as said of Ptolemy (p), in first-order form (t₀ is the time of the decree):")}</p>
{F(final)}
<p>{bi(
 "⟦ptwlmys ꜥnḫ ḏt mry Ptḥ⟧ が p について真になるのは、t₀ 以後のどの時にも p の生きている状態があり、かつ、プタハを動作主、p を対象とする「愛する」事象があるとき、そしてそのときに限る。",
 "⟦ptwlmys ꜥnḫ ḏt mry Ptḥ⟧ is true of p iff at every time from t₀ on there is a state of p's living, and there is an event of loving whose agent is Ptah and whose theme is p.")}</p>
<p>{bi(
 "<b>真理条件は二つの順で同じである。</b>⟦·⟧ は話し言葉の木（層 B と図4）の上で計算する。TRANSPOSE(honorific) は WALK_write だけを変え、どの節の意味にも触れない。したがって Ptḥ を先に書いても mry を先に書いても、上の論理式は一字も変わらない。ギリシア語の語順もまた別であるが、同じ真理条件を与える。",
 "<b>The truth conditions are the same under both orders.</b> ⟦·⟧ is computed on the spoken-grammar tree (layer B and Fig. 4). TRANSPOSE(honorific) changes WALK_write only and touches no node's meaning, so whether Ptḥ or mry is written first, the formula above does not change by a symbol. The Greek word order differs again and yields the same truth conditions.")}</p>
</div>

<h2 id="matters">{bi("7. この例がサイトの議論で担うもの", "7. What this case carries for the rest of the site")}</h2>
<ul>
<li>{bi("<a href=\"derivations\">二層の導出</a>：「一つの木、二つの歩き」の主要な例である。ここでは一つの輪に二種類の入れ替えがあり、どちらも木を変えない。", "<a href=\"derivations\">Two-layer derivations</a>: the main case of 'one tree, two walks'. Here one ring holds two kinds of swap, and neither changes the tree.")}</li>
<li>{bi("<a href=\"notation\">記法</a>：TRANSPOSE を区切られた入れ替えとして書く規則（規格 §9）と、層ごとの SETTLED（§6）は、この例から出て、Syntax · Semantics · Interface が共有の規格に取り込んだ。", "<a href=\"notation\">Notation</a>: scoped TRANSPOSE (standard §9) and per-layer SETTLED (§6) came from this case and were taken into the shared standard by Syntax · Semantics · Interface.")}</li>
<li>{bi("<a href=\"concept\">考え方</a>と<a href=\"" + KANJI + "walk-permutation\">漢字のサイトの「書き順と歩き順の置換」</a>：敬意の転置は reorder の型にあたる。", "<a href=\"concept\">Concept</a> and the kanji site's <a href=\"" + KANJI + "walk-permutation\">written order vs walk order</a>: honorific transposition is of the reorder type.")}</li>
<li>{bi("<a href=\"boundaries\">方形と語</a>：ꜥnḫ ḏt の方形は句の部分と重なるが、語 ḏt はその中で割れる。方形は語の単位ではない。", "<a href=\"boundaries\">Quadrats and words</a>: the ꜥnḫ ḏt quadrat matches a phrase part, but the word ḏt is split inside it; a quadrat is not a word unit.")}</li>
<li>{bi("<a href=\"depth\">深さの在りか</a>：石の配置では ꜥnḫ ḏt の方形の高さが3になる。数は再計算した。", "<a href=\"depth\">Where the depth sits</a>: on the stone's layout the ꜥnḫ ḏt quadrat has height 3; the counts were recomputed.")}</li>
<li>{bi("<a href=\"resolutions#d20\">未決の解決</a>（向き）と <a href=\"resolutions#d22\">d22</a>（書記上の転置）：向きの決定は石でも確かめられた。", "<a href=\"resolutions#d20\">Resolutions</a> (orientation) and <a href=\"resolutions#d22\">d22</a> (graphic transposition): the orientation decision now holds on the stone as well.")}</li>
<li>{bi("方法：二次資料の小さな図は層 A を変えうる。図から作った導出は、できるかぎり物そのものと照らす。", "Method: a small figure in a secondary source can change layer A. Derivations made from figures are checked against the object wherever possible.")}</li>
</ul>

<h2 id="open">{bi("8. 未決の点", "8. Open points")}</h2>
<div class="flag"><ul>
<li>{bi("<b>OPEN</b>：Quirke &amp; Andrews 1988 の模写と大英博物館の高解像度の写真はまだ見ていない（博物館のサイトはこの環境から読めなかった）。N17 と方形の組み方は版画三か所と写真二枚で一致しているが、写真がどの行かは特定していない。", "<b>OPEN</b>: the Quirke &amp; Andrews 1988 facsimile and the British Museum's high-resolution photographs have not been seen (the museum's site could not be read from here). N17 and the grouping agree across three engraved cartouches and two photographs, but which line the photographs show has not been identified.")}</li>
<li>{bi("<b>OPEN</b>：Budge のいう五度のうち、版画で見たのは長い形三つと短い形一つである。残りは確かめていない。", "<b>OPEN</b>: of Budge's five occurrences, three long and one short were checked in the engraving; the rest were not.")}</li>
<li>{bi("<b>OPEN</b>：本書の図の出どころ（Loy 2000）は確かめていない。", "<b>OPEN</b>: the source of the book's figure (Loy 2000) has not been traced.")}</li>
</ul></div>

<h2 id="refs">{bi("出典", "References")}</h2>
<p class="meta">{bi("著者・年・箇所で引く。後で文献管理に移せる形にしてある。", "Cited by author, year and locus, in a form ready to move to a reference manager.")}</p>
<ol class="refs">{refs}</ol>
</div>'''


def figure_pages(bi):
    """Full-size pages for the trees that are wider than a phone (the "View full size" links)."""
    caps = {'d20-a': ('層 A：石の配置', "Layer A: the stone's layout"),
            'd20-a-book': ('A.book：本書の図の配置', "A.book: the book's figure"),
            'd20-b-name': ('層 B：名 ptwlmys', 'Layer B: the name ptwlmys'),
            'd20-b-mry-ptah': ('層 B：mry Ptḥ', 'Layer B: mry Ptḥ'),
            'd20-shell': ('並行（HYPOTHESIS）：mry Ptḥ の Larson の殻', 'Parallel (HYPOTHESIS): mry Ptḥ as a Larson shell'),
            'd20-a-mry-ptah': ('層 A の最後の五つの方形', 'The last five quadrats of layer A')}
    out = []
    back = lambda anchor: f'<p class="meta"><a href="ptolemy#{anchor}">{bi("← d20 石で読む に戻る", "← Back to d20 on the stone")}</a></p>'
    for name, (j, e) in caps.items():
        body = (f'<div class="study figpage">{back("fig-" + name)}<h1>{bi("d20 " + j, "d20 " + e)}</h1>'
                f'<figure class="tree-figure full" id="fig-{name}"><div class="tree-scroll" role="region" tabindex="0" aria-label="{html.escape(e)}">{svgfile(name)}</div>'
                f'<details class="tree-alt" open><summary>{bi("括弧表記", "Bracket notation")}</summary><p class="tree-bracket" translate="no">{html.escape(BR[name])}</p></details></figure></div>')
        out.append((f'fig-{name}', 'd20 ' + j, 'd20 ' + e, body))
    walk = DV.svg_walk(D, ('WALK(tree, LINE)', 'WALK_read'))
    out.append(('fig-d20-walks', 'd20 二つの歩き', 'd20 the two walks',
                f'<div class="study figpage">{back("walks")}<h1>{bi("d20 二つの歩きと二つの転置", "d20 two walks, two transpositions")}</h1>'
                f'<figure class="full walkfig"><div class="svgscroll" role="region" tabindex="0" aria-label="walks">{walk}</div></figure></div>'))
    return out + XB.figure_pages(bi)
