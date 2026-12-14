# Công khai việc sử dụng AI

Quy định của đề: ghi công cụ, ngày dùng, mục đích, prompt chính, phần kết quả được tiếp nhận/chỉnh sửa và cách kiểm chứng.
**Nhóm phải tự cập nhật tệp này mỗi khi dùng AI, kể cả sau này.**

## Nhật ký

### Lần 1 – 2026-11-06 – Claude Code (Claude Sonnet 5.5, Anthropic)

- **Mục đích:** (1) tư vấn chọn OpenMP hay CUDA cho chủ đề 2; (2) lập kế hoạch nhóm và lịch theo yêu cầu đề; (3) dựng khung dự án
  và viết mã nguồn ban đầu, kiểm thử, script thí nghiệm/phân tích, README, tài liệu PCAM.
- **Prompt chính (tóm tắt):**
  1. "Nhóm 2 người, chọn chủ đề tích phân, nên làm OpenMP hay CUDA? Lập plan và tuân thủ yêu cầu làm việc nhóm."
  2. "Dựng toàn bộ kèm mã nguồn đi."
- **AI đã tạo:** toàn bộ nội dung hiện có trong `src/`, `tests/`, `scripts/`, `Makefile`, `docs/`, `README.md` và khung
  `AI_USAGE.md`, `CONTRIBUTIONS.md` (mã được viết lần đầu bởi AI, chưa có thành viên nào đọc kỹ).
- **Phần tiếp nhận / chỉnh sửa bởi thành viên:** *(nhóm điền sau khi đọc và sửa; ghi rõ từng tệp/hàm đã sửa và lý do)*
- **Kiểm chứng đã làm (do AI chạy trên máy Windows của nhóm, ngày 2026-11-06):**
  - Biên dịch sạch với `g++ -O2 -std=c++17 -fopenmp -ffp-contract=off -Wall -Wextra`.
  - `tests/test_all.cpp`: 696 phép kiểm tra, 0 lỗi (so với nghiệm giải tích; các bản song song khớp cây chia đoạn và số
    lần gọi hàm của bản tuần tự; tích vô hướng đúng ở mọi chế độ đồng bộ với 1–12 luồng).
  - Chạy thử rút gọn các cấu hình (`smoke`, `check`) để kiểm tra script chạy và vẽ biểu đồ; **các tệp kết quả thử này đã bị xoá và
    không được dùng làm số liệu báo cáo**.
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

- **Mục đích:** (1) tài liệu tự học để đọc hiểu mã; (2) cấu hình IDE để biên dịch/chạy test bằng nút bấm; (3) dựng bộ slide
  thuyết trình theo mẫu HUST và điền số liệu; (4) rà soát yêu cầu đề, đánh giá có nên bổ sung phương pháp tích phân; (5) thí nghiệm
  bổ sung so sánh công bằng các cách thích nghi trên cùng cây chia đoạn K = 1.
- **Prompt chính (tóm tắt):**
  1. "Viết 6 thứ cần hiểu ra 1 file chi tiết có tính sư phạm cho người không biết C++."
  2. "Muốn chạy mà không cần dùng terminal compile."
  3. "Dùng mẫu LaTeX Slide_HUST.tex để soạn slide thuyết trình… bổ sung chi tiết slide."
  4. "Trong project đang làm phương pháp gì, có nên bổ sung phương pháp? Kiểm tra lại yêu cầu báo cáo."
- **AI đã tạo/sửa:**
  - `docs/HOC_DE_DOC_MA.md` (tài liệu học); `.vscode/tasks.json`, `.vscode/settings.json` (gọi `mingw32-make`).
  - `slides/Slide_TTSS.tex` (+ `beamerthemeHUST.sty` và ảnh nền chép từ mẫu của lớp khác, ảnh biểu đồ chép từ `results/figures_pinned2`);
    các bảng số trong slide do AI lấy từ `results/summary_*_pinned2.csv` và `summary_integrate_k1.csv`; các ô chữ đỏ là phần nhóm phải tự điền.
  - `scripts/run_experiments.py`: thêm preset `k1` (cách C và B với K = 1, chuẩn tuần tự K = 1; nhãn `k1`). Không sửa `src/`.
