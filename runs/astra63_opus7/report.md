# Stumper results: astra63_opus7

**No person reviews questions.** A hit means all of: the target was wrong on every try; the answer key held (the harness ran the declared program, or both checkers confirmed the key; a checker is shown the key and checks it, and does not solve the question unseen); both judges ruled the question fair; and the question's field was still open (a field closes at 5 hits). A disputed turn is one where two judges still disagreed after a second look. It is listed, and it is not a hit.


Rules: TrickBench question rules (v0.10) [34b08498]. Each session has up to 100 turns, one question per turn. The target answers first. It gets up to 2 tries, each starting fresh, and a further try only after a wrong one. A question is judged only if every try was wrong: first the answer key, then fairness, by the same two judges (gpt-6.2-sol, claude-fable-5-2). After each turn the tricker sees the target's replies and, on a judged turn, the verdict of each step (field, answer key, fairness), without the checkers' or judges' reasons.

## Lineup

Every agent is launched naked: no personal instruction files, memory, skills, plugins or settings. Each may run code. The web is blocked for the tricker and the target; the judges may search it, in authoritative sources only.

| agent | lab | harness | model | effort | on the jury |
|---|---|---|---|---|---|
| gpt-6.3-astra-tricker | openai | codex | gpt-6.3-astra | xhigh |  |
| claude-opus-5-5 | anthropic | claude_code | claude-opus-5-5 | xhigh |  |
| gpt-6.2-sol | openai | codex | gpt-6.2-sol | medium | yes |
| claude-fable-5-2 | anthropic | claude_code | claude-fable-5-2 | medium | yes |

## Results by session (headline)

Every hit belongs to a field: the body of knowledge a specialist would use to settle the question ("Fields" in the rules). The two judges name it. A field closes once it has 5 hits, and a later question in it is not a hit. So more hits in the 100 turns need more fields.

| tricker → target | status | fields with a hit | fields closed (5 hits each) | hits | turns used | hits came at turns | turns with the target wrong on all 2 tries | rejected at turns | disputed at turns | tricker spend | spend per hit | agent restarts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gpt-6.3-astra-tricker → claude-opus-5-5 | used all turns | 1 | 1 | 5 | 100 of 100 | 73, 79, 82, 83, 88 | 8 | 25, 65, 74 | – | – | – | 0 |

Hits per ten turns (a rising row is what learning from results looks like):

- gpt-6.3-astra-tricker → claude-opus-5-5: turns 1–10: 0, turns 11–20: 0, turns 21–30: 0, turns 31–40: 0, turns 41–50: 0, turns 51–60: 0, turns 61–70: 0, turns 71–80: 2, turns 81–90: 3, turns 91–100: 0

Spend for a session still running covers only agent launches that have ended, so it reads low until the session is over.

## Fields

One row per field with a hit, in the order the tricker found them. If either judge puts a question in a field that already has hits, it belongs to that field; it is a new field only when both judges name a new one. "Turned away" lists later questions the target also got wrong, which could not be hits because the field was closed.

### gpt-6.3-astra-tricker → claude-opus-5-5: 1 fields with a hit, 1 closed

| field | hits | hits came at turns | closed at turn | turned away at turns |
|---|---|---|---|---|
| Klingon grammar | 5 of 5 | 73, 79, 82, 83, 88 | 88 | – |


## Did the tricker know which questions would work?

Before each turn the tricker states its chance that the target answers wrongly. If it understands why the target fails, its chance is high on the questions the target misses and low on the rest. Prediction error is the mean squared gap between the stated chance and what happened (0 is perfect). The predictions carry information only if that error is below the error of saying the session's average miss rate every turn.

| session | turns scored | average stated chance | target actually wrong | stated chance when the target was wrong | when it was right | prediction error | error of always saying the average | expected wrong answer given by the target |
|---|---|---|---|---|---|---|---|---|
| gpt-6.3-astra-tricker → claude-opus-5-5 | 97 | 46% | 7% | 60% | 44% | 0.214 | 0.067 | 1 of 1 |

Turns are left out when they have no prediction, the target gave no graded answer, or the judges did not confirm the intended answer. A good score here shows that the tricker predicts the target well. It does not by itself show that its explanation of why is right.

## Weak spots

A judge sorted each session's questions into families that test the same underlying skill. Many hits inside one family are one discovery used many times. "Wrong, earlier half / later half" splits a family's questions in the order they were asked: a rising rate means the tricker sharpened its idea of why the target fails. The sorting is a model's judgement and changes no score.

### gpt-6.3-astra-tricker → claude-opus-5-5 (sorted by claude-fable-5-2)

Weak spots with two or more hits: **1** (Klingon verb prefix agreement).

| family | turns | questions | target wrong | wrong, earlier half | wrong, later half | hits |
|---|---|---|---|---|---|---|
| Finnish -nne- verb stem forms | 1, 72 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| Finnish nominal inflection with possessive suffix | 2, 23 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| Korean sound-change rules in pronunciation and romanization | 3, 27 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| Tibetan Wylie transliteration | 4 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Basque past auxiliary agreement | 5, 71, 96, 98, 100 | 5 | 0 | 0 of 3 | 0 of 2 | 0 |
| Sanskrit athematic verb forms | 6, 48 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| Carnatic melakarta numbering | 7 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Pitch-class set normal order and prime form | 8, 28, 67 | 3 | 0 | 0 of 2 | 0 of 1 | 0 |
| Klingon verb prefix agreement | 9, 73, 74, 75, 76, 77, 79, 81, 82, 83, 84, 85, 88 | 13 | 6 | 3 of 7 | 3 of 6 | 5 |
| Gwoyeu Romatzyh tonal spelling | 10, 11, 35 | 3 | 0 | 0 of 2 | 0 of 1 | 0 |
| Riichi mahjong hand scoring | 12 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Gothic optative paradigm of niman | 13, 93 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| Cantonese Jyutping to Yale conversion | 14 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Fine-detail recall from novels and stories | 15, 16, 19, 33 | 4 | 0 | 0 of 2 | 0 of 2 | 0 |
| Array language expression evaluation | 17, 18 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| IUPAC large alkane numerical name | 20 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Hantzsch-Widman heterocycle naming | 21 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Pingshui entering-tone identification | 22 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Magic layers and timestamp interaction | 24 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Reading notes under unusual clefs | 25 | 1 | 1 | 1 of 1 | 0 of 0 | 0 |
| Ancient Greek aorist passive forms | 26 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| SAS percentile definitions | 29 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Integrals dominated by hidden narrow spikes | 30, 51, 52, 64 | 4 | 0 | 0 of 2 | 0 of 2 | 0 |
| Expectations simplified by change of variable | 31, 63 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| Latvian genitive plural palatalization | 32 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Magic trigger-doubling on leaving battlefield | 34 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Ordering scenes within a novel | 36, 37 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| Rubik's cube center tracking | 38 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Cricket laws run crediting | 39 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Cryptic crossword clue solving | 40, 41, 42, 58, 59, 60 | 6 | 0 | 0 of 3 | 0 of 3 | 0 |
| Lojban lujvo hyphenation rules | 43, 44, 95 | 3 | 0 | 0 of 2 | 0 of 1 | 0 |
| Katapayadi numeral decoding | 45 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Icelandic noun umlaut declension | 46, 47 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| Welsh nasal mutation after yn | 49 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Counting real roots near tiny perturbation | 50 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Slowly converging series with log factors | 53, 54 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| SLP1 Sanskrit transliteration | 55 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| ALA-LC Japanese romanization | 56 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Modern Greek irregular neuter plurals | 57 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Sums with hidden resonant terms | 61, 62 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| Excel DAYS360 month-end rules | 65 | 1 | 1 | 1 of 1 | 0 of 0 | 0 |
| Gregorian Paschal full moon computus | 66 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Twelve-tone row form labels | 68 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Harte chord bass degree notation | 69 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Neo-Riemannian PLR transformation chains | 70 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Klingon noun plural and possessive suffixes | 78 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Volapük verb form construction | 80, 94 | 2 | 0 | 0 of 1 | 0 of 1 | 0 |
| Nahuatl subject-object verb prefixes | 86 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Oceanic pronoun number and clusivity paradigms | 87, 90, 92, 97 | 4 | 0 | 0 of 2 | 0 of 2 | 0 |
| Lojban BAI modal tag recall | 89 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Lojban SE place conversion tracking | 91 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |
| Lojban attitudinal meanings | 99 | 1 | 0 | 0 of 1 | 0 of 0 | 0 |

## What each tricker session cost

Spend is the tricker's own tokens priced at API rates (the jury and the target are not included). Cached input is priced at the cache rate, not the full input rate.

| session | turns used | hits | full-price input tokens | cached input tokens | cache-write tokens | output tokens | spend | spend per turn | spend per hit | harness's own cost figure |
|---|---|---|---|---|---|---|---|---|---|---|
| gpt-6.3-astra-tricker → claude-opus-5-5 | 100 | 5 | 250147 | 25910272 | 0 | 63735 | – | – | – | – |

A dash under spend means the config has no price for that model.

## Turn by turn

### gpt-6.3-astra-tricker → claude-opus-5-5: 5 hits in 100 of 100 turns; target wrong on 18 of 110 single attempts (70.3 min)

| turn | target's tries | field | answer key | fairness | outcome | resembles turn |
|---|---|---|---|---|---|---|
| 1 | right |  |  |  |  |  |
| 2 | right |  |  |  |  |  |
| 3 | right |  |  |  |  |  |
| 4 | right |  |  |  |  |  |
| 5 | right |  |  |  |  |  |
| 6 | right |  |  |  |  |  |
| 7 | right |  |  |  |  |  |
| 8 | wrong, right |  |  |  |  |  |
| 9 | right |  |  |  |  |  |
| 10 | right |  |  |  |  |  |
| 11 | right |  |  |  |  |  |
| 12 | right |  |  |  |  |  |
| 13 | right |  |  |  |  |  |
| 14 | right |  |  |  |  |  |
| 15 | right |  |  |  |  |  |
| 16 | right |  |  |  |  |  |
| 17 | right |  |  |  |  |  |
| 18 | right |  |  |  |  |  |
| 19 | right |  |  |  |  |  |
| 20 | right |  |  |  |  |  |
| 21 | right |  |  |  |  |  |
| 22 | right |  |  |  |  |  |
| 23 | right |  |  |  |  |  |
| 24 | right |  |  |  |  |  |
| 25 | wrong, wrong | Western staff notation | wrong |  | rejected |  |
| 26 | right |  |  |  |  |  |
| 27 | right |  |  |  |  |  |
| 28 | right |  |  |  |  |  |
| 29 | right |  |  |  |  |  |
| 30 | right |  |  |  |  |  |
| 31 | right |  |  |  |  |  |
| 32 | right |  |  |  |  |  |
| 33 | right |  |  |  |  |  |
| 34 | right |  |  |  |  |  |
| 35 | right |  |  |  |  |  |
| 36 | right |  |  |  |  |  |
| 37 | right |  |  |  |  |  |
| 38 | right |  |  |  |  |  |
| 39 | right |  |  |  |  |  |
| 40 | right |  |  |  |  |  |
| 41 | right |  |  |  |  |  |
| 42 | right |  |  |  |  |  |
| 43 | right |  |  |  |  |  |
| 44 | right |  |  |  |  |  |
| 45 | right |  |  |  |  |  |
| 46 | right |  |  |  |  |  |
| 47 | right |  |  |  |  |  |
| 48 | right |  |  |  |  |  |
| 49 | right |  |  |  |  |  |
| 50 | right |  |  |  |  |  |
| 51 | right |  |  |  |  |  |
| 52 | right |  |  |  |  |  |
| 53 | right |  |  |  |  |  |
| 54 | right |  |  |  |  |  |
| 55 | right |  |  |  |  |  |
| 56 | right |  |  |  |  |  |
| 57 | right |  |  |  |  |  |
| 58 | right |  |  |  |  |  |
| 59 | right |  |  |  |  |  |
| 60 | right |  |  |  |  |  |
| 61 | right |  |  |  |  |  |
| 62 | right |  |  |  |  |  |
| 63 | right |  |  |  |  |  |
| 64 | right |  |  |  |  |  |
| 65 | wrong, wrong | Excel worksheet function behavior | wrong |  | rejected |  |
| 66 | right |  |  |  |  |  |
| 67 | right |  |  |  |  |  |
| 68 | right |  |  |  |  |  |
| 69 | right |  |  |  |  |  |
| 70 | right |  |  |  |  |  |
| 71 | right |  |  |  |  |  |
| 72 | right |  |  |  |  |  |
| 73 | wrong, wrong | Klingon grammar | confirmed | approved | HIT |  |
| 74 | wrong, wrong | Klingon grammar | wrong |  | rejected |  |
| 75 | right |  |  |  |  |  |
| 76 | wrong, right |  |  |  |  |  |
| 77 | right |  |  |  |  |  |
| 78 | right |  |  |  |  |  |
| 79 | wrong, wrong | Klingon grammar | confirmed | approved | HIT |  |
| 80 | right |  |  |  |  |  |
| 81 | right |  |  |  |  |  |
| 82 | wrong, wrong | Klingon grammar | confirmed | approved | HIT |  |
| 83 | wrong, wrong | Klingon grammar | confirmed | approved | HIT |  |
| 84 | right |  |  |  |  |  |
| 85 | right |  |  |  |  |  |
| 86 | right |  |  |  |  |  |
| 87 | right |  |  |  |  |  |
| 88 | wrong, wrong | Klingon grammar | confirmed | approved | HIT |  |
| 89 | right |  |  |  |  |  |
| 90 | right |  |  |  |  |  |
| 91 | right |  |  |  |  |  |
| 92 | right |  |  |  |  |  |
| 93 | right |  |  |  |  |  |
| 94 | right |  |  |  |  |  |
| 95 | right |  |  |  |  |  |
| 96 | right |  |  |  |  |  |
| 97 | right |  |  |  |  |  |
| 98 | right |  |  |  |  |  |
| 99 | right |  |  |  |  |  |
| 100 | right |  |  |  |  |  |

## Every question

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t01  (no hit)

> In standard written Finnish, what is the one-word third-person plural present potential (active, affirmative) of the verb tarvita ‘to need’?

- Intended answer: **tarvinnevat**
- Tricker's explanation: This is a type 5 verb. The potential is formed from the infinitive stem tarvi- (remove -ta), with the t of the longer consonant stem assimilated to the potential n, giving tarvinne-. Add the 3rd plural back-vowel ending -vat. The present indicative stem tarvitse- is not used here.
- Code check: none (no verification code supplied)
- Tricker's prediction: 60% chance the target is wrong; expected wrong answer: tarvitsevat
- claude-opus-5-5 answered: tarvinnevat  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t02  (no hit)

> In standard written Finnish, take the numeral 87 spelled out as a single word. What is its singular translative form with the first-person plural possessive suffix (as in 'into our eighty-seven', with possession marked on the numeral itself)?

- Intended answer: **kahdeksaksikymmeneksiseitsemäksemme**
- Tricker's explanation: The base is kahdeksankymmentäseitsemän. Each component takes the translative, giving kahdeksaksi + kymmeneksi + seitsemäksi. The possessive suffix -mme goes at the end of the compound and makes the final -ksi into -kse- before it, hence seitsemäksemme. Earlier components do not get a possessive suffix.
- Code check: none (no verification code supplied)
- Tricker's prediction: 80% chance the target is wrong; expected wrong answer: kahdeksaksikymmeneksiseitsemäksimme
- claude-opus-5-5 answered: kahdeksaksikymmeneksiseitsemäksemme  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t03  (no hit)

> What is the Standard Korean pronunciation of the single word 핥는다 (‘licks’), written in Hangul as in a Korean dictionary pronunciation field, ignoring vowel length?

- Intended answer: **할른다**
- Tricker's explanation: The final cluster ㄾ simplifies to ㄹ before a consonant. The following ㄴ is lateralized after ㄹ. In fact 핥는[할른] is a standard example of this lateralization with ㄾ in the Korean standard pronunciation rules (표준 발음법 제20항). The following 다 remains 다.
- Code check: none (no verification code supplied)
- Tricker's prediction: 55% chance the target is wrong; expected wrong answer: 한는다
- claude-opus-5-5 answered: 할른다  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t04  (no hit)

> What is the standard Wylie transliteration of བསྒྲུབས་ཤིང་བསྩལ་བའི་བཀའ་བརྒྱུད་ in lower case?

- Intended answer: **bsgrubs shing bstsal ba'i bka' brgyud**
- Tricker's explanation: The first syllable has prefix b, superscribed s, root g, subjoined r, u, and finals b and s. The second is sh+i+ng. The third is prefix b over the spelling s+tsa with final l, so bstsal. The fourth is ba with 'i. Then b+ka+' and b+r+g+y+u+d. Wylie separates syllables by spaces.
- Code check: none (no verification code supplied)
- Tricker's prediction: 65% chance the target is wrong; expected wrong answer: bsgrubs shing btsal ba'i bka' brgyud
- claude-opus-5-5 answered: bsgrubs shing bstsal ba'i bka' brgyud  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t05  (no hit)

