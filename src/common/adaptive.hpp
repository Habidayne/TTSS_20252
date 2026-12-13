// Loi Simpson thich nghi dung chung cho ban tuan tu va ban song song,
// de hai ban sinh ra CUNG MOT cay chia doan (kiem thu so sanh duoc chinh xac).
#pragma once
#include <cmath>

#include "funcs.hpp"

namespace tp {

struct Acc {
    double v;       // gia tri tich phan
    long long ev;   // so lan goi f
};

inline double simpson_rule(double a, double b, double fa, double fm, double fb) {
    return (b - a) / 6.0 * (fa + 4.0 * fm + fb);
}

// Tieu chuan dung tren mot doan da biet: |S(left)+S(right)-S(whole)| <= 15*tol.
inline bool accept_interval(double delta, double tol, int depth, int maxdepth,
                            double a, double m, double b) {
    return depth >= maxdepth || std::fabs(delta) <= 15.0 * tol || !(m > a && m < b);
}

// Simpson thich nghi de quy. tol giam mot nua moi muc.
inline Acc adaptive_rec(FuncPtr f, double a, double b, double fa, double fm, double fb,
                        double whole, double tol, int depth, int maxdepth) {
    const double m = 0.5 * (a + b), lm = 0.5 * (a + m), rm = 0.5 * (m + b);
    const double flm = f(lm), frm = f(rm);
    const double left = simpson_rule(a, m, fa, flm, fm);
    const double right = simpson_rule(m, b, fm, frm, fb);
    const double delta = left + right - whole;
    if (accept_interval(delta, tol, depth, maxdepth, a, m, b))
        return {left + right + delta / 15.0, 2};  // ngoai suy Richardson
    Acc l = adaptive_rec(f, a, m, fa, flm, fm, left, 0.5 * tol, depth + 1, maxdepth);
    Acc r = adaptive_rec(f, m, b, fm, frm, fb, right, 0.5 * tol, depth + 1, maxdepth);
    return {l.v + r.v, l.ev + r.ev + 2};
}

// Tinh mot doan [a,b] (3 lan goi ham de khoi tao + de quy).
inline Acc adaptive_chunk(FuncPtr f, double a, double b, double tol, int maxdepth) {
    const double fa = f(a), fb = f(b), fm = f(0.5 * (a + b));
    const double whole = simpson_rule(a, b, fa, fm, fb);
    Acc r = adaptive_rec(f, a, b, fa, fm, fb, whole, tol, 0, maxdepth);
    r.ev += 3;
    return r;
}

// Bien cua doan thu i khi chia deu [a,b] thanh K doan.
inline void chunk_bounds(double a, double b, int K, int i, double& ai, double& bi) {
    const double h = (b - a) / K;
    ai = a + i * h;
    bi = (i == K - 1) ? b : a + (i + 1) * h;
}

}  // namespace tp
