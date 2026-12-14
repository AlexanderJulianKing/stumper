import sys
sys.path.insert(0, 'tools')
from mk import mk
prog = open('py/prog38.py').read()
q = ("What does the following program print when it is run with CPython 3.12?\n\n```python\n" + prog + "```")
expl = ("Rules used (PEP 634 / language reference): "
        "the literal patterns True, False and None compare with 'is', while other literals and dotted value patterns compare with '=='. "
        "Class patterns use isinstance (bool is a subclass of int). "
        "Sequence patterns match any collections.abc.Sequence except str, bytes and bytearray, so list, tuple, range and deque all qualify. "
        "Mapping patterns ignore extra keys. Per subject: "
        "1 is not True, 1 != 2, 1 == 1.0, so c. True: a. False: False == 0, so c. 2 == Color.GREEN: b. "
        "Color.RED == 1.0: c. Color.GREEN: b. 2.0 == Color.GREEN (2): b. 0.0 == 0: c. 7: int with n > 5, so e. 7.5: float, so d. "
        "'xy' and b'xy' are excluded from sequence patterns, so i and i. (1, 2): f. [3]: g. range(2) is a length-2 sequence: f. deque([4, 5]): f. "
        "{'x': 1, 'y': 2}: h. {1, 2} (a set) and None: j and j. "
        "Output: cacbcbbcediifgffhjj")
code = open('py/emu38.py').read()
mk('turn38.json', q, 'text', 'cacbcbbcediifgffhjj', [], expl, code=code, miss=30, wrong='cacbcbbcediifgggfhjj')
