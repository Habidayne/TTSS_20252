// Ban GPU (CUDA) cho tich phan va tich vo huong. Bien dich bang nvcc (xem scripts/build_cuda.bat).
// Tinh toan deu bang double (FP64) de giu cung do chinh xac voi ban CPU.
#pragma once
#include <cstdio>
#include <cstdlib>

#include "../common/funcs.hpp"
#include "../common/result.hpp"

#define CUDA_CHECK(call)                                                                   \
    do {                                                                                   \
        cudaError_t e_ = (call);                                                           \
        if (e_ != cudaSuccess) {                                                           \
            std::fprintf(stderr, "CUDA loi %s tai %s:%d\n", cudaGetErrorString(e_), __FILE__, \
                         __LINE__);                                                        \
            std::exit(4);                                                                  \
        }                                                                                  \
    } while (0)

namespace tp {

// Chi so ham thu tren GPU: 0..3 ung voi f1..f4 (con tro ham CPU khong dung duoc tren GPU).
int func_id(const Func& F);

// ---------------- tich phan
// Simpson hop chia deu n doan: moi luong GPU tinh nhieu nut (grid-stride), rut gon trong khoi
// bang bo nho chia se, tong cac khoi cong tren CPU (thu tu co dinh -> ket qua lap lai duoc).
IntegralResult simpson_cuda(const Func& F, long long n, int block);
// Simpson thich nghi theo muc (giong cach C): moi muc mot kernel, moi luong mot doan;
// doan chua dat sinh 2 doan con, vi tri ghi tinh bang prefix sum (CUB). Cung cay chia doan
// voi adaptive_seq(F, tol, K, maxdepth).
IntegralResult adaptive_cuda(const Func& F, double tol, int K, int maxdepth, int block);

// ---------------- tich vo huong
enum class DotCudaMode {
    Reduce,       // rut gon trong khoi (shared memory) + tong cac khoi tren CPU   (khuyen dung)
    BlockAtomic,  // rut gon trong khoi + moi khoi 1 lan atomicAdd                 (~ local_critical)
    Atomic        // moi phan tu 1 lan atomicAdd vao bien tong toan cuc          (~ omp_atomic, cham)
};
const char* dot_cuda_mode_name(DotCudaMode m);
bool parse_dot_cuda_mode(const char* s, DotCudaMode& out);

struct DotTimes {
    double value = 0.0;
    double t_compute = 0.0;  // kernel + doc ket qua ve CPU
};
// Du lieu da nam tren GPU (d_a, d_b). Tra ve gia tri va thoi gian tinh.
DotTimes dot_cuda(DotCudaMode m, const double* d_a, const double* d_b, long long n, int block);

}  // namespace tp
