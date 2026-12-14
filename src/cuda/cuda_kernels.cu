#include <cub/cub.cuh>

#include <cmath>
#include <cstring>
#include <vector>

#include "../common/timing.hpp"
#include "cuda_kernels.cuh"

namespace tp {

int func_id(const Func& F) {
    if (!std::strcmp(F.name, "f1")) return 0;
    if (!std::strcmp(F.name, "f2")) return 1;
    if (!std::strcmp(F.name, "f3")) return 2;
    return 3;
}

// Cung cong thuc voi funcs.hpp (bien dich voi -fmad=false de khong gop nhan-cong).
__device__ __forceinline__ double devf(int id, double x) {
    switch (id) {
        case 0: return x * x * exp(-x);
        case 1: { const double d = x - 0.3; return 1.0 / (1e-4 + d * d); }
        case 2: return sin(1.0 / x) / (x * x);
        default: return sqrt(x);
    }
}

// ------------------------------------------------ rut gon trong khoi
__device__ __forceinline__ double warp_sum(double v) {
    for (int o = 16; o > 0; o >>= 1) v += __shfl_down_sync(0xffffffffu, v, o);
    return v;
}
// Tong cua ca khoi; ket qua dung o luong 0. blockDim.x la boi cua 32, <= 1024.
__device__ double block_sum(double v) {
    __shared__ double ws[32];
    const int lane = threadIdx.x & 31, wid = threadIdx.x >> 5;
    v = warp_sum(v);
    if (lane == 0) ws[wid] = v;
    __syncthreads();
    v = (threadIdx.x < (blockDim.x >> 5)) ? ws[lane] : 0.0;
    if (wid == 0) v = warp_sum(v);
    return v;
}

static int grid_for(long long work, int block) {
    static int sms = 0;
    if (!sms) CUDA_CHECK(cudaDeviceGetAttribute(&sms, cudaDevAttrMultiProcessorCount, 0));
    const long long need = (work + block - 1) / block;
    const long long cap = (long long)sms * 16;  // du nhieu khoi de lap day GPU, it khoi de tong CPU nhanh
    return (int)(need < cap ? (need > 0 ? need : 1) : cap);
}

// Mang tong tung khoi tren GPU va CPU, giu lai giua cac lan goi.
static double* d_part = nullptr;
static std::vector<double> h_part;
static void ensure_part(int grid) {
    if ((int)h_part.size() < grid) {
        if (d_part) CUDA_CHECK(cudaFree(d_part));
        CUDA_CHECK(cudaMalloc(&d_part, sizeof(double) * grid));
        h_part.resize(grid);
    }
}
static double sum_parts(int grid) {
    CUDA_CHECK(cudaMemcpy(h_part.data(), d_part, sizeof(double) * grid, cudaMemcpyDeviceToHost));
    double s = 0.0;
    for (int i = 0; i < grid; i++) s += h_part[i];
    return s;
}

// ------------------------------------------------ Simpson chia deu
__global__ void simpson_kernel(int id, double a, double h, long long n, double* part) {
    double s = 0.0;
    const long long stride = (long long)gridDim.x * blockDim.x;
    for (long long i = 1 + (long long)blockIdx.x * blockDim.x + threadIdx.x; i < n; i += stride)
        s += ((i & 1) ? 4.0 : 2.0) * devf(id, a + (double)i * h);
    s = block_sum(s);
    if (threadIdx.x == 0) part[blockIdx.x] = s;
}

IntegralResult simpson_cuda(const Func& F, long long n, int block) {
    IntegralResult r;
    if (n % 2) n++;
    const int id = func_id(F);
    const int grid = grid_for(n - 1, block);
    const double ti0 = now();
    ensure_part(grid);
    r.t_init = now() - ti0;
    const double h = (F.b - F.a) / (double)n;
    const double t0 = now();
    simpson_kernel<<<grid, block>>>(id, F.a, h, n, d_part);
    CUDA_CHECK(cudaGetLastError());
    const double s = F.f(F.a) + F.f(F.b) + sum_parts(grid);
    r.value = h / 3.0 * s;
    r.t_compute = now() - t0;
    r.evals = n + 1;
    return r;
}

// ------------------------------------------------ Simpson thich nghi theo muc
struct Item {
    double a, b, fa, fm, fb, whole;
};

__global__ void adapt_init_kernel(int id, double a, double b, int K, Item* cur) {
    const int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= K) return;
    const double h = (b - a) / K;  // giong chunk_bounds
    const double ai = a + i * h;
    const double bi = (i == K - 1) ? b : a + (i + 1) * h;
    const double fa = devf(id, ai), fb = devf(id, bi), fm = devf(id, 0.5 * (ai + bi));
    cur[i] = {ai, bi, fa, fm, fb, (bi - ai) / 6.0 * (fa + 4.0 * fm + fb)};
}

