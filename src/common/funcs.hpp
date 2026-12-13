// Cac ham thu va gia tri tich phan chinh xac (dung de do sai so that).
#pragma once
#include <cmath>
#include <cstring>

namespace tp {

typedef double (*FuncPtr)(double);

struct Func {
    const char* name;   // f1..f4
    const char* desc;   // mo ta dac tinh
    FuncPtr f;
    double a, b;        // can tich phan
    double exact;       // gia tri chinh xac
};

// f1: ham tron.            nguyen ham: -(x^2+2x+2) e^-x
inline double f1(double x) { return x * x * std::exp(-x); }
// f2: dinh nhon quanh x=0.3 (do rong ~0.01). nguyen ham: 100*atan((x-0.3)/0.01)
inline double f2(double x) { const double d = x - 0.3; return 1.0 / (1e-4 + d * d); }
// f3: dao dong manh gan x=0.01.  nguyen ham: cos(1/x)
inline double f3(double x) { return std::sin(1.0 / x) / (x * x); }
// f4: ky di dao ham o dau mut x=0. nguyen ham: (2/3) x^(3/2)
inline double f4(double x) { return std::sqrt(x); }

inline const Func* all_funcs(int& count) {
    static const Func F[] = {
        {"f1", "x^2*exp(-x) tren [0,10] (tron)", f1, 0.0, 10.0,
         2.0 - 122.0 * std::exp(-10.0)},
        {"f2", "1/(1e-4+(x-0.3)^2) tren [0,1] (dinh nhon)", f2, 0.0, 1.0,
         100.0 * (std::atan(70.0) + std::atan(30.0))},
        {"f3", "sin(1/x)/x^2 tren [0.01,1] (dao dong manh)", f3, 0.01, 1.0,
         std::cos(1.0) - std::cos(100.0)},
        {"f4", "sqrt(x) tren [0,1] (ky di dau mut)", f4, 0.0, 1.0, 2.0 / 3.0},
    };
    count = 4;
    return F;
}

inline const Func* find_func(const char* name) {
    int n = 0;
    const Func* F = all_funcs(n);
    for (int i = 0; i < n; i++)
        if (std::strcmp(F[i].name, name) == 0) return &F[i];
    return nullptr;
}

}  // namespace tp
