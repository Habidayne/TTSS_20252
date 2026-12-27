# Tích phân thích nghi 1D song song với OpenMP & CUDA (Chủ đề 2 – MI4364)

Báo cáo học phần **Tính toán song song (MI4364)** — **Nhóm 28**, Lớp `174400`, Khoa Toán - Tin, Đại học Bách khoa Hà Nội.

Gồm:

- **Bài riêng (A2 — Chủ đề 2):** tích phân bằng hình thang / Simpson trên miền một chiều, có chia nhỏ thích nghi
  theo sai số cục bộ; so sánh phân hoạch đều và thích nghi; 4 hàm thử với đặc tính khác nhau.
- **Bài chung (A1):** tích vô hướng hai vector, so sánh các cơ chế đồng bộ hóa biến tổng.

Chi tiết phân công thành viên xem [CONTRIBUTIONS.md](CONTRIBUTIONS.md); công khai sử dụng AI xem [AI_USAGE.md](AI_USAGE.md); thiết kế theo quy trình PCAM xem báo cáo nộp riêng. Repository công khai chỉ gồm mã nguồn, kiểm thử, script và kết quả thực nghiệm; báo cáo LaTeX, slide và tài liệu nội bộ không được lưu trong nhánh `main`.

## Yêu cầu

- Trình biên dịch C++17 có OpenMP (đã thử với MinGW-w64 GCC 13.2 trên Windows; GCC trên Linux/WSL cũng được).
- `make` (Windows: `mingw32-make`), Python 3 với `numpy`, `pandas`, `matplotlib`.
  Cài thư viện Python bằng `python -m pip install numpy pandas matplotlib`. Trên Linux có thể dùng
  `python3` và `python3 -m pip` nếu hệ thống không có lệnh `python`.

## Build và kiểm thử

```bash
mingw32-make          # Windows: build/integrate.exe, dot.exe, test_all.exe
mingw32-make test     # Windows: chạy bộ kiểm thử CPU
# Trên Linux/WSL: make && make test
python -m unittest discover -s tests -p "test_*.py"
```

Bộ kiểm thử (`tests/test_all.cpp`) kiểm tra: kết quả so với nghiệm giải tích; các bản chia đều khớp kết quả tuần tự trong dung sai; các bản thích nghi (chia trước, worklist, task)
khớp giá trị và số lần gọi hàm với bản tuần tự có cùng phân hoạch ban đầu; tích vô hướng đúng ở
các chế độ đồng bộ (không tính bản `omp_racy` cố ý sai); với 1, 2, 3, 4, 7, 12 luồng.
Số lần gọi hàm bằng nhau không phải phép kiểm tra trực tiếp toàn bộ cấu trúc cây.
Bản mở rộng kiểm tra thêm các trường hợp biên và tham số CLI tích phân CPU. GitHub Actions
chạy build, test và smoke test CPU; không chạy CUDA hoặc sử dụng thời gian trên CI làm số liệu báo cáo.

## Chạy thí nghiệm

```bash
python scripts/run_experiments.py --preset smoke --tag smoke_review  # không dùng cho báo cáo
python scripts/analyze.py --tag smoke_review
python scripts/run_experiments.py --preset full --tag pinned2_recheck  # chạy lại CPU
python scripts/analyze.py --tag pinned2_recheck
python scripts/run_experiments.py --preset k1 --only integrate --tag k1_recheck
python scripts/analyze.py --tag k1_recheck
```

`pinned2` là **tag dữ liệu đã lưu**, không phải preset. Dùng tag mới cho mỗi lần đo; script từ chối
chạy nếu tag đã tồn tại để tránh ghi đè dữ liệu và biểu đồ. Nếu một cấu hình lỗi hoặc CSV thiếu dòng,
chiến dịch trả mã lỗi khác 0, ghi `results/run_failed_<tag>.log` và không công bố bộ CSV chưa hoàn tất.
Bộ mới có manifest kiểm tra trong tệp môi trường; các bộ cũ vẫn phân tích được nhưng chưa có manifest.

