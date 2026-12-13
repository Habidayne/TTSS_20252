# Việc còn lại của nhóm (AI không làm thay được hoặc không nên làm thay)

Mốc: kho Git **trước 20/11/2026**; báo cáo **14/12/2026**; nộp **28/12/2026**.

## Tuần 1–2 (đến 20/11)
- [ ] Tạo kho Git; **mỗi người dùng tài khoản riêng**; thư mục này là nội dung ban đầu. Commit có ý nghĩa, không dồn vào cuối.
      (Thư mục chưa được `git init` và chưa có commit nào: nhóm tự làm để lịch sử đúng người.)
- [ ] Mỗi người đọc toàn bộ mã và tự trả lời được các câu hỏi bên dưới. Ghi phần đã sửa vào `AI_USAGE.md`.
- [ ] Điền `CONTRIBUTIONS.md` theo thực tế; hỏi thầy xem bài chung của nhóm có đổi không (ghi chú "tích vô hướng và số pi" trong file đăng ký).
- [ ] Chạy `mingw32-make test`; chạy lại `smoke` trên máy của người còn lại.
- [ ] **Cổng quyết định CUDA (20/11):** chỉ làm nếu OpenMP và thực nghiệm sơ bộ đã xong. Máy có RTX 4050 6 GB nhưng chưa cài CUDA Toolkit
      và Visual Studio Build Tools; FP64 chậm nên cân nhắc. Nếu không kịp thì ghi rõ trong báo cáo lý do chỉ làm OpenMP.

## Tuần 3–4 (đến 4/12)
- [ ] Chạy `python scripts/run_experiments.py --preset full` trong điều kiện đo ổn định (cắm sạc, hiệu năng cao, đóng ứng dụng nền);
      lưu `results/env_full.json`. Nếu cần chạy lại phần nào, dùng `--only` và `--tag` khác rồi ghép/ghi chú.
- [ ] `python scripts/analyze.py --tag full`; xem từng biểu đồ, đối chiếu với CSV, giải thích hiện tượng (đừng chỉ dán biểu đồ).
- [ ] Rà soát race condition: chạy lặp `build/dot --mode omp_racy` để thấy kết quả sai; so với `omp_reduction`.

## Tuần 5 (đến 10/12)
- [ ] Báo cáo (PDF/Word) trong `report/`, slide trong `slides/`; README đủ để người khác tái lập; dọn kho.
- [ ] Tập báo cáo; mỗi người phải trả lời được mọi phần.

## Câu hỏi để tự kiểm tra hiểu mã
1. Vì sao `adapt_seq`, `adapt_presplit`, `adapt_worklist` cho cùng số lần gọi hàm? Điều kiện nào có thể làm chúng khác nhau (gợi ý: `-ffp-contract`)?
2. Cách A với `K` nhỏ cho `imbalance` lớn ở f3 vì sao? Cách C khắc phục thế nào và tốn gì?
3. Vì sao `dynamic` có `chunk` quá nhỏ làm chậm chia đều? Vì sao `reduction` nhanh hơn `critical`/`atomic`?
4. `exclusive_scan` hoạt động ra sao; vì sao cần `barrier` rồi `single` trước khi cộng offset?
5. Vì sao tolerance giảm một nửa mỗi mức? Nếu không giảm thì sai số tổng có còn ≤ `tol` không?
6. Tại sao speedup của f1, f2, f4 ở thích nghi có thể nhỏ hơn 1 (thời gian chỉ cỡ phần nghìn giây)? Cân nhắc cách phân tích và các dung sai khắt khe hơn.

## Chất lượng dữ liệu của lần chạy `full` đầu tiên (06/11/2026) – CẦN XEM LẠI
- **Chia đều N = 10⁸ (f1, f3) không ổn định:** thời gian các lần đo trong cùng một cấu hình lệch tới ~4 lần (ví dụ f1, 12 luồng: 0,73 → 3,50 s;
  1 luồng: ~12 s trong khi N = 10⁷ chỉ ~0,45 s, tức chậm hơn 2,6 lần so với tuyến tính). Nguyên nhân nhiều khả năng là CPU laptop bị giảm xung
  (nhiệt/nguồn) hoặc nhiễu hệ thống. Speedup/efficiency ở N = 10⁸ (kể cả giá trị 11,7× với 12 luồng) **không đáng tin**; cần chạy lại sau khi
  máy nguội, có thể thêm nghỉ giữa các cấu hình, rồi ghi nhận IQR lớn trong báo cáo nếu vẫn còn.
