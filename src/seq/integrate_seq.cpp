#include "integrate_seq.hpp"

#include "../common/adaptive.hpp"
#include "../common/timing.hpp"

namespace tp {

IntegralResult trapezoid_seq(const Func& F, long long n) {
    IntegralResult r;
    const double h = (F.b - F.a) / (double)n;
    const double t0 = now();
    double s = 0.5 * (F.f(F.a) + F.f(F.b));
    for (long long i = 1; i < n; i++) s += F.f(F.a + (double)i * h);
    r.value = h * s;
    r.t_compute = now() - t0;
    r.evals = n + 1;
    return r;
}

IntegralResult simpson_seq(const Func& F, long long n) {
    IntegralResult r;
    if (n % 2) n++;
    const double h = (F.b - F.a) / (double)n;
    const double t0 = now();
    double s = F.f(F.a) + F.f(F.b);
    for (long long i = 1; i < n; i++) s += ((i & 1) ? 4.0 : 2.0) * F.f(F.a + (double)i * h);
    r.value = h / 3.0 * s;
    r.t_compute = now() - t0;
    r.evals = n + 1;
    return r;
}

IntegralResult adaptive_seq(const Func& F, double tol, int K, int maxdepth) {
    IntegralResult r;
    const double tolk = tol / K;
    const double t0 = now();
    double sum = 0.0;
    long long ev = 0;
    for (int i = 0; i < K; i++) {
        double ai, bi;
        chunk_bounds(F.a, F.b, K, i, ai, bi);
        Acc c = adaptive_chunk(F.f, ai, bi, tolk, maxdepth);
        sum += c.v;
        ev += c.ev;
    }
    r.value = sum;
    r.evals = ev;
    r.t_compute = now() - t0;
    return r;
}

}  // namespace tp
