"""Demotic word, phrase and clause notes for the sections that carry a sentence.

The word line is a prefix of the TLA Demotic v18 transliteration. The line
under it is a Leipzig label for that token. It is not a translation of the
sentence, and the German translation in the dataset is not used.

Simpson is paraphrased for the Demotic spelling. The book is a grammar of
Demotic, and these sentences are Demotic, so that citation is not marked
HYPOTHESIS.
"""
from __future__ import annotations

import html
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
Y = '\ua7bd'  # the yod of the TLA Demotic transliteration

# A published word line may use only these labels.
GLOSS = {
    'dy': 'give',
    '=f': '3SG.M',
    '=s': '3SG.F',
    '=w': '3PL',
    'smꜣ': 'slay',
    'n': 'PREP',
    '(n)': 'PREP',
    'r': 'PREP',
    'pꜣ': 'DEF.M',
    'tꜣ': 'DEF.F',
    'nꜣ': 'DEF.PL',
    '(nꜣ)': 'DEF.PL',
    'ḥ.t-nṯr': 'temple',
    'mn-nfr': 'Memphis',
    'ḏd': 'say',
    'pꜣy=s-smt': 'like',
    'swn': 'price',
    'nty': 'REL',
    'nb': 'gold',
    'ḥḏ': 'silver',
    'pr.t': 'grain',
    'mnq': 'complete',
    'wpe(.t)': 'work',
    'qnḥy': 'chapel',
    'nṯr.w': 'god.PL',
    'pḥ': 'reach',
    'ḥꜣty': 'heart',
    'wꜥb.w': 'priest',
    '(n-)ḏr.t-ḫpr=f': 'since.3SG.M',
    'mtw': 'CNJ',
    'wꜥ': 'one.M',
    'twt': 'gather',
    'twtw': 'statue',
    'pr-ꜥꜣ': 'king',
    'ḫpr': 'happen',
    'sḫnt': 'crown',
    'ḫꜣꜥ': 'put',
    'sẖ': 'write',
    Y + 'r': 'do',
    Y + '.' + Y + 'r': 'do',
    'md(.t)-nfr.t': 'good',
    'ḥp': 'Apis',
    'mr-wr': 'Mnevis',
    'ḥb.w': 'festival',
    'ꜥy.w': 'great',
    'dy.t': 'give.INF',
    'dy.t-ꜥḥꜥ': 'stand.INF',
    'ḫꜥ': 'appear',
    Y + 'w': 'CIRC',
    'mtre.t': 'midday',
    'sḥn.w': 'order',
    'wꜥb': 'priest',
    Y + 'ꜣw.t': 'office',
}

# One prefix per sentence, in the order the sentences are stored.
OPENINGS = {
    'section-25': [
        ['dy', '=f', 'smꜣ', '=w'],
        [Y + '.' + Y + 'r', 'twt', 'n', 'ḥ.t-nṯr'],
    ],
    'section-26': [
        ['pꜣy=s-smt', 'n', 'swn', 'nꜣ'],
    ],
    'section-32': [
        ['dy', '=f', 'nb', 'ḥḏ', 'pr.t'],
    ],
    'section-33': [
        ['dy', '=f', 'mnq', '=w', 'tꜣ', 'wpe(.t)'],
    ],
    'section-34': [
        ['dy', '=f', 'mnq', '=w', 'ḥ.t-nṯr', 'qnḥy'],
    ],
    'section-36': [
        ['dy', 'n', '=f', 'nꜣ', 'nṯr.w'],
    ],
    'section-37': [
        ['pḥ', '=s', 'n', 'ḥꜣty', '(n)', 'nꜣ', 'wꜥb.w'],
    ],
    'section-38': [
        ['mtw', '=w', 'dy.t-ꜥḥꜥ', 'wꜥ', 'twtw'],
        [Y + 'w', '=w', 'r'],
    ],
    'section-43': [
        [Y + '.' + Y + 'r', 'nꜣ', 'ḥb.w', 'ꜥy.w'],
    ],
    'section-45': [
        ['mtw', 'pꜣ', 'sḫnt', 'ḫpr'],
    ],
    'section-47': [
        ['mtw', '=w', 'ḫꜣꜥ'],
    ],
    'section-48': [
        ['(n-)ḏr.t-ḫpr=f'],
    ],
    'section-53': [
        ['nꜣ', 'wꜥb.w', 'nty', 'n', 'nꜣ'],
    ],
    'section-56': [
        ['mtw', '=s', 'ḫpr'],
    ],
    'section-57': [
        ['mtw', '=w', Y + 'r', 'nꜣ', 'ḥb.w'],
    ],
    'section-58': [
        ['mtw', '=w', 'dy.t-ꜥḥꜥ', '=f', 'n', 'nꜣ'],
    ],
    'sections-28-30': [
        [Y + 'r', '=f', 'md(.t)-nfr.t'],
    ],
    'sections-54-55': [
        ['mtw', '=w', 'sẖ', 'tꜣ', Y + 'ꜣw.t', '(n)', 'wꜥb'],
    ],
}

