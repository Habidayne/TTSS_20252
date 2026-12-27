# Công khai việc sử dụng AI

## Nhật ký

### Lần 1 – 2026-11-06 – Claude Code (Claude Sonnet 5.5, Anthropic)

- **Mục đích:** (1) tư vấn chọn OpenMP hay CUDA cho chủ đề 2; (2) lập kế hoạch nhóm và lịch theo yêu cầu đề; (3) dựng khung dự án
  và viết mã nguồn ban đầu, kiểm thử, script thí nghiệm/phân tích, README, tài liệu PCAM.
- **Prompt chính (tóm tắt):**
  1. "Nhóm 2 người, chọn chủ đề tích phân, nên làm OpenMP hay CUDA? Lập plan và tuân thủ yêu cầu làm việc nhóm."
  2. "Dựng mã nguồn theo thuật toán đề xuất."
- **AI đã tạo:** toàn bộ nội dung hiện có trong `src/`, `tests/`, `scripts/`, `Makefile`, `docs/`, `README.md` và khung
  `AI_USAGE.md`, `CONTRIBUTIONS.md`.
- **Kiểm chứng đã làm:**
  - Biên dịch sạch với `g++ -O2 -std=c++17 -fopenmp -ffp-contract=off -Wall -Wextra`.
  - `tests/test_all.cpp`: 696 phép kiểm tra, 0 lỗi (so với nghiệm giải tích; các bản song song khớp cây chia đoạn và số
    lần gọi hàm của bản tuần tự; tích vô hướng đúng ở mọi chế độ đồng bộ với 1–12 luồng).
  - Chạy thử rút gọn các cấu hình (`smoke`, `check`) để kiểm tra script chạy và vẽ biểu đồ;.
- **Kiểm chứng nhóm còn phải làm:** đọc từng dòng mã và giải thích được; rà soát race condition/deadlock/rò rỉ bằng cách đọc mã
  và chạy lặp (ví dụ `omp_racy` để thấy kết quả sai); tự chạy chiến dịch `full` và kiểm tra số liệu, biểu đồ; không dùng AI để
  sinh số liệu, biểu đồ hay log.
- **Chạy chiến dịch `full` (2026-11-06, 12:35, theo yêu cầu của nhóm):** AI chỉ khởi chạy `scripts/run_experiments.py --preset full --tag full`
  rồi `scripts/analyze.py --tag full` trên máy của nhóm (cắm sạc, kế hoạch nguồn High performance, 5 lần đo/cấu hình, 546 + 60 cấu hình,
  không lỗi). Mọi số trong `results/raw_*_full.csv` do chương trình đo trực tiếp; AI không sửa hay tạo số liệu. Nhóm phải tự kiểm tra
  dữ liệu (xem mục chất lượng dữ liệu trong `docs/TODO_nhom.md`) trước khi dùng.
- **Chạy lại có ghim P-core (2026-11-06, tag `pinned`, theo yêu cầu của nhóm):** sau khi phát hiện lần chạy không ghim bị hệ điều hành chuyển luồng
  sang E-core, AI sửa `scripts/run_experiments.py` (ghim ≤ 8 luồng vào CPU logic 0–7, nâng độ ưu tiên) và khởi chạy lại `full` (tag `pinned`) rồi
  `analyze.py --tag pinned`. Số liệu do chương trình đo; AI không sửa số. Dữ liệu tag `full` và `n1e8` (không ghim) giữ lại nhưng **không dùng** cho báo cáo.
- **Chạy lại lần nữa (2026-11-06, tag `pinned2`, theo yêu cầu của nhóm):** cùng cấu hình `pinned`, sau khi nhóm bật quạt tối đa (chế độ quạt do nhóm ghi
  thủ công vào báo cáo; `env_pinned2.json` không ghi mục này). AI chỉ khởi chạy và chạy `analyze.py --tag pinned2`; không sửa số. Bộ `pinned2` là bộ đề xuất
  dùng cho báo cáo vì ổn định hơn; `pinned` giữ lại để đối chiếu.
- **Nguồn tham khảo:** công thức Simpson và Simpson thích nghi (ngoại suy Richardson) theo giáo trình giải tích số; OpenMP theo slide
  môn học; không sao chép mã từ nguồn ngoài.

### Lần 2 – 2026-11-07 đến 2026-12-13 – Claude Code (Claude Sonnet 5.5, sau đó Claude Opus 5.5; Anthropic)

- **Mục đích:** (1) cấu hình IDE để biên dịch/chạy test bằng nút bấm; (2) dựng bộ slide
  thuyết trình theo mẫu HUST và điền số liệu; (3) rà soát yêu cầu đề, đánh giá có nên bổ sung phương pháp tích phân; (4) thí nghiệm
  bổ sung so sánh công bằng các cách thích nghi trên cùng cây chia đoạn K = 1.
