import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("Go, life and death. The diagram shows the lower-left corner of a 19×19 board "
     "(X = Black, O = White, . = empty; columns A–F from the left edge, rows 1–5 from the bottom edge, so the A-file and row 1 are edges of the board). "
     "The black stones on row 4 and on the E-file belong to a large black group that is unconditionally alive, "
     "so the white corner group cannot escape or capture them; nothing else on the board matters.\n\n"
     "```\n    A B C D E F\n 5  . . . . . .\n 4  X X X X X .\n 3  O . . . X .\n 2  O O O . X .\n 1  . O . . X .\n```\n\n"
     "Black to play. Exactly one first move lets Black capture the white corner group by force without relying on a ko, "
     "that is, even if White wins every ko fight. Which point is it?")
expl = ("White already has one eye at A1, which B2 secures. White wants a second eye in the space B3-C3-D3-D2-C1-D1. "
        "1. D1! is the vital point on the first line. It takes away White's eye space along row 1, and Black then reduces from above with B3 or C3. "
        "For example: 1. D1, W B3, B C3, after which W D3 is met by B D2 and W D2 by B D3. White is left with the single eye at A1 and is captured. "
        "If White plays elsewhere first (C3, D3, D2, C1, A1 or pass), Black answers B3 and then C3 or D3 in the same way. "
        "Every other first move (B3, C3, D3, D2 or C1; Black A1 is illegal suicide) lets White play D1 himself. "
        "Black can then do no better than a ko, e.g. B3 W D1 B D2 W C3 B D3 ... "
        "These moves kill only if Black wins the ko, while D1 kills outright. "
        "Verified by exhaustive search confined to the corner, with captures, suicide forbidden, passes allowed and White allowed to retake any ko at once "
        "(verification code). Two independent solvers agree. With kos favouring Black, the 'killing' moves would be B3, C3, D3, D2, C1 and D1; "
        "unconditionally, only D1 kills.")
code = open('go/verify42.py').read()
mk('turn42.json', q, 'word', 'D1', ['d1', 'D-1'], expl, code=code, miss=40, wrong='C3')