COVER = {
    'section-25': (
        '一つ目の文は dy、smꜣ、ḫt を書く。ヒエログリフの最初の語は欠けている。ギリシア語は τοὺς と ἀφηγησαμένους で始まる。この文は ḫt を含む部分である。二つ目の文は ḥ.t-nṯr と ḏd を書く。神殿で言う部分であり、節の全体ではない。',
        'The first sentence writes dy, smꜣ and ḫt. The first hieroglyphic word is lost. The Greek begins with τοὺς and ἀφηγησαμένους. This sentence is the part that contains ḫt. The second sentence writes ḥ.t-nṯr and ḏd. It is the part about speaking at the temple, not the whole section.',
    ),
    'section-26': (
        '文は swn と nꜣ を書く。ヒエログリフの最初の語は欠けている。ギリシア語は ἀφῆκεν で始まり、うしろに τιμὰς がある。この文は代価の部分であり、冒頭の ἀφῆκεν ではない。',
        'The sentence writes swn and nꜣ. The first hieroglyphic word is lost. The Greek begins with ἀφῆκεν, and τιμὰς comes later. This sentence is the part about the price, not the opening ἀφῆκεν.',
    ),
    'section-32': (
        '文は nb、ḥḏ、pr.t、tꜣ を書く。ヒエログリフの最初の語は欠けている。ギリシア語は Ἀπιεῖον と κατεσκεύασεν を書く。この文は出すものの部分であり、κατεσκεύασεν の部分ではない。',
        'The sentence writes nb, ḥḏ, pr.t and tꜣ. The first hieroglyphic word is lost. The Greek writes Ἀπιεῖον and κατεσκεύασεν. This sentence is the part about what is given, not the part with κατεσκεύασεν.',
    ),
    'section-33': (
        'この節に分かれたギリシア語の節はない。文は mnq と tꜣ と wpe(.t) を書く。ヒエログリフは ḥ(n)ꜥ と sẖkr で始まる。この文は仕事を仕上げる部分である。',
        'This section has no Greek clause of its own. The sentence writes mnq, tꜣ and wpe(.t). The hieroglyphs begin ḥ(n)ꜥ and sẖkr. This sentence is the part about completing the work.',
    ),
    'section-34': (
        '文は mnq、ḥ.t-nṯr、qnḥy を書く。ヒエログリフの末尾は欠けている。ギリシア語は ἱδρύσατο を書き、うしろに προσπυνθανόμενός がある。この文は神殿と祠を仕上げる部分である。',
        'The sentence writes mnq, ḥ.t-nṯr and qnḥy. The hieroglyphic end is lost. The Greek writes ἱδρύσατο, and προσπυνθανόμενός comes later. This sentence is the part about completing the temples and the chapels.',
    ),
    'section-36': (
        '文は nꜣ nṯr.w から ẖrd.w までを書く。ギリシア語の節は θεοὶ から τέκνοις までである。この文は、その節の範囲を覆う。',
        'The sentence writes from nꜣ nṯr.w through ẖrd.w. The Greek clause runs from θεοὶ to τέκνοις. This sentence covers that stretch of the section.',
    ),
    'section-37': (
        '語の行は pḥ、ḥꜣty、nꜣ、wꜥb.w である。文はそのあと pr-ꜥꜣ まで続く。ギリシア語は ἀγαθῆι と ἔδοξεν で始まる。語の行は神官の心の部分であり、ἔδοξεν ではない。残りの文は称号の部分である。',
        'The word line is pḥ, ḥꜣty, nꜣ and wꜥb.w. The sentence continues after that, through pr-ꜥꜣ. The Greek begins with ἀγαθῆι and ἔδοξεν. The word line is the part about the heart of the priests, not ἔδοξεν. The rest of the sentence is the titles.',
    ),
    'section-38': (
        '一つ目の文は twtw と ḏd を書く。ギリシア語は στῆσαι で始まり、εἰκόνα を書く。この文は像を立てて名を言う部分である。二つ目の文は r と rmṯ-(n-)km(y) だけである。人々の部分であり、像の部分ではない。',
        'The first sentence writes twtw and ḏd. The Greek begins with στῆσαι and writes εἰκόνα. This sentence is the part about setting up the statue and saying the name. The second sentence is only r and rmṯ-(n-)km(y). It is the part about the people, not the statue.',
    ),
    'section-43': (
        '文は nꜣ ḥb.w を ḫpr より前に書き、うしろで mtw と ḫꜥ を書く。ギリシア語は πανηγύρεσιν と συνεξοδεύειν を書く。この文は祭りの部分である。',
        'The sentence writes nꜣ ḥb.w before ḫpr, and later writes mtw and ḫꜥ. The Greek writes πανηγύρεσιν and συνεξοδεύειν. This sentence is the part about the festival.',
    ),
    'section-45': (
        '文は mtw、pꜣ、sḫnt、ḫpr、mtre.t、sḥn.w を書く。ギリシア語は ὅπως と συντελεσθῆι を書く。この文は節に置いた文の全体である。',
        'The sentence writes mtw, pꜣ, sḫnt, ḫpr, mtre.t and sḥn.w. The Greek writes ὅπως and συντελεσθῆι. This sentence is the whole sentence placed on the section.',
    ),
    'section-47': (
        '文は mtw と ḫꜣꜥ で始まり、うしろに šmꜥ と mḥw を書く。ヒエログリフの最初の語は欠けている。ギリシア語は ὅτι と ἐστὶν と ποιήσαντος を書く。この文は置く部分から šmꜥ と mḥw までであり、ἐστὶν の部分ではない。',
        'The sentence begins mtw and ḫꜣꜥ, and later writes šmꜥ and mḥw. The first hieroglyphic word is lost. The Greek writes ὅτι, ἐστὶν and ποιήσαντος. This sentence runs from the putting through šmꜥ and mḥw. It is not the part with ἐστὶν.',
    ),
    'section-48': (
        '文は (n-)ḏr.t-ḫpr=f で始まり、pꜣ と hrw-ms と ḥb を書く。ギリシア語は ἐπεὶ と γενέθλια を書く。この文は、その日と祭りの部分である。',
        'The sentence begins (n-)ḏr.t-ḫpr=f and writes pꜣ, hrw-ms and ḥb. The Greek writes ἐπεὶ and γενέθλια. This sentence is the part about that day and the festival.',
    ),
    'section-53': (
        '文は nꜣ wꜥb.w で始まり、うしろで mtw と ḏd と rn を書く。ギリシア語は προσαγορεύεσθαι と ἱερεῖς と ὀνόμασιν を書く。この文は神官と名の部分である。不定詞の中の文字は版が補っている。',
        'The sentence begins nꜣ wꜥb.w and later writes mtw, ḏd and rn. The Greek writes προσαγορεύεσθαι, ἱερεῖς and ὀνόμασιν. This sentence is the part about the priests and the name. The edition restores letters inside the infinitive.',
    ),
    'section-56': (
        '文は mtw と ḫpr で始まり、うしろに gꜣ.t を書く。ギリシア語は ἐξεῖναι で始まり、ναὸν を書く。この文は起こることと gꜣ.t の部分である。',
        'The sentence begins mtw and ḫpr, and later writes gꜣ.t. The Greek begins with ἐξεῖναι and writes ναὸν. This sentence is the part about what happens, and about gꜣ.t.',
    ),
    'section-57': (
        '文は mtw と nꜣ ḥb.w で始まり、うしろに swn と ḏd を書く。ギリシア語は ὅπως と γνώριμον と τιμῶσι を書く。この文は祭りと、知られることの部分である。',
        'The sentence begins mtw and nꜣ ḥb.w, and later writes swn and ḏd. The Greek writes ὅπως, γνώριμον and τιμῶσι. This sentence is the part about the festivals and about being known.',
    ),
    'section-58': (
        '文は mtw、dy.t-ꜥḥꜥ、nꜣ、twtw を書く。ヒエログリフの最初の語は欠けている。ギリシア語は στῆσαι と εἰκόνι を書く。この文は像を立てる部分である。',
        'The sentence writes mtw, dy.t-ꜥḥꜥ, nꜣ and twtw. The first hieroglyphic word is lost. The Greek writes στῆσαι and εἰκόνι. This sentence is the part about setting up the statue.',
    ),
    'sections-28-30': (
        '文は ḥp と mr-wr と nꜣ を書く。ギリシア語は Ἄπει と Μνεύει で始まる。この文は聖なる獣への部分である。',
        'The sentence writes ḥp, mr-wr and nꜣ. The Greek begins with Ἄπει and Μνεύει. This sentence is the part about the sacred animals.',
    ),
    'sections-54-55': (
        '文は mtw、sẖ、tꜣ を書く。ヒエログリフの最初の語は欠けている。ギリシア語は καταχωρίσαι と προσεγκολάπτεσθαι を書く。この文は、職を書き込む部分である。',
        'The sentence writes mtw, sẖ and tꜣ. The first hieroglyphic word is lost. The Greek writes καταχωρίσαι and προσεγκολάπτεσθαι. This sentence is the part about writing the office.',
    ),
}
