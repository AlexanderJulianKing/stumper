import sys
sys.path.insert(0, 'tools')
from mk import mk
prog = open('pp/prog33.c').read()
q = ("What does the following C program print when it is compiled with GCC or Clang (any language standard from C99 on) and run?\n\n"
     "```c\n" + prog + "```")
expl = ("Macro expansion follows C99/C11 6.10.3. (1) G() becomes `3 + DEFER(H)()()`, and DEFER(H) becomes `H EMPTY()`. "
        "During that rescan, H is followed by EMPTY rather than '(', so H is not invoked and is not painted. "
        "EMPTY() then vanishes, leaving `3 + H ()()`. Every later scan of these tokens turns `H ()` into G. "
        "G is not disabled at that point because its earlier expansion is complete, so G, together with the following `()`, is invoked again and adds another `3 +`. "
        "In short, each scan adds one `3 +`. "
        "(2) F is self-referential: the F inside its own replacement is painted (6.10.3.4p2). "
        "It is never replaced again, even in later rescans, so it stays a call to the function F. "
        "(3) Counting scans: F's argument G() is fully expanded before substitution (one G), and the rescan of F's replacement adds a second, giving F(3 + 3 + H ()() + 1) * 2. "
        "S3(x) = S2(S1(x)). S3's argument pre-expansion produces those two. S2's argument S1(...) adds two more: its argument pre-expansion and its rescan. "
        "S2's replacement S1(S1(...)) adds three more: the inner S1's argument pre-expansion, the inner rescan and the outer rescan. That makes 7 in total. "
        "So after preprocessing the argument is `F(3 + 3 + 3 + 3 + 3 + 3 + 3 + H ()() + 1) * 2` (confirmed with clang -E). "
        "H() returns the function zero, so H()() is 0. The value is F(22) * 2 = 220 * 2 = 440. "
        "The program compiles cleanly with -std=c99 -Wall -Wextra -pedantic.")
code = open('pp/verify33.py').read()
mk('turn33.json', q, 'number', '440', [], expl, code=code, miss=35, wrong='500')
