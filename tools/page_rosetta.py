"""Page 'rosetta': glyph-side groundwork for the hieroglyphic section of BM EA 24.
Numbers and brackets are taken from data/rosetta/. No running text is copied out of the TLA."""
import html, json
from pathlib import Path
import running_layout as RL
import quadrat_word_align as QW

ROOT = Path(__file__).resolve().parent.parent
MDC = json.load(open(ROOT / 'data/rosetta/pilot-mdc.json', encoding='utf8'))
DEM = json.load(open(ROOT / 'data/rosetta/demotic-map.json', encoding='utf8'))
GRK = json.load(open(ROOT / 'data/rosetta/greek-map.json', encoding='utf8'))

# Disagreement kinds from data/rosetta/tla-map.md (and README.md). Counts only.
DISAGREE = [
    ('TLA が括弧で補い、RSO が欠落とすること', 'TLA restores in brackets a word RSO leaves as a lacuna', 135),
    ('同じ語で、見出しの ID が違う', 'same word, different lemma ID', 114),
    ('転写が違い、見出しは同じ', 'transliteration differs, same lemma', 90),
    ('語の区切りが違う', 'word division differs', 78),
    ('ID の細かさが違う', 'ID granularity differs', 50),
    ('読みが違う', 'different reading', 36),
    ('TLA にだけあり、括弧の補いではない', 'TLA word with no RSO partner, not bracketed', 35),
    ('書いた語は同じで、見出しの取り方が違う', 'same written word, different lemmatisation', 18),
    ('RSO にだけある', 'RSO word with no TLA partner', 7),
]

SHAPES = [
    ('·', 692),
    ('[⿱ · ·]', 271),
    ('[⿱ · [⿰ · ·]]', 33),
    ('[⿱ [⿰ · ·] ·]', 10),
    ('[INS_bs · ·]', 7),
    ('[INS_b · ·]', 3),
    ('[⿴ · …]', 6),
]
SIGNS_PER_Q = [(1, 692), (2, 281), (3, 43), (6, 1), (8, 2), (15, 1), (17, 1), (18, 1)]
OPS = [('⿱', 322), ('LINE', 283), ('⿰', 46), ('INS_bs', 10), ('⿴', 6), ('INS_b', 3), ('⿳', 0)]

# Codes not in Allen, highest token counts (ptolemaic-signs.md).
NOT_ALLEN = [
    ('Aa56', 16, 'basic-lettered', 'F45A'),
    ('O153C', 7, 'ext-a', '—'),
    ('V71', 7, 'basic-lettered', 'V28A'),
    ('V23A', 5, 'basic-lettered', 'V23A'),
    ('V77', 4, 'unencoded', '—'),
    ('O72', 3, 'ext-a', '—'),
    ('A310', 2, 'unencoded', '—'),
    ('D189', 2, 'unencoded', '—'),
    ('G7D', 2, 'ext-a', '—'),
    ('M8A', 2, 'ext-a', '—'),
    ('O196', 2, 'gardiner', 'R29'),
]

# Variant b, HYPOTHESIS. Brackets from pilot-trees.md.
EXAMPLES = [
    ('jr', 'M17-D21', '[SPELL2 M17:PHON1 D21:PHON1]',
     '両方の読みで決まる。調整は要らない。',
     'Decided in both runs. No adjustment is needed.'),
    ('=sn', 'O34-N35-Z3', '[CLOSE [SPELL2 O34:PHON1 N35:PHON1] Z3:DET]',
     '調整の一つ。O34 に音 s を足した読みである。Allen は z だけを挙げる。HYPOTHESIS。',
     'One adjustment: O34 is given the value s. Allen lists z only. HYPOTHESIS.'),
    ('sḫꜥ', 'O34-N28-D40', '[CLOSE [SPELL2 O34:PHON1 N28:PHON2] D40:DET]',
     '調整の一つ。見出しを sḫꜥj として引き、N28 の ḫꜥ を使う。HYPOTHESIS。',
     'One adjustment: the lemma is looked up as sḫꜥj, so N28’s ḫꜥ applies. HYPOTHESIS.'),
]


def _b_svg(bracket):
    tree, signs = RL.parse_b(bracket)
    for s in signs:
        s['glyph'] = QW.gardiner_to_char(s['code']) or ''
        s['head'] = False
    return RL.draw(tree, signs, 'B', bracket)


def _a_svg(expr):
    tree, signs = RL.parse_layout_expr(expr)
    return RL.draw(tree, signs, 'A', expr)


def _u(cp):
    return chr(int(cp, 16))


