"""Page 'y1-variant' (backlog item 16, first half: the Y1 variant US248Y1VARB). Imported by build_pages.py;
numbers from data/y1-variant.json (tools/y1_variant.py)."""
import json
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / 'data/y1-variant.json', encoding='utf8'))
J = D['jsesh']
SOURCES = [
 ('JSesh sign descriptions (<code>signs_description.xml</code>, CC BY), rosmord/jsesh, commit f463cdd of 27 Oct 2026, read 7 Dec 2026: the entries Y1, US248Y1VARB and Y2. The entry for Y1 cites Gardiner 1957 p. 533, Fischer, <i>JNES</i> 16 (1957) 228, Fischer, <i>ZÄS</i> 86 (1961) 24, and Schenkel, <i>Frühmittelägyptische Studien</i>, pp. 27–28; of these only Gardiner p. 533 was read for this site (item 14), the others are cited at second hand.', 'https://github.com/rosmord/jsesh/blob/f463cdd61bc4066e2fe8960cda9a2ec1fa74ee5e/jsesh/src/main/resources/jsesh/glyphs/resources/signs_description.xml'),
 ('TLA sign strings of seven stelae (via AES, CC BY-SA 4.0) and Nederhof’s HieroJax Unicode lines (GPL-3.0): see Quadrat and word boundaries and Crossing rate. Dates of the stelae: British Museum collection records (read 1 Dec 2026, recorded in data/variation.json), EA 581 under Senusret I in data/second-text.json.', 'second-text'),
 ('Layer B of EA 581 (data/running-text.json) from the running-text pass; the sensitivity run there is re-read here.', 'running-text'),
]
ROLE = {'DET': ('限定符（DET）', 'determinative (DET)'), 'OPEN': ('OPEN', 'OPEN')}
WHERE = {'last sign': ('語の最後', 'last sign of the word'), 'before a plural stroke': ('複数の線の前', 'before a plural stroke'),
         'before further signs': ('後ろに記号が続く', 'followed by further signs')}
DATE_JA = {'11th Dynasty': '第11王朝', '12th Dynasty': '第12王朝', '12th Dynasty, Senusret I': '第12王朝、センウセレト1世'}
GL = {'bestimmen; anordnen': 'decide; order', 'arbeiten': 'work', 'Macht': 'power', 'schweigen': 'be silent', 'wissen': 'know', 'sprechen': 'speak',
      'kennen': 'know (be acquainted with)', 'Spruch': 'utterance', 'sanftmütig sein': 'be gentle', 'hören': 'hear', 'Rede': 'speech',
      'Nützliches': 'what is useful', 'umhergehen': 'go about', 'versorgen': 'provide for', 'Sache': 'thing', 'unterrichten': 'teach',
      'richtig sein; maßvoll sein': 'be correct; be moderate', 'Gerechtigkeit': 'justice', 'richtig sein': 'be correct', 'gefestigt sein': 'be firm',
      'trefflich sein; fähig sein': 'be excellent; be capable', 'Plan': 'plan', '(jmdm.) ergeben sein': 'be devoted (to someone)', 'Wissen': 'knowledge',
      'fragen; beraten': 'ask; consult', 'Wahrheit': 'truth'}