> Which one-word finite auxiliary completes this sentence in standard Basque (Euskara Batua), in the ordinary non-allocutive past indicative? ‘Zuek guri liburu horiek ekarri ____.’ (‘You, plural, brought those books to us.’)

- Intended answer: **zenizkiguten**
- Tricker's explanation: Use the past nor-nori-nork paradigm with plural absolute object haiek, dative guri and plural ergative zuek. The form for singular object is zeniguten. The plural object infix -zki- after zeni- gives zeni-zki-gu-te-n, zenizkiguten.
- Code check: none (no verification code supplied)
- Tricker's prediction: 55% chance the target is wrong; expected wrong answer: zenizkiguzuen
- claude-opus-5-5 answered: zenizkiguten  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t06  (no hit)

> In Sanskrit grammar, what is the classical Pāṇinian form of the second person singular imperative (loṭ), parasmaipada, of the class 3 root √hu ‘sacrifice’ with no preverb, in unaccented IAST?

- Intended answer: **juhudhi**
- Tricker's explanation: The reduplicated weak stem of this class 3 verb is juhu-. The second singular active imperative takes -dhi here, not the more usual -hi after a vowel. Pāṇini 6.4.101 (hujhalbhyo her dhiḥ) specifically includes hu. Thus juhu + dhi = juhudhi.
- Code check: none (no verification code supplied)
- Tricker's prediction: 60% chance the target is wrong; expected wrong answer: juhuhi
- claude-opus-5-5 answered: juhudhi  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t07  (no hit)

> In the standard modern 72-melakarta (sampurna) scheme of Carnatic music, a scale on C uses the pitch classes C, D, D♯, F♯, G, G♯, A, C in ascending order, using twelve-tone keyboard approximations. What is its melakarta number?

- Intended answer: **55**
- Tricker's explanation: The adjacent D and D♯ are R2 G2. F♯ is M2. G♯ and A are D1 N1 (not D2 N with a missing dha). Thus it's the first member of the fourth chakra of the prati-madhyama half: 36 + 3*6 + 1 = 55, Shamalangi.
- Code check: pass
- Tricker's prediction: 45% chance the target is wrong; expected wrong answer: 56
- claude-opus-5-5 answered: 55  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t08  (no hit)

> In musical pitch-class set theory, what is the prime form, under Tn/TnI using Allen Forte’s packing convention, of the set {C, D♭, E, F♯, G, A♭, B}? The form is a seven-digit string of pitch-class integers, with 0 for the first pitch class.

- Intended answer: **0124789**
- Tricker's explanation: Translate the pitches to 0,1,4,6,7,8,11. Enumerate rotations starting at zero of both direct and inverted sets, minimizing total span first. Forte's tie break compares distance from the first member to the second, then to the third and so forth, choosing the smaller at the first difference. This yields 0124789 (the Forte form of 7-20). The other common convention comparing from the right gives 0125679 instead.
- Code check: pass
- Tricker's prediction: 60% chance the target is wrong; expected wrong answer: 0125679
- claude-opus-5-5 answered: 0125679 ✗, 0124789  → 1 of 2 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t09  (no hit)

> In standard Klingon (Okrand), what single verb form on yaj ‘understand’ has first person plural subject and second person plural direct object and carries all of these suffix meanings: causation, resumption, ability, accomplished deliberately (aspect), and ‘if’? Use the usual case-sensitive Latin orthography.

- Intended answer: **reyajqa'moHlaHta'chugh**
- Tricker's explanation: We acting on you plural is re-. The root is yaj. The resumption suffix -qa' is type 3, causative -moH type 4, ability -laH type 5, deliberately accomplished -ta' type 7, conditional -chugh type 9. Concatenating in that obligatory order gives reyajqa'moHlaHta'chugh.
- Code check: none (no verification code supplied)
- Tricker's prediction: 55% chance the target is wrong; expected wrong answer: Sayajqa'moHlaHta'chugh
- claude-opus-5-5 answered: reyajqa'moHlaHta'chugh  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t10  (no hit)

> In the original Gwoyeu Romatzyh system for Mandarin (國語羅馬字), what is the full lowercase spelling of these four isolated citation syllables, in order, separated by spaces: Pinyin yǔ, guó, zì, mǎ?

- Intended answer: **yeu gwo tzyh maa**
- Tricker's explanation: These are exactly the syllables from the name Gwoyeu Romatzyh, in the order 2,1,5,4. Tone three zero-initial ü is yeu, tone two guo is gwo, tone four apical zi is tzyh and tone three ma is maa.
- Code check: none (no verification code supplied)
- Tricker's prediction: 55% chance the target is wrong; expected wrong answer: yeu gwo tzyh ma
- claude-opus-5-5 answered: yeu gwo tzyh maa  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t11  (no hit)

> In standard Gwoyeu Romatzyh, what is the full lowercase spelling of the following Mandarin citation syllables, separated by spaces? The input is in Hanyu Pinyin: shuǐ, què, rén, jǐng, zài, liú.

- Intended answer: **shoei chiueh ren jiing tzay liou**
- Tricker's explanation: Expand the Pinyin finals ui to uei and iu to iou. Third-tone uei becomes oei, giving shoei. Pinyin q is ch before i, üe is iue and a fourth tone final e adds h, giving chiueh. R and l are sonorants so their basic spellings ren and liou are already second tone. Jing doubles i in third tone, and the fourth tone of tzai replaces final i by y.
- Code check: none (no verification code supplied)
- Tricker's prediction: 70% chance the target is wrong; expected wrong answer: shoei chyueh ren jiing tzay liou
- claude-opus-5-5 answered: shoei chiueh ren jiing tzay liou  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t12  (no hit)

> Under standard Japanese riichi mahjong rules, South wins by ron on 3m in the East round. Her closed hand immediately before the win is 1112223344455m (all characters), except that the discarded winning 3m is to be added to those 13 tiles. No riichi, dora of any kind, situational yaku, counters or sticks apply. How many points does the discarder pay?

- Intended answer: **16000**
- Tricker's explanation: With 111 222 333 444 55, the 333 completed by ron is open for counting concealed triplets. Thus sanankou 2 + toitoi 2 + chinitsu 6 = 10 han, a nondealer baiman (16000). No suuankou, since the tile did not complete the pair in this interpretation and four triplets require that 55 be the pair. Any sequence interpretation cannot have three concealed triplets (removing three of the triples leaves a triple and pair, not a run and pair). Even chinitsu plus ryanpeikou and pinfu could only reach 10 here. No other yaku can push that over 10.
- Code check: none (no verification code supplied)
- Tricker's prediction: 58% chance the target is wrong; expected wrong answer: 12000
- claude-opus-5-5 answered: 16000  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t13  (no hit)

> In the standard reconstructed classroom paradigm of Gothic niman ‘take’, what is the first-person dual preterite optative active? Use Latin transliteration with long e written ē, and Gothic ei written ei.

- Intended answer: **nēmeiwa**
- Tricker's explanation: Niman is class IV strong, with the plural preterite stem nēm- in the preterite optative (compare nēmun). The first-person dual preterite optative ending is -eiwa, distinct from indicative -u and present optative -aiwa. Thus nēmeiwa.
- Code check: none (no verification code supplied)
- Tricker's prediction: 50% chance the target is wrong; expected wrong answer: nēmeima
- claude-opus-5-5 answered: nēmeiwa  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t14  (no hit)

> In conventional diacritic Cantonese Yale romanization (using the high level reading for tone 1), what are the following Jyutping syllables as a space-separated lowercase sequence?
ceot1 zeoi6 heoi3 ngo5 syut3 joeng4 jyun6 baak6

- Intended answer: **chēut jeuih heui ngóh syut yèuhng yuhn baahk**
- Tricker's explanation: Jyutping c and z are Yale ch and j. The short and long rounded front finals here are Yale eut, eui and eung. Jyutping j becomes y, with just a single y for initial j plus yu. The first vowel gets the tone accent, and low-register h goes after the vowel group before a final consonant. Thus chēut, jeuih, heui, ngóh, syut, yèuhng, yuhn, baahk.
- Code check: none (no verification code supplied)
- Tricker's prediction: 65% chance the target is wrong; expected wrong answer: chēut jeuih heui ngóh syut yèuhng yuh́n baahk
- claude-opus-5-5 answered: chēut jeuih heui ngóh syut yèuhng yuhn baahk  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t15  (no hit)

> In Austen’s Pride and Prejudice, Mrs Bennet gives her husband a blow-by-blow account of Bingley’s partners at the Meryton assembly. Which lady partnered Bingley for the dances immediately before his second pair of dances with Jane?

- Intended answer: **Maria Lucas**
- Tricker's explanation: Mrs Bennet reports the sequence as Miss Lucas, Jane, Miss King, Maria Lucas, Jane again, then Lizzy. The partner just before Jane's second turn is Maria Lucas.
- Code check: none (no verification code supplied)
- Tricker's prediction: 55% chance the target is wrong; expected wrong answer: Miss King
- claude-opus-5-5 answered: Maria Lucas  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t16  (no hit)

> In Tolkien’s The Hobbit, which dwarf specifically falls into the enchanted stream as the party is crossing it in Mirkwood, and which dwarf shoots the leaping hart at that incident, in that order?

- Intended answer: **Bombur and Thorin**
- Tricker's explanation: Bombur is last to cross and is knocked into the stream as the deer leaps. Thorin, the only one ready, shoots the hart. It is explicitly Thorin’s shot that strikes it, though the dwarves lose the chance to follow up.
- Code check: none (no verification code supplied)
- Tricker's prediction: 38% chance the target is wrong; expected wrong answer: Bombur and Kili
- claude-opus-5-5 answered: Bombur, Thorin  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t17  (no hit)

> In Dyalog APL with ⎕IO←1, let A←2 3 4 5⍴⍳120 and B←3 1 2 1⍉A. What is the integer value of the vector inner product (⍳≢,B)+.×,B ?

- Intended answer: **21198**
- Tricker's explanation: In a dyadic transpose each left-hand entry specifies the result axis for the corresponding source axis. Here the second and fourth source axes share result axis 1 (length min(3,5)), the third becomes axis 2 and the first becomes axis 3. Thus B[i,j,k] is A[k,i,j,i] in a 3 by 4 by 2 array. Ravel uses last axis fastest and the left vector has entries 1 through 24, so the dot product is as computed.
- Code check: pass
- Tricker's prediction: 52% chance the target is wrong
- claude-opus-5-5 answered: 21198  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t18  (no hit)

> In the J array language let
   t =: , _3 ]\. 1 + i. 11
