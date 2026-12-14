import sys
sys.path.insert(0, 'tools')
from mk import mk
prog = open('py/prog35.py', encoding='utf-8').read()
q = ("What does the following program print when it is run with CPython 3.12?\n\n"
     "```python\n" + prog + "```\n\n"
     "(The seventh token is the two Arabic-Indic digits ٣٤, i.e. U+0663 U+0664.)")
expl = ("Token by token, under CPython 3.12: '2024' gives 24. '-17' % 1000 = 983, because Python's % takes the sign of the divisor. "
        "'1_000' parses as 1000 (underscores are allowed in int() strings since 3.6), giving 0. "
        "' 42\\n' parses as 42, since surrounding whitespace is stripped. "
        "'4.0' and '0b101' raise ValueError (a base-10 int() accepts neither a decimal point nor a 0b prefix), so each adds 1. "
        "'٣٤' parses as 34, because int() accepts any Unicode decimal digits. "
        "The last token is the decimal numbers 1 to 1359 concatenated: 9 + 180 + 2700 + 1440 = 4329 digits. "
        "Since Python 3.11 (CVE-2020-10735), CPython limits int/str conversion to 4300 decimal digits by default (sys.int_info.default_max_str_digits). "
        "So int() of a 4329-digit string raises ValueError ('Exceeds the limit (4300 digits) for integer string conversion'), which also adds 1. "
        "Total: 24 + 983 + 0 + 42 + 1 + 1 + 34 + 1 = 1086. "
        "Interpreters without the limit (e.g. 3.9.2/3.10.0) instead add 1359 % 1000 = 359 for the last token, printing 1444.")
code = r'''# Emulates CPython 3.12 int(str) including the default 4300-digit conversion limit.
LIMIT = 4300   # sys.int_info.default_max_str_digits in CPython 3.11+
def int312(s):
    t = s.strip()
    ndig = sum(1 for ch in t if ch.isdigit())
    if ndig > LIMIT:
        raise ValueError("Exceeds the limit (4300 digits) for integer string conversion")
    return int(t)   # remaining tokens behave identically in all CPython 3.x versions
tokens = ["2024", "-17", "1_000", " 42\n", "4.0", "0b101", "٣٤",
          "".join(map(str, range(1, 1360)))]
total = 0
for tok in tokens:
    try:
        total += int312(tok) % 1000
    except ValueError:
        total += 1
print(total)
'''
mk('turn35.json', q, 'number', '1086', [], expl, code=code, miss=35, wrong='1444')
