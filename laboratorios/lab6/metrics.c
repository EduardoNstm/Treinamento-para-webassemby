#include <emscripten/emscripten.h>
#include <math.h>
#include <stdint.h>

EMSCRIPTEN_KEEPALIVE
double average(const int32_t *values, int length) {
    if (!values || length <= 0) {
        return NAN;
    }

    /* Accumulate in 64 bits so adding signed 32-bit values cannot overflow. */
    int64_t total = 0;
    for (int i = 0; i < length; i++) {
        total += values[i];
    }
    return (double)total / length;
}

EMSCRIPTEN_KEEPALIVE
double maximum(const int32_t *values, int length) {
    if (!values || length <= 0) {
        return NAN;
    }

    int32_t result = values[0];
    for (int i = 1; i < length; i++) {
        if (values[i] > result) {
            result = values[i];
        }
    }
    return result;
}

EMSCRIPTEN_KEEPALIVE
int count_above(const int32_t *values, int length, int32_t threshold) {
    if (!values || length <= 0) {
        return 0;
    }

    int count = 0;
    for (int i = 0; i < length; i++) {
        if (values[i] > threshold) {
            count++;
        }
    }
    return count;
}

EMSCRIPTEN_KEEPALIVE
double minimum(const int32_t *values, int length) {
    if (!values || length <= 0) {
        return NAN;
    }

    int32_t result = values[0];
    for (int i = 1; i < length; i++) {
        if (values[i] < result) {
            result = values[i];
        }
    }
    return result;
}

EMSCRIPTEN_KEEPALIVE
double value_range(const int32_t *values, int length) {
    /* Both operands are already doubles, so the full int32 range fits. */
    return maximum(values, length) - minimum(values, length);
}

#ifdef METRICS_SANDBOX
#include <stdio.h>

int main(void) {
    const int32_t values[] = {4, 12, -3, 8, 15, 6};
    const int length = sizeof(values) / sizeof(values[0]);
    const int32_t threshold = 7;

    puts("Input: 4, 12, -3, 8, 15, 6");
    printf("Threshold: %d\n", threshold);
    printf("Average: %.2f\n", average(values, length));
    printf("Maximum: %.0f\n", maximum(values, length));
    printf("Above threshold: %d\n", count_above(values, length, threshold));
    printf("Minimum: %.0f\n", minimum(values, length));
    printf("Range: %.0f\n", value_range(values, length));
    return 0;
}
#endif
