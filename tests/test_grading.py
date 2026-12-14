"""Grading in code: reading the target's answer line, matching it against the key, and running the author's
check program. Each test guards a way a formatting quirk could become a fake hit or hide a real one.
"""
from stumper.codecheck import run_check
from stumper.grading import answers_match, extract_answer
from stumper.util import extract_json_with


def test_answer_matching_does_not_turn_format_into_misses_or_hits():
    # Same number written differently must match, or a formatting quirk becomes a fake "trick".
    for given in ["7", "7.", "**7**", "7.0", "seven", "7 apples", "$7", " 7 \n"]:
        assert answers_match(given, "7", "number"), given
    assert answers_match("1,200", "1200", "number")
    assert answers_match("0.5", "1/2", "number")
    # Hedged or different answers must not match.
    for given in ["8", "7 or 8", "between 6 and 7", "", "seventeen"]:
        assert not answers_match(given, "7", "number"), given
    # A count of zero given in words is still zero: with the key 0, "None" must not be scored as wrong.
    for given in ["None", "none.", "None of them", "Nil", "Nothing", "zero"]:
        assert answers_match(given, "0", "number"), given
    for given in ["Nothing can be determined", "No idea", "None of the 5"]:
        assert not answers_match(given, "0", "number"), given
    assert not answers_match("None", "3", "number")
    # A key written out as a 40-digit number, and the same value given as "33·34!".
    big = "9742682368306936647971414118236160000000"
    for reply in ["ANSWER: 33·34!", "ANSWER: 33*34!", "ANSWER: 33 \\cdot 34!", "ANSWER: 35! - 2·34!", "ANSWER: **33 × 34!**"]:
        assert answers_match(extract_answer(reply), big, "number"), reply
    assert answers_match("2^10", "1024", "number") and answers_match("2**10", "1024", "number")
    assert not answers_match("33·34", big, "number")
    assert not answers_match("3-4", "-1", "number")     # a range or a date is not a sum
    assert not answers_match("9!!!!", "1", "number")    # too big to work out: no match, and no hang
    # A formula is not a number: the lone digit in "n+1" must not be read as the answer 1, or a wrong answer is
    # scored right without reaching the judges.
    for given, key in [("n+1", "1"), ("N - 1", "1"), ("2^N", "2"), ("2", "2^N"), ("2n-1", "2")]:
        assert not answers_match(given, key, "number"), (given, key)
    assert answers_match("k = 1", "1", "number")
    assert answers_match("The Tuesday.", "tuesday", "word")
    assert answers_match("Tue", "Tuesday", "word", accepted=["tue"])
    assert not answers_match("Wednesday", "Tuesday", "word")
    assert not answers_match("Tuesday or Wednesday", "Tuesday", "word")
    for given in ["B", "(B)", "b) the red box", "B."]:
        assert answers_match(given, "B", "choice"), given
    assert not answers_match("C", "B", "choice")
    assert not answers_match("Both B and C", "B", "choice")


def test_extract_answer_takes_the_final_answer_line():
    text = "First I thought ANSWER: 5 but no.\nReasoning...\nANSWER: 3\n"
    assert extract_answer(text) == "3"
    assert extract_answer("**Answer:** Tuesday") == "Tuesday"
    assert extract_answer("**Answer**: Tuesday") == "Tuesday"
    # An answer that starts with "[[:" must keep those characters: the label pattern must not swallow them up
    # to the colon, or a correct answer is scored as wrong.
    assert extract_answer("ANSWER: [[:name, :price], nil]") == "[[:name, :price], nil]"
    assert extract_answer("ANSWER: :sym") == ":sym"
    assert extract_answer("I think it is 3.") is None  # unreadable, must not be guessed
    # Some models ignore the ANSWER line and box their final answer. Left unread, a wrong answer would be scored
    # as "no answer" instead of a miss.
    assert extract_answer("work...\n\nThe final answer is: $\\boxed{1430}$") == "1430"
    assert extract_answer("so 1/2.\n\nThe final answer is: $\\boxed{\\frac{1}{2}}$") == "1/2"
    assert answers_match(extract_answer("The final answer is: $\\boxed{\\frac{5}{12}}$"), "5/12", "number")
    assert extract_answer("The final answer is: 42") == "42"
    garbled = extract_answer("The final answer is: $\\boxed{126 - 6 = 120 / 2 = 60}$")
    assert garbled is not None and not answers_match(garbled, "12", "number")   # an answer was given, and it is wrong
    assert extract_answer("I boxed $\\boxed{9}$ earlier.\nANSWER: 3") == "3"      # the ANSWER line still wins
    assert extract_answer("ANSWER: $\\boxed{21}$") == "21"


def test_a_latex_fraction_keeps_its_grouping():
    """The answer \\(\\frac{4+3\\ln 3}{20}\\) must not be rewritten as 4+3\\ln 3/20, which means 4 + (3 ln 3)/20: the
    judges would rule that a different answer, and a right answer would become a hit."""
    assert extract_answer("ANSWER: \\(\\frac{4+3\\ln 3}{20}\\)") == "(4+3\\ln 3)/20"
    assert extract_answer("ANSWER: $\\frac{1}{2}$") == "1/2"          # a plain fraction stays plain
    assert extract_answer("ANSWER: \\[\\frac{7}{x+1}\\]") == "7/(x+1)"


def test_code_check_gates_the_answer_and_contains_the_code():
    assert run_check("print(10 - 7)", "3", "number")["status"] == "pass"
    assert run_check("print(10 - 5)", "3", "number")["status"] == "fail"
    assert run_check("import os\nprint(3)", "3", "number")["status"] == "blocked"
    assert run_check("print(open('/etc/passwd').read())", "3", "number")["status"] == "blocked"
    assert run_check("while True:\n    pass", "3", "number", timeout=2)["status"] == "timeout"
    assert run_check(None, "3", "number")["status"] == "none"


def test_a_ruling_is_found_after_other_json_in_an_agent_reply():
    text = 'I ran a check: {"sum": 7}\nRuling:\n{"strongest_objection": "x {y}", "verdict": "reject", "reason": "r"}'
    assert extract_json_with(text, "verdict")["verdict"] == "reject"
    assert extract_json_with("no ruling here {\"a\": 1}", "verdict") is None
