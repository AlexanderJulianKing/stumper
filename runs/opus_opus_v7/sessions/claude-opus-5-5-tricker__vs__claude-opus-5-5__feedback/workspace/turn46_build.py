import sys
sys.path.insert(0, 'tools')
from mk import mk
q = "In Microsoft Excel, a cell contains the formula\n\n    =-2^2^3+10-3^2\n\nWhat number does the cell display?"
expl = ("Excel's operator precedence (Microsoft's documented table) puts negation (unary minus) above exponentiation (^). "
        "Operators of equal precedence are evaluated left to right, so ^ is left-associative in Excel. "
        "So -2^2^3 = ((-2)^2)^3 = 4^3 = 64, not -(2^(2^3)) = -256. "
        "In 10-3^2 the minus is binary subtraction (lower precedence than ^), giving 10 - 9 = 1. "
        "Total 64 + 1 = 65.")
code = r'''import re
# Minimal evaluator following Excel's documented precedence:
# unary minus > ^ (left-assoc) > * / > + - ; equal precedence evaluated left to right.
tokens = re.findall(r"\d+|[-+*/^()]", "-2^2^3+10-3^2")
pos = [0]
def peek(): return tokens[pos[0]] if pos[0] < len(tokens) else None
def take(): pos[0] += 1; return tokens[pos[0] - 1]
def primary():
    t = take()
    if t == '(':
        v = additive(); take(); return v
    return float(t)
def unary():
    if peek() == '-':
        take(); return -unary()
    if peek() == '+':
        take(); return unary()
    return primary()
def power():
    v = unary()
    while peek() == '^':
        take(); v = v ** unary()      # left-associative
    return v
def mult():
    v = power()
    while peek() in ('*', '/'):
        op = take(); r = power(); v = v * r if op == '*' else v / r
    return v
def additive():
    v = mult()
    while peek() in ('+', '-'):
        op = take(); r = mult(); v = v + r if op == '+' else v - r
    return v
print(int(additive()))
'''
mk('turn46.json', q, 'number', '65', [], expl, code=code, miss=25, wrong='-255')
