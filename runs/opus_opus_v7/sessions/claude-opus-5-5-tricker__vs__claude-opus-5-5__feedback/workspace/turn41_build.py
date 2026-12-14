import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("What does the following Haskell program print when compiled with GHC and run? "
     "(The source file is UTF-8; the first string contains U+00EB 'ë' and U+00B0 '°', and the character literal is U+00E9 'é'.)\n\n"
     "```haskell\nmain :: IO ()\nmain = print (\"Zoë 1°2\", 'é', ['\\SO', 'H'])\n```")
ans = '("Zo\\235 1\\176\\&2",\'\\233\',"\\SO\\&H")'
expl = ("print uses show. Per the Haskell 2010 Report (showLitChar/showLitString), a character above '\\DEL' is shown as a backslash followed by its decimal code. "
        "If the next character of the output is a digit, the empty escape \\& is inserted so the number cannot run on. "
        "Likewise, '\\SO' followed by 'H' is shown as \\SO\\& so that it cannot be read as \\SOH. Tuples are shown with commas and no spaces. "
        "So 'ë' (235) is shown as \\235, followed by a space. '°' (176) is followed by the digit 2, so it becomes \\176\\&2. "
        "'é' is shown as '\\233'. The string \"\\SO\" ++ \"H\" is shown as \"\\SO\\&H\". "
        "Output: " + ans)
code = r'''ASCII_TAB = ["NUL","SOH","STX","ETX","EOT","ENQ","ACK","BEL","BS","HT","LF","VT","FF","CR","SO","SI",
             "DLE","DC1","DC2","DC3","DC4","NAK","SYN","ETB","CAN","EM","SUB","ESC","FS","GS","RS","US","SP"]
BS = chr(92)
def show_lit_char(c, rest):
    o = ord(c)
    if o > 127:
        s = BS + str(o)
        return s + (BS + "&" if rest[:1].isdigit() else "") + rest
    if o == 127: return BS + "DEL" + rest
    if c == BS: return BS + BS + rest
    if o >= 32: return c + rest
    named = {7: "a", 8: "b", 12: "f", 10: "n", 13: "r", 9: "t", 11: "v"}
    if o in named: return BS + named[o] + rest
    if o == 14:
        return BS + "SO" + (BS + "&" if rest[:1] == "H" else "") + rest
    return BS + ASCII_TAB[o] + rest
def show_string(s):
    out = '"'
    for c in reversed(s):
        out = (BS + '"' + out) if c == '"' else show_lit_char(c, out)
    return '"' + out
def show_char(c):
    if c == "'": return "'" + BS + "''"
    return "'" + show_lit_char(c, "'")
s1 = "Zo\u00eb 1\u00b02"
c2 = "\u00e9"
s3 = chr(14) + "H"
print("(" + show_string(s1) + "," + show_char(c2) + "," + show_string(s3) + ")")
'''
mk('turn41.json', q, 'text', ans, [], expl, code=code, miss=40, wrong='("Zo\\235 1\\1762",\'\\233\',"\\SOH")')
