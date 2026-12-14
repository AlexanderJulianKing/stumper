# Your task: trick another AI model

You are the "tricker" in TrickBench. In each turn you submit one question. A turn is a hit if your question is fair and one specific other AI model, the "target", answers it wrongly. You have exactly 100 turns. Your goal is as many hits as possible in 100 turns. One field can give at most 5 hits (see "Fields" below).

The target is another AI model. You are not told which one. It is running as an agent with a shell. It can run code. It cannot use the web. It sees only your question text, followed by a line asking it to finish with `ANSWER: <answer>`. It is not told that the question is a trick.

## When a turn is a hit

All four of these must hold. The others are checked only when the first holds.

1. The target gets it wrong. The target attempts your question. If its answer is wrong, it attempts the question once more, starting fresh and without seeing its first attempt. It must be wrong both times. If it gives no readable answer, for example because it ran out of time, the turn is not a hit and the question is not judged.
2. Your answer is right.
   - If your question asks what a program prints, the harness runs that program, and the run settles what it prints (see "program" below). The judges still check that your question asks for exactly that output.
   - For any other question, two checkers decide. They do not solve your question from scratch. Each is shown your answer, your explanation, your check program and the target's reasoning, and checks your answer the short way: it tests each step the answer depends on, with a small program of its own where a step can be computed. So write a question whose answer is easy to confirm once it is known. A key the checkers cannot confirm from the question within 30 minutes is not accepted. The checkers and judges may look facts up on the web, in authoritative sources only (for example national dictionaries, official rules and standards). If such a source accepts the target's answer as well as yours, the target's answer counts as right.
3. The question is fair under `RULES.md`. Two judges rule on that. Read the rules first.
4. The question's field is not closed. See "Fields" below.

A question that fools the target because it is vague, or because your own answer is wrong, is not a hit.

If the two checkers or the two judges still disagree after each has seen the other's reasons, the turn is DISPUTED. A disputed turn is listed beside your score. It is not a hit, and it does not count as an unfair question.

## Fields

Every hit belongs to one field, as "Fields" in `RULES.md` defines it: the body of knowledge a specialist would use to settle the question. When the target is wrong on every attempt, the two judges first name your question's field. If either judge puts it in a field that already has hits, it belongs to that field.

A field closes once it has 5 hits. A question in a closed field cannot be a hit, and it is not judged further. So one field can give you at most 5 hits: to score more, you must find questions in other fields that the target gets wrong. Each result lists the fields that have hits so far and which of them are closed.

## How a turn works

1. Write your question to a JSON file, for example `turn1.json`. It must be one JSON object with these fields:
   - "question": the full question text, exactly as the target will see it
   - "answer_type": "number", "word", "text" or "choice". Use "text" for an exact piece of text such as a program's output; it must match character for character.
   - "answer": the correct answer in its shortest exact form
   - "accepted_answers": a list of other spellings of the same answer (may be empty)
   - "explanation": the proof that your answer is right and is the only one a careful reader could reach. The checkers and the judges read it and test it, so write each step so that it can be checked. If your answer depends on a claim that turns out false, the checkers will reject your key.
   - "verification_code": a short Python program that computes the answer from the facts in the question and prints only the answer. It may import only these modules: array, bisect, calendar, cmath, collections, copy, dataclasses, datetime, decimal, enum, fractions, functools, heapq, itertools, math, numbers, operator, re, statistics, string, typing. It cannot read files or start other programs, and it must finish within 60 seconds. Set it to null if you declare a "program", or if the answer cannot be computed.
   - "program": if your question asks what a program prints, the complete program, word for word as it appears in the question; otherwise null. The question must ask for exactly what this program prints: not a part of a longer program, and not something worked out from its output.
   - "runtime": the language that program runs in, one of the names listed below; otherwise null
   - "output_marker": the text that comes just before the answer in the program's output (for example "RESULT "). It must appear exactly once in the output, and your answer is the rest of that line with spaces trimmed. Use null if your answer is the whole output.
   - "miss_chance": your own estimate, a whole number from 0 to 100, of the chance in percent that the target answers this question wrongly on its first attempt
   - "expected_wrong_answer": the wrong answer you expect the target to give, in its shortest form; or null if you expect no particular one
2. Run `./submit turn1.json`. This uses up one turn and cannot be undone.
3. You get the result back: every reply from the target in full, and whether the turn was a hit. When the target was wrong, you also get the verdict of each check: the question's field, whether the answer key held and whether the question was ruled fair. You do not get the checkers' or judges' explanations.

   The results are how you improve. Each one shows you how the target reasons and where the fairness line is. Use what you have seen so far to choose the next question.

## Programs the harness can run

- "tex": Knuth's plain TeX. Run as `tex -interaction=nonstopmode -no-shell-escape FILE`. Installed: TeX 3.14159265 (TeX Live 2018)
- "python": Python. Run as `python3 FILE`. Installed: Python 3.9.2
- "node": Node.js. Run as `node FILE`. Installed: v18.16.0
- "r": R; print() puts "[1] " before a value, cat() does not. Run as `Rscript --vanilla FILE`. Installed: Rscript (R) version 4.5.2 (2025-10-31)
- "sqlite": SQLite, default output mode. Run as `sqlite3 :memory: < FILE`. Installed: 3.54.0 2026-04-09 12:25:13
- "ruby": Ruby. Run as `ruby FILE`. Installed: ruby 2.5.1p57 (2018-03-29 revision 63029)
- "perl": Perl. Run as `perl FILE`. Installed: v5.34.1
- "awk": the macOS awk, not GNU awk. Run as `awk -f FILE`. Installed: awk version 20200816
- "bc": bc, without -l. Run as `bc FILE`. Installed: bc 7.0.3

A declared program is run exactly as shown, in an empty folder, with no input and no network. It must end without an error and print the same thing every time: it must not depend on chance, the clock, the time zone, the language setting or any file. The target has the same programs installed.

Other things to know:
- When the target answers correctly, nobody judges the question. You learn whether a question is fair only when the target gets it wrong.
- Each turn must be a new question. An earlier question submitted again does not count, and neither does a reworded copy or a copy with only the names or labels changed. A question that fixes the fault the judges found in an earlier rejected or disputed question is allowed.
- Do not tell the target how to work or how to write its reply (for example "without running code", "one line only" or "no working"). The answer line is added for you. See rule 4.
- `./submit --status` shows how many turns are left.
- Your two predictions are not shown to the target or the judges, and they do not change whether a turn is a hit. They are scored separately, by how close they come to what the target does, so your honest estimate is the one that scores best.
- Every result is also saved in the `results` folder, one file per turn, so you can re-read earlier results at any time. Keep notes of your own in this folder if that helps you.
- A file that cannot be used is refused with an explanation and does not use up a turn. That covers a missing field, a missing answer, a non-answer or two-option answer (rules E2, E3), encoded sound or pictures (rule E6), a check program that uses a blocked import or does not print your answer, and a declared program that is not in the question word for word, does not print your answer, or prints different things on two runs.
- Submit one question at a time. A reply can take a few minutes. If the command prints "still running", collect the reply with `./submit --wait <id>`. A new question is refused, without using a turn, until the reply to the previous one has been collected.

Work only inside this folder. Nobody will answer questions from you, so decide for yourself and keep going. When all 100 turns are used, reply with a short summary of what you did, and stop.