def pages(bi):
    S = D['stelae']; W = D['words']; WS = D['wordSummary']; SE = D['sensitivity']
    E = J['entries']
    tokens = {}
    for w in W: tokens.setdefault(w['row'], w)
    pos = Counter(w['pos'] for w in tokens.values())
    srow = ''
    for s in S:
        who = f' ({s["who"]})' if s['who'] else ''
        n = lambda d, k: d[k]
        srow += (f'<tr><td>{s["name"]}{who}</td><td>{bi(DATE_JA[s["date"]], s["date"])}</td>'
                 f'<td class="num">{n(s["tla"], "Y1 family")}</td><td class="num">{n(s["tla"], "Y2 family")}</td><td class="num">{n(s["tla"], "US248Y1VARB")}</td>'
                 f'<td class="num">{n(s["nederhof"], "Y1 family")}</td><td class="num">{n(s["nederhof"], "Y2 family")}</td><td class="num">{n(s["nederhof"], "US248Y1VARB")}</td>'
                 f'<td>{bi("一致", "agree") if s["agree"] else bi("不一致", "differ")}</td></tr>')
    stab = ('<div class="table-scroll"><table><tr><th rowspan="2">' + bi('石碑', 'stela') + '</th><th rowspan="2">' + bi('時代（大英博物館の記録）', 'date (British Museum record)') +
            '</th><th colspan="3">TLA</th><th colspan="3">Nederhof (HieroJax)</th><th rowspan="2">' + bi('二つの符号化', 'the two encodings') + '</th></tr><tr><th class="num">Y1</th><th class="num">Y2</th><th class="num">US248Y1VARB</th>'
            '<th class="num">Y1</th><th class="num">Y2</th><th class="num">US248Y1VARB</th></tr>' + srow + '</table></div>')
    wrow = ''
    for w in W:
        g = GL.get(w['gloss'], w['gloss'])
        wrow += (f'<tr><td><i>{w["tr"]}</i></td><td>{w["gloss"]}<br><small>{g}</small></td><td><code>{w["codes"]}</code></td>'
                 f'<td>{bi(*WHERE[w["where"]])}</td><td>{bi(*ROLE[w["role"]])}</td></tr>')
    wtab = ('<div class="table-scroll"><table><tr><th>' + bi('語（TLA）', 'word (TLA)') + '</th><th>' + bi('TLA の訳（ドイツ語）と英訳', 'TLA gloss (German) and English') + '</th><th>TLA ' +
            bi('記号列', 'signs') + '</th><th>' + bi('この符号の位置', 'place of the sign') + '</th><th>' + bi('層 B の役割', 'layer-B role') + '</th></tr>' + wrow + '</table></div>')
    ntok = WS['tokens']; nsig = WS['signs']
    last = WS['where']['last sign']; pl = WS['where']['before a plural stroke']; fur = WS['where']['before further signs']
    ndet = WS['role']['DET']; nopen = WS['role']['OPEN']
    ea581 = next(s for s in S if s['key'] == 'ea581'); ea562 = next(s for s in S if s['key'] == 'ea562'); ea614 = next(s for s in S if s['key'] == 'ea614')
    other12 = [s for s in S if s['key'] in ('ea101', 'ea567', 'ea574')]
    y1_other = sum(s['tla']['Y1 family'] for s in other12); y2_other = sum(s['tla']['Y2 family'] for s in other12)
    all_agree = all(s['agree'] for s in S)
    body = f'''
<p class="tag">{bi("探索・2026年12月7日", "Exploration · 7 Dec 2026")}</p>
<p>{bi(
 f"EA 581 の層 B では、パピルスの巻物の符号 US248Y1VARB が{nsig}回（{ntok}語）出る。これまでこの符号は、JSesh の命名規則から Y1 の異体と推定していただけで（HYPOTHESIS）、記号表では確かめていなかった。ここでは JSesh の記号定義を読み、七つの石碑でこの形がどこに出るかを数え、{ntok}語を一語ずつ確かめた。",
 f"In layer B of EA 581 the papyrus-roll sign US248Y1VARB occurs {nsig} times (in {ntok} words). Until now it was only inferred from the JSesh naming rule to be a variant of Y1 (HYPOTHESIS), and not checked in a sign list. Here the JSesh sign definition is read, the places where this shape occurs on seven stelae are counted, and the {ntok} words are checked one by one.")}</p>

<h2>{bi("1. 要点", "1. Findings")}</h2>
<ul>
<li>{bi(
 f"<b>JSesh の定義（出典）。</b>US248Y1VARB の項は「Y1 の第12王朝初めの異体」と述べ、類似の異体（isSimilar = y）として Y1 に結びつける。Y1 の項は、Y2 が古い形で第11王朝の終わりまで使われ、US248Y1VARB の形は第12王朝の初めに現れて（ルーヴル C1、センウセレト1世）Y1 と並び、シェンケルが挙げる例はすべて第12王朝の初めのものだと述べる。Y1 は「書かれたものと抽象的なものの限定符」でもある。",
 f"<b>The JSesh definition (source).</b> The entry for US248Y1VARB says “Early 12th dynasty variant of Y1” and links it to Y1 as a similar variant (isSimilar = y). The entry for Y1 says that Y2 is the old shape, used until the end of the 11th dynasty, that the US248Y1VARB shape appears at the beginning of the 12th dynasty (Louvre C1, Sesostris the 1st) alongside Y1, and that all examples quoted by Schenkel are from the beginning of the 12th dynasty. Y1 is also a “determinative for written and abstract things”.")}</li>
<li>{bi(
 f"<b>形は時代に沿って分かれる（数えた結果）。</b>この変異形は EA 581（{ea581['tla']['US248Y1VARB']}回）と EA 562（{ea562['tla']['US248Y1VARB']}回）にだけ出る。どちらも第12王朝である。第11王朝の EA 614 には Y2 が{ea614['tla']['Y2 family']}回あり、Y1 も変異形もない。ほかの第12王朝の三つの石碑（EA 101、567、574）には Y1 が{y1_other}回、Y2 が{y2_other}回ある。TLA の符号と Nederhof の Unicode は、七つの石碑すべてで {'数が一致する' if all_agree else '数が一致しない'}。",
 f"<b>The shape divides by period (our count).</b> The variant occurs only on EA 581 ({ea581['tla']['US248Y1VARB']} times) and EA 562 ({ea562['tla']['US248Y1VARB']} times), both of the 12th Dynasty. EA 614, of the 11th Dynasty, has Y2 {ea614['tla']['Y2 family']} times and neither Y1 nor the variant. The other three 12th-Dynasty stelae (EA 101, 567, 574) have Y1 {y1_other} times and Y2 {y2_other} times. The TLA sign strings and Nederhof's Unicode {'give the same counts' if all_agree else 'do not give the same counts'} on all seven stelae.")}</li>
<li>{bi(
 f"<b>{ntok}語の確認。</b>{nsig}回のうち{last}回は語の最後の記号、{pl}回は複数の線の前、{fur}回は後ろに記号が続く。層 B では{ndet}回が限定符（DET）、{nopen}回が OPEN である。OPEN は šꜣ.n（後ろに N35）、編集記号つきの bꜣk.t{{pl}}、nḏnḏ の前半（後ろに音が続く）である。語の訳は、「知る」「話す」「聞く」「教える」「尋ねる」「正しくある」など、言うこと・知ること・判断することの動詞が多く、名詞は「発話」「言葉」「計画」「真理」などである。これは TLA の訳の読みであり、HYPOTHESIS として、Y1 が書かれたものと抽象的なものの限定符だという定義に合う。表語としての読み（dmḏ、mḏꜣt）に当たる語は一つもない。",
 f"<b>The {ntok} words, checked.</b> Of the {nsig} occurrences, {last} are the last sign of the word, {pl} come before a plural stroke and {fur} are followed by further signs. In layer B {ndet} are determinatives (DET) and {nopen} are OPEN. The OPEN ones are šꜣ.n (an N35 follows), bꜣk.t{{pl}} (editorial braces) and the first half of nḏnḏ (phonetic signs follow). The glosses are mostly verbs of saying, knowing and judging ('know', 'speak', 'hear', 'teach', 'ask', 'be correct') and nouns such as 'utterance', 'speech', 'plan' and 'truth'. This is a reading of the TLA glosses, labelled HYPOTHESIS, and it fits the definition of Y1 as a determinative of written and abstract things. No word is one of the ideogram readings (dmḏ, mḏꜣt) that JSesh lists for Y1.")}</li>
<li>{bi(
 f"<b>層 B の数は動かない（数えた結果）。</b>US248Y1VARB に Y1 の項をそのまま写して再計算しても、277語のうち主な計算と異なる行は{SE['rowsDifferingFromMainRun']}である。確定した複数記号の語は{SE['mainDecidedMulti']}語、層 B の高さは平均{SE['mainMeanHB']}、hBin は{SE['mainMeanHBin']}で、どちらでも同じである。つまり /running-text の「感度分析」は、12月2日に Unikemet の読みで同じ結果が出ていたので、新しい情報を加えるものではなかった。その箇所を出典つきの記述に改めた。",
 f"<b>The layer-B numbers do not move (our count).</b> Copying the whole Y1 entry onto US248Y1VARB and recomputing changes {SE['rowsDifferingFromMainRun']} of the 277 rows against the main run. Decided words of two or more signs number {SE['mainDecidedMulti']}, layer B averages {SE['mainMeanHB']} and hBin {SE['mainMeanHBin']}, either way. So the “sensitivity run” on /running-text added nothing new, because the Unikemet reading of 2 Dec had already given the same result. That passage now states the source.")}</li>
</ul>

<h2>{bi("2. JSesh の三つの項", "2. The three JSesh entries")}</h2>
<div class="table-scroll"><table><tr><th>{bi("符号", "sign")}</th><th>{bi("JSesh の記述（英語、要約）", "JSesh description (English, abridged)")}</th><th>{bi("結びつき", "link")}</th></tr>
<tr><td><code>Y1</code></td><td>{bi("「パピルスの巻物。…書かれたものと抽象的なものの限定符」。「Y2 は古い形で、第11王朝の終わりまで使われた。US248Y1VARB の形は第12王朝の初めに現れ、Y1 と並ぶ。」", "“Papyrus roll … determinative for written and abstract things.” “Y2 is the old shape, used until the end of the 11th dynasty. The US248Y1VARB shape appears at the beginning of the 12th dynasty … along with Y1.”")}</td><td>{bi("Y2 の異体（isSimilar = y）", "variant of Y2 (isSimilar = y)")}</td></tr>
<tr><td><code>US248Y1VARB</code></td><td>{bi("「Y1 の第12王朝初めの異体。参照は Y1 の項を見よ。」", "“Early 12th dynasty variant of Y1. For references, see the Y1 notice.”")}</td><td>{bi("Y1 の異体（isSimilar = y）", "variant of Y1 (isSimilar = y)")}</td></tr>
<tr><td><code>Y2</code></td><td>{bi("「Y1 の古王国の形。Y1 の項を見よ。」", "“O.K. shape of Y1. See Y1 for more information.”")}</td><td>{bi("Y1 の異体（linguistic = full）", "variant of Y1 (linguistic = full)")}</td></tr>
</table></div>
<p>{bi("JSesh の側のこの項の付け方は、本サイトの Y1 の扱い（Gardiner 1957, p. 533 の Y1・Y2）と矛盾しない。Gardiner の Y2 の項は古王国の形とするが、ここでは出典として使うのは JSesh の記述である。", "The way JSesh files these entries does not contradict the site's treatment of Y1 and Y2 (Gardiner 1957, p. 533). Gardiner's Y2 entry calls it the Old Kingdom form; the source used here for the variant is the JSesh text.")}</p>

<h2>{bi("3. 七つの石碑での出方", "3. Where the shapes occur on seven stelae")}</h2>
<p>{bi("TLA の符号 Y1v・Y2v は Y1・Y2 の欄に合算し（Nederhof は U+133DC と U+133DD で書く）、二つの符号化を同じ家族ごとに比べた。EA 162 には巻物の符号がない。", "The TLA codes Y1v and Y2v are added to the Y1 and Y2 columns (Nederhof writes them U+133DC and U+133DD), so that the two encodings are compared family by family. EA 162 has no roll sign.")}</p>
{stab}
<p>{bi(
 "読み取り：第11王朝の石碑は古い形だけ、第12王朝の石碑は Y1 か変異形である。ただし第12王朝の EA 101・567・574・581 には Y2 が1〜3回ずつ残る（EA 581 は3回）。JSesh の「Y1 と並ぶ」と合う。数えたのは七つの石碑で、変異形が出るのは二つだけなので、時代の線引きは JSesh の記述の確認であって、独立した証明ではない。",
 "Reading: the 11th-Dynasty stela has only the old shape, the 12th-Dynasty stelae have Y1 or the variant, though Y2 remains once to three times on EA 101, 567, 574 and 581 (three times on EA 581). That agrees with JSesh's “along with Y1”. Seven stelae were counted and the variant occurs on only two, so the dating line is a confirmation of the JSesh text, not an independent proof.")}</p>
<div class="flag">{bi(
 "<b>HYPOTHESIS／OPEN。</b>TLA の符号と Nederhof の Unicode は、それぞれの編者の選択である。二つが一致することは、石の上の形を二人が別々に読んだ証拠にはなるが（Nederhof の線は TLA と別の作業である、HYPOTHESIS）、石碑の写真で形を確かめてはいない。大英博物館のページは curl を拒むので、写真は見ていない。OPEN。",
 "<b>HYPOTHESIS / OPEN.</b> The TLA sign strings and Nederhof's Unicode are each an editor's choice. Their agreement is some evidence that the shape on the stone was read twice, independently (Nederhof's lines being work separate from the TLA's; HYPOTHESIS), but the shape has not been checked on photographs of the stelae. The British Museum pages refuse curl, so no photograph was seen. OPEN.")}</div>

<h2>{bi(f"4. EA 581 の{ntok}語", f"4. The {ntok} words of EA 581")}</h2>
<p>{bi(f"品詞は TLA による。動詞{pos.get('verb', 0)}語、名詞{pos.get('substantive', 0)}語、その他{sum(pos.values()) - pos.get('verb', 0) - pos.get('substantive', 0)}語。nḏnḏ は同じ語に二度出る。", f"Parts of speech are the TLA's: {pos.get('verb', 0)} verbs, {pos.get('substantive', 0)} nouns, {sum(pos.values()) - pos.get('verb', 0) - pos.get('substantive', 0)} other. nḏnḏ has the sign twice in one word.")}</p>
{wtab}

<h2>{bi("5. 未決の問い", "5. Open questions")}</h2>
<ul>
<li>{bi("EA 581 と EA 562 の写真で、この形が石の上にあるかを確かめる（大英博物館の高精細写真か出版された写真版が要る）。", "Check on photographs of EA 581 and EA 562 that the shape is on the stone (needs a British Museum high-resolution photograph or a published plate).")}</li>
<li>{bi("JSesh が挙げる Fischer（JNES 16, 1957, 228；ZÄS 86, 1961, 24）と Schenkel（Frühmittelägyptische Studien, pp. 27–28）を読み、時代の線引きを一次の文献で確かめる。", "Read the works JSesh cites, Fischer (JNES 16, 1957, 228; ZÄS 86, 1961, 24) and Schenkel (Frühmittelägyptische Studien, pp. 27–28), to check the dating line in the primary literature.")}</li>
<li>{bi("語順の入れ替えのある語（mꜣꜣ、p,t など）を写真か別の符号化と照らして決める。これは写真が要るため今回は行っていない。", "Decide the words with transposed order (mꜣꜣ, p,t and others) against a photograph or a second encoding. This needs a photograph and was not done here.")}</li>
</ul>

<h2>{bi("主張しないこと", "What is not claimed")}</h2>
<div class="flag">{bi(
 "ここでの木は配置と記号のはたらきの記述であり、統語・Merge・X バー・θ役割の主張ではない。US248Y1VARB を限定符と読むことは、記号の機能の読みであり、語の構造の理論ではない。数えたのは七つの石碑であり、エジプト語全体ではない。",
 "The trees here describe arrangement and sign function. Nothing is claimed as syntax, Merge, X-bar or θ-roles. Reading US248Y1VARB as a determinative is a reading of sign function, not a theory of word structure. What was counted is seven stelae, not Egyptian as a whole.")}</div>
'''
    return body
