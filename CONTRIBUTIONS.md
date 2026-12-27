# Đóng góp của từng thành viên — Nhóm 28


## Bảng phân công công việc giữa các thành viên

| Họ và tên | Nội dung phụ trách chính | Đánh giá |
|---|---|---|
| **Bùi Trần Hà Bình** | Đồng thực hiện bài chung A1; cài đặt Simpson thích nghi Cách A (chia trước) và Cách C (theo tầng); thiết kế thuật toán song song trên GPU (CUDA); xây dựng bộ kiểm thử tự động; biên soạn báo cáo và slide. | Hoàn thành |
| **Nguyễn Hải Đăng** | Đồng thực hiện bài chung A1; cài đặt bản tuần tự, đề xuất thiết kế song song và bộ hàm thử cho A2; cài đặt OpenMP chia đều và thích nghi Cách B (task); viết script đo, vẽ biểu đồ và phân tích kết quả; biên soạn báo cáo và slide. | Hoàn thành |

## Đóng góp thực tế theo hạng mục

| Hạng mục | Người phụ trách | Ghi chú |
|---|---|---|
| Bài chung A1 (tích vô hướng hai vector) | Cả hai thành viên | So sánh 4 chế độ đồng bộ trên OpenMP và 3 chế độ trên CUDA |
| Bản tuần tự & thiết kế song song cho A2 | Nguyễn Hải Đăng | Đề xuất mô hình song song và bộ 4 hàm thử ($f_1\text{--}f_4$) |
| OpenMP chia đều & thích nghi Cách B (task) | Nguyễn Hải Đăng | Cài đặt `simpson_omp`, `adaptive_task_omp` |
| Simpson thích nghi Cách A (chia trước) & Cách C (theo tầng) | Bùi Trần Hà Bình | Cài đặt `adaptive_presplit_omp`, `adaptive_worklist_omp` |
| Mở rộng GPU (CUDA) | Bùi Trần Hà Bình | Thiết kế thuật toán song song trên GPU cho A1 và A2 |
| Kiểm thử tự động (CPU & GPU) | Bùi Trần Hà Bình | `test_all.cpp` (696/696) và `test_cuda.cu` (189/189) |
| Script thực nghiệm, vẽ biểu đồ & phân tích kết quả | Nguyễn Hải Đăng | Bộ script chạy đo (`pinned2`, `k1`, `cuda10`) và phân tích dữ liệu |
| Báo cáo cuối kỳ & Slide thuyết trình | Cả hai thành viên | Hoàn thiện [report/Main.pdf](report/Main.pdf) và [slides/Slide_TTSS.pdf](slides/Slide_TTSS.pdf) |
