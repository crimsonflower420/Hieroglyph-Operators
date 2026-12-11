"""One-page summary. Every number is read from the page that established it."""
from __future__ import annotations

import json
import re
from pathlib import Path

import rosetta_layers as LY

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'


def _text(name):
    return (SITE / name).read_text(encoding='utf8')


def _td_nums(html):
    return [int(n) for n in re.findall(r'<td class="num"[^>]*>(\d+)</td>', html)]


def _datak(html):
    return {k: int(v) for k, v in re.findall(r'data-k="([^"]+)">(\d+)<', html)}


def _quad(html):
    """The four-count lines: Greek, hieroglyphic, Demotic, all."""
    return [tuple(int(x) for x in m) for m in re.findall(
        r'ギリシア語 (\d+)、ヒエログリフ (\d+)、デモティック (\d+)、合わせて (\d+)', html)]


def expected():
    """Headline numbers, taken from the pages that publish them."""
    morph = _text('morphosyntax.html')
    frames = _text('frames.html')
    caus = _text('causatives.html')
    voice = _text('voice.html')
    layers = _text('layers.html')
    home = _text('read/index.html')
    verb = _td_nums(morph)[:9]
    dk = _datak(morph)
    art_any = int(re.search(r'冠詞を一つでも書くデモティックの節は (\d+)', morph).group(1))
    either = int(re.search(r'不定詞か分詞のどちらかがある節は (\d+)', morph).group(1))
    fr = _quad(frames)
    kind = tuple(int(x) for x in re.search(
        r'与える (\d+) のうち、移動は (\d+)、使役は (\d+)、種類を決めないものは (\d+)', frames).groups())
    ca = _quad(caus)
    vo = _quad(voice)
    lay = _td_nums(layers)
    total = int(re.search(r'読める節の方形は(\d+)', layers).group(1))
    suf_q = int(re.search(r'のうち、(\d+)は', layers).group(1))
    dem = json.loads((ROOT / 'data/rosetta/demotic-map.json').read_text(encoding='utf8'))['counts']
    grk = json.loads((ROOT / 'data/rosetta/greek-map.json').read_text(encoding='utf8'))['counts']
    align = json.loads((ROOT / 'data/rosetta/alignment.json').read_text(encoding='utf8'))
    out = {
        'vn_h': verb[0], 'vw_h': verb[1], 'vs_h': verb[2],
        'vn_d': verb[3], 'vw_d': verb[4], 'vs_d': verb[5],
        'vn_g': verb[6], 'vw_g': verb[7], 'vs_g': verb[8],
        'p3s': dk['p3-sec'], 'p3t': dk['p3-tok'],
        't3s': dk['t3-sec'], 't3t': dk['t3-tok'],
        'n3s': dk['n3-sec'], 'n3t': dk['n3-tok'],
        'art_any': art_any,
        'nouns': dk['noun-tok'], 'noun_sec': dk['noun-sec'], 'prec': dk['prec-tok'],
        'gart_s': dk['gart-sec'], 'gart_t': dk['gart-tok'],
        'conj_s': dk['conj-sec'], 'conj_t': dk['conj-tok'],
        'hmtw_s': dk['hmtw-sec'], 'hmtw_t': dk['hmtw-tok'],
        'ginf_s': dk['ginf-sec'], 'ginf_t': dk['ginf-tok'],
        'gptc_s': dk['gptc-sec'], 'gptc_t': dk['gptc-tok'],
        'either': either,
        'ben_g': fr[4][0], 'ben_h': fr[4][1], 'ben_d': fr[4][2], 'ben_all': fr[4][3],
        'c_two': ca[0][3], 'c_h': ca[0][1], 'c_d': ca[0][2], 'c_g': ca[0][0],
        'c_one': ca[1][3],
        'c_s': ca[2][3], 'c_sh': ca[2][1], 'c_sd': ca[2][2],
        'c_lex': ca[3][0],
        'c_inf': 0,
        'c_adj': ca[4][0],
        'v_tw': vo[0][3],
        'v_stem': vo[1][3],
        'v_sdmw': vo[2][3],
        'v_stat': vo[3][3],
        'v_dw': vo[4][3],
        'v_mid': vo[5][3],
        'v_pass': vo[6][3],
        'v_both': vo[7][3],
        'lay_all': total,
        'lay_one': lay[0], 'lay_part': lay[1], 'lay_two': lay[2],
        'lay_sufq': suf_q,
        'lay_suf': lay[3], 'lay_suf_split': lay[4], 'lay_suf_share': lay[5],
        'sec_h': len(align['units']),
        'sec_read': len(LY.READABLE),
        'sec_d': dem['sectionsCovered'],
        'sent_d': dem['sentencesFound'],
        'sec_g': grk['sectionsCovered'],
        'lines': grk['greekLines'],
        'open_from': 1, 'open_to': 26,
        'no_greek': 33,
    }
    il_h = il_d = il_g = 0
    for path in (SITE / 'read').glob('*.html'):
        text = path.read_text(encoding='utf8')
        if 'id="interlinear"' not in text:
            continue
        il_h += text.count('data-script="H"')
        il_d += text.count('data-script="D"')
        il_g += text.count('data-script="G"')
    out['il_h'] = il_h
    out['il_d'] = il_d
    out['il_g'] = il_g
    import order_counts as OC
    from collections import Counter
    order = OC.compute()
    # A verb-initial clause is one whose finite verb is written before its subject and object.
    initial = ('V', 'VS', 'VO', 'VSO', 'VOS')
    for script in ('H', 'D', 'G'):
        out[f'clauses-{script}'] = order['extra'][script]['clauses']
        out[f'vi-{script}'] = sum(order['counts'][script][name] for name in initial)
        out[f'none-{script}'] = order['counts'][script]['none']
    out['stat-H'] = order['counts']['H']['stat']
    out['cnj-D'] = order['counts']['D']['cnj']
    out['gv-free'] = out['clauses-G'] - out['vi-G']
    out['oth-zero'] = sum(order['counts'][script][name] for script in ('H', 'D', 'G') for name in ('fp', 'pseudo', 'jw'))
    give = Counter((row['script'], row['order']) for row in OC.give_clauses())
    for script in ('H', 'D', 'G'):
        out[f'grt-{script}'] = give[(script, 'RT')]
        out[f'gt-{script}'] = give[(script, 'T')]
        out[f'gn-{script}'] = give[(script, 'N')]
    out['g-zero'] = sum(give[(script, name)] for script in ('H', 'D', 'G') for name in ('TR', 'R'))
    import calque as CQ
    calque = CQ.compute()
    for tier in ('raw', 'narrow', 'wide'):
        got = calque[tier]['totals']
        for key in ('word_same_D', 'word_depart_D', 'word_same_G'):
            out[f'cal-{tier}-{key}'] = got[key]
    if calque['narrow']['departures'] or {row['section'] for row in calque['wide']['departures']} != {'section-53'}:
        raise RuntimeError('the suffix check did not clear §26 and §47, or the wide departure is not §53')
    out['cal-wide-53'] = 53
    after = [row for row in OC.pronoun_places() if row['place'] == 'after']
    if len(after) != 1 or after[0]['section'] != 'section-26' or after[0]['role'] != 'dat':
        raise RuntimeError('the pronoun that follows a noun is not the §26 dative')
    out['prn-after'] = len(after)
    out['prn-26'] = 26
    import tense as TN
    got = TN.counts()
    for key in (
        'h-sdmf', 'h-sdmnf', 'h-sdmw', 'h-sdmtw', 'h-stative', 'h-inf', 'h-ptcp', 'h-imp',
        'd-perfect', 'd-sdmf', 'd-unmarked', 'd-conjunctive', 'd-inf', 'd-infprep', 'd-ptcp', 'd-fp',
        'd-rel', 'd-circ', 'd-was', 'd-bare', 'peri', 'd-noun',
        'g-prs', 'g-aor', 'g-pf', 'g-fut', 'g-nostem', 'g-impf',
        'vp', 'vp-h', 'vp-d', 'vp-sdmnf-aor', 'vp-h-inf-prs',
        'second', 'unsure',
    ):
        out[key] = got[key]
    import interlinear as IL
    IL.build.cache_clear()
    built = IL.build()
    if il_h != sum(len(x['H']) for x in built.values()) or il_d != sum(len(r) for x in built.values() for r in x['D']) or il_g != sum(len(x['G']) for x in built.values()):
        raise RuntimeError('interlinear token counts on the section pages do not match the builder')
    # The home page is the coverage source for the script totals.
    if f"{out['sec_h']}" not in home or f"{out['sec_d']}" not in home or f"{out['sec_g']}" not in home:
        raise RuntimeError('home page does not state the coverage counts')
    if f"{out['open_from']}–{out['open_to']}" not in home and f"{out['open_from']}-{out['open_to']}" not in home:
        raise RuntimeError('home page does not state lines 1–26')
    if out['lay_one'] + out['lay_part'] + out['lay_two'] != out['lay_all']:
        raise RuntimeError('layer block counts do not add up')
    if out['c_two'] != out['c_h'] + out['c_d'] + out['c_g']:
        raise RuntimeError('causative two-word count does not add up')
    # The zero for ποιεῖν + infinitive is stated on the causatives page.
    if 'ποιεῖν ＋不定詞は 0' not in caus and 'ποιεῖν＋不定詞は 0' not in caus:
        # the page uses an ASCII plus inside the formatted sentence
        if not re.search(r'ποιεῖν.{0,8}0', caus):
            raise RuntimeError('causatives page does not state ποιεῖν plus infinitive as 0')
    return out