Xem [checklist tái lập](docs/REPRODUCIBILITY.md) để biết cách kiểm chứng số liệu và môi trường.

Kết quả nằm trong `results/`:

| Tệp | Nội dung |
|---|---|
| `raw_integrate_<tag>.csv`, `raw_dot_<tag>.csv` | mỗi dòng là một lần đo |
| `env_<tag>.json` | môi trường: CPU, số lõi, RAM, OS, compiler, cờ, kế hoạch nguồn |
| `summary_*_<tag>.csv` | median, min, max, Q1, Q3, IQR, độ lệch chuẩn, speedup, efficiency |
| `figures_<tag>/*.png` | biểu đồ (speedup, efficiency, mất cân bằng tải, nghiên cứu K/cutoff, sai số theo chi phí) |

Bộ `pinned2` được đo với preset `full` trên Windows (ghim luồng ≤ 8 vào P-core CPU logic 0–7 và nâng độ ưu tiên): 4 hàm × 3 quy mô chia đều (N = 10⁶, 10⁷, 10⁸) và 3 mức sai số cho trước (10⁻⁶, 10⁻⁹, 10⁻¹²), số luồng
1, 2, 4, 6, 8, 12, **mỗi cấu hình chạy 5 lần** (sau 1 lần chạy khởi động không tính), cùng các nghiên cứu về lịch
(`schedule`), độ mịn phân hoạch trước `K`, ngưỡng `cutoff` của task, và sai số theo số lần gọi hàm. Bài chung chạy
ở 3 kích thước 10⁶, 10⁷, 10⁸ phần tử. Bộ `full` không ghim cũ được giữ lại để đối chiếu nhiễu CPU lai nhưng **không** dùng làm số liệu chính thức trong báo cáo.

Khuyến nghị khi đo trên laptop: cắm sạc, chế độ hiệu năng cao, đóng ứng dụng nền, không dùng máy lúc đang chạy;
CPU i5-12450H có lõi P và lõi E không đồng nhất nên cần nêu rõ khi phân tích kết quả từ 8 luồng trở lên.
Ghim P-core mặc định chỉ áp dụng trên Windows và giả định đúng sơ đồ CPU của máy nhóm; trên máy khác
nên dùng `--affinity none --no-high-priority` nếu chưa xác minh ánh xạ CPU. Có thể thử `--bind close` (đặt
`OMP_PROC_BIND`) và ghi rõ trong báo cáo.

### Chạy từng chương trình

```bash
build/integrate --method adapt_worklist --func f3 --tol 1e-9 --k 1024 --threads 8 --reps 5 --header
build/integrate --method simpson_omp --func f1 --n 1e7 --threads 4 --sched dynamic --chunk 10000
build/dot --mode omp_reduction --n 1e8 --threads 8 --reps 5 --header
```

Phương pháp (`--method`): `trap_seq`, `simpson_seq`, `trap_omp`, `simpson_omp`, `adapt_seq`, `adapt_presplit`
(cách A), `adapt_task` (cách B), `adapt_worklist` (cách C). Chế độ tích vô hướng (`--mode`): `seq`,
`omp_reduction`, `omp_atomic`, `omp_critical`, `omp_local_critical`, `omp_racy` (cố ý có race condition để minh
hoạ, không dùng đo hiệu năng).

## Bản GPU (CUDA, tùy chọn)

Cần CUDA Toolkit 12.x và Visual Studio Build Tools 2022 (C++ x64); đã thử với CUDA 12.8, RTX 4050 Laptop (sm_89).
Dữ liệu GPU chính thức đã lưu có tag `cuda10`; lệnh dưới đây đo lại bằng tag khác.