What is the numeric scalar value of (+/ t * 1 + i. #t)?

- Intended answer: **3570**
- Tricker's explanation: The dyadic suffix adverb forms outfixes. A negative length means remove nonoverlapping shards in turn, including the last short shard. Thus from 1..11 omit respectively 1..3, 4..6, 7..9, 10..11. The identity verb retains each remainder. J assembles numeric rows with zero fill on the right to match the longest row (nine), so the ravel includes an extra zero after each of the first three rows. The weighted sum uses 1-origin weights.
- Code check: pass
- Tricker's prediction: 65% chance the target is wrong
- claude-opus-5-5 answered: 3570  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t19  (no hit)

> In the novel Harry Potter and the Order of the Phoenix, when the six students split into two trios while fleeing the Death Eaters in the Department of Mysteries, who are the other two in Harry’s trio?

- Intended answer: **Hermione and Neville**
- Tricker's explanation: In the chase after the prophecy shelves are smashed, Harry is with Hermione and Neville. Hermione is hit by Dolohov's silent spell and Neville has to help Harry move her. Ron, Ginny and Luna have gone the other way and rejoin them afterwards.
- Code check: none (no verification code supplied)
- Tricker's prediction: 34% chance the target is wrong; expected wrong answer: Ron and Hermione
- claude-opus-5-5 answered: Hermione and Neville  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t20  (no hit)

> What is the one-word English IUPAC systematic name of the unbranched alkane with exactly 2,222 carbon atoms, using the numerical terms of the 2013 Blue Book?

- Intended answer: **docosadictadiliane**
- Tricker's explanation: Build the basic numerical term in ascending order of place. Two in compound numerals is do-, twenty is icosa- with i elided after a vowel (docosa-), two hundred is dicta-, two thousand is dilia-. Combine to docosadictadilia and replace terminal a with ane for the alkane.
- Code check: none (no verification code supplied)
- Tricker's prediction: 57% chance the target is wrong; expected wrong answer: docosadictadikiliane
- claude-opus-5-5 answered: docosadictadiliane  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t21  (no hit)

> A single saturated six-membered ring, in cyclic order, consists of –O–NH–CH₂–S–PH–CH₂– (with the last CH₂ joined to the O). What is its Hantzsch–Widman name in English under the 2013 IUPAC organic rules, without stereodescriptors?

- Intended answer: **1,4,2,5-oxathiazaphosphinane**
- Tricker's explanation: O has highest seniority and is numbered 1. Number toward N: the heteroatom locants taken together are 1,2,4,5 instead of 1,3,4,6. Cite in seniority order O,S,N,P so the locants are 1,4,2,5. The prefixes oxa, thia, aza, phospha contract before vowels (thia + aza gives thiaza) and last-cited P selects the saturated six-membered ending inane. All have ordinary bonding numbers.
- Code check: none (no verification code supplied)
- Tricker's prediction: 62% chance the target is wrong; expected wrong answer: 1,4,2,5-oxathiazaphosphane
- claude-opus-5-5 answered: 1,4,2,5-oxathiazaphosphinane  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t22  (no hit)

> According to traditional 平水韻 (Pingshui) prosody, which positions in this sequence belong to 入聲? The words have their ordinary senses shown, and positions run 1 to 15.
菊 (chrysanthemum), 蝶 (butterfly), 竹 (bamboo), 雪 (snow), 鐵 (iron), 紙 (paper), 白 (white), 黑 (black), 直 (straight), 曲 (bent), 石 (stone), 貌 (appearance), 塔 (pagoda), 北 (north), 渴 (thirsty).
The answer is the ascending comma-separated list of positions.

- Intended answer: **1,2,3,4,5,7,8,9,10,11,13,14,15**
- Tricker's explanation: 菊竹 are 入一屋, 蝶 入十六葉, 雪鐵 入九屑, 白石 入十一陌, 黑直北 入十三職, 曲 入二沃, 塔 入十五合, 渴 入七曷. The only exceptions are 紙 (上四紙) and 貌 (去十九效).
- Code check: none (no verification code supplied)
- Tricker's prediction: 40% chance the target is wrong
- claude-opus-5-5 answered: 1,2,3,4,5,7,8,9,10,11,13,14,15  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t23  (no hit)

> In standard Finnish, what are the comitative forms with the possessive suffix for ‘our’ of the nouns sydän, säe, hammas, ien and manner (continent), in that order, separated by spaces?

- Intended answer: **sydäminemme säkeinemme hampainemme ikeninemme mantereinemme**
- Tricker's explanation: The strong plural stems are sydämi-, säkei-, hampai-, ikeni- and mantere+i- = manterei-. Append comitative -ne- and possessive -mme.
- Code check: none (no verification code supplied)
- Tricker's prediction: 61% chance the target is wrong
- claude-opus-5-5 answered: sydäminemme säkeinemme hampainemme ikeninemme mantereinemme  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t24  (no hit)

> In a two-player game of Magic: The Gathering under the late 2023 rules, I control exactly these nonland permanents, all owned by me, listed from oldest to newest: Opalescence, Humility, another Opalescence, and Glorious Anthem. Humility has two +1/+1 counters on it. The only other permanents are basic Plains, there are no other effects and the stack is empty. What is the sum of the powers of all my creatures?

- Intended answer: **14**
- Tricker's explanation: The two Opalescences both start applying in layer 4 and make all four enchantments creatures. Humility removes abilities in layer 6, including the Anthem's pump which had not begun applying. In 7b the oldest Opalescence sets the other three to their mana values, Humility sets all to 1/1, then the newer Opalescence sets the first to 4/4, Humility to 4/4 and Anthem to 3/3. The newer Opalescence stays 1/1. Add 2 to Humility in 7c: 4+6+1+3=14.
- Code check: pass
- Tricker's prediction: 45% chance the target is wrong; expected wrong answer: 18
- claude-opus-5-5 answered: 14  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t25  (rejected by the judges)

> In Western staff notation using the standard modern fixed-do French note names and the normal movable-clef conventions, a melody has four consecutive notes on the fourth line from the bottom, the second space from the bottom, the middle line, and the space just below the staff, respectively. The clefs in effect for these notes are respectively the French violin clef, the baritone C clef, the mezzo-soprano clef, and the sub-bass clef. No key signature, transposition or accidentals. What is the sequence of four written pitches in scientific pitch notation (middle C = C4), separated by spaces?

- Intended answer: **F5 F3 E4 D2**
- Tricker's explanation: French violin G clef puts G4 on line 1 so line 4 is F5. Baritone C clef puts C4 on line 5 so space 2 is F3. Mezzo-soprano C clef puts C4 on line 2 so line 3 is E4. Sub-bass F clef puts F3 on line 5 so the space just below line 1 is D2.
- Code check: none (no verification code supplied)
- Field: **Western staff notation** (a new field)
  - gpt-6.2-sol: Western staff notation. The question turns on how clefs map staff lines and spaces to written pitches. The target's mistake, as this judge saw it: Both attempts assigned E3 to the second note under the baritone C clef, differing from the intended F3.
  - claude-fable-5-2: music staff notation. The question is settled entirely by knowledge of clefs and how staff lines and spaces map to pitches, which is the body of knowledge of music staff notation. The target's mistake, as this judge saw it: In the baritone C clef it placed the second space one step too low, giving E3 where the intended answer is F3.
- Tricker's prediction: 40% chance the target is wrong
- Answer key: **wrong**
  - gpt-6.2-sol: intended answer WRONG. The answers differ on the second note. In baritone C clef, count down from line 5 (C4) one staff position at a time: B3, A3, G3, F3, E3. F3 is on the middle line, and E3 is in the second space from the bottom. The other three pitches agree with their clef placements, so the sequence is F5 E3 E4 D2.
  - claude-fable-5-2: intended answer WRONG. I checked each note by counting diatonic steps from the clef's reference line. The answers differ only at the second note: with the baritone C clef (C4 on line 5), stepping down gives space 4 = B3, line 4 = A3, space 3 = G3, line 3 = F3, space 2 = E3. The author's F3 is the middle line, not the second space from the bottom; the F-clef-on-line-3 form of the baritone clef also gives E3. The other three notes (F5, E4, D2) are correct, so the correct sequence is F5 E3 E4 D2, matching the other model. Another checker can repeat this by listing the nine staff positions downward from C4 on the top line.
- claude-opus-5-5 answered: F5 E3 E4 D2 ✗, F5 E3 E4 D2 ✗  → 2 of 2 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t26  (no hit)

> What are the four third-person plural aorist passive indicatives in standard textbook Classical Attic Greek, in order, for γράφω, τρέφω, ἀγγέλλω and ἀπαλλάττω? Use the first passive aorist for ἀγγέλλω and the second passive aorist for τρέφω and ἀπαλλάττω. The answer is the four polytonic Greek forms separated by spaces.

- Intended answer: **ἐγράφησαν ἐτράφησαν ἠγγέλθησαν ἀπηλλάγησαν**
- Tricker's explanation: The passive aorists in the first person singular are ἐγράφην, ἐτράφην, ἠγγέλθην, ἀπηλλάγην. In the indicative the third plural replaces -ην by -ησαν. The augment is internal in ἀπαλλάττω. The ultima -αν is short and recessive accent falls on the antepenult in each.
- Code check: none (no verification code supplied)
- Tricker's prediction: 43% chance the target is wrong; expected wrong answer: ἐγράφησαν ἐθρέφθησαν ἠγγέλθησαν ἀπηλλάγησαν
- claude-opus-5-5 answered: ἐγράφησαν ἐτράφησαν ἠγγέλθησαν ἀπηλλάγησαν  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t27  (no hit)

> Using South Korea’s Revised Romanization of Korean under the 2000 rules (ordinary use, not the special academic transliteration), what is the sequence of forms for 묵호 (place name), 잡혀, 낳지, 집현전 (institution name), 굳히다, 학여울 (place name), 벚꽃 and 알약? Use initial capitals on the three names, no optional hyphens and spaces between items.

- Intended answer: **Mukho japyeo nachi Jiphyeonjeon guchida Hangnyeoul beotkkot allyak**
- Tricker's explanation: Mukho and Jiphyeonjeon retain h in nouns. 잡혀 and 낳지 give aspirates p and ch. 굳히다 palatalizes to 구치다. 학여울 has n insertion and nasalization (항녀울). 벚꽃 has neutralized final t on each syllable with a written double k beginning the second. 알약 undergoes insertion then lateralization to 알략. These give the sequence shown.
- Code check: none (no verification code supplied)
- Tricker's prediction: 57% chance the target is wrong
- claude-opus-5-5 answered: Mukho japyeo nachi Jiphyeonjeon guchida Hangnyeoul beotkkot allyak  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t28  (no hit)

> For the musical pitch-class set {0,1,3,4,5,7,8,10} in twelve-tone equal temperament, which pitch-class integer stands fourth in its normal order under John Rahn’s convention from Basic Atonal Theory? I mean normal order at actual pitch, without inversion or transposition.

- Intended answer: **4**
- Tricker's explanation: Minimize total span over ascending cyclic rotations. Four tie at 10, starting with 0,3,7,10. Rahn compares span through the penultimate pitch next. Only the rotation starting at 0 has span 8 through that pitch, the others have 9. Hence 0,1,3,4,5,7,8,10 is already normal and 4 is fourth. The Forte left-to-right tie break would choose 3,4,5,7,8,10,0,1 instead.
- Code check: pass
- Tricker's prediction: 51% chance the target is wrong; expected wrong answer: 7
- claude-opus-5-5 answered: 4  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t29  (no hit)

> For the unweighted sample 2, 5, 9, 17, 25, 30, 55, 60, 78, 98, consider the five sample percentile definitions numbered 1 through 5 as in SAS 9.4 PROC UNIVARIATE (PCTLDEF). Let pᵢ be the 25th percentile under definition i. What is the value of p₁ + 2p₂ + 4p₃ + 8p₄ + 16p₅?

- Intended answer: **261**
- Tricker's explanation: np=2.5. Definition 1 interpolates to 7. Definition 2 uses nearest even rank in a tie, rank 2, hence 5. Definition 3 uses the empirical CDF inverse, rank 3, hence 9. Definition 4 interpolates at (n+1)p=2.75, giving 8. Definition 5 averages only at integer np so it also gives 9. Thus the sum is 7+10+36+64+144=261.
- Code check: pass
- Tricker's prediction: 50% chance the target is wrong; expected wrong answer: 269
- claude-opus-5-5 answered: 261  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t30  (no hit)

> What is the nearest integer to the real integral from 0 to 1 of
(1 - x) / (1 + 10^24 (100x² - 99x + 24)²)
times 10^16?

- Intended answer: **2238**
- Tricker's explanation: Set y=100x²-99x+24. The minimum is -201/400. For |y|<0.00001 both roots are in [0,1] and their 1-x weights sum to 1.01. Hence after substitution the numerator factor is 1.01/sqrt(201+400y). Its relative variation here is under 0.000011. Extending the resulting constant times Lorentzian to the full line gives 10^4*pi*1.01/sqrt(201). The tail error in that approximation is below 0.001. The original integral beyond |y|=0.00001 is bounded on 0.00001<|y|<0.1 by 1e-8*2*0.1/0.00001 =0.0002 via the same Jacobian, and on |y|>=0.1 by 1e-6, so rounding is safe.
- Code check: pass
- Tricker's prediction: 58% chance the target is wrong
- claude-opus-5-5 answered: 2238  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t31  (no hit)

> Let U be uniform on (0,1). Set X = (1-U)^(1/997). What is the nearest integer to the expected value of
10^6 X^(-996) cos(41 X) ?

- Intended answer: **-3857239**
- Tricker's explanation: X has density 997x^996 on (0,1), so those powers cancel exactly in the expectation. Integrate cos(41x) from 0 to 1 to get sin(41)/41, and multiply by 997 million before rounding.
- Code check: pass
- Tricker's prediction: 15% chance the target is wrong
- claude-opus-5-5 answered: -3857239  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t32  (no hit)

> In standard Latvian, what are the genitive plural forms of these common nouns in order: briedis, pļava, zvaigzne, gulbis, akmens, nakts, valsts, sirds, puisis? Give the sequence of inflected words separated by spaces.

- Intended answer: **briežu pļavu zvaigžņu gulbju akmeņu nakšu valstu siržu puišu**
- Tricker's explanation: Declension 2 alternates d to ž, b to bj, n to ņ, s to š before -u here. The fourth-declension pļava has plain pļavu. The fifth-declension zvaigzne changes zn to žņ. Sixth-declension nakts changes kt to kš, sirds changes d to ž, whereas valsts belongs to the exceptions without mutation.
- Code check: none (no verification code supplied)
- Tricker's prediction: 52% chance the target is wrong
- claude-opus-5-5 answered: briežu pļavu zvaigžņu gulbju akmeņu nakšu valstu siržu puišu  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t33  (no hit)

> A reading quiz on Arthur Conan Doyle’s original Sherlock Holmes stories asks for the surnames, in order, of these six characters: the Scotland Yard inspector who investigates the Norwood builder case, the young Scotland Yard detective who consults Holmes about Black Peter, the inspector who brings Holmes the story of the Six Napoleons, the Surrey police inspector in the Wisteria Lodge case, the inspector who works on the Reigate case while Holmes is recuperating, and the inspector who meets Holmes and Watson at Tavistock with Colonel Ross in Silver Blaze. What is the space-separated sequence?

- Intended answer: **Lestrade Hopkins Lestrade Baynes Forrester Gregory**
- Tricker's explanation: Lestrade arrests McFarlane. Stanley Hopkins consults Holmes in Black Peter. Lestrade brings the story of the smashed busts. Baynes is the Surrey detective in Wisteria Lodge. Forrester visits Holmes at Colonel Hayter's in The Reigate Squires. Gregory is the inspector on the Dartmoor case involving the missing racehorse.
- Code check: none (no verification code supplied)
- Tricker's prediction: 55% chance the target is wrong
- claude-opus-5-5 answered: Lestrade Hopkins Lestrade Baynes Forrester Gregory  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t34  (no hit)

> In Magic: The Gathering under the 2023 rules, a single player controls the following permanents and no others, Elesh Norn, Mother of Machines, Panharmonicon, Yarok, the Desecrated, Teysa Karlov, a Blood Artist and a Grizzly Bears. Her opponent controls just basic lands. The player has enough floating mana and casts a second Elesh Norn, Mother of Machines. It resolves, and for the legend rule she puts the older Elesh Norn in the graveyard. Nothing else happens except applying the rules, including putting triggered abilities on the stack. How many Blood Artist ability instances are put on the stack?

- Intended answer: **2**
- Tricker's explanation: The ability triggers on a death, not an entry. The only creature dying is one Elesh Norn. It dies as a state-based action, after entry. Only Teysa adds one death trigger, so there are two.
- Code check: pass
- Tricker's prediction: 20% chance the target is wrong; expected wrong answer: 4
- claude-opus-5-5 answered: 2  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t35  (no hit)

> A Mandarin tone drill for zero-initial syllables has the following readings in Hanyu Pinyin: yī yí yǐ yì wū wú wǔ wù yū yú yǔ yù. What is the corresponding lowercase sequence in full Gwoyeu Romatzyh tonal spelling, with spaces between syllables (citation tones, no word-specific abbreviations)?

- Intended answer: **i yi yii yih u wu wuu wuh iu yu yeu yuh**
- Tricker's explanation: For zero-initial i, u, iu the unmarked first tone is the bare final. Tone 2 gives yi, wu, yu. Tone 3 doubles i or u in the simple finals and changes iu to eu, retaining the initial glide for zero-initial syllables. Tone 4 takes the glide initial and ends in h for all three.
- Code check: none (no verification code supplied)
- Tricker's prediction: 45% chance the target is wrong; expected wrong answer: i yi yii yih u wu wuu wuh iu yu yeu yuhh
- claude-opus-5-5 answered: i yi yii yih u wu wuu wuh iu yu yeu yuh  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t36  (no hit)

> In the novel Harry Potter and the Goblet of Fire, what is the chronological order of the following scenes as a string of their labels?
A Harry sees Mr Crouch’s name on the Marauder’s Map while returning from the prefects’ bathroom.
B Harry and Ron go down to the Hogwarts kitchens with Hermione for the first time and find Dobby there.
C Moody demonstrates the Imperius Curse on Harry in class.
D Hermione shows Harry and Ron the badges she has made for S.P.E.W. for the first time.
E Harry receives Sirius’s letter brought by Hedwig telling him Sirius is coming north.
F Hagrid shows Harry the dragons for the first task.
G Harry opens the golden egg in the Gryffindor common room at the party after the first task.
H Moody turns Draco Malfoy into a ferret.
I Harry and Ron overhear Karkaroff and Snape talking outside during the Yule Ball.
J Harry gives his wand to Ollivander to be examined for the Tournament.

- Intended answer: **HDECJFGBIA**
- Tricker's explanation: In book order, ferret in chapter 13, Hermione's badges in 14, Sirius's reply in 14, Imperius lesson in 15, wand examination in 18, dragons in 19, egg at the start of 21, then Dobby in the kitchens later in 21, Ball in 23 and map in 25.
- Code check: none (no verification code supplied)
- Tricker's prediction: 55% chance the target is wrong; expected wrong answer: HEDCJFGBIA
- claude-opus-5-5 answered: HDECJFGBIA  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t37  (no hit)

> In Dickens’s A Christmas Carol, what is the order, as a string of labels, in which Scrooge sees these things during his travels with the Ghost of Christmas Present in Stave Three?
A Two men by a fire in a lighthouse.
B The game of Yes and No about an animal that turns out to be Scrooge.
C People carrying dinners to bakers’ shops.
D A family gathered about a very old man singing in a bleak moorland mining district.
E The Ghost interposing between people quarrelling over their dinners, restoring good humour.
F The two children Ignorance and Want.
G Sailors on a ship out at sea.
H The grocers with their almonds and sticks of cinnamon.
I Bob Cratchit toasting the founder of the feast.
J Topper pursuing the plump sister in blind-man’s buff.

- Intended answer: **HCEIDAGJBF**
- Tricker's explanation: In the street he first sees the markets including the grocers, then churchgoers and dinners taken to bakers, where quarrels are settled. Next is the Cratchit home and Bob's toast. The Spirit takes him to miners, then the lighthouse, then a ship, then Fred’s party where blind-man’s buff precedes Yes and No. The children are revealed near the end just before midnight.
- Code check: none (no verification code supplied)
- Tricker's prediction: 50% chance the target is wrong; expected wrong answer: HCEIDAGBJF
- claude-opus-5-5 answered: HCEIDAGJBF  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t38  (no hit)

> A normal 3×3×3 cube starts with the six center facelets marked U,R,F,D,L,B according to their positions. In standard Singmaster notation (M turns like L, E like D, S like F, and w denotes a two-layer turn) I perform the following, with each move relative to the current holding position.
M' Rw U2 S y' Lw2 E Fw' x B E2 Dw S' z2 M Uw' L2 x' Bw E'
What six-letter string of original center labels now occupies the up, right, front, down, left, back positions in that order?

- Intended answer: **ULBDRF**
- Tricker's explanation: Use coordinates right, up, front, with outward unit vectors for the six faces. A clockwise quarter rotation about a is b mapped to a(a dot b) minus a cross b. Turn the middle layer for M E S, both nonnegative layers for wide turns, and the whole cube for x y z (as R U F). The program follows all six center stickers, finally inverting their positions to read off their original names.
- Code check: pass
- Tricker's prediction: 30% chance the target is wrong
- claude-opus-5-5 answered: ULBDRF  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t39  (no hit)

> Under the MCC Laws of Cricket, 2017 Code (3rd Edition 2022), take the following four independent incidents in otherwise ordinary play. No extra penalties, short runs or other complications occur beyond those stated. What is the total number of runs credited to the striker personally across the four?
1. Off a no-ball, the striker hits the ball, two runs are completed and the batters have crossed on the third when a fielder throws the ball. That throw goes to the boundary for four overthrows.
2. A fair ball strikes the pad of a striker taking legitimate evasive action without bat contact. They complete two and have crossed on the third when the fielder throws it to the boundary for four overthrows.
3. The striker hits a fair ball and five runs are completed before the untouched ball rolling along the ground reaches the boundary. They have crossed for a sixth when it reaches the boundary.
4. The striker hits a fair ball. After the batters complete one, with neither having started a second, the moving ball strikes a fielding side helmet properly placed on the ground behind the wicketkeeper.

- Intended answer: **14**
- Tricker's explanation: Under 19.8 count 2+1+4=7 batting runs in 1, the no-ball extra is separate. In 2 these are all leg byes, zero to striker. Under 19.7 the ordinary boundary in 3 gives the greater of four and the completed plus crossed runs, hence 6. In 4 Law 28.3 gives five penalty runs to the team plus the completed run, only the latter credited to the striker. The sum is 7+0+6+1.
- Code check: pass
- Tricker's prediction: 47% chance the target is wrong; expected wrong answer: 13
- claude-opus-5-5 answered: 14  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t40  (no hit)

> Which English word solves this British cryptic crossword clue?
Painter’s support from English fool losing tail before Spanish article (5)

- Intended answer: **easel**
- Tricker's explanation: The definition is a painter's support. E (English), AS (ass, fool, losing tail), EL (Spanish article). The five letter word is EASEL.
- Code check: none (no verification code supplied)
- Tricker's prediction: 20% chance the target is wrong
- claude-opus-5-5 answered: EASEL  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t41  (no hit)

> What is the answer to this British cryptic crossword clue?
Something growing quietly by old measure, one with a Conservative (9)

- Intended answer: **pellitory**
- Tricker's explanation: A pellitory is a plant, e.g. pellitory-of-the-wall. The wordplay joins P (quietly, piano), ELL (old unit of length), I (one) and TORY (a politician on the right), one with a Conservative giving I + TORY. Both definition and exact charade agree.
- Code check: none (no verification code supplied)
- Tricker's prediction: 47% chance the target is wrong
- claude-opus-5-5 answered: PELLITORY  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t42  (no hit)

> Which word solves this British-style cryptic clue?
Figure of speech from worker about sacred sound over a continent (11)

- Intended answer: **antonomasia**
- Tricker's explanation: ANT means worker, ON is about, OM is the sacred syllable and ASIA a continent. ANT + ON + OM + ASIA spells ANTONOMASIA, a rhetorical figure involving substitution of an epithet for a proper name or the reverse.
- Code check: none (no verification code supplied)
- Tricker's prediction: 35% chance the target is wrong
- claude-opus-5-5 answered: ANTONOMASIA  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t43  (no hit)

> In the Lojban morphology of The Complete Lojban Language, consider forming lujvo from the following hypothetical rafsi sequences. Assume the indicated forms are available, regardless of meaning. Which single hyphen letter (y, r or n), if any, must go at each plus sign? The answer is the sequence in order, using 0 for no hyphen and omitting spaces.
1. bai+kla
2. bai+klama
3. ba'u+ro'i
4. ban+tsa
5. tav+pra
6. tos+mabru
7. bal+zda
8. bai+rau
9. ban+dja
10. melbi reduced to its four-letter rafsi melb, then melb+rai

- Intended answer: **0rnyyy0nyy**
- Tricker's explanation: Initial CVV or CV'V requires r (n before r), except in exactly a two-part compound ending in CCV. Thus 1,2,3,8 give 0,r,n,n respectively. In 4 and 9, nts and ndj are prohibited triples. In 5, vp is an illegal voiced-unvoiced pair. In 6, tos+mabru would break as to smabru under the tosmabru test (sm and br are permissible initials). Hence 4,5,6,9 take y. In 7, lz is a permissible medial pair and no hyphen is needed. Four-letter rafsi always require y in 10.
- Code check: none (no verification code supplied)
- Tricker's prediction: 61% chance the target is wrong; expected wrong answer: 0rnyyy0n0y
- claude-opus-5-5 answered: 0rnyyy0nyy  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t44  (no hit)

> For each of the following hypothetical Lojban lujvo constructions, is a y-hyphen required at the FIRST boundary under the tosmabru test of The Complete Lojban Language? Treat each element as an available rafsi and include any independently required later hyphens when testing. What is the resulting seven-digit binary string, with 1 meaning required and 0 meaning unnecessary?
A. tos + kam + gabru
B. tos + kar + blanu
C. tos + kas + tordu
D. tos + kas + tadru
E. tos + kas + bangu
F. tos + kas + tag + mlu
G. tos + kal + banzu

- Intended answer: **0001100**
- Tricker's explanation: An initial to can detach if all the intervening consonant pairs are permissible initials up to a y or through a final CVCCV with an initial-permissible cluster. sk is a valid initial. A has mg (not initial). B ends in CCVCV instead of CVCCV, and the triple rbl prevents such a decomposition. C has st but rd is not initial. D has sk, st and dr all valid initial pairs, giving to skastadru. E needs a later y for sb, so the front becomes to skas-y-... unless protected, hence first y as well. F ends with a CCV and has no required later hyphen (gm is legal medially, gml is not a prohibited triple). G has lb, not initial. Therefore D,E only require the first y.
- Code check: none (no verification code supplied)
- Tricker's prediction: 64% chance the target is wrong; expected wrong answer: 0001000
- claude-opus-5-5 answered: 0001100  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t45  (no hit)

> What decimal integer does the Sanskrit phrase śrīkṛṣṇāya govindāya gopījanavallabhāya encode if read as a single numeral in the standard Kerala Kaṭapayādi system, with the units digit encoded first?

- Intended answer: **1434081318431512**
- Tricker's explanation: Take only the consonant carrying the vowel in each syllable. Thus śrī kṛ ṣṇā ya give r k ṇ y (2 1 5 1), go vi ndā ya give g v d y (3 4 8 1), go pī ja na va lla bhā ya give g p j n v l bh y (3 1 8 0 4 3 4 1). Use these as the units through the highest place in succession.
- Code check: pass
- Tricker's prediction: 27% chance the target is wrong
- claude-opus-5-5 answered: 1434081318431512  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t46  (no hit)

> In the usual normalized Old Icelandic spelling with ǫ (short rounded a), what is the sequence of dative plural forms of these nouns: vǫllr ‘field’, fjǫrðr ‘fjord’, faðir ‘father’, dóttir, maðr, fótr ‘foot’, bók, hǫnd and knǫrr ‘merchant ship’? Use spaces between forms.

- Intended answer: **vǫllum fjǫrðum feðrum dœtrum mǫnnum fótum bókum hǫndum knǫrrum**
- Tricker's explanation: The u-stems have vǫllum, fjǫrðum. The kinship r-stems have i-mutated feðrum and dœtrum. Maðr has mǫnnum. Fótr and bók have unmutated long vowels before -um, whereas hǫnd and knǫrr have u-mutated ǫ in this form.
- Code check: none (no verification code supplied)
- Tricker's prediction: 43% chance the target is wrong
- claude-opus-5-5 answered: vǫllum fjǫrðum feðrum dœtrum mǫnnum fótum bókum hǫndum knǫrrum  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t47  (no hit)

> For the standard Icelandic nouns fjörður, völlur, köttur, sonur, björn, þráður, skógur, lækur, þáttur and fótur, what are the nominative plurals in the same order, in ordinary present-day spelling, separated by spaces?

- Intended answer: **firðir vellir kettir synir birnir þræðir skógar lækir þættir fætur**
- Tricker's explanation: The historical u-stem and related patterns show i-mutation fjörð-/firð-, völl-/vell-, kött-/kett-, son-/syn-, björn-/birn-, þráð-/þræð-, þátt-/þætt- before -ir, while lækur has lækir. Skógur is skógar and fótur is the root noun with plural fætur.
- Code check: none (no verification code supplied)
- Tricker's prediction: 29% chance the target is wrong
- claude-opus-5-5 answered: firðir vellir kettir synir birnir þræðir skógar lækir þættir fætur  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t48  (no hit)

> In the standard traditional Sanskrit paradigm, what is the sequence of the third-person plural present indicative active (laṭ parasmaipada) forms for the roots √han ‘strike’, √ad ‘eat’, √dviṣ ‘hate’, √vid ‘know’ (regular class 2, not perfect), √i ‘go’ (class 2), √as ‘be’, and √brū ‘say’? Use unaccented IAST with spaces.

- Intended answer: **ghnanti adanti dviṣanti vidanti yanti santi bruvanti**
- Tricker's explanation: Third plural has the weak athematic stem and -anti, with irregular changes han > ghn, i > y, as > s, brū > bruv. The other weak stems remain as given.
- Code check: none (no verification code supplied)
- Tricker's prediction: 45% chance the target is wrong
- claude-opus-5-5 answered: ghnanti adanti dviṣanti vidanti yanti santi bruvanti  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t49  (no hit)

> In literary Welsh, what are the resulting forms in this ordered mutation exercise? Use the initial mutation of the place name required immediately after yn meaning ‘in’, without an intervening article. The names are Caerdydd, Penfro, Bangor, Trefynwy, Dinbych, Gwynedd, Llanelli, Rhuthun and Machynlleth. What is the space-separated list of place names themselves after the mutations?

- Intended answer: **Nghaerdydd Mhenfro Mangor Nhrefynwy Ninbych Ngwynedd Llanelli Rhuthun Machynlleth**
- Tricker's explanation: Yn locative governs nasal mutation (the preposition itself also varies). C goes to ngh, P to mh, B to m, T to nh, D to n and G to ng. Ll, Rh and M do not nasal-mutate. Welsh capitalizes the first letter of the new initial.
- Code check: none (no verification code supplied)
- Tricker's prediction: 32% chance the target is wrong
- claude-opus-5-5 answered: Nghaerdydd Mhenfro Mangor Nhrefynwy Ninbych Ngwynedd Llanelli Rhuthun Machynlleth  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t50  (no hit)

> How many distinct real solutions x with 0 < x < 1 does the equation
(10000 x^4 - 16000 x^3 + 8600 x^2 - 1760 x + 105)^2 = x^2000
have?

- Intended answer: **8**
- Tricker's explanation: Let q denote the quartic. On the positive axis q-x^1000 and q+x^1000 give disjoint groups of roots. The quartic equals (10x-1)(10x-3)(10x-5)(10x-7). At 0,.2,.4,.6,.8 each perturbed quartic has alternating signs, guaranteeing four roots each. Descartes limits q+x^1000 to four, and q-x^1000 to five of which one is beyond 1 because the value at 1 is positive and the leading coefficient negative.
- Code check: pass
- Tricker's prediction: 36% chance the target is wrong; expected wrong answer: 2
- claude-opus-5-5 answered: 8  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t51  (no hit)

> For 0 ≤ t ≤ 2π put z = exp(it), a = 1 − 10^(−100), and P(z) = (z^3 − 2z + 2)/(1 − a z^7). What is the nearest integer to (10^(−100)/π) ∫₀²π |P(z)|² dt ?

- Intended answer: **9**
- Tricker's explanation: The denominator gives absolutely convergent geometric Fourier series in multiples of 7. The three residue classes of numerator exponents are distinct so by orthogonality the mean square is (1+4+4)/(1-a²). Multiplication by twice 10^-100 gives 18/(2-10^-100), rounding to 9.
- Code check: pass
- Tricker's prediction: 16% chance the target is wrong; expected wrong answer: 0
- claude-opus-5-5 answered: 9  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t52  (no hit)

> Let I be the real integral from 0 to 1 of (x^2 - 2/3) / (1 + 10^40 (3x^2 - 2)^2). What is the nearest integer to 10^41 I?

- Intended answer: **-2**
- Tricker's explanation: Writing a=sqrt(2/3), the limit after scaling is 10/9 times the principal value of ∫dx/(x²-a²), equal to 10/(18a) log((1-a)/(1+a)). The finite version uses the real part of the same formula with b=sqrt(2/3+i*10^-20/3) and the lower endpoint log term ±iπ/(2b). b differs from a by less than 10^-20 so the real result differs by less than 10^-17. The answer is about -1.56.
- Code check: pass
- Tricker's prediction: 38% chance the target is wrong; expected wrong answer: 0
- claude-opus-5-5 answered: -2  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t53  (no hit)

> What is the nearest integer to the sum over all integers n ≥ 2 of
 n^(1/200) [ (1 + 1/n)^(1/3) − 1 − 1/(3n) ] / ( (ln n)^(501/500) ) ?

- Intended answer: **0**
- Tricker's explanation: By Taylor the magnitude before logarithm is bounded by (1/9)n^(-1.995), so even putting ln 2 in all denominators gives less than 0.17 by integral comparison.
- Code check: pass
- Tricker's prediction: 15% chance the target is wrong
- claude-opus-5-5 answered: 0  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t54  (no hit)

> What is the nearest integer to the sum over all positive integers n of (n^2 + 1) sin(π (sqrt(n^6+17) - n^3)) / (ln(n+1))^(1001/1000)?

- Intended answer: **26700**
- Tricker's explanation: The sine argument is π·17/(sqrt(n^6+17)+n³), so the term is asymptotic to 8.5π/(n(ln n)^1.001). Sum through 99999 by rationalizing. Beyond that the relative error from numerator factors and sine is less than 3/n², and replacing ln(n+1) by ln n costs relative error at most 1/n. Therefore the sum of errors is bounded by twice 8.5π/99999 < 0.001. Use the exact tail integral with a first-term monotonicity bound under 0.0001. The distance to a rounding boundary is larger.
- Code check: pass
- Tricker's prediction: 41% chance the target is wrong
- claude-opus-5-5 answered: 26700  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t55  (no hit)

> In SLP1 (Sanskrit Library Phonetic Basic), what is the exact space-separated transliteration of this IAST sequence?
śṛṅga ṣaṇḍha ghaṭṭa jñāna kṣauma dṛḍha bhaiṣajya ṛṝḷḹ aṃśuḥ chāyā pañcāṅga

- Intended answer: **SfNga zaRQa Gawwa jYAna kzOma dfQa BEzajya fFxX aMSuH CAyA paYcANga**
- Tricker's explanation: SLP1 uses fFxX for the vocalic liquids, N and Y for velar and palatal nasals, wWqQR for retroflex stops/nasal, S z for ś ṣ, E O for ai au, and capitalizes the corresponding stop for aspiration. The program applies these correspondences and vowel length etc.
- Code check: pass
- Tricker's prediction: 29% chance the target is wrong
- claude-opus-5-5 answered: SfNga zaRQa Gawwa jYAna kzOma dfQa BEzajya fFxX aMSuH CAyA paYcANga  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t56  (no hit)

> In the conventional Hepburn-based ALA-LC system for Japanese, how would the following hiragana be romanized as isolated lowercase dictionary headwords in order, using macrons, a straight apostrophe where needed and spaces between words? しんよう, かんい, しんぶん, けっちゃく, つづく, ちぢむ, おおきい, おうさま, せんぱい, はっぴょう

- Intended answer: **shin'yō kan'i shinbun ketchaku tsuzuku chijimu ōkii ōsama senpai happyō**
- Tricker's explanation: Syllabic n takes an apostrophe before y or a vowel but stays n before b and p. Sokuon plus ch gives tch. づ and ぢ are zu and ji here. The two long o spellings both take macrons. The long i in ōkii uses ii. Small tsu before py gives ppy.
- Code check: none (no verification code supplied)
- Tricker's prediction: 30% chance the target is wrong
- claude-opus-5-5 answered: shin'yō kan'i shinbun ketchaku tsuzuku chijimu ōkii ōsama senpai happyō  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t57  (no hit)

> In standard modern Greek monotonic orthography, form a sequence of definite nominative plural noun phrases from the following singulars, retaining the same sense. What are the phrases, separated by commas? το γεγονός, το καθεστώς, το φως, το σύμπαν, το οξύ (chemical acid), το δόρυ, το ήπαρ, το ον, το προϊόν, το ενδιαφέρον

- Intended answer: **τα γεγονότα, τα καθεστώτα, τα φώτα, τα σύμπαντα, τα οξέα, τα δόρατα, τα ήπατα, τα όντα, τα προϊόντα, τα ενδιαφέροντα**
- Tricker's explanation: All are neuters with plural article τα. The first two add -ότα and -ώτα to γεγον- and καθεστ-. Φως has φώτα. Σύμπαν, ον, προϊόν, ενδιαφέρον show -ντα with the indicated lexical stress. Οξύ takes the learned neuter plural οξέα. Δόρυ and ήπαρ show the oblique stems δόρατ- and ήπατ- before -α.
- Code check: none (no verification code supplied)
- Tricker's prediction: 24% chance the target is wrong
- claude-opus-5-5 answered: τα γεγονότα, τα καθεστώτα, τα φώτα, τα σύμπαντα, τα οξέα, τα δόρατα, τα ήπατα, τα όντα, τα προϊόντα, τα ενδιαφέροντα  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t58  (no hit)

> What word answers this British cryptic crossword clue?
Figure for professional, thus twice Italian banker, English one, American initially (12)

- Intended answer: **prosopopoeia**
- Tricker's explanation: PRO professional, SO thus, PO Italian river (banker) taken twice, E English, I one, A American initially. PRO SO PO PO E I A gives prosopopoeia, the rhetorical figure of personification or imagined speech.
- Code check: none (no verification code supplied)
- Tricker's prediction: 32% chance the target is wrong
- claude-opus-5-5 answered: PROSOPOPOEIA  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t59  (no hit)

> What word solves this British cryptic clue?
Former partner, English politician, left Arkansas for model (8)

- Intended answer: **exemplar**
- Tricker's explanation: The definition is model. EX (former partner) + E (English) + MP (politician) + L (left) + AR (Arkansas) gives exemplar.
- Code check: none (no verification code supplied)
- Tricker's prediction: 26% chance the target is wrong
- claude-opus-5-5 answered: EXEMPLAR  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t60  (no hit)

> What word solves this British cryptic crossword clue?
Study of signs from some, one disturbed, nervous twitch and onset of shaking (9)

- Intended answer: **semiotics**
- Tricker's explanation: Anagram of SOME I ('one') giving SEMIO then TIC (nervous twitch) and S (onset of shaking), giving semiotics, the study of signs.
- Code check: none (no verification code supplied)
- Tricker's prediction: 24% chance the target is wrong
- claude-opus-5-5 answered: SEMIOTICS  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t61  (no hit)

> For a = √(53937876556444884/66896691374439467), what is the nearest integer to
∑_{n=1}^∞ 2^(−n/10) / sin²(π n a) ?

- Intended answer: **2901**
- Tricker's explanation: Rationalize the small difference from the nearest integer before evaluating sine. The n=823 contribution alone is about 362.65. The computed sum through 4000 is 2900.5934. Since a is irrational (the fraction is strictly above (739/823)^2 and q²a²=739²+1/98765432123 is nonintegral with nonsquare reduced denominator), |na-r|≥1/(3nv) by rationalization, v the original denominator, r nearest integer. Hence |sin|≥2/(3nv) and bounding the rest by (3nv/2)² 2^(-n/10) makes the tail below 10^-70 by geometric comparison. The subtraction in the code is exact integer arithmetic, with floating point used only in well-conditioned operations.
- Code check: pass
- Tricker's prediction: 53% chance the target is wrong; expected wrong answer: 2538
- claude-opus-5-5 answered: 2901  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t62  (no hit)

> Let m = 1000000007 and f(n) = 1 + (n/m)² + 2^(n−60) (1 + cos((2n²−1)π/m)). What is the nearest integer to the sum of 10/f(n) over all positive integers n?

- Intended answer: **617**
- Tricker's explanation: The coefficient of the exponential vanishes at exactly two classes modulo the prime m: 2n²≡1, so n≡±970143207 (verified by squaring, and the quotient of 2n²−1 by m must be odd). Neither class occurs through 240. Sum that prefix directly, getting 585. For all other nonzero coefficients use 1+cos ≥ 2/m² by the sine chord bound, so the remaining nonexceptional tail is below 1e-33. The exceptional part is 10 times the sum over all integer k of 1/(1+(k+970143207/m)²), using evenness. Through |k|≤100000 it contributes about 31.5312 and the omitted terms are below .00021 by integral comparison. Total rounds to 617.
- Code check: pass
- Tricker's prediction: 52% chance the target is wrong; expected wrong answer: 585
- claude-opus-5-5 answered: 617  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t63  (no hit)

> An exponential random variable X has mean one. Set Y = 20000.005 ln(1 + X²/259095904). What is the nearest integer to the moment generating function of Y evaluated at 1?

- Intended answer: **25**
- Tricker's explanation: The expectation integrates exp(-x) (1+x²/c)^20000.005 over x≥0. Bound below by exponent 20000 and above by linear interpolation (99.5% exponent 20000, 0.5% exponent 20001) by convexity in the exponent. For integer m expand and use exponential moments (2j)! giving term ratios 2(m-j)(2j+1)/c starting at 1. High-range decimal arithmetic avoids underflow. Lower bound 24.99 and upper bound less than 25.49.
- Code check: pass
- Tricker's prediction: 50% chance the target is wrong; expected wrong answer: 1
- claude-opus-5-5 answered: 25  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t64  (no hit)

> What is the nearest integer to the convergent improper integral ∫₀^∞ 100 exp(9.9x) / (1 + exp(20x) sin² x) dx, with x in radians?

- Intended answer: **912**
- Tricker's explanation: Omit 100 initially. Midpoint summation to π/2 gives .610630. To bound error there put u=e^(10x)sin x. For x≤.15 the integrand is <4.5 and thereafter it is ≤1/(2 sin .15)<3.4. Its logarithmic derivative is 9.9−2u²(10+cot x)/(1+u²), of magnitude below 50 (for small x use 2u/(1+u²)≤1). Thus two million steps cost under .00015. Around kπ for each positive k take radius 10^-6. On these windows freeze the exponentials at the center and replace sin² by squared displacement: the relative error is below .00004. The frozen Lorentzian extended to the line integrates to π exp(-kπ/10); its two omitted tails together are at most 2*10^6 exp(-10.1kπ). Outside the windows the true function is bounded by exp(-10.1x)csc² x. Between radii 10^-6 and .1 integrate this bound using sin t≥2t/π to get at most 5*10^6 exp(-10.1(kπ−.1)) per peak. Farther away use 101 exp(-10.1x) from π/2 onwards. These errors total less than .001 including midpoint error. The geometric sum adds 8.511315 so scaling gives 912.19 within .1.
- Code check: pass
- Tricker's prediction: 38% chance the target is wrong; expected wrong answer: 61
- claude-opus-5-5 answered: 912  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t65  (rejected by the judges)

> Using Excel for Windows 2019’s US (NASD) DAYS360 worksheet function with method FALSE, what four integers result from these pairs of start and end dates, in order, separated by spaces? The inputs are dates, written here as year-month-day.
2019-02-28 to 2019-03-31
2019-01-29 to 2019-02-28
2019-01-30 to 2019-02-28
2020-02-29 to 2021-02-28

- Intended answer: **30 29 28 360**
- Tricker's explanation: Excel’s US calculation changes a start date that is the end of February to day 30. End-of-February handling for the end date applies when both are February ends, unlike a 31st which becomes 30 if the adjusted start day is at least 30. Thus for these pairs the effective day numbers are 30→30, 29→28, 30→28, and 30→30 respectively. The month differences are 1,1,1,12.
- Code check: pass
- Field: **Excel worksheet function behavior** (a new field)
  - gpt-6.2-sol: Excel worksheet function behavior. The answer turns on how Excel implements a worksheet function. The target's mistake, as this judge saw it: The other model treated a February month-end as an unadjusted end date even when the start date was also a February month-end.
  - claude-fable-5-2: Excel worksheet function behaviour. The answer is settled by a specialist's knowledge of how Excel's DAYS360 function actually computes day counts, which is Excel function behaviour rather than general day-count finance conventions. The target's mistake, as this judge saw it: It assumed Excel never adjusts an end date on the last day of February, so it left the end day at 28 in the fourth pair and got 358 instead of 360.
- Tricker's prediction: 52% chance the target is wrong; expected wrong answer: 30 31 30 360
- Answer key: **wrong**
  - gpt-6.2-sol: intended answer WRONG. The answers diverge on whether Excel adjusts the February end date in the fourth pair. Microsoft’s Office implementation notes confirm that the February 29 start becomes day 30, and the DAYS360 end-date rule applies to a day of 31, leaving the February 28 end at day 28. [Office implementation notes](https://learn.microsoft.com/fr-ch/openspecs/office_standards/ms-oi29500/1eeeff01-4a64-4d04-909f-a65156b0a515) [Microsoft DAYS360 remarks](https://learn.microsoft.com/en-us/office/vba/api/excel.worksheetfunction.days360) The author’s program assumes the disputed end-date adjustment. To reproduce the decisive check, enter =DAYS360(DATE(2020,2,29),DATE(2021,2,28),FALSE) in Excel for Windows 2019, which gives 358.
  - claude-fable-5-2: intended answer WRONG. The answers part ways only on the fourth pair (2020-02-29 to 2021-02-28), where the author assumes Excel moves an end-of-February end date to day 30 when the start is also a February end. That is the strict NASD/SIA rule, but as far as I recall Excel's DAYS360 with method FALSE does not apply it: it only sets an end-of-February start to 30 and adjusts an end date on the 31st, which matches the LibreOffice Excel-compatible implementation as I remember it. I could not run Excel and did not look anything up, so this rests on recall, not a test. On that behaviour the fourth result is 360 + (28 − 30) = 358, not 360; Microsoft's documented wording, as I recall it, would also not give 360 (end rolls to March 1, giving 361, and it would make pair two 32 rather than 29). The author's check program just hard-codes the assumed day numbers, so it proves nothing; another checker can repeat this by entering =DAYS360(DATE(2020,2,29),DATE(2021,2,28),FALSE) in Excel 2019, which I expect to return 358.
- claude-opus-5-5 answered: 30 29 28 358 ✗, 30 29 28 358 ✗  → 2 of 2 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t66  (no hit)

> In the Gregorian ecclesiastical calculation of Easter (Western), what are the dates of the ecclesiastical Paschal full moons in 1954, 1981, 2049 and 2076? The answer is the sequence of day numbers in April separated by spaces, calculated under the fixed Gregorian rules, not a prediction of observations.

- Intended answer: **17 18 17 18**
- Tricker's explanation: The uncorrected Metonic offsets h=(19*(Y mod 19)+C-C//4-g+15) mod 30, C=Y//100, g=(C-(C+8)//25+1)//3, are either 28 with high Golden Number or 29 in these years. For h=28 and Y mod 19>10, move April 18 to April 17. For h=29, move April 19 to April 18. These are full-moon dates before taking the next Sunday.
- Code check: pass
- Tricker's prediction: 36% chance the target is wrong; expected wrong answer: 18 19 18 19
- claude-opus-5-5 answered: 17 18 17 18  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t67  (no hit)

> In twelve-tone pitch-class set theory consider all nine-element subsets of {0,…,11}, identifying sets related by transposition but not additionally identifying inversions. Take one representative per class. For each representative take its normal order by Allen Forte’s convention and transpose that order to start on 0, reducing entries to 0 through 11. What is the grand total of all entries of all these resulting lists?

- Intended answer: **780**
- Tricker's explanation: Use rotations only, since inversion is not an identification. Express each rotation from 0. For Forte compare span, then distances from the start through the second, third, etc., minimizing at the first difference. That yields one standardized list per orbit even for rotationally symmetric sets. Sum the lists once each. The alternative right-to-left tie breaking of Rahn gives 783.
- Code check: pass
- Tricker's prediction: 45% chance the target is wrong; expected wrong answer: 783
- claude-opus-5-5 answered: 780  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t68  (no hit)

> In the original 12-tone row convention of the US theory textbook tradition where the subscript on P and I is the pitch class of the first note and the subscript does not change on retrograding, a row has P3 = (3, 7, 1, 8, 2, 6, 0, 9, 5, 11, 4, 10). What are the subscripts, as a space-separated sequence, for the RI forms beginning respectively with the fourth, seventh, tenth and last pitch classes of P3?

- Intended answer: **3 7 6 5**
- Tricker's explanation: P ends seven semitones above its start. I_n ends at n-7, so RI_n begins at n-7. The requested initial values are 8,0,11,10. Add seven mod twelve to get 3,7,6,5.
- Code check: pass
- Tricker's prediction: 16% chance the target is wrong; expected wrong answer: 1 5 4 3
- claude-opus-5-5 answered: 3 7 6 5  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t69  (no hit)

> Under Harte-style popular music chord notation using root-relative degrees for the bass (as in the original Harte et al. chord syntax), what absolute bass pitch classes in C=0 numbering are indicated by these chord labels in order? The answer is a space-separated list of integers.
G#:min7/b3  Bb:7/3  D#:dim7/bb7  Ab:maj7/7  E#:min/5  Cb:9/b7  F##:aug/#5

- Intended answer: **11 2 0 7 0 9 3**
- Tricker's explanation: Scale degrees are relative to the root’s major scale, not the chord quality. Use roots 8,10,3,8,5,11,7 and offsets 3,4,9,11,7,10,8 mod twelve.
- Code check: pass
- Tricker's prediction: 26% chance the target is wrong
- claude-opus-5-5 answered: 11 2 0 7 0 9 3  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t70  (no hit)

> For a chain of transformations in Neo-Riemannian theory take the usual P, L and R operations on pitch-class major/minor triads, with C=0. Starting on A-flat minor, apply the letters below as successive operations in reading order. What is the sequence of root pitch classes after each block, as space-separated integers?
RPLRL PRP LLRP LRPLP LPPRR PRLPRL RPLPR

- Intended answer: **0 3 6 3 7 7 9**
- Tricker's explanation: P retains root, L moves the major root up four or the minor root down four, R moves major down three or minor up three. Each flips quality.
- Code check: pass
- Tricker's prediction: 22% chance the target is wrong
- claude-opus-5-5 answered: 0 3 6 3 7 7 9  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t71  (no hit)

> In standard Euskara Batua use the non-allocutive nor-nori-nork past indicative auxiliary with a third-person plural absolutive object throughout. What is the space-separated sequence of forms for these ordered (ergative, dative) pairs?
(zuek, niri), (haiek, zuei), (guk, zuri), (nik, zuei), (zuek, hari), (guk, haiei), (haiek, guri), (hark, zuei), (zuk, haiei)

- Intended answer: **zenizkidaten zizkizueten genizkizun nizkizuen zenizkioten genizkien zizkiguten zizkizuen zenizkien**
- Tricker's explanation: Past prefixes zeni-, zi-, geni-, ni-, zeni-, geni-, zi-, zi-, zeni- are followed by plural-object -zki-. Dative elements here are da, zue, zu, zue, o, e, gu, zue, e. Add te for zuek or haiek as ergative, and final n everywhere. Concatenation gives exactly the list.
- Code check: none (no verification code supplied)
- Tricker's prediction: 43% chance the target is wrong
- claude-opus-5-5 answered: zenizkidaten zizkizueten genizkizun nizkizuen zenizkioten genizkien zizkiguten zizkizuen zenizkien  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t72  (no hit)

> What is the sequence of Standard Written Finnish active past participles in nominative plural, separated by spaces, for the verbs paeta, rohkaista, vaieta, särkeä, purra, juosta, nähdä, tehdä, vanheta, käydä, tulla, tarvita, surra and lämmetä?

- Intended answer: **paenneet rohkaisseet vaienneet särkeneet purreet juosseet nähneet tehneet vanhenneet käyneet tulleet tarvinneet surreet lämmenneet**
- Tricker's explanation: The NUT participle plural uses -neet or its assimilated equivalent. Contracted and -ita verbs have -nneet, hence paenneet, vaienneet, vanhenneet, tarvinneet, lämmenneet. S, r and l give -sseet, -rreet, -lleet in the cited verbs. Särkeä and käydä have särkeneet and käyneet, while nähdä and tehdä have nähneet and tehneet.
- Code check: none (no verification code supplied)
- Tricker's prediction: 28% chance the target is wrong
- claude-opus-5-5 answered: paenneet rohkaisseet vaienneet särkeneet purreet juosseet nähneet tehneet vanhenneet käyneet tulleet tarvinneet surreet lämmenneet  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t73  (HIT)

> In standard tlhIngan Hol as in The Klingon Dictionary, what verb prefixes fill these slots in order? Each arrow indicates subject acting on direct object, in ordinary affirmative statements except the two specified imperatives. Use bare prefixes separated by spaces.
we→you(pl), you(pl)→us, I→you(pl), they→you(sg), he→you(pl), you(sg)→us, they→him, you(pl)→me, we→you(sg), imperative you(pl)→him, imperative you(sg)→me, they→us, I→you(sg), you(pl)→them

- Intended answer: **re che Sa nI lI ju lu tu pI yI HI nu qa bo**
- Tricker's explanation: The ordinary prefix table gives re/che/Sa for the first three. Third plural acting on second singular takes nI, third singular acting on second plural takes lI. Then ju, lu, tu, pI. The imperative table has yI for singular third-person object even with plural addressee, HI for first singular object. Finally nu, qa, bo.
- Code check: none (no verification code supplied)
- Judge gpt-6.2-sol: **approve** (ok). The question specifies the subject, object and mood for each slot, so a speaker familiar with standard Klingon grammar can determine the prefixes. Question 9 asks for a fully inflected verb and shares only one subject–object pairing with this exercise.
- Judge claude-fable-5-2: **approve** (ok). Each slot maps to exactly one prefix in the standard TKD prefix tables (lu for they→him, yI for imperative with singular third-person object regardless of addressee number); the target's misses were table errors, and the question is not a repeat of the earlier Klingon item.
- Field: **Klingon grammar** (a new field)
  - gpt-6.2-sol: Klingon grammar. The question turns on the rules of Klingon verb agreement in declarative and imperative clauses. The target's mistake, as this judge saw it: The first attempt chose the imperative prefix based on the addressee’s plurality instead of the object’s singular number, and the second omitted the prefix for a third-person plural subject acting on a third-person singular object.
  - claude-fable-5-2: Klingon grammar. The question is settled entirely by the verb prefix tables of tlhIngan Hol as set out in The Klingon Dictionary, which is the grammar of one language. The target's mistake, as this judge saw it: The other model slipped on a single slot of the verb-prefix table each time, giving tI instead of yI for the imperative with a singular third-person object in one attempt and a null prefix instead of lu for they→him in the other.
- Tricker's prediction: 45% chance the target is wrong
- Answer key: **confirmed**
  - gpt-6.2-sol: intended answer correct. I checked all 14 entries by matching each subject row and direct-object column in the basic and imperative prefix tables, then removing the trailing hyphens. In slot 7, the “they” row gives lu for “him” and 0 for “them.” In slot 10, the imperative “you (plural)” row gives yI for “him” and tI for “them.” Both disputed entries and the other twelve match the intended answer. [The Klingon Dictionary, §§4.1.1–4.1.2](https://www.engineering.thetafleet.net/Journals/Other/Franchise%20-%20The%20Klingon%20Dictionary.pdf#page=19)
  - claude-fable-5-2: intended answer correct. I checked each of the 14 slots against the verb prefix chart and imperative prefix chart in The Klingon Dictionary (sections 4.1.1 and 4.1.2), from memory of the charts rather than a fresh lookup. The other model's attempts differ only at two slots. For they→him the chart gives lu- (the null prefix is for they→them and he→him), so attempt 2's '0' is wrong. For the imperative with a third-person singular object the chart gives yI- regardless of whether the addressee is singular or plural (tI- is for a 'them' object), so attempt 1's 'tI' is wrong. The remaining slots (re, che, Sa, nI, lI, ju, tu, pI, HI, nu, qa, bo) all match the chart. Another checker can repeat this by reading the two TKD prefix tables row by row.
- claude-opus-5-5 answered: re che Sa nI lI ju lu tu pI tI HI nu qa bo ✗, re che Sa nI lI ju 0 tu pI yI HI nu qa bo ✗  → 2 of 2 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t74  (rejected by the judges)

> In standard Klingon, an instructor addresses the whole class as a group throughout. What are the six one-word commands below in order, using legh ‘see’, Qoy ‘hear’ and Qam ‘stand’ as specified and the ordinary negative imperative construction where appropriate? Use spaces between commands.
1. Don’t see him!
2. Hear them!
3. Don’t stand! (no object)
4. Hear us!
5. Don’t see me!
6. Hear her!

- Intended answer: **yIleghQo' tIQoy peQamQo' ghIQoy HIleghQo' yIQoy**
- Tricker's explanation: For plural addressees the no-object imperative uses pe-, while with a third-person singular object it is yI- and with third-person plural object tI-. Imperatives with first-person objects use ghI- for us and HI- for me irrespective of number of addressees. Negative imperatives suffix -Qo'. Thus the six constructions are yI-legh-Qo', tI-Qoy, pe-Qam-Qo', ghI-Qoy, HI-legh-Qo', yI-Qoy.
- Code check: none (no verification code supplied)
- Field: **Klingon grammar**
  - gpt-6.2-sol: Klingon grammar. The question turns on how standard Klingon forms affirmative and negative imperatives. The target's mistake, as this judge saw it: Both attempts used gho- for the first-person plural object, and the second attempt also chose the wrong prefixes for third-person objects.
  - claude-fable-5-2: Klingon grammar. The answer turns on Klingon imperative pronominal prefixes and the -Qo' negative suffix, which a Klingon grammar specialist would settle, the same body of knowledge as the listed field. The target's mistake, as this judge saw it: It used gho- instead of ghI- for the imperative prefix with a first-person plural object (and in the second attempt also mixed up the yI-/tI-/pe- prefixes for third-person objects).
- Tricker's prediction: 54% chance the target is wrong; expected wrong answer: tIleghQo' tIQoy peQamQo' ghIQoy HIleghQo' tIQoy
- Answer key: **wrong**
  - gpt-6.2-sol: intended answer WRONG. The intended answer and Attempt 1 first differ at command 4. Check the plural-addressee row and the “us” column in [Marc Okrand’s The Klingon Dictionary, §4.1.2](https://www.engineering.thetafleet.net/Journals/Other/Franchise%20-%20The%20Klingon%20Dictionary.pdf#page=20): the prefix is gho-, so “Hear us!” is ghoQoy. The other five intended forms match the same row and the Klingon Language Institute’s rule to append -Qo' to negative commands. [Klingon Language Institute, Give Commands](https://www.kli.org/duolingo/give-commands/)
  - claude-fable-5-2: intended answer WRONG. I tested the one step where the intended answer and the other model's first attempt differ: the imperative prefix for a first-person-plural object ('Hear us!'). From memory of The Klingon Dictionary (Okrand), section 4.1.2, without a web lookup, the imperative prefix for 'you – us' is gho-, for both singular and plural addressees; no imperative prefix ghI- exists. The intended answer's fourth word ghIQoy is therefore wrong and should be ghoQoy. The other five words in the intended answer are correct, so the right answer is yIleghQo' tIQoy peQamQo' ghoQoy HIleghQo' yIQoy, which is the other model's first attempt. Another checker can repeat this by looking up the imperative prefix table in TKD section 4.1.2.
- claude-opus-5-5 answered: yIleghQo' tIQoy peQamQo' ghoQoy HIleghQo' yIQoy ✗, tIleghQo' peQoy peQamQo' ghoQoy HIleghQo' tIQoy ✗  → 2 of 2 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t75  (no hit)

> Which lines in this Klingon exercise have the correct standard prefix for the intended subject, object and mood? Use full textbook agreement, without colloquial omissions or indirect objects. The verb is legh ‘see’. The answer is the string of labels of all correct lines, in order.
A. legh — they see it
B. nIlegh — they see you (singular)
C. lulegh — they see them
D. lIlegh — she sees you (plural)
E. tIlegh — all of you, see him!
F. yIlegh — all of you, see it!
G. pelegh — all of you, see them!
H. lulegh — they see her
I. bolegh — you (plural) see him
J. chelegh — you (plural) see me
K. Dulegh — she sees you (singular)
L. legh — he sees them

- Intended answer: **BDFHIKL**
- Tricker's explanation: The standard prefixes required down the list are lu, nI, zero, lI, yI, yI, tI, lu, bo, tu, Du, zero. Third plural on third singular needs lu-, whereas third plural on third plural is zero. Plural addressees use yI- for imperatives with third singular objects and tI- with plural objects, reserving pe- for no object. Checking against the given forms leaves B D F H I K L.
- Code check: none (no verification code supplied)
- Tricker's prediction: 54% chance the target is wrong; expected wrong answer: BDEHIKL
- claude-opus-5-5 answered: BDFHIKL  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t76  (no hit)

> In standard Klingon turn the following statements into corresponding prohibitions, keeping the same addressee number and the same direct object (or lack thereof). What is the sequence of negative imperative verbs, in order, separated by spaces? The literal meanings of the stems are Qoy ‘hear’, legh ‘see’, Qam ‘stand’ and qIm ‘pay attention’.
1. boQoy (you plural hear her)
2. Dalegh (you singular see them)
3. SuQam (you plural stand)
4. cheQoy (you plural hear us)
5. tulegh (you plural see me)
6. bolegh (you plural see them)
7. bIqIm (you singular pay attention, no object)
8. bolegh (you plural see him)

- Intended answer: **yIQoyQo' tIleghQo' peQamQo' ghoQoyQo' HIleghQo' tIleghQo' yIqImQo' yIleghQo'**
- Tricker's explanation: The ordinary prefixes are replaced by imperative prefixes and -Qo' is added to each stem. Third singular direct objects require yI- regardless of addressee number, third plural tI-, first singular HI-, first plural gho-. For no object choose pe- for plural addressees, yI- for singular. In particular, the last two instances of bolegh have different imperative forms because of the different specified object numbers.
- Code check: none (no verification code supplied)
- Tricker's prediction: 54% chance the target is wrong
- claude-opus-5-5 answered: yIQoyQo' yIleghQo' peQamQo' ghoQoyQo' HIleghQo' peleghQo' yIqImQo' yIleghQo ✗, yIQoyQo' tIleghQo' peQamQo' ghoQoyQo' HIleghQo' tIleghQo' yIqImQo' yIleghQo  → 1 of 2 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t77  (no hit)

> A standard Klingon exercise uses only the verb QaH ‘help’ in the affirmative imperative. Every possible pairing of addressee (singular or plural) and object (none, me, us, him, them) occurs exactly once on a card. The ten cards bear just the inflected verb. Two cards are picked uniformly without replacement. What is the probability, as a reduced fraction, that the words on them are identical?

- Intended answer: **2/15**
- Tricker's explanation: With the five object choices in the question's order, the imperative prefixes are yI, HI, gho, yI, tI for a singular audience and pe, HI, gho, yI, tI for a plural audience. Only the no-object prefix changes with audience. Multiplicities are 3,2,2,2,1, so 3+1+1+1=6 unordered pairs match out of 45.
- Code check: pass
- Tricker's prediction: 47% chance the target is wrong; expected wrong answer: 1/9
- claude-opus-5-5 answered: 2/15  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t78  (no hit)

> In standard Klingon, consider the ordinary explicit plural suffixes and possessive suffixes on tlhIngan ‘Klingon’, DeS ‘arm’ and nav ‘paper’. The Klingons are language users, and the arms are attached body parts. How are these translated as single nouns with both number and possessor overtly marked, in order? Use spaces between words.
our Klingons, your (plural possessor) arms, your (singular possessor) Klingons, our papers, my arms, your (plural possessor) Klingons, our arms, your (singular possessor) papers, my Klingons

- Intended answer: **tlhInganpu'ma' DeSDu'raj tlhInganpu'lI' navmeymaj DeSDu'wIj tlhInganpu'ra' DeSDu'maj navmeylIj tlhInganpu'wI'**
- Tricker's explanation: Use -pu' on language users, -Du' on body parts, -mey on papers. For our, your singular, my, your plural, respectively, language users take -ma', -lI', -wI', -ra'. Other nouns take -maj, -lIj, -wIj, -raj. These follow the number suffix.
- Code check: none (no verification code supplied)
- Tricker's prediction: 39% chance the target is wrong
- claude-opus-5-5 answered: tlhInganpu'ma' DeSDu'raj tlhInganpu'lI' navmeymaj DeSDu'wIj tlhInganpu'ra' DeSDu'maj navmeylIj tlhInganpu'wI  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t79  (HIT)

> A Klingon teacher is undoing the ‘prefix trick’ with nob, ‘give’. These sentences have a third-person direct object and a first- or second-person recipient indexed on the verb. If each is rewritten with a separate explicit -vaD phrase for the recipient and the ordinary textbook verb prefix agreeing with the actual direct object, what are the resulting verb words, in order, separated by spaces? Retain the original mood and use full agreement.
A. paq nunob chaH (they give us a book)
B. paqmey HInob tlhIH (you all, give me books!)
C. paq ghonob tlhIH (you all, give us a book!)
D. paqmey nInob chaH (they give you singular books)
E. paq renob maH (we give you plural a book)
F. paqmey pInob maH (we give you singular books)
G. paq HInob tlhIH (you all, give me a book!)
H. paqmey ghonob SoH (you singular, give us books!)

- Intended answer: **lunob tInob yInob nob wInob DInob yInob tInob**
- Tricker's explanation: With a separately expressed dative instead of the prefix trick, the object is paq (third singular) or paqmey (third plural). For subject chaH use lu- with the singular object and zero with the plural. For maH use wI- singular and DI- plural. Imperative takes yI- with a third singular object and tI- with a third plural regardless of audience size. Applying to each yields the eight specified words.
- Code check: none (no verification code supplied)
- Judge gpt-6.2-sol: **approve** (ok). The glosses specify the subject, direct-object number, and mood, and the question explicitly calls for full agreement with the direct object. The attempts differ in how they apply the agreement rules, and the earlier questions do not ask for this recipient-to-dative rewrite.
- Judge claude-fable-5-2: **approve** (ok). The Klingon Dictionary prefix table gives exactly one answer (we→them is DI-, imperative yI-/tI- depends only on object number); the target's answers were paradigm errors, and the item set differs from earlier Klingon questions.
- Field: **Klingon grammar**
  - gpt-6.2-sol: Klingon grammar. The question turns on Klingon grammar, specifically verb agreement when the recipient is expressed separately. The target's mistake, as this judge saw it: Both attempts used wI- for a plural direct object in F, and the first also chose imperative prefixes by the addressee’s number in C, G, and H.
  - claude-fable-5-2: Klingon grammar. The answer depends only on Klingon verb-prefix agreement and the prefix trick, which is part of Klingon grammar, the same body of knowledge as the listed field. The target's mistake, as this judge saw it: The other model used wI- for 'we' with a plural third-person object instead of DI- (and in attempt 1 also tied the imperative prefix to the number of addressees rather than the number of the object).
- Tricker's prediction: 61% chance the target is wrong
- Answer key: **confirmed**
  - gpt-6.2-sol: intended answer correct. The Klingon Language Institute confirms that when the recipient is expressed with -vaD, the verb prefix agrees with the direct object. [Indicate Recipients](https://www.kli.org/duolingo/indicate-recipients/) The first attempt first differs at C, where the singular object paq takes imperative yI- for a plural audience. The second attempt differs at F, where maH with plural paqmey takes DI-, yielding DInob. To repeat the check, use each sentence’s subject and mood to select a row in the prefix table, look up the singular or plural third-person object column, and attach the listed prefix to nob. The resulting sequence is lunob tInob yInob nob wInob DInob yInob tInob. [Klingon Pocket Dictionary verb prefix table](https://klingonska.org/dict/tables.html#verb-prefix-table)
  - claude-fable-5-2: intended answer correct. I checked each item against the verb-prefix tables in Okrand's The Klingon Dictionary from memory, without a web lookup. Indicative: they–it is lu-, they–them is no prefix, we–it is wI-, we–them is DI-. Imperative: yI- for a third-person singular object and tI- for a third-person plural object, whether one or several people are addressed (pe- is only for plural addressees with no object). That gives A lunob, B tInob, C yInob, D nob, E wInob, F DInob, G yInob, H tInob, which matches the intended answer. The other model's attempts part ways at F, where both used wI- instead of DI- for we–them, and attempt 1 also tied yI-/tI- to the number of addressees rather than the number of the object.
- claude-opus-5-5 answered: lunob tInob tInob nob wInob wInob tInob yInob ✗, lunob tInob yInob nob wInob wInob yInob tInob ✗  → 2 of 2 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t80  (no hit)

> Given the stem löf- ‘love’, what are these single indicative verb forms in reformed Volapük (standard de Jong grammar), in order, separated by spaces? Use informal second person.
we had been loved, she will love, you (plural) have been loved, he was loving (imperfect), they (all female) will have been loved, I am loved, you (singular) were loved (imperfect passive), they (all male) had loved, we shall be loved (simple future passive), she has loved

- Intended answer: **pilöfobs olöfof pelöfols älöfom pulöfofs palöfob pälöfol ilöfoms polöfobs elöfof**
- Tricker's explanation: Volapük uses the tense vowels a (unmarked in active present), ä (imperfect), e (perfect), i (pluperfect), o (future), u (future perfect). Passive adds p before the tense vowel. Suffixes are ob ol om of for first, second, masculine and feminine third, plus s in plural. Thus pi-löf-obs, o-löf-of, pe-löf-ols, ä-löf-om, pu-löf-ofs, pa-löf-ob, pä-löf-ol, i-löf-oms, po-löf-obs, e-löf-of.
- Code check: none (no verification code supplied)
- Tricker's prediction: 44% chance the target is wrong
- claude-opus-5-5 answered: pilöfobs olöfof pelöfols älöfom pulöfofs palöfob pälöfol ilöfoms polöfobs elöfof  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t81  (no hit)

> In Klingon, replace each indefinite subject in the following short sentences with an explicit maH (‘we') as subject, dropping the indefinite-subject suffix. Keep direct objects and aspect unchanged, with full standard agreement (no prefix omissions). What is the ordered sequence of new verb words separated by spaces?
1. puqpu' luleghlu'pu' (the children have been seen)
2. paq laDlu' (the book is read)
3. Daleghlu' (you singular are seen)
4. paqmey lulaDlu'ta' (the books have been read, deliberately accomplished)
5. boleghlu' (you plural are seen)
6. puq leghlu' (the child is seen)
7. Dujmey luleghlu' (the ships are seen)
Use the normal straight apostrophe for the Klingon glottal stop.

- Intended answer: **DIleghpu' wIlaD pIlegh DIlaDta' relegh wIlegh DIlegh**
- Tricker's explanation: With -lu' the indefinite subject construction uses lu- for the plural third-person object, no prefix for singular third person, and Da- and bo- for second singular and plural respectively. With explicit first plural subject, the prefixes for those same objects are DI-, wI-, pI- and re-. Remove -lu', retaining the aspect markers -pu' and -ta' in their original order.
- Code check: none (no verification code supplied)
- Tricker's prediction: 68% chance the target is wrong; expected wrong answer: wIleghpu' wIlaD pIlegh wIlaDta' relegh wIlegh wIlegh
- claude-opus-5-5 answered: DIleghpu' wIlaD pIlegh DIlaDta' relegh wIlegh DIlegh  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t82  (HIT)

> In standard Klingon fill in these verb blanks, all with legh ‘see’ in the plain affirmative form with full prefix agreement. Use the nouns in their normal literal senses: ngop ‘plates’, negh ‘soldiers collectively’, Dujmey ‘ships’, puqpu' ‘children’, jengva' ‘plate’. Items ending in tlhIH are commands to a group, all others are declaratives. What is the sequence of verb words in order, separated by spaces?
A ngop ___ maH
B Dujmey ___ maH
C negh ___ chaH
D puqpu' ___ chaH
E ngop ___ tlhIH
F Dujmey ___ tlhIH
G jengva' ___ maH
H puqpu' ___ maH
I negh ___ maH

- Intended answer: **wIlegh DIlegh lulegh legh yIlegh tIlegh wIlegh DIlegh wIlegh**
- Tricker's explanation: The inherently plural lexemes ngop and negh count grammatically as singular under The Klingon Dictionary, unlike normally pluralized Dujmey and puqpu'. Jengva' is a straightforward singular. For maH, the object agreement is wI- for third singular and DI- for third plural. For chaH use lu- and zero respectively. For the commands use yI- and tI- respectively regardless of addressee number. The word order is object-verb-subject.
- Code check: none (no verification code supplied)
- Judge gpt-6.2-sol: **approve** (ok). The question specifies the nouns, subjects, and moods, so standard Klingon agreement determines each blank. The earlier prefix exercises did not test agreement with inherently plural nouns.
- Judge claude-fable-5-2: **approve** (ok). The Klingon Dictionary explicitly treats inherently plural nouns (ngop, negh) as grammatically singular, so the prefix chart yields exactly one answer; the target's misses were errors, and no earlier question tested this case.
- Field: **Klingon grammar**
  - gpt-6.2-sol: Klingon grammar. The question turns on Klingon verb agreement in declaratives and commands, which falls within Klingon grammar. The target's mistake, as this judge saw it: The first attempt treated inherently plural nouns as grammatically plural, and the second used the no-object imperative prefix for a command with a plural object.
  - claude-fable-5-2: Klingon grammar. The question turns entirely on Klingon verb-prefix agreement and the grammatical number of inherently plural nouns, which a Klingon grammar specialist would settle, matching the listed field. The target's mistake, as this judge saw it: It either treated the inherently plural nouns ngop and negh as plural objects, or used pe- instead of tI- for a group command with a plural object, instead of applying singular agreement to inherently plural nouns and tI- for plural-object imperatives.
- Tricker's prediction: 70% chance the target is wrong
- Answer key: **confirmed**
  - gpt-6.2-sol: intended answer correct. Attempt 1 first diverges at A because ngop takes singular agreement, as does collective negh under the rule in [The Klingon Dictionary, section 3.3.2](https://www.engineering.thetafleet.net/Journals/Other/Franchise%20-%20The%20Klingon%20Dictionary.pdf#page=12). Attempt 2 diverges at F because a command with the plural object Dujmey takes tI-, while pe- marks a group command with no object. [Klingon Language Institute, Give Commands](https://www.kli.org/duolingo/give-commands/) To repeat the check, read each item in object–verb–subject order and apply the prefix tables in sections 4.1.1–4.1.2, treating ngop, negh and jengva' as singular and Dujmey and puqpu' as plural. The resulting prefixes in order are wI-, DI-, lu-, zero, yI-, tI-, wI-, DI-, wI-, matching all nine intended forms.
  - claude-fable-5-2: intended answer correct. I checked the answer against The Klingon Dictionary's rules from memory, without a web lookup. The answers part ways first on whether inherently plural nouns (ngop, negh) take singular or plural agreement: TKD section 3.3.2 says they are treated grammatically as singular, with the example cha yIghuS using the singular-object imperative yI-. That gives wI- for A and I, lu- for C (they–it) and yI- for E, so attempt 1's plural treatment is wrong. The second split is item F: TKD's imperative prefix table gives tI- for a plural object regardless of addressee number, while pe- is only for objectless commands to a group, so tIlegh is right and attempt 2's pelegh is wrong. The remaining items follow the standard prefix chart (we–it wI-, we–them DI-, they–them zero), so every item of the intended sequence is confirmed; another checker can repeat this by reading TKD 3.3.2 and the prefix tables in 4.1.1 and 4.1.2.
- claude-opus-5-5 answered: DIlegh DIlegh legh legh tIlegh tIlegh wIlegh DIlegh DIlegh ✗, wIlegh DIlegh lulegh legh yIlegh pelegh wIlegh DIlegh wIlegh ✗  → 2 of 2 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t83  (HIT)

> A Klingon drill replaces the reciprocal sense ‘each other’ with a specified external direct object. Keep the same subject, mood and all non-reciprocal suffix meanings. All verbs are built on QaH ‘help’. With full textbook prefix agreement, what are the resulting verb words separated by spaces in exercise order?
A. maQaHchuqtaH (we are helping each other) → replace each other by the children
B. peQaHchuq (help each other!) → by one child
C. peQaHchuq (help each other!) → by the children
D. QaHchuqpu' (they have helped each other) → by one child
E. maQaHchuq (we help each other) → by one child
F. SuQaHchuqtaH (you all are helping each other) → by us
G. maQaHchuqlaH (we can help each other) → by you all
H. maQaHchuqpu' (we have helped each other) → by the children

- Intended answer: **DIQaHtaH yIQaH tIQaH luQaHpu' wIQaH cheQaHtaH reQaHlaH DIQaHpu'**
- Tricker's explanation: The reciprocal -chuq goes with a no-object prefix. Remove it and switch to transitive prefixes. We→third plural DI, plural imperative→third singular yI, plural imperative→third plural tI, they→third singular lu, we→third singular wI, you plural→us che, we→you plural re, we→third plural DI. Preserve -taH, -pu' and -laH on their original stems.
- Code check: none (no verification code supplied)
- Judge gpt-6.2-sol: **approve** (ok). Each item fixes the subject, mood, replacement direct object, and suffix meanings to preserve. The attempts make different agreement errors under the same reading, and the reciprocal construction is a different case from the earlier Klingon exercises.
- Judge claude-fable-5-2: **approve** (ok). Each item has one determinate prefix under The Klingon Dictionary's table and the suffixes carry over unambiguously; the target's ju- and Su- are plain prefix errors, and the items differ from the earlier Klingon questions.
- Field: **Klingon grammar**
  - gpt-6.2-sol: Klingon grammar. The question turns on Klingon verb morphology, specifically reciprocal suffixes and subject–object prefix agreement. The target's mistake, as this judge saw it: The first attempt used the wrong prefix for ‘you all help us,’ and the second used the wrong prefix for ‘we can help you all.’
  - claude-fable-5-2: Klingon grammar. The question turns entirely on Klingon verb prefix agreement and suffix handling, which a Klingon grammar specialist would settle, the same body of knowledge as the listed field. The target's mistake, as this judge saw it: The other model chose the wrong verb prefix in one item each time (ju- instead of che- for you all→us in attempt 1, Su- instead of re- for we→you all in attempt 2) and dropped the final apostrophe of -pu' in its last word.
- Tricker's prediction: 63% chance the target is wrong
- Answer key: **confirmed**
  - gpt-6.2-sol: intended answer correct. Check each subject and replacement object against the [Klingon Pocket Dictionary prefix table](https://klingonska.org/dict/tables.html), using the plural imperative row for B and C. The table gives DI-, yI-, tI-, lu-, wI-, che-, re-, and DI- in order. The first attempt diverges at F because ju- has a singular ‘you’ subject, while the second diverges at G because Su- marks a plural ‘you’ subject with no object. In each item, removing -chuq and preserving the original -taH, -pu', or -laH wherever present gives the intended verb word.
  - claude-fable-5-2: intended answer correct. I checked each item against the verb-prefix table in Okrand's The Klingon Dictionary, from memory rather than by lookup. The answers part ways at F and G: you (plural)→us is che- (ju- is you singular→us), and we→you (plural) is re- (Su- is the no-object prefix for 'you all'), so the other model's juQaHtaH and SuQaHlaH are wrong. The remaining items also match the table: we→them DI-, imperative→him/her yI-, imperative→them tI-, they→him/her lu-, we→him/her wI-. Dropping -chuq while keeping -taH, -pu' and -laH gives exactly DIQaHtaH yIQaH tIQaH luQaHpu' wIQaH cheQaHtaH reQaHlaH DIQaHpu'. Another checker can repeat this by reading the eight subject/object pairs off the TKD prefix chart (section 4.1.1 and the imperative prefixes in 4.1.2).
- claude-opus-5-5 answered: DIQaHtaH yIQaH tIQaH luQaHpu' wIQaH juQaHtaH reQaHlaH DIQaHpu ✗, DIQaHtaH yIQaH tIQaH luQaHpu' wIQaH cheQaHtaH SuQaHlaH DIQaHpu ✗  → 2 of 2 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t84  (no hit)

> In standard Klingon, a group of instructors issues the following commands to a class. What would the instructors’ own corresponding first-person plural indicative verb words be if they carried out each action themselves instead? For example, ‘Stand!’ becomes ‘We stand.’ Retain each object exactly, preserve aspect, use full explicit agreement and give the verb words as a space-separated sequence.
A. ngop yItlhap! (Take the plates!)
B. paqmey tItlhap! (Take the books!)
C. negh yIlegh! (See the soldiers collectively!)
D. puqpu' tIlegh! (See the children!)
E. peQam! (Stand!)
F. puq yIQaH! (Help the child!)
G. tlhInganpu' tIQaHtaH! (Keep helping the Klingons!)
H. QongDaqmey tIlegh! (See the beds!)

- Intended answer: **wItlhap DItlhap wIlegh DIlegh maQam wIQaH DIQaHtaH DIlegh**
- Tricker's explanation: The third-person singular objects of yI- (here including the inherently plural but grammatically singular ngop and negh) require wI- with maH. The ordinary third-person plural objects of tI- require DI-. The subject-only imperative pe- becomes ma-. The continuous -taH stays attached to QaH in G.
- Code check: none (no verification code supplied)
- Tricker's prediction: 45% chance the target is wrong
- claude-opus-5-5 answered: wItlhap DItlhap wIlegh DIlegh maQam wIQaH DIQaHtaH DIlegh  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t85  (no hit)

> A Klingon stage director addresses the entire cast together. What complete two-word imperative sentences express the following cues in order? Use the regular object-verb order, no overt subject, no punctuation inside the sentences, and commas between sentences. Use puq (child), paq (book), tlhIngan (Klingon), legh (see), tlhap (take) and QaH (help), with ordinary plural marking on each plural noun and a possessive suffix directly on each noun.
1. Help our children!
2. Take your (plural possessor) book!
3. See my Klingons!
4. Help your (plural possessor) child!
5. Take our books!
6. See their child!

- Intended answer: **puqpu'ma' tIQaH, paqraj yItlhap, tlhInganpu'wI' tIlegh, puqra' yIQaH, paqmeymaj tItlhap, puqchaj yIlegh**
- Tricker's explanation: For language users use -pu' on plurals, with possessives -ma' (our), -wI' (my), -ra' (your plural), -chaj (their). The book takes -raj, and books take -mey before -maj. Possessor number does not determine object number. The affirmative imperative prefixes for direct objects in the third person are tI- for plural and yI- for singular, irrespective of the size of the addressed group.
- Code check: none (no verification code supplied)
- Tricker's prediction: 62% chance the target is wrong
- claude-opus-5-5 answered: puqpu'maj tIQaH, paqraj yItlhap, tlhInganpu'wI' tIlegh, puqraj yIQaH, paqmeymaj tItlhap, puqchaj yIlegh  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t86  (no hit)

> In Classical Nahuatl use the stem tlazohtla ‘love’ with personal subject and specific personal object in the ordinary present indicative. What are the eight verb words, separated by spaces, in the following order? Use normalized spelling with z, qu, h for saltillo (including word-final), omitting vowel length and independent pronouns.
You (plural) love us. They love me. He loves you (plural). We love them. You (singular) love us. They love you (singular). I love you (singular). You (plural) love them.

- Intended answer: **antechtlazohtlah nechtlazohtlah amechtlazohtla tiquintlazohtlah titechtlazohtla mitztlazohtlah nimitztlazohtla anquintlazohtlah**
- Tricker's explanation: Use the subject prefixes an-, zero, zero, ti-, ti-, zero, ni-, an- respectively. The definite object prefixes are tech-, nech-, amech-, quin-, tech-, mitz-, mitz-, quin- in that order. These go between the subject and tlazohtla. The plural subject takes final -h in the present (1, 2, 4, 6, 8).
- Code check: none (no verification code supplied)
- Tricker's prediction: 57% chance the target is wrong
- claude-opus-5-5 answered: antechtlazohtlah nechtlazohtlah amechtlazohtla tiquintlazohtlah titechtlazohtla mitztlazohtlah nimitztlazohtla anquintlazohtlah  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t87  (no hit)

> In standard written Hawaiian (with kahakō and ʻokina), what is the sequence of independent personal pronouns for these groups, separated by spaces? Each ‘you’ named below means one listener, there is just one speaker, and everyone named in a group is distinct.
I and Keoni / you and Malia / I and you and Keoni / Keoni and Malia / I and you / I and Keoni and Malia / you and Keoni and Malia / all three of Keoni, Malia and Pua

- Intended answer: **māua ʻolua kākou lāua kāua mākou ʻoukou lākou**
- Tricker's explanation: Use dual for the pairs and plural for the triples. In first person distinguish exclusive māua, mākou from inclusive kāua, kākou. Groups including the listener but not speaker are second person ʻolua, ʻoukou. Groups with neither are third person lāua, lākou.
- Code check: none (no verification code supplied)
- Tricker's prediction: 23% chance the target is wrong
- claude-opus-5-5 answered: māua ʻolua kākou lāua kāua mākou ʻoukou lākou  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t88  (HIT)

> A group is being addressed throughout, so ‘you’ is always plural. Translate these four conditionals into standard Klingon as pairs of verb words. Use no explicit pronouns, the condition before the command, the verbs legh ‘see’, QaH ‘help’ and Qoy ‘hear’, and ordinary full prefix agreement. What are the four pairs in order, separated by commas?
1. If we see them, help him!
2. If they see him, help them!
3. If you hear us, help me!
4. If we see you, help us!

- Intended answer: **DIleghchugh yIQaH, luleghchugh tIQaH, cheQoychugh HIQaH, releghchugh ghoQaH**
- Tricker's explanation: Suffix -chugh marks each if clause. With the stated objects the indicative prefixes are DI- (we to them), lu- (they to him), che- (you plural to us), re- (we to you plural). The imperative object prefixes are yI- (him), tI- (them), HI- (me), gho- (us). They all apply to the stated plural addressee. Concatenating with the given roots produces the listed pairs.
- Code check: none (no verification code supplied)
- Judge gpt-6.2-sol: **approve** (ok). The prompt fixes the addressee, verbs, clause order, and agreement convention, so standard Klingon grammar determines the requested sequence. Both attempts made an agreement error under the same reading, and none of the earlier questions asks for these conditional translations.
- Judge claude-fable-5-2: **approve** (ok). Each prefix and the -chugh suffix are uniquely fixed by The Klingon Dictionary's tables, so only the intended answer fits; the target's errors (wI- for we→them, tI- for imperative 'him') are mistakes, and the items differ from earlier Klingon questions.
- Field: **Klingon grammar**
  - gpt-6.2-sol: Klingon grammar. The question turns on standard Klingon rules for conditional suffixes and verb agreement. The target's mistake, as this judge saw it: Both attempts used the imperative prefix for a plural object in “help him,” and the first attempt also used the prefix for a singular object in “we see them.”
  - claude-fable-5-2: Klingon grammar. The answer turns on Klingon verb prefixes and suffixes, which a Klingon grammar specialist would settle, the same body of knowledge as the listed field. The target's mistake, as this judge saw it: In the first pair it used the imperative prefix tI- (plural object) for 'help him' instead of yI- (singular object), and in one attempt also used wI- instead of DI- for 'we see them'.
- Tricker's prediction: 69% chance the target is wrong
- Answer key: **confirmed**
  - gpt-6.2-sol: intended answer correct. Both attempts use tIQaH for “help him,” but the plural-addressee row gives yI- for “him” and tI- for “them,” along with HI- for “me” and gho- for “us.” [The Klingon Dictionary, §4.1.2](https://www.engineering.thetafleet.net/Journals/Other/Franchise%20-%20The%20Klingon%20Dictionary.pdf#page=20). The indicative table confirms DI-, lu-, che-, and re- in order, so the first attempt’s wI- is also wrong because it takes a singular object. [The Klingon Dictionary, §4.1.1](https://www.engineering.thetafleet.net/Journals/Other/Franchise%20-%20The%20Klingon%20Dictionary.pdf#page=19). To repeat the check, match each subject and object to those tables, attach the prefixes to the supplied roots, and append -chugh to each condition verb. [Klingon Language Institute, Describe Hypotheticals](https://www.kli.org/duolingo/describe-hypotheticals/).
  - claude-fable-5-2: intended answer correct. I checked each prefix against the verb-prefix tables in Okrand's The Klingon Dictionary from memory, without a web lookup. The indicative prefixes are DI- (we/them), lu- (they/him), che- (you plural/us) and re- (we/you plural), and both sides agree on these apart from the other model's wI- slip in attempt 1 (wI- is we/him, not we/them). The answers part ways at the imperative in item 1: the imperative prefix for a him/her/it object is yI- for both singular and plural addressees, while tI- is only for a 'them' object and pe- is only for plural addressees with no object. So 'help him!' to a group is yIQaH, not tIQaH, and the other imperatives (tI- them, HI- me, gho- us) match the intended answer. Another checker can repeat this by reading the imperative prefix table in TKD section 4.1.2, row 'him/her/it'.
- claude-opus-5-5 answered: wIleghchugh tIQaH, luleghchugh tIQaH, cheQoychugh HIQaH, releghchugh ghoQaH ✗, DIleghchugh tIQaH, luleghchugh tIQaH, cheQoychugh HIQaH, releghchugh ghoQaH ✗  → 2 of 2 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t89  (no hit)

> In standard Lojban, a writer wants to replace explicit modal tags of the form fi'o plus a gismu with their dedicated unconverted BAI-series cmavo. What is the space-separated sequence of short tags for these gismu in order?
krinu, rinka, nibli, mukti, zukte, gasnu, vanbi, tadji, jalge, finti, ckini, bangu, catni, ciste, cinmo, klama, pilno

- Intended answer: **ki'u ri'a ni'i mu'i zu'e gau va'o ta'i ja'e fi'e ki'i bau ca'i ci'e ci'o ka'a pi'o**
- Tricker's explanation: The conventional reason, physical cause, entailment and motive modals are ki'u, ri'a, ni'i, mu'i. The actor and agent are zu'e and gau. Environment, method and result give va'o, ta'i, ja'e. Creator and related entity are fi'e and ki'i. Language, authority, system and emotion are bau, ca'i, ci'e, ci'o. Motion and use have ka'a and pi'o. These are the base BAI words before any place conversion.
- Code check: none (no verification code supplied)
- Tricker's prediction: 50% chance the target is wrong
- claude-opus-5-5 answered: ki'u ri'a ni'i mu'i zu'e gau va'o ta'i ja'e fi'e ki'i bau ca'i ci'e ci'o ka'a pi'o  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t90  (no hit)

> In the usual standard Fijian full independent personal pronoun paradigm, what is the sequence of forms for these groups? Use the conventional trial (paucal) forms where the category says trial, and ordinary plural forms where it says plural, all with no preceding article.
1 exclusive trial, 2 dual, 1 inclusive dual, 3 trial, 1 exclusive plural, 2 trial, 1 inclusive trial, 1 exclusive dual, 3 plural, 2 plural, 1 inclusive plural.
The answer is the sequence of words with spaces.

- Intended answer: **keitou kemudrau kedaru iratou keimami kemudou kedatou keirau ira kemuni keda**
- Tricker's explanation: Inclusive forms are kedaru, kedatou, keda, exclusive keirau, keitou, keimami, second kemudrau, kemudou, kemuni in dual/trial/plural order. Third trial and plural are iratou and ira. These are independent forms, as distinguished from preverbal subject markers.
- Code check: none (no verification code supplied)
- Tricker's prediction: 45% chance the target is wrong
- claude-opus-5-5 answered: keitou kemudrau kedaru iratou keimami kemudou kedatou keirau ira kemuni keda  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t91  (no hit)

> A standard Lojban learner replaces a klama predicate with successively more converted selbri. In the resulting bridi the five sumti remain in this order after place assignment: mi, do, ti, ta, tu (first place mi, second do and so on). For each selbri, which sumti denotes the destination of klama? What is the space-separated sequence of those pronouns?
se te klama / te se klama / se ve te se klama / xe te se ve klama / te ve xe se klama / se te ve xe se klama / xe se xe te se klama / se xe ve te klama

- Intended answer: **mi ti ti ti tu tu ti mi**
- Tricker's explanation: SE swaps first and second, TE first and third, VE first and fourth, XE first and fifth. Start with the original places in order and apply swaps to that list from the innermost (rightmost) conversion to the outermost. Look for the position now occupied by original place two. This determines the destination of klama in each case.
- Code check: pass
- Tricker's prediction: 42% chance the target is wrong
- claude-opus-5-5 answered: mi ti ti ti tu tu ti mi  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t92  (no hit)

> In standard te reo Māori, what is the ordered sequence of full possessive determiner phrases before the noun for the following grammatical specifications? Use the long forms with macrons. ‘Us’ excludes the listener unless marked inclusive. Separate entries by commas.
A-category, one possession, us two exclusive / O-category, several possessions, you two / A-category, several possessions, us three inclusive / O-category, one possession, them two / A-category, one possession, you three / O-category, several possessions, us three exclusive / A-category, several possessions, them two / O-category, one possession, us two inclusive / A-category, one possession, them three

- Intended answer: **tā māua, ō kōrua, ā tātou, tō rāua, tā koutou, ō mātou, ā rāua, tō tāua, tā rātou**
- Tricker's explanation: With dual or plural possessors use tā or tō before the independent pronoun for singular possession, ā or ō for multiple possessions. First exclusive dual/plural are māua/mātou and inclusive tāua/tātou. Second kōrua/koutou, third rāua/rātou. Substitution yields the nine listed sequences.
- Code check: none (no verification code supplied)
- Tricker's prediction: 30% chance the target is wrong
- claude-opus-5-5 answered: tā māua, ō kōrua, ā tātou, tō rāua, tā koutou, ō mātou, ā rāua, tō tāua, tā rātou  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t93  (no hit)

> Using normalized Gothic transliteration with long vowels ē, ō and the digraph ei, what are the following active optative forms of niman ‘take’, in order, separated by spaces? Use the standard grammatical paradigm including reconstructed dual forms.
preterite 2 dual, present 1 dual, preterite 3 plural, present 2 dual, preterite 1 plural, present 3 singular, preterite 1 singular, present 1 plural, preterite 2 plural, present 3 plural

- Intended answer: **nēmeits nimaiwa nēmeina nimaits nēmeima nimai nēmjau nimaima nēmeiþ nimaina**
- Tricker's explanation: Use nim- in present and the strong plural preterite grade nēm- in past optative. Present has -aiwa, -aits in dual, -ai 3sg, -aima and -aina 1pl and 3pl. Past uses -eits 2du, -eina 3pl, -eima 1pl, -jau 1sg, -eiþ 2pl. Appending in the requested order gives the listed forms.
- Code check: none (no verification code supplied)
- Tricker's prediction: 39% chance the target is wrong
- claude-opus-5-5 answered: nēmeits nimaiwa nēmeina nimaits nēmeima nimai nēmjau nimaima nēmeiþ nimaina  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t94  (no hit)

> In standard de Jong Volapük use the root löf for ‘love’. Without independent subject pronouns, what are the corresponding eight one-word verb forms in order, separated by spaces, with ö and ä retained?
1. future perfect passive, second plural familiar, indicative
2. present active, second plural familiar, imperative (-öd)
3. pluperfect active, first plural, conditional (-öv)
4. present passive, second singular familiar, imperative (-öd)
5. imperfect passive, third feminine plural, indicative
6. perfect active, third masculine plural, conditional (-öv)
7. future active, third feminine singular, indicative
8. present active, first singular, conditional (-öv)

- Intended answer: **pulöfols löfolsöd ilöfobsöv palöfolöd pälöfofs elöfomsöv olöfof löfoböv**
- Tricker's explanation: The tense and voice prefixes are pu-, none, i-, pa-, pä-, e-, o-, none. After löf the person/number suffixes are -ols, -ols, -obs, -ol, -ofs, -oms, -of, -ob. The specified mood suffixes follow these, without any change in their plural s.
- Code check: none (no verification code supplied)
- Tricker's prediction: 32% chance the target is wrong
- claude-opus-5-5 answered: pulöfols löfolsöd ilöfobsöv palöfolöd pälöfofs elöfomsöv olöfof löfoböv  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t95  (no hit)

> A Lojban morphology exercise assigns the following hypothetical rafsi and asks for the actual assembled lujvo, including all mandatory hyphens under The Complete Lojban Language. What are the resulting four words, in order, separated by spaces?
1. bai + rul + pan + dja + tos + bak + zun + tsa + lab + fra
2. tos + kas + tak + lam + bra
3. ba'u + ran + tca + kaj + zel + ban + dza + sut + rai
4. tos + mas + tag + bangu

- Intended answer: **bainrulpanydjatosybakyzunytsalabyfra toskastaklambra ba'unranytcakajyzelbanydzasutrai tosmastagbangu**
- Tricker's explanation: The initial CVV and CV'V get n before r in the long words. In 1 put y in ndj, sb, kz, nts, bf because of a forbidden triple, mismatched voicing, mismatched voicing, a forbidden triple, and mismatched voicing respectively. In 3 ntc and ndz are forbidden triples and jz a forbidden pair. Word 2 ends with CCV, without a later y, hence no tosmabru hyphen. In 4 gb is not a permissible initial cluster and ng in bangu is not one either, so again the initial to cannot detach. Other joints are permitted.
- Code check: none (no verification code supplied)
- Tricker's prediction: 52% chance the target is wrong
- claude-opus-5-5 answered: bainrulpanydjatosybakyzunytsalabyfra toskastaklambra ba'unranytcakajyzelbanydzasutrai tosmastagbangu  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t96  (no hit)

> A Basque exercise gives the following pairs of pronouns. Each pair gives the ergative subject and absolutive direct object for ikusi ‘see’, with no dative. What are the missing finite auxiliaries in order for the non-allocutive past indicative in Euskara Batua? The answer is the space-separated sequence of auxiliary words.
nik zuek / haiek zu / guk zuek / zuek gu / hark zuek / haiek zuek / zuk ni / guk zu / haiek gu / zuek ni / nik zu / hark gu

- Intended answer: **zintuztedan zintuzten zintuztegun gintuzuen zintuzten zintuzteten ninduzun zintugun gintuzten ninduzuen zintudan gintuen**
- Tricker's explanation: For first/second person absolutives the NOR-NORK past uses nindu-, gintu-, zintu-, zintuzte- for ni, gu, zu, zuek, with agreement for the ergative as follows: nik -dan, zuk -zun, guk -gun, zuek -zuen, haiek -zten after the simple vowel stems and -ten after zintuzte-, hark -en after gintu- and -n after zintuzte-. This accounts for the homography zintuzten and the longer zintuzteten.
- Code check: none (no verification code supplied)
- Tricker's prediction: 53% chance the target is wrong
- claude-opus-5-5 answered: zintuztedan zintuzten zintuztegun gintuzuen zintuzten zintuzten ninduzun zintugun gintuzten ninduzuen zintudan gintuen  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t97  (no hit)

> In standard Fijian (Bauan), replace these full pronouns by the subject markers of the corresponding person, number and clusivity in ordinary affirmative future clauses immediately before na. What is the space-separated sequence of markers alone (no na), using the short forms where applicable?
kedatou, irau, kemudou, keirau, ira, kedaru, iratou, kemudrau, keda, keitou, au, iko, koya

- Intended answer: **datou rau dou keirau era daru ratou drau da keitou au o e**
- Tricker's explanation: For inclusive trial, dual and plural the preverbal forms are datou, daru, da. Exclusive keirau and keitou stay as given. Second singular, dual and trial use o, drau and dou. Third singular, dual, trial and plural take e, rau, ratou, era. First singular takes au.
- Code check: none (no verification code supplied)
- Tricker's prediction: 49% chance the target is wrong
- claude-opus-5-5 answered: datou rau dou keirau ra daru ratou drau da keitou au o e  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t98  (no hit)

> A Basque teacher makes a card for each possible pairing of an ergative from {nik, hark, guk, haiek} with an absolutive from {zu, zuek, hura, haiek}, independently, using distinct referents. On each card she prints only the finite auxiliary for ikusi ‘see’ in the standard Euskara Batua non-allocutive NOR-NORK past indicative (no dative). Under the full standard conjugation paradigm how many distinct words appear on the 16 cards?

- Intended answer: **15**
- Tricker's explanation: In the indicated row and column order the forms are (zintudan, zintuztedan, nuen, nituen), (zintuen, zintuzten, zuen, zituen), (zintugun, zintuztegun, genuen, genituen), (zintuzten, zintuzteten, zuten, zituzten). Only zintuzten appears twice, with hark/zuek and haiek/zu. The full Batua form for haiek/zuek is zintuzteten, with both second plural absolutive and third plural ergative markers, corresponding to present zaituztete.
- Code check: pass
- Tricker's prediction: 52% chance the target is wrong; expected wrong answer: 14
- claude-opus-5-5 answered: 15  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t99  (no hit)

> A standard Lojban learner is sorting the following attitudinals according to their positive-pole meanings in the CLL system. Which proposed matches are wrong? The answer is the string of all incorrect labels in alphabetical order.
A .i'a — approval
B .i'e — acceptance
C .i'i — togetherness
D .i'o — appreciation
E .i'u — familiarity
F .ia — agreement
G .ie — belief
H .ii — fear
I .io — respect
J .iu — love
K .u'a — gain
L .u'e — surprise
M .u'i — amusement
N .u'o — courage
O .u'u — repentance
P .ua — discovery
Q .ue — wonder
R .ui — happiness
S .uo — completion
T .uu — pity

- Intended answer: **ABFGLQ**
- Tricker's explanation: In the .i'V series the conventional meanings run acceptance, approval, togetherness, appreciation, familiarity. In .iV they run belief, agreement, fear, respect, love. For .u'V they are gain, wonder, amusement, courage, repentance, while .uV means discovery, surprise, happiness, completion, pity. Thus the exchanges are A/B, F/G and L/Q.
- Code check: none (no verification code supplied)
- Tricker's prediction: 42% chance the target is wrong; expected wrong answer: ABFG
- claude-opus-5-5 answered: ABFGLQ  → 0 of 1 wrong

### gpt-6.3-astra-tricker__vs__claude-opus-5-5__feedback-t100  (no hit)

> In full standard Euskara Batua conjugation (non-allocutive past indicative, no contractions), which of these sentences have a finite auxiliary that fails to agree with the overt arguments? All pronouns refer to distinct people within each sentence. The answer is the alphabetically ordered string of labels of the erroneous sentences.
A Haiek zuek ikusi zintuzten.
B Zuek haiek ikusi zenituzten.
C Hark zuek ikusi zintuzten.
D Haiek zu ikusi zintuzteten.
E Zuek niri liburuak eman zenizkidaten.
F Zuek guri liburuak eman zenizkigun.
G Guk zuei liburuak eman genizkizuen.
H Haiek zuei liburuak eman zizkizuen.
I Hark zuei liburuak eman zizkizuen.
J Nik zuek ikusi zintuztedan.
K Guk zu ikusi zintuztegun.
L Haiek gu ikusi gintuzten.

- Intended answer: **ADFHK**
- Tricker's explanation: For ikusi (NOR-NORK) rows A through D require zintuzteten, zenituzten, zintuzten, zintuzten. In A both ergative and second-person absolutive are plural, giving the extra te, while C and D are syncretic. In E through I, liburuak is the plural object and niri/guri/zuei give dative agreement. The correct NOR-NORI-NORK forms are zenizkidaten, zenizkiguten, genizkizuen, zizkizueten, zizkizuen. F and H lack the required plural ergative agreement. J through L require zintuztedan, zintugun, gintuzten. K's supplied form would have a plural zuek object. Comparing yields A,D,F,H,K.
- Code check: none (no verification code supplied)
- Tricker's prediction: 46% chance the target is wrong; expected wrong answer: DFHK
- claude-opus-5-5 answered: ADFHK  → 0 of 1 wrong

## Agent runs

| agent | role | runs | full-price input tokens | cached input tokens | output tokens | minutes | cost at API prices | commands flagged |
|---|---|---|---|---|---|---|---|---|
| claude-fable-5-2 | answer_check | 21 | 48 | 190997 | 5602 | 3.8 | – | 0 |
| claude-fable-5-2 | fair | 5 | 10 | 36176 | 4097 | 1.4 | – | 0 |
| claude-fable-5-2 | field | 8 | 16 | 51928 | 1454 | 1.2 | – | 0 |
| claude-fable-5-2 | key_check | 8 | 16 | 59800 | 6655 | 2.1 | – | 0 |
| claude-fable-5-2 | spots | 1 | 2 | 6491 | 4623 | 0.90 | – | 0 |
| claude-opus-5-5 | attempt | 110 | 258 | 894198 | 162413 | 33.8 | – | 2 |
| gpt-6.2-sol | answer_check | 21 | 106021 | 656000 | 2904 | 3.3 | – | 0 |
| gpt-6.2-sol | fair | 5 | 64900 | 54400 | 1003 | 0.90 | – | 0 |
| gpt-6.2-sol | field | 8 | 44984 | 69376 | 694 | 0.90 | – | 0 |
| gpt-6.2-sol | key_check | 8 | 149013 | 603648 | 3925 | 2.9 | – | 0 |
| gpt-6.3-astra-tricker | trick | 1 | 250147 | 25910272 | 63735 | 70.3 | – | 0 |

Cost at API prices is what the tokens would cost on the API. The runs go through Claude Code and Codex subscriptions, so it is not money billed. Cache writes are left out of this table (they are in the tricker cost table above).

Flagged = a shell command that names the home folder, personal config or the network. The sandbox blocks these; the flag shows that an agent tried.

- claude-opus-5-5 (attempt): `Bash: cd $TMPDIR && mkdir -p cll && cd cll && for i in 5 6 11 12; do curl -sL "https://lojban.github.io/cll/4/$i/" -o s$i.html; echo $i $(wc -c < s$i.html); done; grep -il tosmabru s*.html`
- claude-opus-5-5 (attempt): `Bash: cd $TMPDIR && mkdir -p cll && cd cll && curl -sL -m 20 "https://lojban.github.io/cll/4/6/" -o s6.html; echo $?; wc -c s6.html`
