#pragma once
#include <cmath>

namespace tp {

// Ket qua mot lan tinh tich phan.
struct IntegralResult {
    double value = 0.0;          // gia tri tich phan tinh duoc
    long long evals = 0;         // so lan goi ham f
    double t_init = 0.0;         // thoi gian khoi tao (cap phat, tao danh sach ban dau)
    double t_compute = 0.0;      // thoi gian tinh toan (khong gom khoi tao)
    double imbalance = NAN;      // max/mean thoi gian ban cua cac luong (NAN neu khong do)
};

}  // namespace tp
