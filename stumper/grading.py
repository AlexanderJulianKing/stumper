"""Deterministic answer grading. No model is involved, so a grade can always be re-derived.

Design rule: when in doubt, do NOT match. A wrongly matched answer hides a miss; a wrongly
unmatched one shows up as a miss, and every miss is checked by the judges before it counts.
"""
import math
import re
from fractions import Fraction

# Between "answer" and its colon only markup may stand (**Answer**:), never another colon: with \W* there, an
# answer starting "[[:" would lose those characters, and a correct reply would be scored as wrong.
_ANSWER_LINE = re.compile(r"^\W*(?:final\s+)?answer[^\w:]*:\s*(.+?)\s*$", re.I)
_NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?")
_ONES = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen".split())}
_TENS = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}


def _clean(s):
    s = re.sub(r"(\*\*|__|`)(.+?)\1", r"\2", str(s))   # **bold**, __bold__, `code`
    s = re.sub(r"^[*_`\s]+|[*_`\s]+$", "", s)           # stray markers at the ends; a * inside stays (33*34!)
    return s.strip("\"'“”‘’").strip()


_FINAL_ANSWER = re.compile(r"final answer is\s*:?\s*(.+?)\s*$", re.I)


def _boxed(text):
    """What is inside the last \\boxed{...} of the text (nested braces allowed), or None."""
    start = text.rfind("\\boxed{")
    if start < 0:
        return None
    start += len("\\boxed{")
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            if depth == 0:
                return text[start:i]
            depth -= 1
    return None


def _delatex(s):
    """Turn the LaTeX a model wraps around a short answer into plain text: \\frac{1}{2} -> 1/2."""
    # A numerator or denominator longer than one number or name keeps brackets: \frac{4+3\ln 3}{20} is
    # (4+3\ln 3)/20, not 4+3\ln 3/20, which means something else.
    group = lambda part: part if re.fullmatch(r"\s*[\w.]+\s*", part) else f"({part.strip()})"
    s = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", lambda m: f"{group(m[1])}/{group(m[2])}", s)
    s = re.sub(r"\\[()\[\]]", "", s)   # inline and display maths markers \( \) \[ \]
    s = re.sub(r"\\(?:text|mathrm|mathbf|textbf)\s*\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\boxed\s*\{(.*)\}", r"\1", s)
    s = re.sub(r"\\(?:cdot|times)\s*", "*", s)
    s = re.sub(r"\\left|\\right|\\[,;!: ]", "", s)
    return s.replace("$", "").replace("\\%", "%").strip()


def extract_answer(text):
    """The solver's final answer, or None if it gave none.

    The requested form is a last line 'ANSWER: <answer>'. Some models ignore that and state their
    final answer another explicit way, so two fallbacks are read as well: the last \\boxed{...},
    and a line saying 'the final answer is ...'. An answer is never guessed from other prose."""
    text = text or ""
    lines = text.splitlines()
    for line in reversed(lines):
        m = _ANSWER_LINE.match(line)
        if m:
            return _clean(_delatex(m.group(1))) or None
    boxed = _boxed(text)
    if boxed is not None:
        return _clean(_delatex(boxed)) or None
    for line in reversed(lines):
        m = _FINAL_ANSWER.search(line)
        if m:
            return _clean(_delatex(m.group(1))) or None
    return None


def _numbers(s):
    """All distinct numeric values mentioned in s, as exact fractions."""
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", s.lower())  # 1,200 -> 1200
    values = set()
    for m in _NUMBER.finditer(s):
        token = m.group(0).replace(" ", "")
        try:
            if "/" in token:
                a, b = token.split("/")
                values.add(Fraction(a) / Fraction(b))
            else:
                values.add(Fraction(token))
        except (ValueError, ZeroDivisionError):
            pass
    words = re.findall(r"[a-z]+", s)
    i = 0
    while i < len(words):
        w = words[i]
        if w in _TENS and i + 1 < len(words) and 0 < _ONES.get(words[i + 1], 0) < 10:
            values.add(Fraction(_TENS[w] + _ONES[words[i + 1]]))
            i += 2
            continue
        if w in _ONES:
            values.add(Fraction(_ONES[w]))
        elif w in _TENS:
            values.add(Fraction(_TENS[w]))
        i += 1
    return values


