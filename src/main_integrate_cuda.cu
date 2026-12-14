// Chuong trinh do tich phan tren GPU. Cung dinh dang CSV voi build/integrate
// (cot threads = so luong moi khoi CUDA). Co kem ban tuan tu (bien dich boi MSVC) de doi chieu.
#include <cuda_runtime.h>

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

#include "common/funcs.hpp"
#include "cuda/cuda_kernels.cuh"
#include "seq/integrate_seq.hpp"

using namespace tp;

static void usage() {
    std::fprintf(stderr,
                 "integrate_cuda --method simpson_cuda|adapt_cuda|simpson_seq|adapt_seq\n"
                 "               --func f1|f2|f3|f4|all [--n N] [--tol T] [--k K] [--block B]\n"
                 "               [--maxdepth M] [--reps R] [--warmup W] [--label L] [--header]\n");
}

int main(int argc, char** argv) {
    std::string method = "simpson_cuda", func = "f1", label = "cuda";
    long long n = 1000000;
    double tol = 1e-9;
    int K = 1, block = 256, maxdepth = 40, reps = 5, warmup = 1;
    bool header = false;
    for (int i = 1; i < argc; i++) {
        const char* k = argv[i];
        auto val = [&](void) -> const char* { return (i + 1 < argc) ? argv[++i] : ""; };
        if (!std::strcmp(k, "--method")) method = val();
        else if (!std::strcmp(k, "--func")) func = val();
        else if (!std::strcmp(k, "--n")) n = (long long)std::atof(val());
        else if (!std::strcmp(k, "--tol")) tol = std::atof(val());
        else if (!std::strcmp(k, "--k")) K = std::atoi(val());
        else if (!std::strcmp(k, "--block")) block = std::atoi(val());
        else if (!std::strcmp(k, "--maxdepth")) maxdepth = std::atoi(val());
        else if (!std::strcmp(k, "--reps")) reps = std::atoi(val());
        else if (!std::strcmp(k, "--warmup")) warmup = std::atoi(val());
        else if (!std::strcmp(k, "--label")) label = val();
        else if (!std::strcmp(k, "--header")) header = true;
        else { usage(); return 2; }
    }
    if (block < 32 || block > 1024 || block % 32) { usage(); return 2; }
    std::vector<const Func*> fs;
    if (func == "all") {
        int cnt;
        const Func* F = all_funcs(cnt);
        for (int i = 0; i < cnt; i++) fs.push_back(&F[i]);
    } else {
        const Func* F = find_func(func.c_str());
        if (!F) { usage(); return 2; }
        fs.push_back(F);
    }
    const bool is_seq = (method == "simpson_seq" || method == "adapt_seq");
    const bool is_uniform = method.rfind("simpson", 0) == 0;
    if (!is_seq) CUDA_CHECK(cudaFree(0));  // tao CUDA context truoc khi do

    auto run_once = [&](const Func& F, IntegralResult& out) -> bool {
        if (method == "simpson_cuda") out = simpson_cuda(F, n, block);
        else if (method == "adapt_cuda") out = adaptive_cuda(F, tol, K, maxdepth, block);
        else if (method == "simpson_seq") out = simpson_seq(F, n);
        else if (method == "adapt_seq") out = adaptive_seq(F, tol, K, maxdepth);
        else return false;
        return true;
    };

    if (header)
        std::printf("label,method,func,n,tol,k,threads,sched,chunk,cutoff,rep,t_init_s,t_compute_s,"
                    "t_total_s,value,abs_err,rel_err,evals,imbalance\n");
    for (const Func* F : fs) {
        IntegralResult r;
        for (int w = 0; w < warmup; w++)
            if (!run_once(*F, r)) { usage(); return 2; }
        for (int rep = 0; rep < reps; rep++) {
            if (!run_once(*F, r)) { usage(); return 2; }
            const double abs_err = std::fabs(r.value - F->exact);
            std::printf("%s,%s,%s,%lld,%.3e,%d,%d,-,0,0,%d,%.9g,%.9g,%.9g,%.17g,%.6e,%.6e,%lld,nan\n",
                        label.c_str(), method.c_str(), F->name, is_uniform ? n : 0LL,
                        is_uniform ? 0.0 : tol, is_uniform ? 0 : K, is_seq ? 1 : block, rep,
                        r.t_init, r.t_compute, r.t_init + r.t_compute, r.value, abs_err,
                        abs_err / std::fabs(F->exact), r.evals);
        }
    }
    return 0;
}
