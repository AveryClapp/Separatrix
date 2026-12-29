// D2: adjacent execution without data flow between kernels.
#include <stdio.h>
#include <stdlib.h>

static int clamp(int x) {
    if (x > 40) return 40;
    return x;
}
static int tariff(int x) {
    if (x < 24) return x * 3;
    return 72 + (x - 24) * 5;
}
static int pulse(int x) {
    if (x >= 13 && x < 21) return 7;
    return 0;
}
static int quantize(int x) {
    if (x % 8 >= 4) return x / 8 + 1;
    return x / 8;
}
static int cycle(int x) {
    if (x % 11 < 5) return 3;
    return -3;
}
static int ramp(int x) {
    if (x <= 32) return 2 * x;
    return 128 - 2 * x;
}

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    int x = atoi(argv[1]);
    if (x < 0 || x > 64) return 1;
    int a = clamp(x);
    int b = tariff(x);
    int c = pulse(x);
    int d = quantize(x);
    int e = cycle(x);
    int f = ramp(x);
    printf("%d %d %d %d %d %d\n", a, b, c, d, e, f);
    return 0;
}
