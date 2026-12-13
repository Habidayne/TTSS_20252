// Chuong trinh do tich phan. Moi lan chay in ra mot dong CSV cho moi lan do (rep).
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

#include "common/funcs.hpp"
#include "common/result.hpp"
#include "omp/integrate_omp.hpp"
#include "seq/integrate_seq.hpp"

using namespace tp;

static void usage() {
    std::fprintf(stderr,
        "integrate --method trap_seq|simpson_seq|trap_omp|simpson_omp|adapt_seq|adapt_presplit|\n"
        "                  adapt_task|adapt_worklist\n"
        "          --func f1|f2|f3|f4|all  [--n N] [--tol T] [--k K] [--threads P]\n"
        "          [--sched static|dynamic|guided] [--chunk C] [--cutoff D] [--maxdepth M]\n"
        "          [--reps R] [--warmup W] [--label L] [--header]\n");
}

int main(int argc, char** argv) {
    std::string method = "simpson_seq", func = "f1", label = "main", sched_s = "static";
    long long n = 1000000;
    double tol = 1e-9;
    int K = 1024, threads = 1, chunk = 0, cutoff = 12, maxdepth = 40, reps = 5, warmup = 1;
    bool header = false;
    for (int i = 1; i < argc; i++) {
        const char* k = argv[i];
        auto val = [&](void) -> const char* { return (i + 1 < argc) ? argv[++i] : ""; };
        if (!std::strcmp(k, "--method")) method = val();
        else if (!std::strcmp(k, "--func")) func = val();
        else if (!std::strcmp(k, "--n")) n = (long long)std::atof(val());
        else if (!std::strcmp(k, "--tol")) tol = std::atof(val());
        else if (!std::strcmp(k, "--k")) K = std::atoi(val());
        else if (!std::strcmp(k, "--threads")) threads = std::atoi(val());
        else if (!std::strcmp(k, "--sched")) sched_s = val();
        else if (!std::strcmp(k, "--chunk")) chunk = std::atoi(val());
        else if (!std::strcmp(k, "--cutoff")) cutoff = std::atoi(val());
        else if (!std::strcmp(k, "--maxdepth")) maxdepth = std::atoi(val());
        else if (!std::strcmp(k, "--reps")) reps = std::atoi(val());
        else if (!std::strcmp(k, "--warmup")) warmup = std::atoi(val());
        else if (!std::strcmp(k, "--label")) label = val();
        else if (!std::strcmp(k, "--header")) header = true;
        else { usage(); return 2; }
    }
    Sched sc;
    if (!parse_sched(sched_s.c_str(), sc)) { usage(); return 2; }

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

    const bool is_seq = (method == "trap_seq" || method == "simpson_seq" || method == "adapt_seq");
    const bool is_uniform = (method.rfind("trap", 0) == 0 || method.rfind("simpson", 0) == 0);
    if (is_seq) threads = 1;

    auto run_once = [&](const Func& F, IntegralResult& out) -> bool {
        if (method == "trap_seq") out = trapezoid_seq(F, n);
        else if (method == "simpson_seq") out = simpson_seq(F, n);
        else if (method == "adapt_seq") out = adaptive_seq(F, tol, K, maxdepth);
        else if (method == "trap_omp") out = trapezoid_omp(F, n, threads, sc, chunk);
        else if (method == "simpson_omp") out = simpson_omp(F, n, threads, sc, chunk);
        else if (method == "adapt_presplit") out = adaptive_presplit_omp(F, tol, K, threads, sc, chunk, maxdepth);
        else if (method == "adapt_task") out = adaptive_task_omp(F, tol, threads, cutoff, maxdepth);
        else if (method == "adapt_worklist") out = adaptive_worklist_omp(F, tol, K, threads, maxdepth);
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
            const double rel_err = abs_err / std::fabs(F->exact);
            // truong khong lien quan duoc ghi 0 (n voi thich nghi, tol/k/cutoff voi chia deu...)
            const long long n_out = is_uniform ? n : 0;
            const double tol_out = is_uniform ? 0.0 : tol;
            const int k_out = (is_uniform || method == "adapt_task") ? (method == "adapt_task" ? 1 : 0) : K;
            const int cut_out = (method == "adapt_task") ? cutoff : 0;
            const char* sched_out = (is_seq || method == "adapt_task" || method == "adapt_worklist")
                                        ? "-" : sched_name(sc);
            std::printf("%s,%s,%s,%lld,%.3e,%d,%d,%s,%d,%d,%d,%.9g,%.9g,%.9g,%.17g,%.6e,%.6e,%lld,%.6g\n",
                        label.c_str(), method.c_str(), F->name, n_out, tol_out, k_out, threads,
                        sched_out, (sched_out[0] == '-') ? 0 : chunk, cut_out, rep, r.t_init,
                        r.t_compute, r.t_init + r.t_compute, r.value, abs_err, rel_err, r.evals,
                        r.imbalance);
        }
    }
    return 0;
}
