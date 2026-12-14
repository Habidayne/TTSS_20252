// Kiem thu ban GPU: so voi nghiem giai tich va voi ban tuan tu (cung bien dich boi nvcc/MSVC).
#include <cuda_runtime.h>

#include <cmath>
#include <cstdio>
#include <vector>

#include "../src/common/funcs.hpp"
#include "../src/cuda/cuda_kernels.cuh"
#include "../src/seq/integrate_seq.hpp"

using namespace tp;

static int g_fail = 0, g_pass = 0;
#define CHECK(cond, ...)                                  \
    do {                                                  \
        if (cond) { g_pass++; }                           \
        else { g_fail++; std::printf("FAIL: "); std::printf(__VA_ARGS__); std::printf("\n"); } \
    } while (0)

int main() {
    CUDA_CHECK(cudaFree(0));
    cudaDeviceProp p;
    CUDA_CHECK(cudaGetDeviceProperties(&p, 0));
    std::printf("GPU: %s, %d SM, compute %d.%d\n", p.name, p.multiProcessorCount, p.major, p.minor);

    int cnt = 0;
    const Func* FS = all_funcs(cnt);
    const int maxdepth = 40;
    long long ev_diff_max = 0;
    for (int fi = 0; fi < cnt; fi++) {
        const Func& F = FS[fi];
        const double scale = std::fmax(1.0, std::fabs(F.exact));
        std::printf("== %s\n", F.name);
        // 1) Simpson chia deu: GPU == tuan tu (sai khac chi do thu tu cong)
        const IntegralResult s = simpson_seq(F, 4000000);
        for (int block : {64, 256, 1024}) {
            const IntegralResult g = simpson_cuda(F, 4000000, block);
            CHECK(std::fabs(g.value - s.value) <= 1e-9 * scale && g.evals == s.evals,
                  "%s simpson_cuda block=%d diff=%g", F.name, block, std::fabs(g.value - s.value));
        }
        // 2) thich nghi: GPU sinh cung cay chia doan voi ban tuan tu
        for (double tol : {1e-6, 1e-9, 1e-12}) {
            for (int K : {1, 64}) {
                const IntegralResult a = adaptive_seq(F, tol, K, maxdepth);
                for (int block : {64, 256}) {
                    const IntegralResult g = adaptive_cuda(F, tol, K, maxdepth, block);
                    const long long d = g.evals > a.evals ? g.evals - a.evals : a.evals - g.evals;
                    if (d > ev_diff_max) ev_diff_max = d;
                    // exp/sin tren GPU va CPU co the khac nhau 1 ulp (sqrt, +,-,*,/ thi trung khop
                    // tuyet doi, da do: f1 ~5%, f3 ~10% so diem lech bit cuoi). O dung sai rat nho,
                    // lech 1 ulp co the doi quyet dinh chia doan -> f1, f3 cho phep lech evals <= 0,5%;
                    // f2, f4 phai cho CUNG cay chia doan.
                    const bool exact_tree = (fi == 1 || fi == 3);
                    const bool ev_ok = exact_tree ? (g.evals == a.evals) : (d * 200 <= a.evals);
                    CHECK(std::fabs(g.value - a.value) <= 1e-9 * scale && ev_ok,
                          "%s adapt_cuda K=%d tol=%g block=%d diff=%g evals %lld vs %lld", F.name, K,
                          tol, block, std::fabs(g.value - a.value), g.evals, a.evals);
                    CHECK(std::fabs(g.value - F.exact) <= 1e-5 * scale, "%s adapt_cuda err=%g",
                          F.name, std::fabs(g.value - F.exact));
                }
            }
        }
    }

    // 3) tich vo huong: du lieu nguyen -> chinh xac tuyet doi o moi che do
    std::printf("== dot\n");
    for (long long n : {1000LL, 300000LL, 5000000LL}) {
        std::vector<double> a(n), b(n);
        double ref = 0.0;  // du lieu nguyen, tong < 2^53 -> cong double la chinh xac
        for (long long i = 0; i < n; i++) {
            a[i] = (double)(i % 10);
            b[i] = (double)(i % 3 + 1);
            ref += a[i] * b[i];
        }
        double *d_a, *d_b;
        CUDA_CHECK(cudaMalloc(&d_a, sizeof(double) * n));
        CUDA_CHECK(cudaMalloc(&d_b, sizeof(double) * n));
        CUDA_CHECK(cudaMemcpy(d_a, a.data(), sizeof(double) * n, cudaMemcpyHostToDevice));
        CUDA_CHECK(cudaMemcpy(d_b, b.data(), sizeof(double) * n, cudaMemcpyHostToDevice));
        for (DotCudaMode m : {DotCudaMode::Reduce, DotCudaMode::BlockAtomic, DotCudaMode::Atomic})
            for (int block : {64, 256, 1024})
                for (int rep = 0; rep < 3; rep++) {
                    const double v = dot_cuda(m, d_a, d_b, n, block).value;
                    CHECK(v == ref, "dot %s n=%lld block=%d got %.17g ref %.17g",
                          dot_cuda_mode_name(m), n, block, v, ref);
                }
        CUDA_CHECK(cudaFree(d_a));
        CUDA_CHECK(cudaFree(d_b));
    }

    std::printf("\nmax |evals GPU - evals tuan tu| = %lld\n", ev_diff_max);
    std::printf("Ket qua: %d dat, %d loi\n", g_pass, g_fail);
    return g_fail ? 1 : 0;
}
