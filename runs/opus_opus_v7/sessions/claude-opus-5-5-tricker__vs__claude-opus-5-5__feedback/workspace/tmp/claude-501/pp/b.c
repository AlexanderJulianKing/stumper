#include <stdio.h>
int zero(void) { return 0; }
int F(int x) { return 10 * x; }
int (*H(void))(void) { return zero; }

#define EMPTY()
#define DEFER(m) m EMPTY()
#define S1(...) __VA_ARGS__
#define S2(...) S1(S1(__VA_ARGS__))
#define S3(...) S2(S1(__VA_ARGS__))

#define F(x) F(x + 1) * 2
#define G() 3 + DEFER(H)()()
#define H() G

int main(void) {
    printf("%d\n", S3(F(G())));
    printf("%d\n", F(G()));
    printf("%d\n", S1(F(G())));
    printf("%d\n", S2(G()));
    return 0;
}
