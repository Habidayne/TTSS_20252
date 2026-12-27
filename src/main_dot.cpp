// A1 (tich vo huong). Moi lan chay in ra mot dong CSV cho moi lan do.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

#include "common/timing.hpp"
#include "dot/dot_kernels.hpp"

using namespace tp;

static void usage() {
  std::fprintf(
      stderr,
      "dot --mode "
      "seq|omp_reduction|omp_atomic|omp_critical|omp_local_critical|omp_racy\n"
      "    --n N --threads P --reps R [--warmup W] [--data int|rand] [--label "
      "L] [--header]\n");
}

int main(int argc, char **argv) {
  DotMode mode = DotMode::Seq;
  long long n = 1000000;
  int threads = 1, reps = 5, warmup = 1;
  bool rnd = false, header = false;
  std::string label = "main", data = "int";
  for (int i = 1; i < argc; i++) {
    const char *k = argv[i];
    auto val = [&](void) -> const char * {
      return (i + 1 < argc) ? argv[++i] : "";
    };
    if (!std::strcmp(k, "--mode")) {
      if (!parse_dot_mode(val(), mode)) {
        usage();
        return 2;
      }
    } else if (!std::strcmp(k, "--n"))
      n = (long long)std::atof(val());
    else if (!std::strcmp(k, "--threads"))
      threads = std::atoi(val());
    else if (!std::strcmp(k, "--reps"))
      reps = std::atoi(val());
    else if (!std::strcmp(k, "--warmup"))
      warmup = std::atoi(val());
    else if (!std::strcmp(k, "--data")) {
      data = val();
      rnd = (data == "rand");
    } else if (!std::strcmp(k, "--label"))
      label = val();
    else if (!std::strcmp(k, "--header"))
      header = true;
    else {
      usage();
      return 2;
    }
  }
  if (mode == DotMode::Seq)
    threads = 1;

  // khoi tao (do rieng)
  const double ti0 = now();
  double *a = (double *)std::malloc((size_t)n * sizeof(double));
  double *b = (double *)std::malloc((size_t)n * sizeof(double));
  if (!a || !b) {
    std::fprintf(stderr, "khong du bo nho\n");
    return 3;
  }
  dot_init(a, b, n, rnd, threads);
  const double t_init = now() - ti0;
  const long double ref = dot_reference(a, b, n);

  if (header)
    std::printf("label,mode,data,n,threads,rep,t_init_s,t_compute_s,t_total_s,"
                "value,ref,rel_err\n");
  for (int w = 0; w < warmup; w++)
    (void)dot_run(mode, a, b, n, threads);
  for (int r = 0; r < reps; r++) {
    const double t0 = now();
    const double v = dot_run(mode, a, b, n, threads);
    const double tc = now() - t0;
    const double rel = (double)(std::fabs((long double)v - ref) /
                                (std::fabs(ref) > 0 ? std::fabs(ref) : 1.0L));
    std::printf("%s,%s,%s,%lld,%d,%d,%.9g,%.9g,%.9g,%.17g,%.17g,%.3e\n",
                label.c_str(), dot_mode_name(mode), data.c_str(), n, threads, r,
                t_init, tc, t_init + tc, v, (double)ref, rel);
  }
  std::free(a);
  std::free(b);
  return 0;
}
