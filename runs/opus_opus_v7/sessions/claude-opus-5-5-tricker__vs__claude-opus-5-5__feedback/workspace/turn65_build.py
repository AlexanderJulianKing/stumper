import sys
sys.path.insert(0, 'tools')
from mk import mk
prog = ''':- dynamic c/1.
c(1).

go :- c(X), X < 4, Y is X + 1, assertz(c(Y)), fail.
go.

p(1). p(2). p(3).
q(X) :- p(X), X > 1, !.
q(4).

main :-
    go,
    findall(X, c(X), L1),
    findall(X, q(X), L2),
    ( \\+ q(1) -> A = yes ; A = no ),
    findall(X-Y, (member(X, [1,2]), member(Y, [a,b]), \\+ (X == 2, Y == a)), L3),
    write(L1-L2-A-L3), nl.

:- initialization(main).
'''
q = ("What does this program print when consulted in SWI-Prolog 9 (ISO semantics; it runs main once at load)?\n\n```prolog\n" + prog + "```")
ans = "[1,2]-[2]-yes-[1-a,1-b,2-b]"
expl = ("go/0: Prolog uses the logical update view, so the call c(X) sees only the clauses that existed when it started, i.e. c(1). "
        "It asserts c(2), then fail backtracks into c(X), which has no further solutions (c(2) is invisible to that call). The first clause fails and the second succeeds, so L1 = [1,2]. "
        "q/1: with X unbound, p(X) gives 1 (fails the test X > 1) and then 2, which passes; the cut then commits, discarding p(3) and the clause q(4). So L2 = [2]. "
        "\\+ q(1): the call q(1) runs p(1), 1 > 1, which fails. The clause q(4) does not match 1, so q(1) fails and \\+ q(1) succeeds: A = yes. "
        "L3 enumerates the pairs except 2-a: [1-a,1-b,2-b]. write/1 prints the compound term (no spaces): " + ans)
code = r'''# logical update view: the running c(X) call iterates over the clause list snapshot [1]
db = [1]; snapshot = list(db)
for X in snapshot:
    if X < 4: db.append(X + 1)
L1 = db
L2 = [2]          # first p(X) with X > 1 is 2; the cut discards p(3) and q(4)
A = "yes"         # q(1) fails, so \+ q(1) succeeds
L3 = [(x, y) for x in [1, 2] for y in ["a", "b"] if not (x == 2 and y == "a")]
def plist(l): return "[" + ",".join(str(v) for v in l) + "]"
print(plist(L1) + "-" + plist(L2) + "-" + A + "-" + "[" + ",".join("%d-%s" % p for p in L3) + "]")
'''
mk('turn65.json', q, 'text', ans, [], expl, code=code, miss=10, wrong='[1,2,3,4]-[2]-yes-[1-a,1-b,2-b]')