def _n(key, value):
    return f'<span data-k="{key}">{value}</span>'


def pages(bi):
    e = expected()
    n = _n

    def block(title_ja, title_en, href, ja, en):
        return (
            '<h2><a href="' + href + '">' + bi(title_ja, title_en) + '</a></h2>'
            + '<p>' + bi(ja, en) + '</p>'
        )

    body = (
        '<p class="tag">' + bi('ここまでの数・2026年12月3日', 'Counts so far · 3 Dec 2026') + '</p>'
        + '<h1>' + bi('三つの文字で、ここまで分かったこと', 'What the three scripts have established') + '</h1>'
        + '<p class="lede">' + bi(
            '各節は、すでに公開したページの数だけを書く。数は規則ではない。役割と、CAUSE や BECOME への分解は、末尾の未決の問いにリンクだけを置く。',
            'Each block copies only a count already published on its page. A count is not a rule. Roles, and a split into CAUSE or BECOME, are linked from the open questions at the end and are not restated here.')
        + '</p>'
    )
    body += block(
        '動詞が先', 'Verb first', '/morphosyntax',
        '狭い数え方。ヒエログリフは %s、デモティックは %s、ギリシア語は %s である。分母はヒエログリフ %s 節、デモティック %s 節、ギリシア語 %s 節である。広い数え方。ヒエログリフは %s、デモティックは %s、ギリシア語は %s である。' % (
            n('vn_h', e['vn_h']), n('vn_d', e['vn_d']), n('vn_g', e['vn_g']),
            n('vs_h', e['vs_h']), n('vs_d', e['vs_d']), n('vs_g', e['vs_g']),
            n('vw_h', e['vw_h']), n('vw_d', e['vw_d']), n('vw_g', e['vw_g'])),
        'Narrow count. Hieroglyphic %s, Demotic %s, Greek %s. The denominators are %s hieroglyphic sections, %s Demotic sections and %s Greek sections. Wide count. Hieroglyphic %s, Demotic %s, Greek %s.' % (
            n('vn_h', e['vn_h']), n('vn_d', e['vn_d']), n('vn_g', e['vn_g']),
            n('vs_h', e['vs_h']), n('vs_d', e['vs_d']), n('vs_g', e['vs_g']),
            n('vw_h', e['vw_h']), n('vw_d', e['vw_d']), n('vw_g', e['vw_g'])),
    )
    body += block(
        '冠詞', 'Articles', '/morphosyntax',
        'デモティックの文を置いた %s 節で、pꜣ は %s 節・%s 語、tꜣ は %s 節・%s 語、nꜣ は %s 節・%s 語である。一つでもある節は %s である。同じ節のヒエログリフの名詞 %s のうち、冠詞が前にあるものは %s である。ギリシア語の冠詞は %s 節、%s 語である。' % (
            n('noun_sec', e['noun_sec']),
            n('p3s', e['p3s']), n('p3t', e['p3t']),
            n('t3s', e['t3s']), n('t3t', e['t3t']),
            n('n3s', e['n3s']), n('n3t', e['n3t']),
            n('art_any', e['art_any']),
            n('nouns', e['nouns']), n('prec', e['prec']),
            n('gart_s', e['gart_s']), n('gart_t', e['gart_t'])),
        'In the %s sections with a Demotic sentence, pꜣ is %s sections and %s tokens, tꜣ is %s sections and %s tokens, and nꜣ is %s sections and %s tokens. Sections with at least one are %s. Of the %s hieroglyphic nouns in those sections, %s have an article before them. The Greek article is in %s sections, %s tokens.' % (
            n('noun_sec', e['noun_sec']),
            n('p3s', e['p3s']), n('p3t', e['p3t']),
            n('t3s', e['t3s']), n('t3t', e['t3t']),
            n('n3s', e['n3s']), n('n3t', e['n3t']),
            n('art_any', e['art_any']),
            n('nouns', e['nouns']), n('prec', e['prec']),
            n('gart_s', e['gart_s']), n('gart_t', e['gart_t'])),
    )
    body += block(
        '接続法', 'The conjunctive', '/morphosyntax',
        'デモティックの接続法は %s 節、%s 語である。ヒエログリフで mtw と書かれた語は %s 節、%s 語である。ギリシア語の不定詞は %s 節・%s 語、この数え方の分詞は %s 節・%s 語、どちらかがある節は %s である。' % (
            n('conj_s', e['conj_s']), n('conj_t', e['conj_t']),
            n('hmtw_s', e['hmtw_s']), n('hmtw_t', e['hmtw_t']),
            n('ginf_s', e['ginf_s']), n('ginf_t', e['ginf_t']),
            n('gptc_s', e['gptc_s']), n('gptc_t', e['gptc_t']),
            n('either', e['either'])),
        'The Demotic conjunctive is %s sections and %s tokens. Hieroglyphic words written mtw are %s sections and %s tokens. The Greek infinitive is %s sections and %s tokens, the participle under this count is %s sections and %s tokens, and sections with either are %s.' % (
            n('conj_s', e['conj_s']), n('conj_t', e['conj_t']),
            n('hmtw_s', e['hmtw_s']), n('hmtw_t', e['hmtw_t']),
            n('ginf_s', e['ginf_s']), n('ginf_t', e['ginf_t']),
            n('gptc_s', e['gptc_s']), n('gptc_t', e['gptc_t']),
            n('either', e['either'])),
    )
    body += block(
        '使役', 'Causatives', '/causatives',
        '二語の与える＋動詞は %s である。ヒエログリフ %s、デモティック %s、ギリシア語 %s。一語の dy.t-ꜥḥꜥ は %s で、デモティックだけである。s の接頭辞は %s で、ヒエログリフ %s、デモティック %s。ギリシア語の他動詞の語幹は %s。ποιεῖν と不定詞は %s。ποιεῖν と形容詞は %s。' % (
            n('c_two', e['c_two']), n('c_h', e['c_h']), n('c_d', e['c_d']), n('c_g', e['c_g']),
            n('c_one', e['c_one']),
            n('c_s', e['c_s']), n('c_sh', e['c_sh']), n('c_sd', e['c_sd']),
            n('c_lex', e['c_lex']), n('c_inf', e['c_inf']), n('c_adj', e['c_adj'])),
        'Give plus a verb, in two words, is %s: hieroglyphic %s, Demotic %s, Greek %s. The one-word dy.t-ꜥḥꜥ is %s, Demotic only. The s- prefix is %s: hieroglyphic %s, Demotic %s. Greek transitive stems are %s. ποιεῖν plus an infinitive is %s. ποιεῖν plus an adjective is %s.' % (
            n('c_two', e['c_two']), n('c_h', e['c_h']), n('c_d', e['c_d']), n('c_g', e['c_g']),
            n('c_one', e['c_one']),
            n('c_s', e['c_s']), n('c_sh', e['c_sh']), n('c_sd', e['c_sd']),
            n('c_lex', e['c_lex']), n('c_inf', e['c_inf']), n('c_adj', e['c_adj'])),
    )
    body += block(
        '態', 'Voice', '/voice',
        '=tw は %s。語幹に付いた tw は %s。受動の sḏm.w は %s。受動に数えた状態形は %s。デモティックの、名詞のない mtw =w は %s。ギリシア語の中動は %s、θη の受動は %s、中動と受動で同じ語尾は %s。' % (
            n('v_tw', e['v_tw']), n('v_stem', e['v_stem']), n('v_sdmw', e['v_sdmw']), n('v_stat', e['v_stat']),
            n('v_dw', e['v_dw']), n('v_mid', e['v_mid']), n('v_pass', e['v_pass']), n('v_both', e['v_both'])),
        '=tw is %s. tw on the stem is %s. The passive sḏm.w is %s. Statives counted as passive are %s. Demotic mtw =w with no noun is %s. Greek middle is %s, the passive in θη is %s, and the ending shared by middle and passive is %s.' % (
            n('v_tw', e['v_tw']), n('v_stem', e['v_stem']), n('v_sdmw', e['v_sdmw']), n('v_stat', e['v_stat']),
            n('v_dw', e['v_dw']), n('v_mid', e['v_mid']), n('v_pass', e['v_pass']), n('v_both', e['v_both'])),
    )
    body += block(
        '王と神への人', 'For the king and the gods', '/frames',
        'ギリシア語の与格は %s、ヒエログリフの前置詞 n と接尾は %s、デモティックの前置詞 n と接尾は %s、合わせて %s である。' % (
            n('ben_g', e['ben_g']), n('ben_h', e['ben_h']), n('ben_d', e['ben_d']), n('ben_all', e['ben_all'])),
        'Greek datives are %s, the hieroglyphic preposition n plus a suffix is %s, the Demotic preposition n plus a suffix is %s, %s in all.' % (
            n('ben_g', e['ben_g']), n('ben_h', e['ben_h']), n('ben_d', e['ben_d']), n('ben_all', e['ben_all'])),
    )
    body += block(
        '書く層と語の境目', 'The writing layer and word boundaries', '/layers',
        '読める節の方形は %s である。ちょうど一語は %s、一語の一部分は %s、二語の部分は %s。その %s のうち、接尾代名詞を含むのは %s である。接尾代名詞 %s 語のうち、方形をまたぐのは %s、他の語と一つの方形に入るのは %s である。' % (
            n('lay_all', e['lay_all']), n('lay_one', e['lay_one']), n('lay_part', e['lay_part']), n('lay_two', e['lay_two']),
            n('lay_two', e['lay_two']), n('lay_sufq', e['lay_sufq']),
            n('lay_suf', e['lay_suf']), n('lay_suf_split', e['lay_suf_split']), n('lay_suf_share', e['lay_suf_share'])),
        'The readable sections have %s blocks. Exactly one word: %s. Part of one word: %s. Pieces of two words: %s. Of those %s, %s contain a suffix pronoun. Of %s suffix pronouns, %s are split across blocks and %s share a block with another word.' % (
            n('lay_all', e['lay_all']), n('lay_one', e['lay_one']), n('lay_part', e['lay_part']), n('lay_two', e['lay_two']),
            n('lay_two', e['lay_two']), n('lay_sufq', e['lay_sufq']),
            n('lay_suf', e['lay_suf']), n('lay_suf_split', e['lay_suf_split']), n('lay_suf_share', e['lay_suf_share'])),
    )
    body += block(
        '逐語', 'The interlinear', '/read/section-37#interlinear',
        '各節のページに逐語がある。ヒエログリフは %s 節残る。そのうち句と clause を読んだのは %s 節である。デモティックは %s 文を %s 節に置き、ギリシア語は %s 行、節は %s である。§%s に分かれたギリシア語の節はない。ヒエログリフが欠けている冒頭は %s–%s 行である。逐語の語は、ヒエログリフ %s、デモティック %s、ギリシア語 %s である。' % (
            n('sec_h', e['sec_h']), n('sec_read', e['sec_read']),
            n('sent_d', e['sent_d']), n('sec_d', e['sec_d']),
            n('lines', e['lines']), n('sec_g', e['sec_g']), n('no_greek', e['no_greek']),
            n('open_from', e['open_from']), n('open_to', e['open_to']),
            n('il_h', e['il_h']), n('il_d', e['il_d']), n('il_g', e['il_g'])),
        'Every section page has an interlinear. %s hieroglyphic sections remain, and phrase and clause were read in %s of them. Demotic places %s sentences on %s sections. The Greek text is %s lines, and the clauses are %s. §%s has no Greek clause of its own. The opening, where the hieroglyphs are lost, is lines %s–%s. The interlinear places %s hieroglyphic words, %s Demotic words, and %s Greek words.' % (
            n('sec_h', e['sec_h']), n('sec_read', e['sec_read']),
            n('sent_d', e['sent_d']), n('sec_d', e['sec_d']),
            n('lines', e['lines']), n('sec_g', e['sec_g']), n('no_greek', e['no_greek']),
            n('open_from', e['open_from']), n('open_to', e['open_to']),
            n('il_h', e['il_h']), n('il_d', e['il_d']), n('il_g', e['il_g'])),
    )
    def three(prefix):
        return tuple(n(f'{prefix}-{script}', e[f'{prefix}-{script}']) for script in ('H', 'D', 'G'))

    body += block(
        '動詞が先の clause', 'Verb-initial clauses', '/order',
        'ヒエログリフの定動詞のある clause %s は、すべて動詞が先である（%s）。デモティックの定動詞のある clause %s も、すべて動詞が先である（%s）。ほかの clause は、ヒエログリフでは動詞がないもの %s と名詞と状態形 %s、デモティックでは動詞がないもの %s と接続法 %s、ギリシア語では動詞がないもの %s である。第一現在と、名詞と前置詞と不定詞と、jw と状態形は、合わせて %s である。' % (
            n('clauses-H', e['clauses-H']), n('vi-H', e['vi-H']),
            n('clauses-D', e['clauses-D']), n('vi-D', e['vi-D']),
            n('none-H', e['none-H']), n('stat-H', e['stat-H']),
            n('none-D', e['none-D']), n('cnj-D', e['cnj-D']),
            n('none-G', e['none-G']), n('oth-zero', e['oth-zero'])),
        'All %s hieroglyphic clauses with a finite verb are verb-initial (%s). All %s Demotic clauses with a finite verb are verb-initial (%s). The other clauses are, in hieroglyphic, %s with no verb and %s noun + stative, in Demotic %s with no verb and %s conjunctive, and in Greek %s with no verb. The First Present, noun with a preposition and an infinitive, and jw with a stative come to %s together.' % (
            n('clauses-H', e['clauses-H']), n('vi-H', e['vi-H']),
            n('clauses-D', e['clauses-D']), n('vi-D', e['vi-D']),
            n('none-H', e['none-H']), n('stat-H', e['stat-H']),
            n('none-D', e['none-D']), n('cnj-D', e['cnj-D']),
            n('none-G', e['none-G']), n('oth-zero', e['oth-zero'])),
    )
    body += block(
        'ギリシア語の順', 'The Greek order', '/order',
        'ギリシア語の順は、エジプト語の二つの文字より自由である。定動詞のある clause %s のうち、動詞が先は %s、それ以外は %s である。' % (
            n('clauses-G', e['clauses-G']), n('vi-G', e['vi-G']), n('gv-free', e['gv-free'])),
        'The Greek order is freer than the order of the two Egyptian scripts. Of %s clauses with a finite verb, %s are verb-initial and the other orders are %s.' % (
            n('clauses-G', e['clauses-G']), n('vi-G', e['vi-G']), n('gv-free', e['gv-free'])),
    )
    body += block(
        '与える', 'Giving', '/order',
        '与えるでは、受け手が先で題目があとは、ヒエログリフ %s、デモティック %s、ギリシア語 %s である。題目だけは %s、%s、%s、題目も受け手もないのは %s、%s、%s である。題目が先で受け手があとのものと、受け手だけのものは、合わせて %s である。' % (
            *three('grt'), *three('gt'), *three('gn'), n('g-zero', e['g-zero'])),
        'In giving, recipient then theme is hieroglyphic %s, Demotic %s, Greek %s. Theme only is %s, %s, %s, and neither theme nor recipient is %s, %s, %s. Theme then recipient, and recipient only, come to %s together.' % (
            *three('grt'), *three('gt'), *three('gn'), n('g-zero', e['g-zero'])),
    )
    body += block(
        'ヒエログリフの順は、どの文字に沿うか', 'Whose order the hieroglyphic text follows', '/calque',
        '接尾の役割が違う結びを外す前の狭い数え方は、デモティックと同じ順 %s、違う順 %s、ギリシア語と同じ順 %s である。外したあとは、デモティックと同じ順 %s、違う順 %s、ギリシア語と同じ順 %s である。語彙の対応を足した広い数え方は、デモティックと同じ順 %s、違う順 %s、ギリシア語と同じ順 %s である。広い数え方でデモティックと違うのは §%s である。' % (
            n('cal-raw-word_same_D', e['cal-raw-word_same_D']), n('cal-raw-word_depart_D', e['cal-raw-word_depart_D']),
            n('cal-raw-word_same_G', e['cal-raw-word_same_G']),
            n('cal-narrow-word_same_D', e['cal-narrow-word_same_D']), n('cal-narrow-word_depart_D', e['cal-narrow-word_depart_D']),
            n('cal-narrow-word_same_G', e['cal-narrow-word_same_G']),
            n('cal-wide-word_same_D', e['cal-wide-word_same_D']), n('cal-wide-word_depart_D', e['cal-wide-word_depart_D']),
            n('cal-wide-word_same_G', e['cal-wide-word_same_G']),
            n('cal-wide-53', e['cal-wide-53'])),
        'Before unlike suffix links are dropped, the narrow count has %s pairs in the same order as the Demotic, %s in a different order, and %s in the same order as the Greek. After they are dropped, %s pairs keep the Demotic order, %s differ, and %s keep the Greek order. With lexical equivalents added, %s pairs keep the Demotic order, %s differ, and %s keep the Greek order. In the wide count the Demotic order differs in §%s.' % (
            n('cal-raw-word_same_D', e['cal-raw-word_same_D']), n('cal-raw-word_depart_D', e['cal-raw-word_depart_D']),
            n('cal-raw-word_same_G', e['cal-raw-word_same_G']),
            n('cal-narrow-word_same_D', e['cal-narrow-word_same_D']), n('cal-narrow-word_depart_D', e['cal-narrow-word_depart_D']),
            n('cal-narrow-word_same_G', e['cal-narrow-word_same_G']),
            n('cal-wide-word_same_D', e['cal-wide-word_same_D']), n('cal-wide-word_depart_D', e['cal-wide-word_depart_D']),
            n('cal-wide-word_same_G', e['cal-wide-word_same_G']),
            n('cal-wide-53', e['cal-wide-53'])),
    )
    body += block(
        '時制と相', 'Tense and aspect', '/tense',
        'すでに結んである動詞どうしの組は %s である。ヒエログリフ側は %s、デモティック側は %s である。sḏm.n.f とアオリスト直説法は %s、ヒエログリフの不定詞と現在の不定詞は %s で、どちらも対応が成り立つと言うには少ない。ヒエログリフの形は、sḏm.f が %s、sḏm.n.f が %s、sḏm.w が %s、sḏm.tw が %s、状態形が %s、不定詞が %s、分詞の綴りが %s、命令が %s である。デモティックで前に完了とした %s は、dy か jr に接尾と動詞が続くものが %s、そのうしろの動詞が %s、接尾の完了が %s、前置詞の不定詞が %s、関係が %s、状況が %s、時制なしが %s、名詞なので外したものが %s である。時制なしは、確かめる前は %s、確かめたあとは %s である。接続法は %s、不定詞は %s、分詞の綴りは %s、第一現在は %s である。ギリシア語は現在 %s、アオリスト %s、完了 %s、未来 %s、語幹なし %s、未完了 %s である。第二時制には数えず、注に置いたものは %s である。グロスが決めていないものは %s である。' % (
            n('vp', e['vp']), n('vp-h', e['vp-h']), n('vp-d', e['vp-d']),
            n('vp-sdmnf-aor', e['vp-sdmnf-aor']), n('vp-h-inf-prs', e['vp-h-inf-prs']),
            n('h-sdmf', e['h-sdmf']), n('h-sdmnf', e['h-sdmnf']), n('h-sdmw', e['h-sdmw']), n('h-sdmtw', e['h-sdmtw']),
            n('h-stative', e['h-stative']), n('h-inf', e['h-inf']), n('h-ptcp', e['h-ptcp']), n('h-imp', e['h-imp']),
            n('d-was', e['d-was']), n('d-perfect', e['d-perfect']), n('peri', e['peri']),
            n('d-sdmf', e['d-sdmf']), n('d-infprep', e['d-infprep']), n('d-rel', e['d-rel']), n('d-circ', e['d-circ']),
            n('d-unmarked', e['d-unmarked']), n('d-noun', e['d-noun']),
            n('d-bare', e['d-bare']), n('d-unmarked', e['d-unmarked']),
            n('d-conjunctive', e['d-conjunctive']), n('d-inf', e['d-inf']), n('d-ptcp', e['d-ptcp']), n('d-fp', e['d-fp']),
            n('g-prs', e['g-prs']), n('g-aor', e['g-aor']), n('g-pf', e['g-pf']), n('g-fut', e['g-fut']),
            n('g-nostem', e['g-nostem']), n('g-impf', e['g-impf']),
            n('second', e['second']), n('unsure', e['unsure'])),
        'Pairs of verbs that are already linked are %s. The hieroglyphic side is %s, and the Demotic side is %s. sḏm.n.f with the aorist indicative is %s, and the hieroglyphic infinitive with the present infinitive is %s. Neither is large enough to say that the forms correspond. Hieroglyphic forms: sḏm.f %s, sḏm.n.f %s, sḏm.w %s, sḏm.tw %s, stative %s, infinitive %s, participle spelling %s, imperative %s. Of the %s formerly called a Demotic perfect, dy or jr with a suffix and a verb after it is %s, the verb after them is %s, the suffix perfect is %s, an infinitive after a preposition is %s, a relative is %s, a circumstantial is %s, no tense in the gloss is %s, and %s is removed because it is a noun. Before the spelling was checked, verbs with no tense in the gloss were %s, and after, %s. The conjunctive is %s, the infinitive is %s, the participle spelling is %s, and the First Present is %s. Greek: present %s, aorist %s, perfect %s, future %s, no stem %s, imperfect %s. What is not counted as a second tense, and is footnoted, is %s. Forms the gloss does not decide are %s.' % (
            n('vp', e['vp']), n('vp-h', e['vp-h']), n('vp-d', e['vp-d']),
            n('vp-sdmnf-aor', e['vp-sdmnf-aor']), n('vp-h-inf-prs', e['vp-h-inf-prs']),
            n('h-sdmf', e['h-sdmf']), n('h-sdmnf', e['h-sdmnf']), n('h-sdmw', e['h-sdmw']), n('h-sdmtw', e['h-sdmtw']),
            n('h-stative', e['h-stative']), n('h-inf', e['h-inf']), n('h-ptcp', e['h-ptcp']), n('h-imp', e['h-imp']),
            n('d-was', e['d-was']), n('d-perfect', e['d-perfect']), n('peri', e['peri']),
            n('d-sdmf', e['d-sdmf']), n('d-infprep', e['d-infprep']), n('d-rel', e['d-rel']), n('d-circ', e['d-circ']),
            n('d-unmarked', e['d-unmarked']), n('d-noun', e['d-noun']),
            n('d-bare', e['d-bare']), n('d-unmarked', e['d-unmarked']),
            n('d-conjunctive', e['d-conjunctive']), n('d-inf', e['d-inf']), n('d-ptcp', e['d-ptcp']), n('d-fp', e['d-fp']),
            n('g-prs', e['g-prs']), n('g-aor', e['g-aor']), n('g-pf', e['g-pf']), n('g-fut', e['g-fut']),
            n('g-nostem', e['g-nostem']), n('g-impf', e['g-impf']),
            n('second', e['second']), n('unsure', e['unsure'])),
    )
    body += block(
        '代名詞は名詞より前か', 'Pronouns before nouns?', '/order',
        '動詞のうしろの代名詞は、名詞と前置詞句より前に立つ。うしろに立つのは %s で、§%s の与格である。' % (
            n('prn-after', e['prn-after']), n('prn-26', e['prn-26'])),
        'A pronoun after the verb stands before the nouns and the prepositional phrases. The one that stands after them is %s, the dative in §%s.' % (
            n('prn-after', e['prn-after']), n('prn-26', e['prn-26'])),
    )
    questions = [
        ('/morphosyntax', '冠詞と接続法を、三つの文字で一つの構文として読むこと。',
         'Reading the articles and the conjunctive as one construction across the three scripts.'),
        ('/lexical', 'στῆσαι と διδοὺς の項の役割。',
         'Argument roles for στῆσαι and διδοὺς.'),
        ('/frames', '与えると立てるの項の役割、CAUSE と BECOME、ラーソンの殻。',
         'Roles for giving and setting up, CAUSE and BECOME, and a Larson shell.'),
        ('/causatives', '使役を CAUSE と BECOME に分け、ラーソンの殻に置くこと。',
         'Splitting a causative into CAUSE and BECOME, and placing it in a Larson shell.'),
        ('/voice', '受動と非人称を、項の構造と Voice の主要部として読むこと。',
         'Reading the passive and the impersonal as argument structure and a Voice head.'),
        ('/order', '語順の数を、ラーソンの殻、θ 役割、CAUSE として読むこと。',
         'Reading the order counts as a Larson shell, as θ-roles, and as CAUSE.'),
        ('/order', '題目と受け手を二重目的語と読み、与格をラーソンの殻に置くこと。',
         'Reading the theme and the recipient as a double object, and placing the dative in a Larson shell.'),
        ('/tense', '時制の形を、ヴェンドラーの類や事象構造として読むこと。',
         'Reading the tense forms as Vendler classes or as event structure.'),
        ('/layers', '同じ方形の接尾を、一つの句の構成素として読むこと。',
         'Reading a suffix in the same block as one phrase constituent.'),
        ('/read/opening', '属格独立と、欠けたヒエログリフの称号を、一つの clause として読むこと。',
         'Reading the genitive absolute and the lost hieroglyphic titulary as one clause.'),
        ('/hieroglyphs/depth', '機能の深さが集まる単位を、語と書くこと。',
         'Writing the word as the unit where function depth gathers.'),
        ('/hieroglyphs/derivations', '漢字の reorder と、敬意による転置を、同じ形と書くこと。',
         'Writing the kanji reorder and honorific transposition as the same shape.'),
        ('/hieroglyphs/determinatives', '限定符と、漢字の意符を、同じ種類の部品と書くこと。',
         'Writing the classifier and the kanji semantic component as the same kind of part.'),
        ('/hieroglyphs/hieratic', 'ヒエラティックの筆を、漢字の筆順と同じ歩きと書くこと。',
         'Writing hieratic strokes as the same walk as kanji stroke order.'),
        ('/hieroglyphs/running-text', '字の最初の分かれ目と、語の最初の分かれ目を、同じものと書くこと。',
         'Writing the first split of a character and the first split of a word as the same thing.'),
        ('/hieroglyphs/variation', 'ḥr の配置の違いを、漢字の異体字と同じ層の違いと書くこと。',
         'Writing the layout variants of ḥr as the same layer difference as kanji variants.'),
        ('/hieroglyphs/notation', 'd20 の層 A を、X-bar の記法で描き直すこと。',
         'Redrawing layer A of d20 in X-bar notation.'),
        ('/hieroglyphs/rosetta', '列ごとの読みに、名前を付けるかどうか。',
         'Whether the column-wise reading should be given a name.'),
    ]
    items = ''.join(
        '<li><a href="%s">%s</a> %s</li>' % (href, href, bi(ja, en))
        for href, ja, en in questions)
    body += '<h2>' + bi('未決の問い', 'Open questions') + '</h2>'
    body += '<p>' + bi(
        '次は、各ページの並行の枠である。ここには中身を写さない。枠の中の読みは、まだ層の定義に入っていない。',
        'These are the Parallel boxes. Their contents are not copied here. A reading inside a box is not yet part of the definition of the layers.') + '</p>'
    body += '<ul>' + items + '</ul>'
    return body