- **Prompt chính (tóm tắt):**
  1. "Muốn chạy mà không cần dùng terminal compile."
  2. "Dùng mẫu LaTeX Slide_HUST.tex để soạn slide thuyết trình… bổ sung chi tiết slide."
  3. "Có nên bổ sung phương pháp? Kiểm tra lại yêu cầu báo cáo."
- **AI đã tạo/sửa:**
  - `.vscode/tasks.json`, `.vscode/settings.json` (gọi `mingw32-make`).
  - `scripts/run_experiments.py`: thêm preset `k1` (cách C và B với K = 1, chuẩn tuần tự K = 1; nhãn `k1`). Không sửa `src/`.
- **Thí nghiệm `k1` (2026-12-13):** AI chạy `run_experiments.py --preset k1 --only integrate --tag k1` (ghim P-core, ưu tiên cao như `pinned2`)
  rồi `analyze.py --tag k1`. Số liệu trong `results/raw_integrate_k1.csv` do chương trình đo trực tiếp; AI không sửa số.
- **Kiểm chứng đã làm (do AI chạy):** `mingw32-make test` 696 đạt / 0 lỗi trước khi đo; với bộ `k1`, số lần gọi hàm của cách B và C khớp
  tuyệt đối bản tuần tự K = 1 ở mọi số luồng, sai số tuyệt đối ≤ dung sai; slide biên dịch bằng `pdflatex` không lỗi.
- **Kiểm chứng nhóm còn phải làm:** đối chiếu từng số trong slide với CSV; tự giải thích được bảng "Kết quả 3" và kết luận về chia trước K;
  không dùng AI để tạo số liệu hay biểu đồ.
- **Ghi chú:** một bản phân tích "phương pháp tích phân nào dễ song song theo PCAM" (Monte Carlo, hợp thành, Romberg, thích nghi) do nhóm lấy từ
  công cụ khác có trích dẫn dạng `[passage index]` không rõ nguồn; AI khuyên không cài thêm phương pháp ngoài phạm vi đề và không dùng các trích dẫn đó
  trong báo cáo khi chưa tìm được nguồn gốc.

### Lần 3 – 2026-12-12 – Claude Code (Claude Opus 5.5; Anthropic)

- **Mục đích:** bổ sung bản GPU (CUDA) cho cả tích phân và tích vô hướng; đo và so sánh với bản CPU.
- **Prompt chính:** "Bổ sung CUDA cho 2 phần tích vô hướng lẫn tích phân."
- **AI đã làm:** cài CUDA Toolkit 12.8; viết
  `src/cuda/cuda_kernels.cu(h)`, `src/main_integrate_cuda.cu`, `src/main_dot_cuda.cu`, `tests/test_cuda.cu`,
  `scripts/build_cuda.bat`, `scripts/run_cuda.py`, `scripts/analyze_cuda.py`; thêm mục README và 1 slide "Mở rộng: GPU".
  Không sửa mã CPU trong `src/seq`, `src/omp`, `src/dot`.
- **Thí nghiệm `cuda`:** AI chạy `run_cuda.py --tag cuda` (5 lần đo, ghim P-core) và `analyze_cuda.py`; số liệu trong
  `results/raw_*_cuda.csv` do chương trình đo, AI không sửa số.
- **Kiểm chứng đã làm (do AI chạy):** `test_cuda.exe` 189 đạt / 0 lỗi. Lần đầu có 4 lỗi (f3, tol 1e-12: số lần gọi hàm GPU
  khác tuần tự 0,09%); AI đo trực tiếp và xác nhận `exp`/`sin` GPU khác CPU 1 ulp ở ~5–10% số điểm (`sqrt` trùng tuyệt đối),
  nên nới điều kiện cho f1, f3 (lệch ≤ 0,5% số lần gọi hàm), giữ điều kiện trùng tuyệt đối cho f2, f4. Phát hiện thêm:
  bản tuần tự MSVC tính f1 nhanh hơn bản GCC/MinGW ~8 lần, f3 ~4 lần (thư viện toán MinGW chậm) — đã ghi chú trong slide/README.

### Lần 4 – 2026-12-14 đến 2026-12-27 – Antigravity (Google DeepMind / Gemini)

