# Thiết kế theo PCAM

Hai bài của đồ án: (1) tích phân thích nghi 1D (bài riêng), (2) tích vô hướng (bài chung A1).

## 1. Tích phân (chia đều)

- **Partitioning:** phân rã theo miền dữ liệu; mỗi điểm chia `x_i` (một lần gọi `f`) là một task nhỏ nhất, tổng cộng N + 1 task, độc lập nhau.
- **Communication:** không có truyền thông giữa các task, chỉ gộp tổng riêng phần ở cuối (`reduction`).
- **Agglomeration:** gom các chỉ số liền kề thành khối (do `schedule` quyết định kích thước `chunk`).
- **Mapping:** `schedule(static)` vì mỗi lần lặp tốn công như nhau; có so sánh `dynamic`/`guided` (nghiên cứu `study_sched_uniform`).
  Mã: `src/omp/integrate_omp.cpp` (`trapezoid_omp`, `simpson_omp`).

## 2. Tích phân thích nghi

Khối lượng việc **không đều** (vùng hàm biến thiên mạnh cần chia nhỏ nhiều hơn), và chỉ biết trong lúc chạy.
Tiêu chuẩn dừng trên mỗi đoạn: `|S(trái) + S(phải) − S(đoạn)| ≤ 15·tol` (tol giảm một nửa mỗi mức), giá trị đoạn
được chấp nhận là `S(trái) + S(phải) + delta/15` (ngoại suy Richardson).

- **Partitioning:** task = một đoạn con. Phân rã theo miền; số task phụ thuộc hàm và dung sai.
- **Communication:** chỉ gộp giá trị tích phân và số lần gọi hàm; hai nửa của một đoạn chỉ cần `f(a), f(m), f(b)` đã tính ở mức cha.
- **Agglomeration:** ba cách hiện thực, mỗi cách gom task theo một kiểu:
  - **A – chia trước (`adapt_presplit`):** chia đều [a, b] thành `K` đoạn lớn, mỗi đoạn là một task chạy thích nghi tuần tự. `K` nhỏ thì ít overhead nhưng mất cân bằng tải (đoạn khó tập trung vào vài task); `K` lớn thì cân bằng hơn nhưng có chi phí lập lịch. Nghiên cứu `study_k`.
  - **B – task đệ quy (`adapt_task`):** `omp task` cho hai nửa, chỉ ở độ sâu `< cutoff`; sâu hơn thì chạy đệ quy tuần tự để tránh chi phí tạo task. Nghiên cứu `study_cutoff`.
  - **C – worklist (`adapt_worklist`):** danh sách các đoạn đang hoạt động theo từng mức; `parallel for` đánh giá mọi đoạn, prefix sum song song rồi gom (compaction) các đoạn cần chia tiếp sang mức sau. Cân bằng tải đều theo từng mức, đổi lại tốn thêm băng thông bộ nhớ.
- **Mapping:** A dùng `schedule(static)` và `schedule(dynamic, 1)` (so sánh mất cân bằng tải bằng `imbalance = max/mean` thời gian bận của các luồng); B để runtime của OpenMP lập lịch task; C chia đều theo từng mức (`static`).

Tính đúng: ba cách song song cho **cùng cây chia đoạn** với `adapt_seq` (cùng `K`, hoặc `K = 1` với task) nên số lần gọi hàm giống hệt và giá trị khác nhau chỉ ở sai số làm tròn do thứ tự cộng (`tests/test_all.cpp`).

## 3. Tích vô hướng (A1)

- **Partitioning:** mỗi phép nhân `a[i]*b[i]` là một task.
- **Communication:** chỉ ở bước gộp tổng; đây là chỗ khác nhau giữa các cách:
  `omp_reduction` (mỗi luồng cộng vào bản sao riêng, gộp một lần), `omp_local_critical` (tổng cục bộ rồi một khối `critical`),
  `omp_atomic` và `omp_critical` (cập nhật biến chung từng phần tử, rất chậm do tranh chấp), `omp_racy` (không đồng bộ, minh hoạ race condition).
- **Agglomeration:** khối `N/p` phần tử mỗi luồng (`schedule(static)`).
- **Mapping:** ánh xạ tĩnh, công việc mỗi phần tử như nhau.
