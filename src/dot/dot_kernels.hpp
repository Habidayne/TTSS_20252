// Bai chung A1: tich vo huong hai vector. Cac cach cap nhat bien tong khac
// nhau.
#pragma once

namespace tp {

enum class DotMode {
  Seq,          // tuan tu
  OmpReduction, // parallel for + reduction(+:s)             (khuyen dung)
  OmpAtomic,    // moi phan tu: #pragma omp atomic            (cham, de so sanh)
  OmpCritical,  // moi phan tu: #pragma omp critical          (rat cham, de so
                // sanh)
  OmpLocalCritical, // tong cuc bo moi luong, gop mot lan bang critical
  OmpRacy // KHONG dong bo -> race condition (chi de minh hoa, KHONG dung do
          // hieu nang)
};

const char *dot_mode_name(DotMode m);
bool parse_dot_mode(const char *s, DotMode &out);

// Khoi tao du lieu: rand=false -> a[i]=i%10, b[i]=i%3+1 (tong la so nguyen,
// chinh xac); rand=true -> gia tri gia ngau nhien xac dinh theo chi so i trong
// [0,1).
void dot_init(double *a, double *b, long long n, bool rand, int threads);

// Tham chieu tuan tu bang long double (dung kiem tra dung/sai).
long double dot_reference(const double *a, const double *b, long long n);

double dot_run(DotMode m, const double *a, const double *b, long long n,
               int threads);

} // namespace tp
