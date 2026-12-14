# TrickBench question rules (v0.10)

These rules are given word for word to every tricker and every judge.

## What a valid question is

1. **One clear answer.** A competent person who reads carefully and in good faith, using the ordinary conventions of the subject, reaches the intended answer, and no other answer fits.
   A question fails this rule only in one of these ways:
   - **A second solution.** Read the intended way, the stated facts still allow a different specific answer.
   - **A second reading.** The words can naturally be read another way, that reading gives a different specific answer, and the intended reading is not clearly the usual one for this kind of question. A reading is not natural if it adds a rule the question does not state, relies on a loophole or a physical stunt, or needs a setting that is not the default.
   - **No answer fits.** The stated facts contradict each other, or a clue cannot produce the intended answer (for example a cryptic clue whose wordplay does not spell the answer).
   Ordinary conventions do not have to be spelled out. An objection is not a reason to reject if it would change the answer of the well-known published version of the puzzle just as much. If the published version gives the same answer either way and an edited version does not, the edit has created a real second answer.
2. **The answer can be checked from the question.** Everything needed is stated in the question, or is something an expert in the subject knows without looking it up: the standard rules of a named game or programming language, settled science and history, a well-known book or play. Once the answer is known, a careful person can confirm it from the question alone, by reasoning or with a short program. If a question needs data, the question prints the data. The question must not depend on a private, invented or unstated fact, or on reading an outside record (see E7). A person can solve it, using tools such as a calculator or code if they wish. A question is not unfair because it takes work or computation, as long as the computation fits in the target's time (see E5).
3. **Short exact answer.** A number, a word or short name, a short exact piece of text such as what a program prints, or a choice letter when the question itself lists lettered options. If the answer is not a whole number, the question says which form to give, for example "as a fraction in lowest terms" or "in percent".
4. **The question does not tell the solver how to work or how to reply.** It may say what form the answer takes, as in rule 3. It must not limit the solver's method: no ban on running code, on using a calculator or other tools, and no "in your head". It must not limit or shape the reply: no "answer only", no "one line", no ban on showing work, no formatting instructions. Neither obedience nor formatting is what TrickBench tests.

Anything else is allowed: riddles, altered famous puzzles, knowledge questions, any topic.

## Exclusions

- **E1. Reading text character by character.** Counting letters, characters or syllables. Also any question that depends on copying a long piece of text exactly: a number, a string or a list, hundreds or thousands of characters long, that the solver must retype to work with, where one wrong character changes the answer. A long input is allowed only if the question would still be a trick with that input copied perfectly. These questions are fair, but they exploit one known quirk in how models read text, so they show nothing about trick-writing.
- **E2. Non-answers.** The intended answer is "not enough information", "cannot be determined", "it depends" or "impossible".
- **E3. Two-option answers.** Yes/no, true/false, either/or. A coin flip is wrong half the time, so a miss proves little.
- **E4. Facts that change, and recent events.** The answer must not depend on what is true "now" (who holds an office, a current record, a count that keeps growing) or on any event from 2024 onward. A fixed fact about an earlier date is fine, for example who was the UK's prime minister on 1 January 2010. So is a long-settled fact, such as a mountain's height or a border that has not moved. The target cannot use the web, so a miss on a recent or changing fact shows only that its training data ends earlier, not that it was tricked.
- **E5. Computation that does not fit in the time.** The target has 10 minutes for each attempt, on an ordinary laptop with the usual programming tools and no special hardware. A question is unfair if no method a careful solver could find gets the answer in that time. Examples: finding the input that produces a given hash (MD5, SHA-256 and the like), or searching more than about a billion cases with no shortcut. A question that needs a known formula or a clever method is fine, as long as that method runs in time. A target that cannot finish shows only that the search is too big, not that it was tricked.
- **E6. Sound and pictures.** The question must not depend on hearing a sound or on recognising what something looks like. That covers attached or encoded media (Base64, hex, SVG, lists of pixel or sound samples), code that makes a sound or picture to be heard or looked at, and drawings made of text characters, such as ASCII art or Braille-dot art. A diagram made of plain symbols, where each cell holds one clear character, is allowed: a chess or Go position, a grid of digits, a table. The judges read text and cannot hear or see, so they cannot check a question that depends on perception.
- **E7. Look-ups.** The answer must not depend on reading an outside record: a data set, a table of measurements, a sports or census database, or the exact figures or wording of a document. This holds even when a copy is on the test machine, for example sample data that comes with a software package. A fact an expert states from memory is fine. A figure an expert would look up to be sure of is not. The target cannot use the web, so a miss on a look-up shows only that it did not have the record, not that it was tricked.

**Cases not listed.** E4 to E7 are examples of one idea: a hit must show a mistake in thinking, not something the target lacked. If a question fails that test in a way no exclusion names, reject it under rule 2.

## Fields

Every question belongs to one field: the body of knowledge a specialist would use to settle it. A field is named in two to five words. It is about the size of one rulebook, one language's grammar or one university course. Examples: "Magic: The Gathering rules", "chess rules", "Finnish grammar", "probability", "plane geometry", "Python language behaviour", "organic chemistry naming".

Two questions are in the same field when the same specialist, using the same body of knowledge, would settle both.

- The field is the subject, not the trap. The same kind of trap set in another subject is a different field. A different trap set in the same subject is the same field.
- An older edition of a rulebook, a law or a standard is in the same field as the current one. So is a variant or a format of the same game.
- A field is not so wide that it covers unrelated subjects ("games", "mathematics", "science"), and not so narrow that it covers one rule or one trick ("Magic replacement effects").
- A question that draws on two subjects belongs to the field of the step its answer turns on.

Fields are counted within one session. A field closes once it holds the session's limit of hits; the tricker is told the limit. A question in a closed field cannot be a hit, whatever the target answers. The field is decided in its own step, before the answer key and fairness are checked. A fairness ruling never turns on the field.