- **Mục đích:** (1) rà soát tính tái lập của số liệu trên slide và biên soạn lại slide thuyết trình dễ hiểu hơn; (2) đo bổ sung GPU 10 lần (`cuda10`) và phân tích rõ sự khác biệt giữa chỉ tính kernel với tính cả thời gian chép dữ liệu qua PCIe; (3) dựng và chỉnh sửa báo cáo cuối kỳ; (4) đối chiếu nguồn trích dẫn giáo trình và chuẩn hóa về định dạng IEEE.
- **Prompt chính (tóm tắt):**
  1. "Kiểm tra tính tái lập của số liệu."
  2. "Tái lập và chạy lại CUDA 10 lần, ghi rõ công đoạn chỉ tính kernel hay tính cả chép dữ liệu."
  3. "Từ slide hiện tại, dựng mẫu báo cáo LaTeX chuẩn HUST."
  4. "Rà soát câu từ, cấu trúc, hình/bảng từng chương và chuẩn hóa trích dẫn theo IEEE."
- **AI đã tạo/sửa:**
  - `slides/Slide_TTSS.tex` (43 trang).
  - Bổ sung dữ liệu đo GPU 10 lần (`results/*_cuda10.*`) phục vụ đối chiếu trung vị/trung bình trong báo cáo và slide.
  - Dựng và hoàn thiện thư mục `report/`.
  - Rút gọn và chuẩn hóa toàn bộ trích dẫn trong báo cáo về dạng IEEE ngắn gọn với 5 sách giáo trình chính thống (`Phạm Kỳ Anh`, `Burden & Faires`, `Trobec et al.`, `Chandra et al.`, `Hager & Wellein`); gỡ 2 mục slide nội bộ khỏi `TLTK.bib`.
  - Cập nhật đồng bộ `CONTRIBUTIONS.md`, `AI_USAGE.md` và `README.md` theo báo cáo và bảng phân công cuối cùng.
- **Phần tiếp nhận / chỉnh sửa và kiểm chứng bởi thành viên:**
  - Nhóm trực tiếp rà soát nội dung, cấu trúc, thuật ngữ từng chương (đổi thuật ngữ thống nhất sang *sai số cho trước*, *điểm nghẽn*, *mất cân bằng tải*, *báo cáo*), tinh chỉnh câu chữ ở `Loimodau.tex`, `Ch1_TongQuan.tex`, `Ch2_LyThuyet_PCAM.tex`, `Bia.tex` và `Phancong.tex`.
  - Thành viên tự chạy trực tiếp trên máy các lệnh tái lập (`python scripts/run_experiments.py --preset smoke`, `build/integrate.exe`, `build/dot.exe`, `build/dot_cuda.exe`, `build/integrate_cuda.exe`) và xác nhận kết quả khớp sát với số liệu trong báo cáo: `adapt_worklist` ($f_3, 10^{-12}, K=1, 12\text{t}$) đạt `0,0686 s` / `3.391.597` lần gọi hàm; `simpson_omp` ($f_1, 10^8, 8\text{t}$) đạt `0,865 s`; `dot` (`omp_reduction`, $10^8, 12\text{t}$) đạt `40,2 ms` (sai số `0`); `dot_cuda` (`cuda_reduce`, $10^8$) đạt kernel `9,9 ms` / chép PCIe `189,5 ms`; `adapt_cuda` ($f_3, 10^{-12}, K=1$) đạt `13,4 ms` / `3.385.329` lần gọi hàm.

### Lần 5 – 2026-12-27 – ChatGPT (OpenAI)

- **Mục đích:** rà soát repository và chuẩn bị patch hoàn thiện trước khi nộp.
  Nhóm yêu cầu 5 thay đổi: kiểm tra và bảo vệ dữ liệu thực nghiệm, đồng bộ README,
  bổ sung test biên, CI CPU và checklist tái lập.
- **AI đã đề xuất và chuẩn bị:** kiểm tra CSV/manifest, không ghi đè tag cũ;
  kiểm tra tham số CLI tích phân CPU, thêm test biên C++ và test Python;
  cấu hình GitHub Actions CPU, cập nhật tài liệu. Không đổi lõi thuật toán,
  mã CUDA, CSV/biểu đồ thực nghiệm đã lưu hoặc phân công thành viên.
- **Kiểm chứng của AI trên môi trường Linux riêng:** GCC 14.2.0, Python 3.12.16;
  718 phép kiểm tra CPU đạt, 0 lỗi (696 cũ + 22 mới); 11 test Python đạt.
  Smoke (116 cấu hình, 232 dòng), check (205 cấu hình, 205 dòng) và bước phân tích
  đều thành công. Đây là lần chạy kiểm chứng trên máy khác, không phải số liệu báo cáo.
- **Giới hạn:** chưa kiểm thử thực tế CUDA/Windows và chưa chạy GitHub Actions trên GitHub.
  Thành viên cần đọc patch, kiểm tra lại trên máy nhóm và duyệt trước khi đưa vào nhánh chính.
