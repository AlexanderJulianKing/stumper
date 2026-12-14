#include <stdio.h>
int zero(void) { return 0; }
int (*NEXT_I(void))(void) { return zero; }
#define EMPTY()
#define DEFER(id) id EMPTY()
#define E1(...) __VA_ARGS__
#define E2(...) E1(E1(__VA_ARGS__))
#define E3(...) E2(E2(__VA_ARGS__))
#define NEXT() 1 + DEFER(NEXT_I)()()
#define NEXT_I() NEXT
int main(void) {
    printf("%d\n", E3(NEXT()));
    return 0;
}