```bat
scripts\build_cuda.bat test                    :: biên dịch + kiểm thử GPU (189 phép kiểm tra)
python scripts/run_cuda.py --reps 10 --tag cuda10_recheck
python scripts/analyze_cuda.py --tag cuda10_recheck
```

- `build/integrate_cuda.exe --method simpson_cuda|adapt_cuda|simpson_seq|adapt_seq ... [--block B]`:
  Simpson đều (mỗi luồng nhiều nút, rút gọn trong khối) và Simpson thích nghi theo mức (giống cách C,
  prefix sum bằng CUB). Cùng định dạng CSV với `build/integrate` (cột `threads` = số luồng mỗi khối).
- `build/dot_cuda.exe --mode seq|cuda_reduce|cuda_block_atomic|cuda_atomic ...`: thêm cột `t_copy_s`
  (thời gian chép dữ liệu sang GPU), tách khỏi `t_compute_s` (kernel + đọc kết quả).
- Lưu ý khi so sánh: `exp`/`sin` của MinGW chậm hơn MSVC 4–8 lần, nên với f1, f3 so GPU với bản tuần tự
  MSVC đo cùng lần (`t_seq_msvc` trong `results/compare_cuda_cuda10.csv`). `exp`/`sin` trên GPU khác CPU 1 ulp
  ở một phần nhỏ số điểm, nên cây chia đoạn của f1, f3 có thể lệch rất ít (≤ 0,1% số lần gọi hàm); f2, f4 trùng tuyệt đối.


## Cấu trúc

```
src/common/   hàm thử + nghiệm đúng (funcs.hpp), lõi Simpson thích nghi (adaptive.hpp), đo thời gian
src/seq/      bản tuần tự: hình thang, Simpson, Simpson thích nghi
src/omp/      bản OpenMP: chia đều, thích nghi A (chia trước), B (task), C (worklist + prefix sum)
src/dot/      bài chung: tích vô hướng
src/cuda/     bản GPU (CUDA): Simpson đều, Simpson thích nghi theo mức, tích vô hướng
src/main_*.cpp, src/main_*_cuda.cu  chương trình đo, in CSV
tests/        kiểm thử tự động C++/Python
.github/workflows/  CI CPU
docs/         checklist tái lập
scripts/      chạy đo, kiểm tra dữ liệu CSV, ghi môi trường và phân tích CPU/GPU
results/      dữ liệu đo gốc, bảng tổng hợp, biểu đồ và thông tin môi trường
AI_USAGE.md  CONTRIBUTIONS.md
```

## Các hàm thử

| Hàm | Đoạn | Đặc tính | Nghiệm đúng |
|---|---|---|---|
| f1 = x²e⁻ˣ | [0, 10] | trơn | 2 − 122e⁻¹⁰ |
| f2 = 1/(10⁻⁴ + (x−0,3)²) | [0, 1] | đỉnh nhọn (rộng ~0,01) | 100·(arctan 70 + arctan 30) |
| f3 = sin(1/x)/x² | [0,01; 1] | dao động mạnh gần 0,01 | cos 1 − cos 100 |
| f4 = √x | [0, 1] | đạo hàm kỳ dị ở đầu mút | 2/3 |

## Cách đọc speedup

Speedup = (thời gian median của bản tuần tự có cùng thiết lập bài toán) / (median của bản song song):

- chia đều: so với bản tuần tự cùng công thức và N (Simpson với Simpson, hình thang với hình thang);
- `adapt_presplit`, `adapt_worklist`: so với `adapt_seq` cùng `K` và `tol` (hai bên chia đoạn giống hệt nhau);
- `adapt_task`: so với `adapt_seq` với `K = 1` (cây chia đoạn bắt đầu từ cả đoạn [a, b]).

Thời gian được tách thành `t_init` (cấp phát, tạo danh sách ban đầu) và `t_compute`; tích vô hướng tính
`t_init` riêng (cấp phát, khởi tạo, first-touch) và `t_compute` là phần tính tổng.
