"""Page /layers: stone quadrats against RSO word cuts, in the readable sections."""
import html

import quadrat_word_align as QW
import rosetta_layers as LY
import running_layout as RL


def _sec(sec):
    body = sec.removeprefix('sections-').removeprefix('section-').replace('-', '–')
    return '§' + body


def _glyphs(codes):
    out = []
    for c in codes:
        g = QW.gardiner_to_char(c)
        if g:
            out.append(f'<span class="h" title="{html.escape(c)}">{g}</span>')
        else:
            out.append('<span class="mono">' + html.escape(c) + '</span>')
    return ' '.join(out)


def _tree(bracket):
    tree, signs = RL.parse_layout_expr(bracket)
    return ('<pre class="bracket">' + html.escape(bracket) + '</pre>'
            + '<div class="svgscroll">' + RL.draw(tree, signs, 'A', bracket) + '</div>')


def _example(bi, title_ja, title_en, sec, words, quads):
    """words: list of (tr, note_ja, note_en). quads: list of quadrat dicts."""
    caps = []
    for tr, ja, en in words:
        caps.append('<b>' + html.escape(tr) + '</b> ' + bi(ja, en))
    fig = ('<figure class="tree-figure"><figcaption>'
           + bi(title_ja, title_en) + ' · <a href="/read/' + sec + '">' + _sec(sec) + '</a><br>'
           + ' '.join(caps) + '</figcaption>')
    for q in quads:
        fig += '<p class="signs">' + _glyphs(q['signs']) + '</p>' + _tree(q['bracket'])
    return fig + '</figure>'


