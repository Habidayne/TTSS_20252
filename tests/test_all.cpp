// Kiem thu dung/sai: so voi nghiem giai tich, so voi ban tuan tu, lap lai nhieu so luong.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>

#include "../src/common/funcs.hpp"
#include "../src/dot/dot_kernels.hpp"
#include "../src/omp/integrate_omp.hpp"
#include "../src/seq/integrate_seq.hpp"

using namespace tp;

static int g_fail = 0, g_pass = 0;
#define CHECK(cond, ...)                                  \
    do {                                                  \
        if (cond) { g_pass++; }                           \
        else { g_fail++; std::printf("FAIL: "); std::printf(__VA_ARGS__); std::printf("\n"); } \
    } while (0)

int main() {
    int cnt = 0;
    const Func* FS = all_funcs(cnt);
    const std::vector<int> TH = {1, 2, 3, 4, 7, 12};
    const int maxdepth = 40;

    for (int fi = 0; fi < cnt; fi++) {
        const Func& F = FS[fi];
        std::printf("== %s: %s (exact=%.15g)\n", F.name, F.desc, F.exact);
        const double scale = std::fmax(1.0, std::fabs(F.exact));

        // 1) chia deu: Simpson va hinh thang gan dung nghiem
        IntegralResult s = simpson_seq(F, 4000000);
        // f4 co ky di dau mut: hoi tu cham (O(h^1.5)) nen dung sai rong hon
        const double tol_u = (fi == 3) ? 1e-6 : 1e-7;
        CHECK(std::fabs(s.value - F.exact) <= tol_u * scale, "%s simpson_seq err=%g", F.name,
              std::fabs(s.value - F.exact));
        IntegralResult t = trapezoid_seq(F, 4000000);
        CHECK(std::fabs(t.value - F.exact) <= 1e-5 * scale, "%s trap_seq err=%g", F.name,
              std::fabs(t.value - F.exact));

        for (int P : TH) {
            // 2) chia deu song song == tuan tu
            for (Sched sc : {Sched::Static, Sched::Dynamic, Sched::Guided}) {
                IntegralResult so = simpson_omp(F, 4000000, P, sc, sc == Sched::Dynamic ? 1000 : 0);
                CHECK(std::fabs(so.value - s.value) <= 1e-9 * scale,
                      "%s simpson_omp P=%d %s diff=%g", F.name, P, sched_name(sc),
                      std::fabs(so.value - s.value));
                IntegralResult to = trapezoid_omp(F, 4000000, P, sc, 0);
                CHECK(std::fabs(to.value - t.value) <= 1e-9 * scale,
                      "%s trap_omp P=%d %s diff=%g", F.name, P, sched_name(sc),
                      std::fabs(to.value - t.value));
            }
        }

        // 3) thich nghi: dung nghiem, va cac cach song song cho CUNG cay chia doan voi ban tuan tu
        for (double tol : {1e-6, 1e-9}) {
            const int K = 64;
            IntegralResult aseq = adaptive_seq(F, tol, K, maxdepth);
            IntegralResult aseq1 = adaptive_seq(F, tol, 1, maxdepth);
            CHECK(std::fabs(aseq.value - F.exact) <= 1e-5 * scale, "%s adapt_seq K=%d tol=%g err=%g",
                  F.name, K, tol, std::fabs(aseq.value - F.exact));
            CHECK(std::fabs(aseq1.value - F.exact) <= 1e-5 * scale, "%s adapt_seq K=1 tol=%g err=%g",
                  F.name, tol, std::fabs(aseq1.value - F.exact));
            for (int P : TH) {
                for (Sched sc : {Sched::Static, Sched::Dynamic, Sched::Guided}) {
                    IntegralResult a = adaptive_presplit_omp(F, tol, K, P, sc, 1, maxdepth);
                    CHECK(std::fabs(a.value - aseq.value) <= 1e-9 * scale && a.evals == aseq.evals,
                          "%s presplit P=%d %s tol=%g diff=%g evals %lld vs %lld", F.name, P,
                          sched_name(sc), tol, std::fabs(a.value - aseq.value), a.evals, aseq.evals);
                }
                IntegralResult w = adaptive_worklist_omp(F, tol, K, P, maxdepth);
                CHECK(std::fabs(w.value - aseq.value) <= 1e-9 * scale && w.evals == aseq.evals,
                      "%s worklist P=%d tol=%g diff=%g evals %lld vs %lld", F.name, P, tol,
                      std::fabs(w.value - aseq.value), w.evals, aseq.evals);
                for (int cutoff : {0, 4, 12}) {
                    IntegralResult k = adaptive_task_omp(F, tol, P, cutoff, maxdepth);
                    CHECK(std::fabs(k.value - aseq1.value) <= 1e-9 * scale && k.evals == aseq1.evals,
                          "%s task P=%d cutoff=%d tol=%g diff=%g evals %lld vs %lld", F.name, P,
                          cutoff, tol, std::fabs(k.value - aseq1.value), k.evals, aseq1.evals);
                }
            }
        }
    }

    // 4) tich vo huong: tat ca che do dung (tru omp_racy) va lap lai on dinh
    std::printf("== dot\n");
    for (bool rnd : {false, true}) {
        const long long n = 300000;
        std::vector<double> a(n), b(n);
        dot_init(a.data(), b.data(), n, rnd, 4);
        const long double ref = dot_reference(a.data(), b.data(), n);
        const DotMode modes[] = {DotMode::Seq, DotMode::OmpReduction, DotMode::OmpAtomic,
                                 DotMode::OmpCritical, DotMode::OmpLocalCritical};
        for (DotMode m : modes) {
            for (int P : TH) {
                for (int rep = 0; rep < 3; rep++) {
                    double v = dot_run(m, a.data(), b.data(), n, P);
                    long double err = std::fabs((long double)v - ref) / std::fabs(ref);
                    // du lieu nguyen: ket qua phai chinh xac tuyet doi; du lieu ngau nhien: sai so lam tron nho
                    CHECK(rnd ? (err <= 1e-12L) : (err == 0.0L), "dot %s P=%d data=%s rel_err=%Lg",
                          dot_mode_name(m), P, rnd ? "rand" : "int", err);
                }
            }
        }
    }
    // du lieu nguyen, n lon hon: omp_reduction/local_critical phai khop chinh xac
    {
        const long long n = 5000000;
        std::vector<double> a(n), b(n);
        dot_init(a.data(), b.data(), n, false, 4);
        const long double ref = dot_reference(a.data(), b.data(), n);
        for (int P : TH) {
            CHECK((long double)dot_run(DotMode::OmpReduction, a.data(), b.data(), n, P) == ref,
                  "dot reduction n=%lld P=%d", n, P);
            CHECK((long double)dot_run(DotMode::OmpLocalCritical, a.data(), b.data(), n, P) == ref,
                  "dot local_critical n=%lld P=%d", n, P);
        }
    }

    std::printf("\nKET QUA: %d dat, %d loi\n", g_pass, g_fail);
    return g_fail ? 1 : 0;
}
