import sys
sys.path.insert(0, 'tools')
from mk import mk
prog = '''-module(t).
-export([main/0]).

main() ->
    L = lists:sort([b, 2, "ab", {1}, 1.0, [], a, 3, {0, 9}, #{k => 1}]),
    io:format("~w~n", [L]),
    io:format("~w ~w ~w~n", [-7 div 2, -7 rem 2, 7 / 2]).
'''
q = ("What does calling t:main() print in Erlang/OTP 26?\n\n```erlang\n" + prog + "```\n\nGive both output lines, separated by ' | '.")
ans = "[1.0,2,3,a,b,{1},{0,9},#{k=>1},[],[97,98]] | -3 -1 3.5"
expl = ("Erlang's standard term order is number < atom < reference < fun < port < pid < tuple < map < nil ([]) < list < bit string. "
        "Numbers compare by value (1.0 < 2 < 3) and atoms alphabetically (a < b). "
        "Tuples are compared by size first, so {1} < {0,9}. Then comes the map, then [], then the list \"ab\", which ~w prints as [97,98]. "
        "~w writes the map as #{k=>1}. div truncates toward zero, so -7 div 2 = -3. rem takes the sign of the dividend, so -7 rem 2 = -1. "
        "/ always yields a float: 3.5. Output: " + ans)
code = r'''# Erlang term order: number < atom < tuple (by size, then elements) < map < [] < list
nums = sorted([2, 1.0, 3]); atoms = sorted(["a", "b"]); tuples = sorted([(1,), (0, 9)], key=lambda t: (len(t), t))
def fmt_num(x): return repr(x) if isinstance(x, float) else str(x)
items = [fmt_num(x) for x in nums] + atoms + ["{" + ",".join(map(str, t)) + "}" for t in tuples] + ["#{k=>1}", "[]", "[97,98]"]
line1 = "[" + ",".join(items) + "]"
line2 = "%d %d %s" % (int(-7 / 2), -7 - 2 * int(-7 / 2), repr(7 / 2))
print(line1 + " | " + line2)
'''
mk('turn66.json', q, 'text', ans, [], expl, code=code, miss=10, wrong='[1.0,2,3,a,b,{1},{0,9},#{k=>1},[],"ab"] | -3 -1 3.5')