def pages(bi):
    d = LY.compute()
    st = d['stats']
    rows = [
        ('ちょうど一語', 'exactly one word', d['one']),
        ('一語の一部分', 'part of one word', d['part']),
        ('二語の部分', 'pieces of two words', d['two']),
    ]
    table = ('<div class="table-scroll"><table><tr><th>' + bi('方形の中身', 'what the block holds')
             + '</th><th class="num">' + bi('方形', 'blocks') + '</th></tr>'
             + ''.join('<tr><td>' + bi(ja, en) + '</td><td class="num">' + str(n) + '</td></tr>'
                       for ja, en, n in rows)
             + '</table></div>')
    # class rows: name, base, split, share
    classes = [
        ('接尾代名詞（転写が = で始まる）', 'suffix pronoun (transliteration begins with =)',
         d['baseC']['suf'], d['splitC']['suf'], d['shareC']['suf']),
        ('複数の印（綴り分析の PL）', 'plural mark (PL in the spelling analysis)',
         d['baseC']['pl'], d['splitC']['pl'], d['shareC']['pl']),
        ('限定符（綴り分析の CL）', 'classifier (CL in the spelling analysis)',
         d['baseC']['cl'], d['splitC']['cl'], d['shareC']['cl']),
    ]
    ctable = ('<div class="table-scroll"><table><tr><th>' + bi('語の種類', 'word class')
              + '</th><th class="num">' + bi('語', 'words')
              + '</th><th class="num">' + bi('方形をまたぐ', 'split across blocks')
              + '</th><th class="num">' + bi('他の語と一つの方形', 'share a block')
              + '</th></tr>'
              + ''.join('<tr><td>' + bi(ja, en) + '</td><td class="num">' + str(b)
                        + '</td><td class="num">' + str(sp) + '</td><td class="num">' + str(sh)
                        + '</td></tr>' for ja, en, b, sp, sh in classes)
              + '</table></div>')

    def q_of(word_id):
        for qi, q in enumerate(d['quads']):
            if word_id in [d['words'][w]['id'] for w in LY.quadrat_words(d, qi)]:
                yield q

    ex = []
    ex.append(_example(
        bi, '一語が一つの方形', 'One word, one block', 'section-38',
        [('pr(j)', '出る。三つの記号が一つの方形に収まる。', 'Come forth. Three signs sit in one block.')],
        list(q_of('PTOL_0990'))))
    ex.append(_example(
        bi, '接尾が前の語と同じ方形', 'A suffix in the same block as the word before it', 'section-37',
        [('ꜥq', '入る。', 'Enter.'),
         ('=s', '三人称女性単数の接尾。同じ方形の最後の記号。', 'Third-person feminine suffix. The last sign of the same block.')],
        list(q_of('PTOL_0815'))))
    ex.append(_example(
        bi, 'mtw と =tw が一つの方形', 'mtw and =tw in one block', 'section-38',
        [('mtw', '接続の標識。', 'Conjunctive marker.'),
         ('=tw', '非人称の接尾。', 'Impersonal suffix.')],
        list(q_of('PTOL_0935'))))
    ex.append(_example(
        bi, '複数の印が次の方形', 'The plural stroke in the next block', 'section-42',
        [('kꜣr.(w)', '祠と、複数の印。印は次の方形に一つで立つ。',
          'Shrine, and a plural stroke. The stroke stands alone in the next block.')],
        list(q_of('PTOL_1450'))))

    return f'''
<p class="tag">{bi("書く層と語の層・2026年12月2日", "Writing layer and word level · 2 Dec 2026")}</p>
<h1>{bi("方形の境目と語の境目", "Block boundaries and word boundaries")}</h1>
<p class="lede">{bi(
 "読める十九節で、石の方形が、語の切れ目のどこに落ちるかを数える。方形は RSO の TEI にある石の配置だけを使う。TLA の MdC の配置は使わない。語の切れ目は、節のページと同じ RSO の区切りである。",
 "In the nineteen readable sections, where a block on the stone falls against a word cut. The blocks are the stone’s layout in the RSO TEI only. The TLA MdC layout is not used. The word cut is the RSO segmentation, the same one as on the section pages.")}</p>
<p>{bi(
 f"TEI のヒエログリフは{d['teiSigns']}記号、{len(d['quads'])}方形である。RSO の語が持つ記号欄は{d['rsoSlots']}である。二つを記号の順で揃えると、入れ替わりが{st['substitutions']}、TEI にだけある記号が{st['teiOnly']}である。読める節の方形で、このために数えから外したものはない。数は規則ではない。",
 f"The hieroglyphic TEI has {d['teiSigns']} signs in {len(d['quads'])} blocks. The RSO words carry {d['rsoSlots']} sign slots. Lined up in sign order, {st['substitutions']} signs differ and {st['teiOnly']} TEI signs have no RSO slot. No block in the readable sections was left out of the count because of that. A count is not a rule.")}</p>
<p>{bi(
 "十九節は §28–30、§36、§37、§38、§39、§40、§41、§42、§43、§44、§45、§46、§47、§48、§50、§51、§53、§56、§57 である。方形は、行の中でいちばん外にあるまとまりである。記号が一つで立つものも方形に数える。",
 "The nineteen sections are §28–30, §36, §37, §38, §39, §40, §41, §42, §43, §44, §45, §46, §47, §48, §50, §51, §53, §56 and §57. A block is an outermost group in a line. A sign that stands alone is counted as a block too.")}</p>
<h2>{bi("数", "Counts")}</h2>
<p>{bi(
 f"読める節の方形は{d['one'] + d['part'] + d['two']}である。",
 f"The readable sections have {d['one'] + d['part'] + d['two']} blocks.")}</p>
{table}
<p>{bi(
 f"二語の部分が入る方形{d['two']}のうち、{d['sufQ']}は接尾代名詞を含む。接尾は、その方形の中で前の語のうしろに書かれる。",
 f"Of the {d['two']} blocks that hold pieces of two words, {d['sufQ']} contain a suffix pronoun. The suffix is written in that block, after the preceding word.")}</p>
<h2>{bi("どの種類の語が、方形をまたぐか", "Which words split a block, or share one")}</h2>
<p>{bi(
 f"記号を割り当てた語は{d['baseN']}である。方形をまたぐ語は{d['splitN']}、他の語と一つの方形に入る語は{d['shareN']}である。一つの語が両方に入ることがある。種類は重なる。接尾代名詞は、他の語と一つの方形に入ることが最も多い。複数の印は、方形をまたぐことが最も多い。",
 f"{d['baseN']} words received signs. {d['splitN']} are split across blocks, and {d['shareN']} share a block with another word. One word can be both. The classes overlap. Suffix pronouns are the class that most often shares a block. Plural marks are the class that most often splits across blocks.")}</p>
{ctable}
<h2>{bi("四つの例", "Four examples")}</h2>
<p>{bi(
 "記号は TEI の順である。木は層 A で、石のまとまりを演算子で書いたものである。TLA の MdC ではない。グロスは、このサイトがすでに使っている言い方である。",
 "The signs are in the TEI order. The tree is layer A: the stone’s group written with operators. It is not the TLA MdC. The glosses are the ones this site already uses.")}</p>
{''.join(ex)}
<p>{bi(
 "mtw と =tw の方形は、列で読むと左が mtw、右が =tw になる。その読みは<a href=\"/hieroglyphs/rosetta\">ロゼッタのヒエログリフ</a>にある。方形が一つであることは、その読みでも変わらない。",
 "Read by columns, the left of the mtw =tw block is mtw and the right is =tw. That reading is on <a href=\"/hieroglyphs/rosetta\">Rosetta hieroglyphs</a>. The block is still one block under that reading.")}</p>
<p>{bi(
 "方形の境目は、書かれた配置の事実である。句の境目ではない。",
 "A block boundary is a fact of the writing. It is not a phrase boundary.")}</p>
<div class="flag spec"><h3>{bi("並行（グラントの承認待ち）", "Parallel (for Grant to approve)")}</h3>
<p>{bi(
 "接尾が前の語と同じ方形に入ることを、その二つが一つの句の構成素である、と読むことはできる。上の数は、その読みを採っていない。承認されるまで、層の定義には入れない。",
 "A suffix in the same block as the word before it can be read as the two forming one phrase constituent. The counts above do not adopt that reading. It is not part of the definition of the layers until it is approved.")}</p></div>
'''