- **Nguyên nhân đã xác định (06/11/2026):** không phải giảm xung. Chạy riêng 1 luồng `simpson_seq` f1 N = 10⁸ cho thời gian các lần đo
  4,3 → 6,1 → 11,9 → 12,4 → 11,8 → 4,4 s (cùng mã, cùng tiến trình), trong khi bộ đếm hiệu năng CPU gần như không đổi. Khi ghim tiến trình
  vào một CPU logic của P-core và nâng độ ưu tiên thì **6 lần liên tiếp đều ≈ 4,15 s**. Vậy hệ điều hành đang chuyển luồng giữa P-core và
  E-core (CPU lai i5-12450H, lõi E chậm khoảng 3 lần). **Mọi số trong lần chạy `full` đầu và `n1e8` (không ghim) đều có thể bị ảnh hưởng**,
  kể cả khi IQR nhỏ (luồng có thể nằm trọn trên E-core).
- Script đã được sửa: `run_experiments.py` mặc định ghim (Windows) – ≤ 8 luồng vào CPU logic 0–7 (4 P-core × 2 luồng HT), 12 luồng dùng tất cả –
  và nâng độ ưu tiên (`--affinity none` để tắt). Cần **chạy lại `full`** với bản mới và ghi rõ trong báo cáo: 1–4 luồng chạy trên P-core riêng lẻ,
  5–8 luồng dùng thêm siêu phân luồng (HT), 12 luồng thêm 4 E-core nên speedup sẽ không tuyến tính. Kiểm tra mapping CPU logic (P-core có phải 0–7)
  trên máy của nhóm trước khi tin (`PCPUS` trong script).
- **Lần chạy lại có ghim (tag `pinned`):** với ≤ 8 luồng, độ phân tán nhỏ (IQR/median thường < 5%; N = 10⁸ f1/f3 chỉ 0,1–2%), speedup hợp lý
  (f3 N = 10⁸: 1,9 / 3,5 / 5,0 / 6,4 / 7,6 với 2/4/6/8/12 luồng). Còn lại **12 luồng vẫn nhiễu** (luồng thứ 9–12 nằm trên lõi E và chia sẻ với hệ thống;
  một cấu hình f1 N = 10⁸ có IQR gấp 2,3 lần median; `adapt_presplit` f3 ở 12 luồng chậm hơn 1 luồng). Nên báo cáo 12 luồng riêng, kèm cảnh báo, hoặc chạy
  lại riêng các cấu hình 12 luồng (cân nhắc `--affinity none` cho 12 luồng, nhiều lần đo hơn).
- N = 10⁶ và 10⁷, thích nghi (IQR nhỏ) và tích vô hướng nhất quán hơn. Tích vô hướng chỉ đạt ~2× (giới hạn băng thông bộ nhớ) – cần giải thích đúng.
- Các nghiên cứu `study_*` và `accuracy` đã chạy; xem `results/figures_full/`.

## Lưu ý đã thấy khi dựng khung (chỉ là quan sát ban đầu trên một lần chạy thử, không phải kết quả báo cáo)
- f1, f2, f4 ở các dung sai trên chỉ mất vài chục micro đến vài mili giây nên overhead tạo luồng chiếm ưu thế; f3 (dao động) mới là ca có đủ việc để đánh giá speedup.
- Cách A với `K = 1024` có mất cân bằng tải lớn ở f3 (công việc tập trung vào vài đoạn gần x = 0,01); cách C scale tốt hơn nhưng bản 1 luồng chậm hơn bản đệ quy vì tốn băng thông bộ nhớ.
- Cách B (task) với `K = 1` có cây chia đoạn khác (dung sai không chia cho `K`), nên so sánh với `adapt_seq` `K = 1`, không so với `K = 1024`.
