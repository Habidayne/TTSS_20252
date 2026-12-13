#include "dot_kernels.hpp"

#include <omp.h>

#include <cstring>

namespace tp {

const char* dot_mode_name(DotMode m) {
    switch (m) {
        case DotMode::Seq: return "seq";
        case DotMode::OmpReduction: return "omp_reduction";
        case DotMode::OmpAtomic: return "omp_atomic";
        case DotMode::OmpCritical: return "omp_critical";
        case DotMode::OmpLocalCritical: return "omp_local_critical";
        default: return "omp_racy";
    }
}

bool parse_dot_mode(const char* s, DotMode& out) {
    static const DotMode all[] = {DotMode::Seq, DotMode::OmpReduction, DotMode::OmpAtomic,
                                  DotMode::OmpCritical, DotMode::OmpLocalCritical,
                                  DotMode::OmpRacy};
    for (DotMode m : all)
        if (!std::strcmp(s, dot_mode_name(m))) {
            out = m;
            return true;
        }
    return false;
}

static inline double u01(unsigned long long i) {  // splitmix64 -> [0,1)
    unsigned long long z = i + 0x9E3779B97F4A7C15ULL;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    z ^= z >> 31;
    return (double)(z >> 11) * (1.0 / 9007199254740992.0);
}

void dot_init(double* a, double* b, long long n, bool rand, int threads) {
    omp_set_dynamic(0);
#pragma omp parallel for schedule(static) num_threads(threads)
    for (long long i = 0; i < n; i++) {
        if (rand) {
            a[i] = u01((unsigned long long)(2 * i));
            b[i] = u01((unsigned long long)(2 * i + 1));
        } else {
            a[i] = (double)(i % 10);
            b[i] = (double)(i % 3 + 1);
        }
    }
}

long double dot_reference(const double* a, const double* b, long long n) {
    long double s = 0.0L;
    for (long long i = 0; i < n; i++) s += (long double)a[i] * (long double)b[i];
    return s;
}

double dot_run(DotMode m, const double* a, const double* b, long long n, int threads) {
    omp_set_dynamic(0);
    double s = 0.0;
    switch (m) {
        case DotMode::Seq:
            for (long long i = 0; i < n; i++) s += a[i] * b[i];
            break;
        case DotMode::OmpReduction:
#pragma omp parallel for reduction(+ : s) schedule(static) num_threads(threads)
            for (long long i = 0; i < n; i++) s += a[i] * b[i];
            break;
        case DotMode::OmpAtomic:
#pragma omp parallel for schedule(static) num_threads(threads)
            for (long long i = 0; i < n; i++) {
                const double p = a[i] * b[i];
#pragma omp atomic
                s += p;
            }
            break;
        case DotMode::OmpCritical:
#pragma omp parallel for schedule(static) num_threads(threads)
            for (long long i = 0; i < n; i++) {
                const double p = a[i] * b[i];
#pragma omp critical(dot_sum)
                s += p;
            }
            break;
        case DotMode::OmpLocalCritical:
#pragma omp parallel num_threads(threads)
        {
            double loc = 0.0;
#pragma omp for schedule(static) nowait
            for (long long i = 0; i < n; i++) loc += a[i] * b[i];
#pragma omp critical(dot_sum2)
            s += loc;
        }
        break;
        case DotMode::OmpRacy:
#pragma omp parallel for schedule(static) num_threads(threads)
            for (long long i = 0; i < n; i++) s += a[i] * b[i];  // RACE CONDITION co chu y
            break;
    }
    return s;
}

}  // namespace tp
