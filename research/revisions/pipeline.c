// D1: deterministic integer routing. Domain: arguments 0 through 101.
#include <stdio.h>
#include <stdlib.h>

static int adjust0(int x) { return x < 4 ? x + 2 : x; }
static int adjust1(int x) { return x % 3 == 0 ? x + 3 : x; }
static int adjust2(int x) { return x >= 12 ? x - 3 : x; }
static int adjust3(int x) { return x == 6 ? 11 : x; }
static int adjust4(int x) { return x & 1 ? 2 * x : x; }
static int adjust5(int x) { return x > 9 && x < 13 ? 4 : x; }

static int decide0(int x) {
    int y = adjust0(x);
    if (x < 5) return y + 10;
    return y + 1;
}
static int decide1(int x) {
    int y = adjust1(x);
    if (x >= 9) return y + 10;
    return y + 1;
}
static int decide2(int x) {
    int y = adjust2(x);
    if (x <= 11) return y + 10;
    return y + 1;
}
static int decide3(int x) {
    int y = adjust3(x);
    if (x > 3) return y + 10;
    return y + 1;
}
static int decide4(int x) {
    int y = adjust4(x);
    if (x == 7) return y + 10;
    return y + 1;
}
static int decide5(int x) {
    int y = adjust5(x);
    if (x != 14) return y + 10;
    return y + 1;
}

static int finalize(int v) {
    if (v > 20) return 3 * v;
    return 2 * v;
}

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    int n = atoi(argv[1]);
    if (n < 0 || n >= 102) return 1;
    int x = n % 17;
    int v;
    switch (n / 17) {
    case 0: v = decide0(x); break;
    case 1: v = decide1(x); break;
    case 2: v = decide2(x); break;
    case 3: v = decide3(x); break;
    case 4: v = decide4(x); break;
    default: v = decide5(x); break;
    }
    printf("%d\n", finalize(v));
    return 0;
}
