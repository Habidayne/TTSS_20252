#pragma once
#include "../common/funcs.hpp"
#include "../common/result.hpp"

namespace tp {

// Hinh thang hop, chia deu n doan.
IntegralResult trapezoid_seq(const Func& F, long long n);
// Simpson hop, chia deu n doan (n duoc lam chan).
IntegralResult simpson_seq(const Func& F, long long n);
// Simpson thich nghi tuan tu: chia deu K doan lon, moi doan chay thich nghi de quy
// voi dung sai tol/K. K=1 la thich nghi tren ca doan [a,b].
IntegralResult adaptive_seq(const Func& F, double tol, int K, int maxdepth);

}  // namespace tp