def _unencoded(bi):
    """The five Rosetta codes with no Unicode point. Neighbours are encoded signs, not drawings of these codes."""
    d32, w24 = _u('13098'), _u('133CC')
    v28, d21 = _u('1339B'), _u('1308B')
    s29, t30 = _u('132F4'), _u('1332A')
    a23, s5 = _u('1301B'), _u('132D6')
    s40, s56 = _u('13300'), _u('13306')
    rows = [
        ('D189', 2, '§28–30, §37',
         'D32 の似た異体。D32 と W24 を含む。',
         'A similar variant of D32. Contains D32 and W24.',
         f'D32 {d32} U+13098。Two arms, lowered, with the elbows bent outwards, and the palms of the hands facing each other. W24 {w24} U+133CC。A round vessel with an upstanding rim.',
         f'D32 {d32} U+13098. Two arms, lowered, with the elbows bent outwards, and the palms of the hands facing each other. W24 {w24} U+133CC. A round vessel with an upstanding rim.'),
        ('V77', 4, '§37, §40, §40, §42',
         '組。音 ḥnꜥ。V28 と D21 を含む。一つの異体元はない。',
         'A group. Phonogram ḥnꜥ. Contains V28 and D21. No single base variant.',
         f'一つの近い符号にはしない。V28 {v28} U+1339B。A wick of twisted flax, consisting of three loops. D21 {d21} U+1308B。A mouth.',
         f'Not one nearer sign. V28 {v28} U+1339B. A wick of twisted flax, consisting of three loops. D21 {d21} U+1308B. A mouth.'),
        ('S126', 1, '§51',
         '組。S29 と T30A を含む。',
         'A group. Contains S29 and T30A.',
         f'S29 {s29} U+132F4。A folded piece of cloth. T30A は kEH_JSesh にない。JSesh は T30A を T30 の似た異体とする。T30 {t30} U+1332A。A knife with a rounded blade and rounded handle. Unikemet は別の記述の中で T30A を、triangular blade and straight handle の刀、と書く。T30 を S126 の字形としては描かない。',
         f'S29 {s29} U+132F4. A folded piece of cloth. T30A is not a kEH_JSesh value. JSesh marks T30A as a similar variant of T30. T30 {t30} U+1332A. A knife with a rounded blade and rounded handle. In other descriptions Unikemet calls T30A a knife with a triangular blade and straight handle. T30 is not drawn as the glyph of S126.'),
        ('A310', 2, '§38, §39',
         'A23 の似た異体。A23 と S5 を含む。王または神、冠、立つ、棒を持つ。',
         'A similar variant of A23. Contains A23 and S5. Tags: king or god, with crown, standing, holding a stick.',
         f'A23 {a23} U+1301B。The king, standing, with a long straight beard and short wig/coif, with a uraeus bound to the forehead, right arm forward, hand at the height of the shoulder, holding a staff with a triangular piece (point down) at the height of the waist, left arm hanging beside the body, holding a mace (T3) horizontally. S5 {s5} U+132D6。The union of the red crown of Lower Egypt and the white crown of Upper Egypt, with the white crown worn within the red crown.',
         f'A23 {a23} U+1301B. The king, standing, with a long straight beard and short wig/coif, with a uraeus bound to the forehead, right arm forward, hand at the height of the shoulder, holding a staff with a triangular piece (point down) at the height of the waist, left arm hanging beside the body, holding a mace (T3) horizontally. S5 {s5} U+132D6. The union of the red crown of Lower Egypt and the white crown of Upper Egypt, with the white crown worn within the red crown.'),
        ('A23D', 1, '§58',
         'A23 の似た異体。S57 と S40 を含む。立つ、王または神、何かを持つ。',
         'A similar variant of A23. Contains S57 and S40. Tags: standing, king or god, holding something.',
         f'異体の元は A23 {a23} U+1301B。上と同じ記述。S40 {s40} U+13300。A sceptre with a straight shaft, a forked base, topped with the head of the Seth animal. S57 は kEH_JSesh にない。JSesh は S57 を S56 の似た異体とする。S56 {s56} U+13306。A head-cloth.',
         f'The variant base is A23 {a23} U+1301B, described above. S40 {s40} U+13300. A sceptre with a straight shaft, a forked base, topped with the head of the Seth animal. S57 is not a kEH_JSesh value. JSesh marks S57 as a similar variant of S56. S56 {s56} U+13306. A head-cloth.'),
    ]
    head = ('<div class="table-scroll"><table><tr><th>' + bi('符号', 'code')
            + '</th><th class="num">' + bi('出現', 'tokens')
            + '</th><th>' + bi('節', 'sections')
            + '</th><th>' + bi('JSesh の記録', 'JSesh record')
            + '</th><th>' + bi('近い符号。Unikemet の記述', 'Nearer sign, Unikemet description')
            + '</th></tr>')
    body = ''.join(
        '<tr><td class="mono">' + html.escape(code) + '</td><td class="num">' + str(n)
        + '</td><td>' + html.escape(secs) + '</td><td>' + bi(j_rel, e_rel)
        + '</td><td>' + bi(j_near, e_near) + '</td></tr>'
        for code, n, secs, j_rel, e_rel, j_near, e_near in rows)
    return head + body + '</table></div>'


