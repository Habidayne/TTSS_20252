// Bai chung A1 tren GPU: tich vo huong. Tach rieng thoi gian khoi tao (CPU), chep du lieu
// sang GPU (t_copy_s) va tinh (t_compute_s = kernel + doc ket qua ve CPU).
#include <cuda_runtime.h>

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

#include "common/timing.hpp"
#include "cuda/cuda_kernels.cuh"

using namespace tp;

static double u01(unsigned long long i) {  // giong dot_kernels.cpp (splitmix64 -> [0,1))
    unsigned long long z = i + 0x9E3779B97F4A7C15ULL;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    z ^= z >> 31;
    return (double)(z >> 11) * (1.0 / 9007199254740992.0);
}

// Tong Neumaier (bu sai so) lam tham chieu: MSVC khong co long double 80 bit.
static double dot_ref(const double* a, const double* b, long long n) {
    double s = 0.0, c = 0.0;
    for (long long i = 0; i < n; i++) {
        const double x = a[i] * b[i], t = s + x;
        c += (std::fabs(s) >= std::fabs(x)) ? (s - t) + x : (x - t) + s;
        s = t;
    }
    return s + c;
}

static void usage() {
    std::fprintf(stderr,
                 "dot_cuda --mode seq|cuda_reduce|cuda_block_atomic|cuda_atomic --n N [--block B]\n"
                 "         [--reps R] [--warmup W] [--data int|rand] [--label L] [--header]\n");
}

int main(int argc, char** argv) {
    std::string mode_s = "cuda_reduce", label = "cuda", data = "int";
    long long n = 1000000;
    int block = 256, reps = 5, warmup = 1;
    bool header = false;
    for (int i = 1; i < argc; i++) {
        const char* k = argv[i];
        auto val = [&](void) -> const char* { return (i + 1 < argc) ? argv[++i] : ""; };
        if (!std::strcmp(k, "--mode")) mode_s = val();
        else if (!std::strcmp(k, "--n")) n = (long long)std::atof(val());
        else if (!std::strcmp(k, "--block")) block = std::atoi(val());
        else if (!std::strcmp(k, "--reps")) reps = std::atoi(val());
        else if (!std::strcmp(k, "--warmup")) warmup = std::atoi(val());
        else if (!std::strcmp(k, "--data")) data = val();
        else if (!std::strcmp(k, "--label")) label = val();
        else if (!std::strcmp(k, "--header")) header = true;
        else { usage(); return 2; }
    }
    const bool seq = (mode_s == "seq"), rnd = (data == "rand");
    DotCudaMode mode = DotCudaMode::Reduce;
    if (!seq && !parse_dot_cuda_mode(mode_s.c_str(), mode)) { usage(); return 2; }
    if (block < 32 || block > 1024 || block % 32) { usage(); return 2; }
    if (!seq) CUDA_CHECK(cudaFree(0));  // tao CUDA context truoc khi do

    // Khoi tao tren CPU, bo nho ghim (pinned) de chep sang GPU nhanh.
    const double ti0 = now();
    double *a, *b;
    CUDA_CHECK(cudaMallocHost(&a, sizeof(double) * n));
    CUDA_CHECK(cudaMallocHost(&b, sizeof(double) * n));
    for (long long i = 0; i < n; i++) {
        a[i] = rnd ? u01((unsigned long long)(2 * i)) : (double)(i % 10);
        b[i] = rnd ? u01((unsigned long long)(2 * i + 1)) : (double)(i % 3 + 1);
    }
    const double t_init = now() - ti0;
    const double ref = dot_ref(a, b, n);

    double t_copy = 0.0, *d_a = nullptr, *d_b = nullptr;
    if (!seq) {
        const double tc0 = now();
        CUDA_CHECK(cudaMalloc(&d_a, sizeof(double) * n));
        CUDA_CHECK(cudaMalloc(&d_b, sizeof(double) * n));
        CUDA_CHECK(cudaMemcpy(d_a, a, sizeof(double) * n, cudaMemcpyHostToDevice));
        CUDA_CHECK(cudaMemcpy(d_b, b, sizeof(double) * n, cudaMemcpyHostToDevice));
        t_copy = now() - tc0;
    }

    auto run = [&](void) -> DotTimes {
        if (!seq) return dot_cuda(mode, d_a, d_b, n, block);
        DotTimes r;
        const double t0 = now();
        double s = 0.0;
        for (long long i = 0; i < n; i++) s += a[i] * b[i];
        r.value = s;
        r.t_compute = now() - t0;
        return r;
    };

    if (header)
        std::printf("label,mode,data,n,threads,rep,t_init_s,t_copy_s,t_compute_s,t_total_s,value,ref,rel_err\n");
    for (int w = 0; w < warmup; w++) (void)run();
    for (int rep = 0; rep < reps; rep++) {
        const DotTimes r = run();
        const double rel = std::fabs(r.value - ref) / (std::fabs(ref) > 0 ? std::fabs(ref) : 1.0);
        std::printf("%s,%s,%s,%lld,%d,%d,%.9g,%.9g,%.9g,%.9g,%.17g,%.17g,%.3e\n", label.c_str(),
                    mode_s.c_str(), data.c_str(), n, seq ? 1 : block, rep, t_init, t_copy,
                    r.t_compute, t_init + t_copy + r.t_compute, r.value, ref, rel);
    }
    if (d_a) CUDA_CHECK(cudaFree(d_a));
    if (d_b) CUDA_CHECK(cudaFree(d_b));
    CUDA_CHECK(cudaFreeHost(a));
    CUDA_CHECK(cudaFreeHost(b));
    return 0;
}
