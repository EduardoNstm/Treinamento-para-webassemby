#include <algorithm>
#include <cmath>
#include <cstdint>
#include <numeric>

extern "C" {

double average(const int32_t* values, int length) {
    if (!values || length <= 0) return NAN;

    // The initial value sets the accumulator width, even on wasm32.
    const auto sum = std::accumulate(values, values + length, int64_t{0});
    return static_cast<double>(sum) / length;
}

double max_value(const int32_t* values, int length) {
    if (!values || length <= 0) return NAN;
    return *std::max_element(values, values + length);
}

double min_value(const int32_t* values, int length) {
    if (!values || length <= 0) return NAN;
    return *std::min_element(values, values + length);
}

int count_greater_than(const int32_t* values, int length, int32_t threshold) {
    if (!values || length <= 0) return 0;
    return std::count_if(values, values + length, [threshold](int32_t value) {
        return value > threshold;
    });
}

}  // extern "C"