// Moi luong xu ly 1 doan cua muc hien tai (giong vong lap trong adaptive_worklist_omp).
__global__ void adapt_level_kernel(int id, const Item* cur, long long n, double tol, int level,
                                   int maxdepth, Item* child, int* flag, double* contrib) {
    const long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    const Item it = cur[i];
    const double m = 0.5 * (it.a + it.b), lm = 0.5 * (it.a + m), rm = 0.5 * (m + it.b);
    const double flm = devf(id, lm), frm = devf(id, rm);
    const double left = (m - it.a) / 6.0 * (it.fa + 4.0 * flm + it.fm);
    const double right = (it.b - m) / 6.0 * (it.fm + 4.0 * frm + it.fb);
    const double delta = left + right - it.whole;
    if (level >= maxdepth || fabs(delta) <= 15.0 * tol || !(m > it.a && m < it.b)) {
        contrib[i] = left + right + delta / 15.0;  // ngoai suy Richardson
        flag[i] = 0;
    } else {
        contrib[i] = 0.0;
        flag[i] = 1;
        child[2 * i] = {it.a, m, it.fa, flm, it.fm, left};
        child[2 * i + 1] = {m, it.b, it.fm, frm, it.fb, right};
    }
}

// Don cac doan con cua doan chua dat ve dau mang next theo vi tri pos (prefix sum).
__global__ void adapt_compact_kernel(const Item* child, const int* flag, const int* pos,
                                     long long n, Item* next, int* d_cnt) {
    const long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    if (flag[i]) {
        next[2 * (long long)pos[i]] = child[2 * i];
        next[2 * (long long)pos[i] + 1] = child[2 * i + 1];
    }
    if (i == n - 1) *d_cnt = pos[i] + flag[i];
}

// Vung nho lam viec, giu lai giua cac lan goi (lan chay lam nong cap phat, cac lan do sau khong).
namespace {
struct Workspace {
    Item *cur = nullptr, *next = nullptr, *child = nullptr;
    long long cap_cur = 0, cap_next = 0, cap_child = 0, cap_n = 0, cap_tmp = 0;
    int *flag = nullptr, *pos = nullptr, *cnt = nullptr;
    double *contrib = nullptr, *lsum = nullptr;
    char* tmp = nullptr;
};
Workspace W;

template <class T>
void grow(T*& p, long long& cap, long long need) {
    if (cap >= need) return;
    long long c = cap ? cap : (1 << 16);
    while (c < need) c *= 2;
    if (p) CUDA_CHECK(cudaFree(p));
    CUDA_CHECK(cudaMalloc(&p, sizeof(T) * c));
    cap = c;
}
void ensure(long long n) {
    grow(W.child, W.cap_child, 2 * n);
    grow(W.next, W.cap_next, 2 * n);
    if (W.cap_n < n) {
        long long c = W.cap_n ? W.cap_n : (1 << 16);
        while (c < n) c *= 2;
        long long c1 = 0, c2 = 0, c3 = 0;
        grow(W.flag, c1, c);
        grow(W.pos, c2, c);
        grow(W.contrib, c3, c);
        W.cap_n = c;
        size_t b1 = 0, b2 = 0;
        cub::DeviceScan::ExclusiveSum(nullptr, b1, W.flag, W.pos, (int)c);
        cub::DeviceReduce::Sum(nullptr, b2, W.contrib, W.lsum, (int)c);
        grow(W.tmp, W.cap_tmp, (long long)(b1 > b2 ? b1 : b2));
    }
    if (!W.cnt) CUDA_CHECK(cudaMalloc(&W.cnt, sizeof(int)));
    if (!W.lsum) CUDA_CHECK(cudaMalloc(&W.lsum, sizeof(double)));
}
}  // namespace

