import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("How many permutations (a_1, a_2, ..., a_40) of the integers 1, 2, ..., 40 satisfy |a_(i+1) − a_i| ≤ 5 for every i = 1, 2, ..., 39?")
ans = "22742162424420017976880"
expl = ("Such a permutation is a Hamiltonian path in the graph on 1..40 where i and j are adjacent when 1 ≤ |i − j| ≤ 5 (the 5th power of a path). "
        "Each undirected Hamiltonian path gives two permutations. Count with a frontier (connectivity) transfer DP over the vertices 1..40 in increasing order. "
        "The state records the degrees of the last 5 vertices, how path fragments pair up their endpoints, and how many endpoints have been closed off "
        "(a vertex leaving the window with degree 1 becomes one of the path's two ends). "
        "Rejected configurations: degree-0 vertices leaving the window, cycles, more than two ends, and a completed fragment while vertices remain. "
        "The DP agrees with brute-force enumeration for all k ≤ 6, n ≤ 11, and for k = 5 up to n = 16 "
        "(e.g. n = 16 gives 780194112). For n = 40 it gives 2 × 11371081212210008988440 = " + ans + ". "
        "Direct enumeration is infeasible, and the sequence's linear recurrence has order around 60, so it cannot be fitted from small brute-force terms.")
code = open('perm/verify44.py').read()
mk('turn44.json', q, 'number', ans, [], expl, code=code, miss=45, wrong=None)
