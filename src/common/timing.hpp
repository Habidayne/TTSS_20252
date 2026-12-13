#pragma once
#include <chrono>

namespace tp {
// Thoi gian tuong (giay), do bang dong ho don dieu.
inline double now() {
    using clk = std::chrono::steady_clock;
    return std::chrono::duration<double>(clk::now().time_since_epoch()).count();
}
}  // namespace tp