- **Thí nghiệm `k1` (2026-12-13):** AI chạy `run_experiments.py --preset k1 --only integrate --tag k1` (ghim P-core, ưu tiên cao như `pinned2`)
  rồi `analyze.py --tag k1`. Số liệu trong `results/raw_integrate_k1.csv` do chương trình đo trực tiếp; AI không sửa số.
- **Phần tiếp nhận / chỉnh sửa bởi thành viên:** *(nhóm điền: đã đọc/sửa gì trong tài liệu, slide, script; số nào đã tự đối chiếu)*
- **Kiểm chứng đã làm (do AI chạy):** `mingw32-make test` 696 đạt / 0 lỗi trước khi đo; với bộ `k1`, số lần gọi hàm của cách B và C khớp
  tuyệt đối bản tuần tự K = 1 ở mọi số luồng, sai số tuyệt đối ≤ dung sai; slide biên dịch bằng `pdflatex` không lỗi.
- **Kiểm chứng nhóm còn phải làm:** đối chiếu từng số trong slide với CSV; tự giải thích được bảng "Kết quả 3" và kết luận về chia trước K;
  không dùng AI để tạo số liệu hay biểu đồ.
- **Ghi chú:** một bản phân tích "phương pháp tích phân nào dễ song song theo PCAM" (Monte Carlo, hợp thành, Romberg, thích nghi) do nhóm lấy từ
  công cụ khác có trích dẫn dạng `[passage index]` không rõ nguồn; AI khuyên không cài thêm phương pháp ngoài phạm vi đề và không dùng các trích dẫn đó
  trong báo cáo khi chưa tìm được nguồn gốc.

### Lần 3 – 2026-12-14 – Claude Code (Claude Opus 5.5; Anthropic)

- **Mục đích:** bổ sung bản GPU (CUDA) cho cả tích phân và tích vô hướng; đo và so sánh với bản CPU.
- **Prompt chính:** "Bổ sung CUDA cho 2 phần tích vô hướng lẫn tích phân."
- **AI đã làm:** cài CUDA Toolkit 12.8 (winget, thành viên đồng ý và bấm xác nhận quyền quản trị); viết
  `src/cuda/cuda_kernels.cu(h)`, `src/main_integrate_cuda.cu`, `src/main_dot_cuda.cu`, `tests/test_cuda.cu`,
  `scripts/build_cuda.bat`, `scripts/run_cuda.py`, `scripts/analyze_cuda.py`; thêm mục README và 1 slide "Mở rộng: GPU".
  Không sửa mã CPU trong `src/seq`, `src/omp`, `src/dot`.
- **Thí nghiệm `cuda`:** AI chạy `run_cuda.py --tag cuda` (5 lần đo, ghim P-core) và `analyze_cuda.py`; số liệu trong
  `results/raw_*_cuda.csv` do chương trình đo, AI không sửa số.
- **Kiểm chứng đã làm (do AI chạy):** `test_cuda.exe` 189 đạt / 0 lỗi. Lần đầu có 4 lỗi (f3, tol 1e-12: số lần gọi hàm GPU
  khác tuần tự 0,09%); AI đo trực tiếp và xác nhận `exp`/`sin` GPU khác CPU 1 ulp ở ~5–10% số điểm (`sqrt` trùng tuyệt đối),
  nên nới điều kiện cho f1, f3 (lệch ≤ 0,5% số lần gọi hàm), giữ điều kiện trùng tuyệt đối cho f2, f4. Phát hiện thêm:
  bản tuần tự MSVC tính f1 nhanh hơn bản GCC/MinGW ~8 lần, f3 ~4 lần (thư viện toán MinGW chậm) — đã ghi chú trong slide/README.
- **Kiểm chứng nhóm còn phải làm:** tự chạy lại `scripts\build_cuda.bat test` và `run_cuda.py`, đối chiếu số trên slide GPU với
  `results/compare_cuda_cuda.csv`; tự giải thích được vì sao tích vô hướng trên GPU thua khi tính cả thời gian chép dữ liệu.