IntegralResult adaptive_cuda(const Func& F, double tol, int K, int maxdepth, int block) {
    IntegralResult r;
    const int id = func_id(F);
    const double ti0 = now();
    ensure(K);
    grow(W.cur, W.cap_cur, K);
    r.t_init = now() - ti0;

    const double t0 = now();
    adapt_init_kernel<<<(K + block - 1) / block, block>>>(id, F.a, F.b, K, W.cur);
    CUDA_CHECK(cudaGetLastError());
    double sum = 0.0;
    long long ev = 3LL * K, n = K;
    int level = 0;
    while (n > 0) {
        ensure(n);
        const double tol_l = (tol / K) / std::ldexp(1.0, level);
        const int g = (int)((n + block - 1) / block);
        adapt_level_kernel<<<g, block>>>(id, W.cur, n, tol_l, level, maxdepth, W.child, W.flag,
                                         W.contrib);
        size_t tb = (size_t)W.cap_tmp;
        cub::DeviceScan::ExclusiveSum(W.tmp, tb, W.flag, W.pos, (int)n);
        tb = (size_t)W.cap_tmp;
        cub::DeviceReduce::Sum(W.tmp, tb, W.contrib, W.lsum, (int)n);
        adapt_compact_kernel<<<g, block>>>(W.child, W.flag, W.pos, n, W.next, W.cnt);
        CUDA_CHECK(cudaGetLastError());
        double ls;
        int cnt;
        CUDA_CHECK(cudaMemcpy(&ls, W.lsum, sizeof(double), cudaMemcpyDeviceToHost));
        CUDA_CHECK(cudaMemcpy(&cnt, W.cnt, sizeof(int), cudaMemcpyDeviceToHost));
        sum += ls;
        ev += 2 * n;
        std::swap(W.cur, W.next);
        std::swap(W.cap_cur, W.cap_next);
        n = 2LL * cnt;
        level++;
    }
    r.t_compute = now() - t0;
    r.value = sum;
    r.evals = ev;
    return r;
}

// ------------------------------------------------ tich vo huong
const char* dot_cuda_mode_name(DotCudaMode m) {
    switch (m) {
        case DotCudaMode::Reduce: return "cuda_reduce";
        case DotCudaMode::BlockAtomic: return "cuda_block_atomic";
        default: return "cuda_atomic";
    }
}
bool parse_dot_cuda_mode(const char* s, DotCudaMode& out) {
    for (DotCudaMode m : {DotCudaMode::Reduce, DotCudaMode::BlockAtomic, DotCudaMode::Atomic})
        if (!std::strcmp(s, dot_cuda_mode_name(m))) { out = m; return true; }
    return false;
}

__global__ void dot_reduce_kernel(const double* a, const double* b, long long n, double* part,
                                  int block_atomic) {
    double s = 0.0;
    const long long stride = (long long)gridDim.x * blockDim.x;
    for (long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x; i < n; i += stride)
        s += a[i] * b[i];
    s = block_sum(s);
    if (threadIdx.x == 0) {
        if (block_atomic) atomicAdd(part, s);
        else part[blockIdx.x] = s;
    }
}
__global__ void dot_atomic_kernel(const double* a, const double* b, long long n, double* out) {
    const long long stride = (long long)gridDim.x * blockDim.x;
    for (long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x; i < n; i += stride)
        atomicAdd(out, a[i] * b[i]);
}

DotTimes dot_cuda(DotCudaMode m, const double* d_a, const double* d_b, long long n, int block) {
    DotTimes r;
    const int grid = grid_for(n, block);
    ensure_part(grid);
    const double t0 = now();
    if (m == DotCudaMode::Reduce) {
        dot_reduce_kernel<<<grid, block>>>(d_a, d_b, n, d_part, 0);
        CUDA_CHECK(cudaGetLastError());
        r.value = sum_parts(grid);
    } else {
        CUDA_CHECK(cudaMemset(d_part, 0, sizeof(double)));
        if (m == DotCudaMode::BlockAtomic) dot_reduce_kernel<<<grid, block>>>(d_a, d_b, n, d_part, 1);
        else dot_atomic_kernel<<<grid, block>>>(d_a, d_b, n, d_part);
        CUDA_CHECK(cudaGetLastError());
        CUDA_CHECK(cudaMemcpy(&r.value, d_part, sizeof(double), cudaMemcpyDeviceToHost));
    }
    r.t_compute = now() - t0;
    return r;
}

}  // namespace tp