def pages(bi):
    dis = ('<div class="table-scroll"><table><tr><th>' + bi('食い違いの種類', 'kind of disagreement')
           + '</th><th class="num">' + bi('件数', 'count') + '</th></tr>'
           + ''.join(f'<tr><td>{bi(ja, en)}</td><td class="num">{n}</td></tr>' for ja, en, n in DISAGREE)
           + '</table></div>')
    shapes = ('<div class="table-scroll"><table><tr><th>' + bi('形', 'shape')
              + '</th><th class="num">' + bi('方形数', 'quadrats') + '</th></tr>'
              + ''.join(f'<tr><td class="mono">{html.escape(s)}</td><td class="num">{n}</td></tr>' for s, n in SHAPES)
              + '</table></div>')
    perq = ('<div class="table-scroll"><table><tr><th class="num">' + bi('方形の中の記号数', 'signs in the quadrat')
            + '</th><th class="num">' + bi('方形数', 'quadrats') + '</th></tr>'
            + ''.join(f'<tr><td class="num">{k}</td><td class="num">{n}</td></tr>' for k, n in SIGNS_PER_Q)
            + '</table></div>')
    ops = ('<div class="table-scroll"><table><tr><th>' + bi('演算子', 'operator')
           + '</th><th class="num">' + bi('節点数', 'nodes') + '</th></tr>'
           + ''.join(f'<tr><td class="mono">{html.escape(op)}</td><td class="num">{n}</td></tr>' for op, n in OPS)
           + '</table></div>')
    signs = ('<div class="table-scroll"><table><tr><th>' + bi('符号', 'code')
             + '</th><th class="num">' + bi('出現', 'tokens') + '</th><th>' + bi('分類', 'class')
             + '</th><th>' + bi('Unicode 名', 'Unicode name') + '</th></tr>'
             + ''.join(f'<tr><td class="mono">{html.escape(c)}</td><td class="num">{n}</td><td>{html.escape(k)}</td><td class="mono">{html.escape(u)}</td></tr>'
                       for c, n, k, u in NOT_ALLEN)
             + '</table></div>')
    unencoded = _unencoded(bi)

    trees = ''
    for word, mdc, bracket, ja, en in EXAMPLES:
        trees += (f'<figure class="tree-figure"><figcaption><b>{html.escape(word)}</b> '
                  f'<span class="mono">{html.escape(mdc)}</span> · HYPOTHESIS<br>{bi(ja, en)}</figcaption>'
                  f'<pre class="bracket">{html.escape(bracket)}</pre>'
                  f'<div class="svgscroll">{_b_svg(bracket)}</div></figure>')
    stone = '[⿳ Aa15 [⿰ Z7 Z7] [⿰ X1 X1]]'
    stone_svg = _a_svg(stone)
    dc = DEM['counts']

    def sec_label(sec):
        body = sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')
        return '§' + body

    covered = '、'.join(sec_label(s) for s in dc['sectionsCoveredList'])
    covered_en = ', '.join(sec_label(s) for s in dc['sectionsCoveredList'])
    import suffix_role as SR
    kept = SR.report()
    pair_rows = ''
    for sec, n in dc['formMatchedPerSection'].items():
        after = kept['per'].get(sec, {}).get('after', n)
        pair_rows += f'<tr data-sec="{html.escape(sec)}"><td>{html.escape(sec_label(sec))}</td><td class="num">{after}</td></tr>'
    pair_table = ('<div class="table-scroll"><table><tr><th>' + bi('節', 'section')
                  + '</th><th class="num">' + bi('組', 'pairs') + '</th></tr>'
                  + pair_rows + '</table></div>')

    def pair_line(sec, hid):
        for p in DEM['formMatched']:
            if p['section'] == sec and p['hieroglyphic']['id'] == hid:
                return p
        raise KeyError(sec + hid)

    ex_nd = pair_line('section-38', '90950')
    ex_sm = pair_line('section-48', '154850')
    gc = GRK['counts']
    greek_covered = '、'.join(sec_label(s) for s in gc['sectionsCoveredList'])
    greek_covered_en = ', '.join(sec_label(s) for s in gc['sectionsCoveredList'])

    def greek_name(section, name):
        for p in GRK['nameMatched']:
            if p['section'] == section and p['name'] == name:
                return p
        raise KeyError(section + name)

    ex_apis = greek_name('sections-28-30', 'Apis')
    ex_ptol = greek_name('section-38', 'Ptolemy')

    return f'''
<p class="tag">{bi("探索・2026年12月2日", "Exploration · 2 Dec 2026")}</p>
<h1>{bi("ロゼッタ・ストーンのヒエログリフ", "The Rosetta Stone hieroglyphs")}</h1>
<p class="lede">{bi(
 "大英博物館 EA 24（メンフィス布告、紀元前196年）のヒエログリフ部分を読むための準備である。後に、ヒエログリフ・デモティック・ギリシア語の三つの版を比べる予定である。このページが扱うのは字形の側だけであり、統語の主張はしない。",
 "This is groundwork toward reading the hieroglyphic section of British Museum EA 24, the Memphis decree of 196 BCE. Later, the three versions, hieroglyphic, Demotic and Greek, are to be compared. This page covers the glyph side only and makes no claim about syntax.")}</p>

<h2>{bi("1. 出典とライセンス", "1. Sources and licences")}</h2>
<ul>
<li>{bi(
 "Rosetta Stone Online（Werning ほか）の TEI は OSF にあり、CC BY-SA 4.0 である。表示は Werning ほかとする。層 A の石の側は、この TEI の配置から取る。",
 "The TEI of Rosetta Stone Online (Werning et al.) is on OSF and is CC BY-SA 4.0, attributed to Werning et al. The stone side of layer A is taken from that TEI layout.")} <a href="https://osf.io/">OSF</a></li>
<li>{bi(
 "TLA の本文 FNXUNEJ2OBGDPM6HCHZJC2672Q は、Birk（本文）、Treptow（ヒエログリフ）、Schweitzer による。コーパス版は 21 である。学術的な引用として短く引く。TLA の文とドイツ語訳は、ここでは写さない。言い換えにとどめる。TLA は、ヒエログリフが原石の方形どおりに並んでいない、と記している。したがって TLA の MdC は版の配置であり、石の配置ではない。",
 "TLA text FNXUNEJ2OBGDPM6HCHZJC2672Q is by Birk (text), Treptow (hieroglyphs) and Schweitzer, corpus edition 21. It is cited as academic quotation, and only in short examples. The TLA sentences and the German translations are not reproduced here; they are paraphrased. The TLA states that its hieroglyphs are not arranged in quadrats as on the original, so the TLA MdC is an edition layout, not the stone’s.")} <a href="https://thesaurus-linguae-aegyptiae.de/text/FNXUNEJ2OBGDPM6HCHZJC2672Q">TLA</a></li>
<li>{bi(
 "ギリシア語は Dittenberger の OGIS I 90（1903年）であり、パブリックドメインである。",
 "The Greek is Dittenberger’s OGIS I 90 (1903), which is in the public domain.")}</li>
<li>{bi(
 "デモティックの文は、TLA の Hugging Face 資料 tla-demotic-v18-premium（train、Daniel A. Werning / BBAW）から取った。CC BY-SA 4.0 である。",
 "The Demotic sentences are taken from the TLA dataset tla-demotic-v18-premium on Hugging Face (train split, Daniel A. Werning / BBAW). It is CC BY-SA 4.0.")}</li>
</ul>

<h2>{bi("2. 二つの版の食い違い", "2. Where the two editions disagree")}</h2>
<p>{bi(
 "TLA（Birk）の33文を、Rosetta Stone Online の語の並びに当てた。食い違いは次のとおりである。読みが違う36件には、欠落のそばで対応がずれたものも少し混じる。",
 "The 33 sentences of the TLA (Birk) were set against the word sequence of Rosetta Stone Online. The disagreements are below. The 36 different readings include a few alignment slips beside lacunae.")}</p>
{dis}
<p>{bi(
 "kꜣr と gꜣj.t は、食い違いとして8回確かめられた。RSO が kꜣr と読むところを、TLA は gꜣj.t（祠）と読む。r-sꜣ と qb.t は、両方の版が同じに読む。r-rw.t と qbḥ.t は Thissen の読みであり、この二つの版の読みではない。",
 "kꜣr against gꜣj.t is confirmed eight times: where RSO reads kꜣr, the TLA reads gꜣj.t, a shrine. r-sꜣ and qb.t are read the same in both editions. r-rw.t and qbḥ.t are Thissen’s readings, not readings of these two editions.")}</p>
<p>{bi(
 "§25 の読みの違いの一例である。TLA は ẖꜣb.t のあとに m と取り、「誤って、その中に」と読む。RSO は jꜣṯ =sn と取り、「彼らは傷つけた」と読む。前後の文は写さない。",
 "One reading difference in §25: the TLA takes ẖꜣb.t followed by m, read as “wrong, in …”. RSO takes jꜣṯ =sn, read as “they injured”. The surrounding text is not copied.")}</p>

<h2>{bi("3. 層 A：版の配置であり、石ではない", "3. Layer A: edition layout, not the stone")}</h2>
<p>{bi(
 "ここからの方形の形は、TLA の MdC から取った版の配置である。石ではない。記号のある語は602、配置が一つに取れたものは565、OPEN は37である。方形は1022である。演算子に ⿳ はない。",
 "The quadrat shapes below are the edition layout taken from the TLA MdC. They are not the stone. Of the words with signs, 602 have an entry, 565 have one layout, and 37 are OPEN. There are 1022 quadrats. The operator ⿳ does not occur.")}</p>
{ops}
{perq}
{shapes}

<h2>{bi("4. 記号の内訳", "4. Sign inventory")}</h2>
<p>{bi(
 "TLA の MdC にある記号は1453回、異なる符号は199である。Allen の表にあるものは1380回で、95.0% である。残りは、基本ブロックの字母つき異体が34回（2.3%）、拡張A（プトレマイオス時代のレパートリー）が25回（1.7%）、符号点のないものが10回（0.7%）、Allen の抜き出しにない Gardiner 番号が4回（0.3%）である。数は規則ではない。",
 "The TLA MdC has 1453 sign tokens and 199 distinct codes. 1380 tokens, 95.0%, are in Allen’s list. The rest are 34 lettered variants of the basic block (2.3%), 25 in Extended-A, the Ptolemaic repertoire (1.7%), 10 with no code point (0.7%), and 4 Gardiner numbers absent from the Allen extract (0.3%). A count is not a rule.")}</p>
<p>{bi(
 "Allen にない符号のうち、多いものから順に挙げる。拡張Aの最も多い符号は O153C（7回）である。",
 "Of the codes absent from Allen, the most frequent are listed below. The most frequent Extended-A code is O153C (7 tokens).")}</p>
{signs}
<h3>{bi("符号点のない五つ", "Five codes with no code point")}</h3>
<p>{bi(
 "上の「符号点のないもの」10回は、次の五つの符号である。字形は描かない。近い符号は、JSesh の signs_description.xml が variantOf または contains と書く符号のうち、Unikemet 18.0.0 に kEH_JSesh として載るものである。Unikemet の記述は kEH_Desc である。この五つの符号自体は、kEH_JSesh にない。",
 "The 10 tokens with no code point, above, are these five codes. No glyph is drawn for them. A nearer sign is a code that JSesh’s signs_description.xml marks with variantOf or contains, and that Unikemet 18.0.0 lists as kEH_JSesh. The description is that file’s kEH_Desc. None of these five codes is itself a kEH_JSesh value.")}</p>
{unencoded}

<h2>{bi("5. 機能の木の試し", "5. A pilot of the function trees")}</h2>
<p>{bi(
 "残っているヒエログリフの語636語に、EA 581 と同じ層 B の方法を当てた。状態はすべて HYPOTHESIS である。Allen の表をそのまま使うと、確定215、一部 OPEN 231、全体 OPEN 190 である。プトレマイオス時代向けの調整を三つ足すと、確定269、一部 OPEN 204、全体 OPEN 163 である。三つの調整は、O34 に音 s を足すこと、Aa15 を音 m とすること、sḫꜥ を見出し sḫꜥj として引くことである。どれも記号表には書き戻していない。",
 "The same layer-B method as on EA 581 was applied to the 636 surviving hieroglyphic words. Every tree is HYPOTHESIS. With Allen’s list as it stands, 215 are decided, 231 partly OPEN and 190 open. With three Ptolemaic adjustments, 269 are decided, 204 partly OPEN and 163 open. The three adjustments are: O34 is also given the value s, Aa15 is read as m, and sḫꜥ is looked up under the lemma sḫꜥj. None of the three is written back into the sign list.")}</p>
{RL.legend_html(bi)}
{trees}
<h3>{bi("TLA の符号で同一性を直す", "Sign identity from the TLA codes")}</h3>
<p>{bi(
 f"RSO の TEI は、似た形の符号を当てることがある。多いのは D36、Aa15、F45A、Z13、O4、O49 である。見出しで対応し、記号の数が同じで、RSO の符号がその当て字か Allen にないときだけ、TLA の MdC の符号を同一性に使う。配置は RSO の TEI のままである。規則は走る本文と同じで、Allen、次に Unikemet、次に TLA の区切りである。同じ見出しの写し越しは、版をまたいでは使わない。木は HYPOTHESIS のままである。符号を取り替えた語は{MDC['wordsWithAReplacement']}語である。",
 f"The RSO TEI sometimes uses a look-alike code. The frequent ones are D36, Aa15, F45A, Z13, O4 and O49. The TLA MdC code is used for identity only when the words are paired by lemma, the sign counts are equal, and the RSO code is one of those stand-ins or has no Allen entry. Layout stays the RSO TEI. The rules are the same as on the running-text page: Allen, then Unikemet, then the TLA boundary. The same-lemma carry is not used across editions. The trees stay HYPOTHESIS. {MDC['wordsWithAReplacement']} words had at least one code replaced.")}</p>
<p>{bi(
 f"636語について、厳密には確定{MDC['counts']['strict']['decided']}、一部 OPEN {MDC['counts']['strict']['partial']}、全体 OPEN {MDC['counts']['strict']['open']} である（以前は 215 / 231 / 190）。三つの調整を足すと、確定{MDC['counts']['b']['decided']}、一部 OPEN {MDC['counts']['b']['partial']}、全体 OPEN {MDC['counts']['b']['open']} である（以前は 269 / 204 / 163）。同じ規則で RSO の符号のまま数えると、厳密は {MDC['counts']['controlStrict']['decided']} / {MDC['counts']['controlStrict']['partial']} / {MDC['counts']['controlStrict']['open']}、調整つきは {MDC['counts']['controlB']['decided']} / {MDC['counts']['controlB']['partial']} / {MDC['counts']['controlB']['open']} である。TLA の符号そのもので増えた確定は、それぞれ 8 語である。",
 f"Of the 636 words, the strict run is {MDC['counts']['strict']['decided']} decided, {MDC['counts']['strict']['partial']} partly OPEN and {MDC['counts']['strict']['open']} open (previously 215 / 231 / 190). With the three adjustments it is {MDC['counts']['b']['decided']} decided, {MDC['counts']['b']['partial']} partly OPEN and {MDC['counts']['b']['open']} open (previously 269 / 204 / 163). The same rules on the unchanged RSO codes give {MDC['counts']['controlStrict']['decided']} / {MDC['counts']['controlStrict']['partial']} / {MDC['counts']['controlStrict']['open']} strict and {MDC['counts']['controlB']['decided']} / {MDC['counts']['controlB']['partial']} / {MDC['counts']['controlB']['open']} with the adjustments. The TLA codes themselves add 8 decided words in each run.")}</p>
<p>{bi(
 "符号の同一性で最も残っていた節は §58、§49、§43、§52 である。調整つきの確定は、§58 が 14 から 15、§49 が 20 から 21、§43 が 13 から 14、§52 が 15 から 16 になる。増分が大きいのは §40（15 から 19）、§28–30（18 から 21）、§53（3 から 6）である。",
 "The sections that previously had the most sign-identity problems were §58, §49, §43 and §52. With the adjustments, decided words go from 14 to 15 in §58, 20 to 21 in §49, 13 to 14 in §43 and 15 to 16 in §52. The larger gains are §40 (15 to 19), §28–30 (18 to 21) and §53 (3 to 6).")}</p>
<figure class="tree-figure"><figcaption><b>wꜥb.(w)</b> <span class="mono">A6H-Z2 → A6-Z2</span> · HYPOTHESIS<br>{bi(
 "前は A6H が Allen になく OPEN である。TLA の符号は A6 で、表語になる。Z2 は RSO のままである。",
 "Before, A6H is not in Allen and stays OPEN. The TLA code is A6, which is the ideogram. Z2 stays the RSO code.")}</figcaption>
<pre class="bracket">[PL A6H:OPEN Z2:PL]</pre>
<div class="svgscroll">{_b_svg('[PL A6H:OPEN Z2:PL]')}</div>
<pre class="bracket">[PL A6:LOGO Z2:PL]</pre>
<div class="svgscroll">{_b_svg('[PL A6:LOGO Z2:PL]')}</div>
<p class="meta">{bi("符号の出典", "Code source")}: A6 = TLA, Z2 = RSO</p></figure>

<h2>{bi("6. mtw と =tw", "6. mtw and =tw")}</h2>
<p>{bi(
 "石の TEI では、同じ記号が一つの方形になる。三か所とも同じである。既定の歩きは Aa15、Z7、Z7、X1、X1 である。読みは m-w-t と w-t であり、左の列が mtw、右の列が =tw である。列ごとに読むと、二つの語になる。",
 "In the TEI of the stone the same signs make one quadrat, the same way in all three places. The default walk is Aa15, Z7, Z7, X1, X1. The reading is m-w-t and w-t: the left column is mtw and the right column is =tw. Read column by column, the block is two words.")}</p>
<figure class="tree-figure"><figcaption>{bi("石の方形。版の配置ではない。", "The stone’s quadrat. Not the edition layout.")} <span class="mono">{html.escape(stone)}</span></figcaption>
<div class="svgscroll">{stone_svg}</div></figure>
<p>{bi(
 "TLA はこれを二つの語に分ける。一つ目は Aa15 の下に Z7 と X1、二つ目は Z7 の下に X1 である。版の配置を歩くと読みの順になる。これは版の並べ方であり、石の証拠ではない。",
 "The TLA splits this into two words. The first is Z7 and X1 under Aa15, and the second is X1 under Z7. Walking that edition layout gives the reading order. That arrangement is the edition’s, and it is not evidence about the stone.")}</p>
<div class="flag spec"><h3>{bi("グラントへの未決の問い", "Open question for Grant")}</h3>
<p>{bi(
 "規格は、この列ごとの読みを名前で呼ぶべきか。ここでは名前を付けず、規格にも足さない。",
 "Should the standard name this column-wise reading? It is not named here, and it is not added.")}</p></div>

<h2>{bi("7. デモティック文との対応", "7. The Demotic sentences")}</h2>
<p>{bi(
 "TLA のデモティック資料（Hugging Face の tla-demotic-v18-premium、train、" + str(dc['datasetRows']) + "文）を2026年12月2日に読んだ。編者は Daniel A. Werning（BBAW）で、ライセンスは CC BY-SA 4.0 である。公開ページでは文を写さない。",
 "The TLA Demotic dataset on Hugging Face, tla-demotic-v18-premium, train split, " + str(dc['datasetRows']) + " sentences, was read on 2 Dec 2026. It is curated by Daniel A. Werning (BBAW) and is CC BY-SA 4.0. This page does not copy the sentences out.")}</p>
<p>{bi(
 "布告のデモティック文は" + str(dc['sentencesFound']) + "文ある。RSO が節のデモティックに付けた TLA の見出し番号と重なるので、この" + str(dc['sentencesFound']) + "文は28節のうち" + str(dc['sectionsCovered']) + "節を覆う。覆う節は、" + covered + " である。",
 "The decree has " + str(dc['sentencesFound']) + " Demotic sentences. They share lemma numbers with the Demotic lemmas RSO already records for a section, so these " + str(dc['sentencesFound']) + " sentences cover " + str(dc['sectionsCovered']) + " of the 28 sections: " + covered_en + ".")}</p>
<p>{bi(
 "ヒエログリフの TLA 見出し番号と、デモティックの TLA 見出し番号は、別の番号である。文字をまたいで語を組にするには、橋が要る。",
 "The hieroglyphic TLA lemma numbers and the Demotic TLA lemma numbers are separate numberings. A cross-script pairing of words needs a bridge.")}</p>
<p>{bi(
 "橋は一つで、すべての節に同じに当てる。節の中で、見出しの転写を揃えた形が同じであり、その形がヒエログリフ側に一つ、デモティック側に一つだけあるとき、その二つを組にする。揃え方は、語尾を示す点と括弧を外し、j と y とエジプト学の yod を j に畳む。yod の古い書きは、TLA の見出し検索が U+A7BD に畳むのと同じである。弱い i は i のままである。組は form-matched であり、状態は HYPOTHESIS である。語順の主張ではない。組は" + str(dc['formMatchedPairs']) + "である。",
 "One bridge, applied the same way in every section. Inside a section, a hieroglyphic TLA lemma is paired with a Demotic TLA lemma when the normalised citation forms are the same and that form is unique on each side. Normalisation strips the dots and parentheses that mark endings, and folds j, y, and the Egyptological yod to j. The older spellings of the yod are folded the way TLA lemma search folds them onto U+A7BD. A weak i stays i. Each pair is form-matched and HYPOTHESIS. This is not a claim about word order. There are " + str(dc['formMatchedPairs']) + " pairs.")}</p>
<p>{bi(
 "接尾の役割が違う組を外す前は <span data-k=\"form-before\">" + str(kept['before']) + "</span>、外したあとは <span data-k=\"form-after\">" + str(kept['after']) + "</span> である。表の数は、外したあとの数である。",
 "There are <span data-k=\"form-before\">" + str(kept['before']) + "</span> form-matched pairs before unlike suffix roles are left out, and <span data-k=\"form-after\">" + str(kept['after']) + "</span> after. The table gives the count after.")}</p>
{pair_table}
<p>{bi(
 "例。" + sec_label(ex_nd['section']) + " の " + ex_nd['hieroglyphic']['lemma'] + "（見出し " + ex_nd['hieroglyphic']['id'] + "）と " + ex_nd['demotic']['lemma'] + "（見出し " + ex_nd['demotic']['id'] + "）。form-matched。HYPOTHESIS。",
 "Example. " + sec_label(ex_nd['section']) + " sets " + ex_nd['hieroglyphic']['lemma'] + " (lemma " + ex_nd['hieroglyphic']['id'] + ") beside " + ex_nd['demotic']['lemma'] + " (lemma " + ex_nd['demotic']['id'] + "). form-matched. HYPOTHESIS.")}</p>
<p>{bi(
 "例。" + sec_label(ex_sm['section']) + " の " + ex_sm['hieroglyphic']['lemma'] + "（見出し " + ex_sm['hieroglyphic']['id'] + "）と " + ex_sm['demotic']['lemma'] + "（見出し " + ex_sm['demotic']['id'] + "）。点を外すと形が同じになる。form-matched。HYPOTHESIS。",
 "Example. " + sec_label(ex_sm['section']) + " sets " + ex_sm['hieroglyphic']['lemma'] + " (lemma " + ex_sm['hieroglyphic']['id'] + ") beside " + ex_sm['demotic']['lemma'] + " (lemma " + ex_sm['demotic']['id'] + "). Stripping the dot makes the forms the same. form-matched. HYPOTHESIS.")}</p>

<h2>{bi("8. ギリシア語との対応", "8. The Greek text")}</h2>
<p>{bi(
 "ギリシア語は Dittenberger『Orientis Graeci Inscriptiones Selectae』第1巻90番（1903年）である。パブリックドメインである。2026年12月2日に、その版を写した PHI Greek Inscriptions の本文219002から読んだ。現代語の訳は載せない。",
 "The Greek is Wilhelm Dittenberger, Orientis Graeci Inscriptiones Selectae, vol. I, no. 90 (1903). It is in the public domain. On 2 Dec 2026 it was read from PHI Greek Inscriptions, text 219002, which reproduces that edition. No modern translation is given.")}</p>
<p>{bi(
 "石のギリシア語は" + str(gc['greekLines']) + "行である。1行から26行は、ヒエログリフの残っていない前半に当たる。ヒエログリフのある28節のうち、ギリシア語の節を持つのは" + str(gc['sectionsCovered']) + "節である。節は、" + greek_covered + " である。§33 には、この対応で分かれたギリシア語の節がない。",
 "The Greek on the stone is " + str(gc['greekLines']) + " lines. Lines 1 to 26 belong to the opening, where the hieroglyphs are lost. Of the 28 sections that keep hieroglyphs, " + str(gc['sectionsCovered']) + " have a Greek clause: " + greek_covered_en + ". §33 has no Greek clause of its own in this alignment.")}</p>
<p>{bi(
 "名前の橋を一つ、すべての節に同じに当てる。閉じた表の名前（プトレマイオス、アルシノエ、アピス、ムネウィス、プタハ、メンフィス）が、その節のギリシア語にあり、かつその節のヒエログリフの見出しに同じ名前の一節があるとき、組にする。見出しの一節とは、ハイフンで切った一片が名前そのものであることである。組は name-matched であり、状態は HYPOTHESIS である。語順の主張ではない。組は" + str(gc['nameMatched']) + "である。",
 "One name bridge, applied the same way in every section. A name from a closed list (Ptolemy, Arsinoe, Apis, Mnevis, Ptah, Memphis) is paired when the section’s Greek has a word of that name and a hieroglyphic TLA lemma of the section has that name as a whole hyphen-piece. Each pair is name-matched and HYPOTHESIS. This is not a claim about word order. There are " + str(gc['nameMatched']) + " pairs.")}</p>
<p>{bi(
 "例。" + sec_label(ex_apis['section']) + " の " + html.escape(ex_apis['greek']) + " と " + html.escape(ex_apis['hieroglyphic']['lemma']) + "（見出し " + ex_apis['hieroglyphic']['id'] + "）。name-matched。HYPOTHESIS。",
 "Example. " + sec_label(ex_apis['section']) + " sets " + html.escape(ex_apis['greek']) + " beside " + html.escape(ex_apis['hieroglyphic']['lemma']) + " (lemma " + ex_apis['hieroglyphic']['id'] + "). name-matched. HYPOTHESIS.")}</p>
<p>{bi(
 "例。" + sec_label(ex_ptol['section']) + " の " + html.escape(ex_ptol['greek']) + " と " + html.escape(ex_ptol['hieroglyphic']['lemma']) + "（見出し " + ex_ptol['hieroglyphic']['id'] + "）。name-matched。HYPOTHESIS。",
 "Example. " + sec_label(ex_ptol['section']) + " sets " + html.escape(ex_ptol['greek']) + " beside " + html.escape(ex_ptol['hieroglyphic']['lemma']) + " (lemma " + ex_ptol['hieroglyphic']['id'] + "). name-matched. HYPOTHESIS.")}</p>
'''
