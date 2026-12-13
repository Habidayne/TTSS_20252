#pragma once
#include "../common/funcs.hpp"
#include "../common/result.hpp"

namespace tp {

enum class Sched { Static, Dynamic, Guided };

bool parse_sched(const char* s, Sched& out);
const char* sched_name(Sched s);

// --- Chia deu: parallel for + reduction ---
IntegralResult trapezoid_omp(const Func& F, long long n, int threads, Sched s, int chunk);
IntegralResult simpson_omp(const Func& F, long long n, int threads, Sched s, int chunk);

// --- Thich nghi cach A: chia truoc K doan, moi doan thich nghi tuan tu, gan doan cho luong
//     bang schedule (static/dynamic/guided). Do mat can bang tai (imbalance).
IntegralResult adaptive_presplit_omp(const Func& F, double tol, int K, int threads, Sched s,
                                     int chunk, int maxdepth);

// --- Thich nghi cach B: de quy dung omp task, chi sinh task o do sau < cutoff.
IntegralResult adaptive_task_omp(const Func& F, double tol, int threads, int cutoff,
                                 int maxdepth);

// --- Thich nghi cach C: danh sach doan theo tung muc (worklist), parallel for danh gia,
//     prefix sum song song de gom cac doan can chia tiep.
IntegralResult adaptive_worklist_omp(const Func& F, double tol, int K, int threads,
                                     int maxdepth);

}  // namespace tp
