#include "integrate_omp.hpp"

#include <omp.h>

#include <algorithm>
#include <cstring>
#include <vector>

#include "../common/adaptive.hpp"
#include "../common/timing.hpp"

namespace tp {

bool parse_sched(const char* s, Sched& out) {
    if (!std::strcmp(s, "static")) out = Sched::Static;
    else if (!std::strcmp(s, "dynamic")) out = Sched::Dynamic;
    else if (!std::strcmp(s, "guided")) out = Sched::Guided;
    else return false;
    return true;
}

const char* sched_name(Sched s) {
    switch (s) {
        case Sched::Static: return "static";
        case Sched::Dynamic: return "dynamic";
        default: return "guided";
    }
}

// Dat schedule(runtime) theo tham so de co the so sanh static/dynamic/guided.
static void set_sched(Sched s, int chunk) {
    omp_sched_t k = omp_sched_static;
    if (s == Sched::Dynamic) k = omp_sched_dynamic;
    else if (s == Sched::Guided) k = omp_sched_guided;
    omp_set_schedule(k, chunk);  // chunk = 0: mac dinh
}

// ---------------------------------------------------------------- chia deu
IntegralResult trapezoid_omp(const Func& F, long long n, int threads, Sched sc, int chunk) {
    IntegralResult r;
    omp_set_dynamic(0);
    set_sched(sc, chunk);
    const double h = (F.b - F.a) / (double)n;
    const double t0 = now();
    double s = 0.5 * (F.f(F.a) + F.f(F.b));
#pragma omp parallel for reduction(+ : s) schedule(runtime) num_threads(threads)
    for (long long i = 1; i < n; i++) s += F.f(F.a + (double)i * h);
    r.value = h * s;
    r.t_compute = now() - t0;
    r.evals = n + 1;
    return r;
}

IntegralResult simpson_omp(const Func& F, long long n, int threads, Sched sc, int chunk) {
    IntegralResult r;
    if (n % 2) n++;
    omp_set_dynamic(0);
    set_sched(sc, chunk);
    const double h = (F.b - F.a) / (double)n;
    const double t0 = now();
    double s = F.f(F.a) + F.f(F.b);
#pragma omp parallel for reduction(+ : s) schedule(runtime) num_threads(threads)
    for (long long i = 1; i < n; i++) s += ((i & 1) ? 4.0 : 2.0) * F.f(F.a + (double)i * h);
    r.value = h / 3.0 * s;
    r.t_compute = now() - t0;
    r.evals = n + 1;
    return r;
}

// ------------------------------------------------- thich nghi cach A: presplit
IntegralResult adaptive_presplit_omp(const Func& F, double tol, int K, int threads, Sched sc,
                                     int chunk, int maxdepth) {
    IntegralResult r;
    omp_set_dynamic(0);
    set_sched(sc, chunk);
    const double tolk = tol / K;
    // mang thoi gian ban moi luong, dem them de tranh false sharing (8 double = 64 byte)
    const double ti0 = now();
    std::vector<double> busy((size_t)threads * 8, 0.0);
    r.t_init = now() - ti0;

    double sum = 0.0;
    long long ev = 0;
    const double t0 = now();
#pragma omp parallel num_threads(threads)
    {
        const int tid = omp_get_thread_num();
#pragma omp for schedule(runtime) reduction(+ : sum, ev)
        for (int i = 0; i < K; i++) {
            const double s0 = now();
            double ai, bi;
            chunk_bounds(F.a, F.b, K, i, ai, bi);
            Acc c = adaptive_chunk(F.f, ai, bi, tolk, maxdepth);
            sum += c.v;
            ev += c.ev;
            busy[(size_t)tid * 8] += now() - s0;
        }
    }
    r.t_compute = now() - t0;
    r.value = sum;
    r.evals = ev;
    double mx = 0.0, tot = 0.0;
    for (int t = 0; t < threads; t++) {
        mx = std::max(mx, busy[(size_t)t * 8]);
        tot += busy[(size_t)t * 8];
    }
    r.imbalance = (tot > 0.0) ? mx / (tot / threads) : NAN;
    return r;
}

// ---------------------------------------------------- thich nghi cach B: task
static Acc rec_task(FuncPtr f, double a, double b, double fa, double fm, double fb, double whole,
                    double tol, int depth, int maxdepth, int cutoff) {
    const double m = 0.5 * (a + b), lm = 0.5 * (a + m), rm = 0.5 * (m + b);
    const double flm = f(lm), frm = f(rm);
    const double left = simpson_rule(a, m, fa, flm, fm);
    const double right = simpson_rule(m, b, fm, frm, fb);
    const double delta = left + right - whole;
    if (accept_interval(delta, tol, depth, maxdepth, a, m, b))
        return {left + right + delta / 15.0, 2};
    Acc l, rr;
    if (depth < cutoff) {
#pragma omp task shared(l) firstprivate(f, a, m, fa, flm, fm, left, tol, depth, maxdepth, cutoff)
        l = rec_task(f, a, m, fa, flm, fm, left, 0.5 * tol, depth + 1, maxdepth, cutoff);
        rr = rec_task(f, m, b, fm, frm, fb, right, 0.5 * tol, depth + 1, maxdepth, cutoff);
#pragma omp taskwait
    } else {
        l = adaptive_rec(f, a, m, fa, flm, fm, left, 0.5 * tol, depth + 1, maxdepth);
        rr = adaptive_rec(f, m, b, fm, frm, fb, right, 0.5 * tol, depth + 1, maxdepth);
    }
    return {l.v + rr.v, l.ev + rr.ev + 2};
}

IntegralResult adaptive_task_omp(const Func& F, double tol, int threads, int cutoff,
                                 int maxdepth) {
    IntegralResult r;
    omp_set_dynamic(0);
    const double t0 = now();
    const double fa = F.f(F.a), fb = F.f(F.b), fm = F.f(0.5 * (F.a + F.b));
    const double whole = simpson_rule(F.a, F.b, fa, fm, fb);
    Acc res{0.0, 0};
#pragma omp parallel num_threads(threads)
#pragma omp single
    { res = rec_task(F.f, F.a, F.b, fa, fm, fb, whole, tol, 0, maxdepth, cutoff); }
    r.value = res.v;
    r.evals = res.ev + 3;
    r.t_compute = now() - t0;
    return r;
}

// ------------------------------------------------ thich nghi cach C: worklist
namespace {
struct Item {
    double a, b, fa, fm, fb, whole;
};
const long long MINPAR = 256;  // duoi nguong nay chay tuan tu de tranh overhead

// Prefix sum loai tru song song theo khoi. Tra ve tong.
long long exclusive_scan(const std::vector<int>& flag, std::vector<int>& pos, long long n,
                         int threads) {
    if (n < MINPAR) {
        long long run = 0;
        for (long long i = 0; i < n; i++) {
            pos[i] = (int)run;
            run += flag[i];
        }
        return run;
    }
    std::vector<long long> bs((size_t)threads + 1, 0);
    long long total = 0;
#pragma omp parallel num_threads(threads)
    {
        const int t = omp_get_thread_num(), nt = omp_get_num_threads();
        const long long lo = n * t / nt, hi = n * (t + 1) / nt;
        long long run = 0;
        for (long long i = lo; i < hi; i++) {
            pos[i] = (int)run;
            run += flag[i];
        }
        bs[t + 1] = run;
#pragma omp barrier
#pragma omp single
        {
            for (int k = 0; k < nt; k++) bs[k + 1] += bs[k];
            total = bs[nt];
        }
        const long long off = bs[t];
        for (long long i = lo; i < hi; i++) pos[i] += (int)off;
    }
    return total;
}
}  // namespace

IntegralResult adaptive_worklist_omp(const Func& F, double tol, int K, int threads,
                                     int maxdepth) {
    IntegralResult r;
    omp_set_dynamic(0);
    const double ti0 = now();
    std::vector<Item> cur((size_t)K), next, child;
    std::vector<int> flag, pos;
    r.t_init = now() - ti0;

    const double t0 = now();
    double sum = 0.0;
    long long ev = 3LL * K;
    // muc 0: K doan deu
#pragma omp parallel for schedule(static) num_threads(threads)
    for (int i = 0; i < K; i++) {
        double ai, bi;
        chunk_bounds(F.a, F.b, K, i, ai, bi);
        const double fa = F.f(ai), fb = F.f(bi), fm = F.f(0.5 * (ai + bi));
        cur[(size_t)i] = {ai, bi, fa, fm, fb, simpson_rule(ai, bi, fa, fm, fb)};
    }
    long long n = K;
    int level = 0;
    while (n > 0) {
        const double tol_l = (tol / K) / std::ldexp(1.0, level);
        child.resize((size_t)(2 * n));
        flag.resize((size_t)n);
        pos.resize((size_t)n);
        const int lvl = level;
#pragma omp parallel for schedule(static) reduction(+ : sum, ev) num_threads(threads) if (n >= MINPAR)
        for (long long i = 0; i < n; i++) {
            const Item& it = cur[(size_t)i];
            const double m = 0.5 * (it.a + it.b), lm = 0.5 * (it.a + m), rm = 0.5 * (m + it.b);
            const double flm = F.f(lm), frm = F.f(rm);
            const double left = simpson_rule(it.a, m, it.fa, flm, it.fm);
            const double right = simpson_rule(m, it.b, it.fm, frm, it.fb);
            const double delta = left + right - it.whole;
            ev += 2;
            if (accept_interval(delta, tol_l, lvl, maxdepth, it.a, m, it.b)) {
                sum += left + right + delta / 15.0;
                flag[(size_t)i] = 0;
            } else {
                flag[(size_t)i] = 1;
                child[(size_t)(2 * i)] = {it.a, m, it.fa, flm, it.fm, left};
                child[(size_t)(2 * i + 1)] = {m, it.b, it.fm, frm, it.fb, right};
            }
        }
        const long long cnt = exclusive_scan(flag, pos, n, threads);
        next.resize((size_t)(2 * cnt));
#pragma omp parallel for schedule(static) num_threads(threads) if (n >= MINPAR)
        for (long long i = 0; i < n; i++) {
            if (flag[(size_t)i]) {
                next[(size_t)(2 * (long long)pos[(size_t)i])] = child[(size_t)(2 * i)];
                next[(size_t)(2 * (long long)pos[(size_t)i] + 1)] = child[(size_t)(2 * i + 1)];
            }
        }
        cur.swap(next);
        n = 2 * cnt;
        level++;
    }
    r.t_compute = now() - t0;
    r.value = sum;
    r.evals = ev;
    return r;
}

}  // namespace tp
