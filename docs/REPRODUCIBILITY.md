# Checklist tái lập kết quả thực nghiệm

Tài liệu này dành cho người muốn kiểm tra lại mã nguồn và cách sinh số liệu của Nhóm 28.
Không cần sửa các thuật toán hoặc ghi đè bộ CSV đã dùng trong báo cáo.

## 1. Nhận diện dữ liệu đã nộp

| Tag | Nội dung | Số lần đo |
|---|---|---|
| `pinned2` | CPU: preset `full`, OpenMP và tuần tự | 5/cấu hình (nhánh `accuracy`: 1) |
| `k1` | CPU: f2, f3; so sánh task và worklist với K = 1 | 5/cấu hình |
| `cuda10` | GPU: CUDA và bản tuần tự MSVC cùng phiên đo | 10/cấu hình |
| `full`, `pinned`, `n1e8`, `cuda` | Các lần đo cũ để đối chiếu | Xem tệp `env_<tag>.json` |

Môi trường gốc ghi trong [env_pinned2.json](../results/env_pinned2.json),
[env_k1.json](../results/env_k1.json) và [env_cuda10.json](../results/env_cuda10.json):
Intel Core i5-12450H (8 lõi vật lý, 12 luồng logic), RAM 15,7 GB, Windows 11,
MinGW-w64 GCC 13.2.0, Python 3.13.3, chế độ nguồn High performance;
GPU RTX 4050 Laptop, CUDA 12.8, kiến trúc sm_89, MSVC 14.44.
Hai tệp môi trường CPU cũ có trường `git_commit` rỗng; không suy ra được chính xác
commit tại thời điểm đo từ chúng.

- [ ] Chọn đúng tag và đọc `env_<tag>.json`.
- [ ] Giữ nguyên `raw_*_<tag>.csv`; không sửa số đo bằng tay.
- [ ] Khi tái lập, dùng tag riêng để không ảnh hưởng số liệu đã nộp.

## 2. Chuẩn bị môi trường

- [ ] Ghi commit bằng `git rev-parse HEAD` và trạng thái bằng `git status --short`.
- [ ] Ghi phiên bản compiler, Python, NumPy, pandas, matplotlib, OpenMP; nếu dùng GPU,
  ghi CUDA, driver và GPU thực tế. Có thể lưu đầu ra `python -m pip freeze`.
- [ ] Cắm sạc, chọn chế độ nguồn và quạt ổn định, đóng tác vụ nền; ghi các thiết lập
  mà script không thu thập, đặc biệt là nhiệt độ, chế độ quạt và cờ compiler thật sự.
- [ ] Nếu dùng affinity, xác minh ánh xạ P-core và E-core trước khi chạy.
  Script CPU mặc định yêu cầu mask CPU logic 0–7 với tối đa 8 luồng trên Windows,
  dựa trên máy của nhóm; đây không phải cơ chế tự phát hiện P-core hay xác nhận OS đã ghim thành công.
  Với máy khác chưa xác minh cấu hình, thêm `--affinity none --no-high-priority`.
- [ ] Cài thư viện Python: `python -m pip install numpy pandas matplotlib`.

## 3. Build và kiểm thử CPU

Windows (MinGW-w64):

```bash
mingw32-make
mingw32-make test
python -m unittest discover -s tests -p "test_*.py"
```

Linux/WSL với GCC/OpenMP:

```bash
make
make test
python -m unittest discover -s tests -p "test_*.py"
```

- [ ] Kiểm tra cả mã thoát lẫn dòng tổng kết kiểm thử. Bản gốc ghi nhận 696 phép
  kiểm tra CPU; bản mở rộng thêm 22 phép kiểm tra về tình huống biên.
- [ ] Kiểm tra đầu vào sai bị từ chối bởi CLI tích phân CPU.
- [ ] Chạy GitHub Actions hoặc các lệnh tương đương tại máy. CI chỉ kiểm tra CPU và
  smoke test; không sử dụng thời gian đo của runner CI trong báo cáo.

## 4. Thử nhanh, sau đó chạy dữ liệu CPU mới

```bash
python scripts/run_experiments.py --preset smoke --tag smoke_review
python scripts/analyze.py --tag smoke_review
python scripts/run_experiments.py --preset check --tag check_review
python scripts/analyze.py --tag check_review
```

Các tag `smoke` và `check` chỉ dùng để kiểm tra luồng chạy.
Trên bản đã cập nhật, có thể dùng `make smoke SMOKE_TAG=smoke_review2`
(Windows: `mingw32-make smoke SMOKE_TAG=smoke_review2`) để tránh trùng tag.

Đo lại theo cấu hình báo cáo, trên máy đã xác minh ánh xạ P-core như máy gốc:

```bash
python scripts/run_experiments.py --preset full --tag pinned2_recheck
python scripts/analyze.py --tag pinned2_recheck
python scripts/run_experiments.py --preset k1 --only integrate --tag k1_recheck
python scripts/analyze.py --tag k1_recheck
```