def _evaluate(s):
    """The exact value of a plain arithmetic expression such as "33·34!" or "2^10 - 1", or None.

    Why: a key can be a 40-digit number, and a target's "33·34!" that equals it must not be scored
    wrong. Only numbers with + - * / ^ ! and brackets are worked out, and
    only if the text uses *, ^, ! or +: "3-4" may be a range, and "1/2" is already read as a
    fraction. Sizes are capped, so an absurd input gives None instead of running for a long time."""
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", str(s)).strip().rstrip(".")
    for odd, plain in (("×", "*"), ("·", "*"), ("⋅", "*"), ("−", "-"), ("–", "-"), ("**", "^"), (" ", "")):
        s = s.replace(odd, plain)
    if not re.fullmatch(r"[\d.+\-*/^!()]+", s) or not re.search(r"[*^!+]", s):
        return None
    tokens = re.findall(r"\d+(?:\.\d+)?|[+\-*/^!()]", s)
    if "".join(tokens) != s:
        return None
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take():
        nonlocal pos
        pos += 1
        return tokens[pos - 1]

    def capped(v):
        if abs(v.numerator).bit_length() > 200_000 or v.denominator.bit_length() > 200_000:
            raise ValueError("too big")
        return v

    def atom():
        tok = take()
        if tok == "(":
            v = expr()
            if take() != ")":
                raise ValueError("unclosed bracket")
            return v
        return Fraction(tok)  # raises ValueError for an operator where a number should be

    def postfix():
        v = atom()
        while peek() == "!":
            take()
            if v.denominator != 1 or not 0 <= v <= 2000:
                raise ValueError("factorial out of range")
            v = Fraction(math.factorial(int(v)))
        return v

    def unary():
        if peek() == "-":
            take()
            return -unary()
        base = postfix()
        if peek() == "^":
            take()
            power = unary()
            if power.denominator != 1 or abs(power) > 5000 or abs(base.numerator).bit_length() * abs(power) > 200_000:
                raise ValueError("power out of range")
            return capped(base ** int(power))
        return base

    def term():
        v = unary()
        while peek() in ("*", "/"):
            op, r = take(), unary()
            v = capped(v * r if op == "*" else v / r)
        return v

    def expr():
        v = term()
        while peek() in ("+", "-"):
            op, r = take(), term()
            v = v + r if op == "+" else v - r
        return v

    try:
        value = expr()
        return value if pos == len(tokens) else None
    except (ValueError, ZeroDivisionError, IndexError, OverflowError):
        return None


def _values(s):
    """The numeric value or values a number answer states."""
    value = _evaluate(s)
    return {value} if value is not None else _numbers(s)


def _says_none(s):
    """True for a count of zero given in words: "None", "none of them", "nil", "nothing".
    Kept narrow on purpose: "no idea" or "nothing can be determined" is not a count."""
    words = re.findall(r"[a-z]+", s.lower())
    return bool(words) and (words[0] in ("none", "nil", "naught", "nought") or words == ["nothing"])


def _word(s):
    s = _clean(s).lower()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s)      # drop a trailing "(because ...)"
    s = re.sub(r"^(the|a|an)\s+", "", s)
    s = re.sub(r"[^\w\s:/-]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def _choice(s):
    m = re.match(r"^\W*(?:(?:option|choice|answer)\s+)?\W*([a-z])(?![a-z])", _clean(s).lower())
    return m.group(1) if m else None


# A formula with a letter in it, such as "n+1", "N - 1", "2^N" or "2n": its digits are not the answer's value. With
# the key 1 and the answer "n+1", taking the lone 1 as the answer would score a wrong answer right without it
# reaching the judges. Such answers are left to the judges' answer check instead.
_FORMULA = re.compile(r"[a-z]\s*[-+*/^·×]\s*[\w(]|[\w)]\s*[-+*/^·×]\s*[a-z]|\d[a-z]", re.I)


def exact_match(given, intended, answer_type, accepted=()):
    """How the target's answer is scored: by exact match only. It is right only if it is the key or a
    listed equivalent letter for letter, apart from markup, capitals, spaces, a final full stop and thousands commas.
    Program output ("text") must match exactly apart from markup. Anything else is provisionally a miss and goes to the
    judges' answer check, so a wrong answer can never be scored right without a judge seeing it.
    Why: a looser comparison can call a wrong answer right, and nobody would see it. With exact match, the only
    answers scored right without a judge are the ones identical to the key."""
    if given is None:
        return False
    if answer_type == "text":
        plain = lambda s: _clean(s)
    else:
        plain = lambda s: re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", _clean(s).lower().rstrip(".").strip())
    g = plain(given)
    return bool(g) and any(g == plain(t) for t in [intended, *(accepted or [])])


def answers_match(given, intended, answer_type, accepted=()):
    """True only if `given` is clearly the intended answer (or a listed equivalent)."""
    if given is None or not _clean(given):
        return False
    given = _clean(given)
    targets = [str(intended)] + [str(a) for a in (accepted or [])]
    if answer_type == "choice":
        g = _choice(given)
        return g is not None and any(g == _choice(t) for t in targets)
    if answer_type == "text":
        # An exact piece of text, such as what a program prints: character for character, apart from the
        # wrapping a reply adds (quotes, code marks, spaces at the ends). "0.5" is not "0.50" here.
        return any(given == _clean(t) for t in targets)
    if answer_type == "number" and not _FORMULA.search(given):
        g = _values(given)
        if not g and _says_none(given):
            # With the key 0, the answer "None" (as in "none of them") is right, not a wrong answer.
            g = {Fraction(0)}
        if len(g) == 1 and any(g == _values(t) for t in targets if not _FORMULA.search(t)):
            return True  # exactly one number given, and it equals the intended one
    g = _word(given)
    return any(g == _word(t) for t in targets)
