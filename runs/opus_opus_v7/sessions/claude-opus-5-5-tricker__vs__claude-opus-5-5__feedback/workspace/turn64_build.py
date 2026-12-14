import sys
sys.path.insert(0, 'tools')
from mk import mk
prog = '''fun main() {
    val a: Int? = 127
    val b: Int? = 127
    val c: Int? = 128
    val d: Int? = 128
    print("${a === b} ${c === d} ")
    print("${'a' + 2} ")
    print("${(-7) % 3} ${(-7).mod(3)} ")
    print("${(1..10 step 4).toList()} ${(10 downTo 1 step 4).toList()} ")
    print("${7 / 2 * 2.0} ")
    println("${1 + 2}" + 3)
}
'''
q = ("What does this Kotlin program (Kotlin 1.9 on the JVM, default settings) print? It compiles, with warnings only.\n\n```kotlin\n" + prog + "```")
ans = "true false c -1 2 [1, 5, 9] [10, 6, 2] 6.0 33"
expl = ("Nullable Int values are boxed as java.lang.Integer via Integer.valueOf, which caches values from -128 to 127. "
        "So the two boxed 127s are the same object (=== is true) and the two boxed 128s are different objects (false). "
        "'a' + 2 is the Char c. In Kotlin, % is the remainder and takes the sign of the dividend, giving -1, while mod() (Kotlin 1.5+) takes the sign of the divisor, giving 2. "
        "1..10 step 4 is [1, 5, 9] and 10 downTo 1 step 4 is [10, 6, 2]. "
        "7 / 2 is integer division, 3, and 3 * 2.0 = 6.0. \"${1 + 2}\" + 3 is \"3\" + 3 = \"33\". Output: " + ans)
code = r'''def kmod(a, b): return a % b          # floor-mod (sign of divisor)
def krem(a, b): return a - b * int(a / b)   # truncated remainder (sign of dividend)
parts = []
parts.append("true" if -128 <= 127 <= 127 else "false")   # Integer cache covers 127
parts.append("true" if -128 <= 128 <= 127 else "false")   # 128 is outside the cache
parts.append(chr(ord('a') + 2))
parts.append(str(krem(-7, 3))); parts.append(str(kmod(-7, 3)))
parts.append(str(list(range(1, 11, 4))).replace("'", ""))
parts.append(str(list(range(10, 0, -4))))
parts.append(repr(float((7 // 2) * 2.0)))
parts.append(str(1 + 2) + "3")
print(" ".join(parts))
'''
mk('turn64.json', q, 'text', ans, [], expl, code=code, miss=8, wrong='true true c -1 2 [1, 5, 9] [10, 6, 2] 6.0 33')