`pinned2` là tên bộ dữ liệu, không phải tên preset.
Không dùng lại tag ở lần chạy tiếp theo. Nếu chạy trên máy khác, bổ sung tùy chọn
affinity phù hợp và ghi rõ sự khác biệt với máy gốc.
Số liệu thời gian phụ thuộc phần cứng, tải hệ thống và compiler; không kỳ vọng
thời gian chạy trùng từng chữ số.

## 5. GPU (tùy chọn, Windows)

```bat
scripts\build_cuda.bat test
python scripts/run_cuda.py --reps 10 --block 256 --tag cuda10_recheck
python scripts/analyze_cuda.py --tag cuda10_recheck --cpu-tag pinned2_recheck --k1-tag k1_recheck
```

Nếu chỉ muốn đối chiếu GPU mới với CPU đã lưu, dùng `--cpu-tag pinned2 --k1-tag k1`
và ghi rõ nguồn baseline. Script build CUDA hiện cấu hình kiến trúc sm_89 (RTX 40xx);
với GPU khác cần kiểm tra khả năng hỗ trợ và điều chỉnh nếu cần.
Script GPU hiện dùng chung cơ chế affinity/ưu tiên Windows mặc định của runner CPU.

- [ ] Chạy và kiểm tra `build/test_cuda.exe` (bộ gốc: 189 phép kiểm tra).
- [ ] Kiểm tra `t_compute_s` bao gồm tính toán và lấy kết quả về CPU, không phải
  thời gian kernel thuần túy; `t_copy_s` của bài A1 ghi riêng cấp phát bộ nhớ GPU
  và chép vector CPU → GPU.
- [ ] Khi so sánh CPU với GPU, phân biệt bản tuần tự biên dịch bằng MSVC và GCC.
  `speedup_incl_copy` hiện tính từ median thời gian tính và median thời gian chép,
  không phải median của tổng theo từng lần đo.

## 6. Kiểm tra dữ liệu và đọc kết quả

- [ ] Với các bộ đo mới, kiểm tra script kết thúc mã 0. Mỗi chương trình con
  phải trả đủ số dòng đo và đúng cấu hình, không có các giá trị số bắt buộc NaN/Inf.
  `imbalance` được phép là NaN nếu không đo.
- [ ] Manifest `validation` trong `env_<tag>.json` ghi số cấu hình, số dòng và
  SHA-256 của từng CSV (chuẩn hóa LF/CRLF). Script phân tích sẽ từ chối nếu thiếu
  file hoặc nội dung không khớp. Bộ dữ liệu cũ không có manifest nên vẫn đọc được
  nhưng hiện cảnh báo; manifest không phải chứng nhận độc lập về tính đúng đắn số học.
- [ ] Nếu chiến dịch lỗi, xem `run_failed_<tag>.log` và chạy lại. CSV lỗi không
  được công bố. Nếu tiến trình bị tắt đột ngột, thư mục khóa `.<tag>.lock` có thể
  còn lại: chỉ xóa khóa/thư mục tạm sau khi chắc chắn không có tiến trình đang chạy.
  Nếu đã xuất bản manifest nhưng thiếu CSV do gián đoạn ghi đĩa, giữ nguyên để
  kiểm tra và dùng tag mới.
- [ ] Đối chiếu giá trị tích phân với nghiệm giải tích của f1–f4, sai số tuyệt đối,
  số lần gọi hàm và số lần đo thực tế. Với Simpson đều, N lẻ được làm tròn lên
  số chẵn trong thuật toán; CSV cũ và mới vẫn ghi N yêu cầu, `evals` phản ánh N thực tế + 1.
- [ ] Lưu ý: tiêu chuẩn Simpson thích nghi là ước lượng sai số cục bộ;
  đạt `maxdepth` hoặc không còn điểm giữa biểu diễn được cũng dừng thuật toán,
  kể cả khi ước lượng sai số chưa đạt dung sai. Không tự động xem việc trả về
  kết quả hay `evals` trùng nhau là bằng chứng đạt sai số hoặc hai cây hoàn toàn đồng nhất.
- [ ] Khi tính speedup, dùng baseline cùng N và công thức hoặc cùng tol/K
  (task có K = 1). So sánh trực tiếp các thuật toán dùng số lần gọi hàm khác nhau
  phải nêu rõ sự khác biệt khối lượng việc.
- [ ] Đối chiếu bảng/biểu đồ từ CSV gốc với báo cáo, không thay số đo. Phân tích
  lại tag đã lưu có thể ghi lại summary/figures của tag đó; nếu chỉ muốn đối chiếu
  hãy thực hiện trên bản sao riêng.

## 7. Trước khi nộp

- [ ] Chỉ commit mã, test, script và bộ kết quả thực nghiệm cần thiết.
- [ ] Không commit file build, kết quả smoke/check, thư mục tạm hay log lỗi.
- [ ] Không nhận kết quả CI hoặc lần chạy kiểm chứng khác máy làm số liệu báo cáo.
- [ ] Cập nhật `AI_USAGE.md` nếu có dùng AI và xác nhận lại phần thực sự do nhóm kiểm tra.
