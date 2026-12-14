# Giải thích trọn bộ 43 trang Slide — Bản đọc hiểu bằng tiếng Việt đời thường

> **Tài liệu này viết cho ai?** Viết cho người chưa rành lập trình song song hay giải tích số vẫn đọc hiểu ngay từng trang slide đang nói gì, **tại sao lại ra con số đó**, và **khi đứng lên thuyết trình thì nói câu gì cho tự nhiên**.  
> Mọi thuật ngữ tiếng Anh bắt buộc xuất hiện trên slide đều được dịch sang tiếng Việt kèm ví dụ đời thường ngay bên cạnh.

---

## Bảng giải nghĩa nhanh các từ khóa hay gặp trên slide

| Chữ trên slide | Nghĩa tiếng Việt dễ hiểu | Ví dụ đời thường |
|---|---|---|
| **Tuần tự** | Chạy bằng **1 người** làm từ đầu đến cuối | 1 người tự gọt hết 100 quả táo |
| **Song song** (`OpenMP` / `CUDA`) | Chia việc cho **nhiều người** làm cùng lúc | 8 người cùng gọt 100 quả táo |
| **Luồng** (`thread`) | Một "công nhân" nhận việc trên CPU | 12 luồng = tối đa 12 công nhân cùng chạy |
| **Độ tăng tốc** (`speedup`) | Nhanh hơn bản 1 người **bao nhiêu lần** ($T_s / T_p$) | 1 người mất 10 giây, nhiều người mất 2 giây $\Rightarrow$ nhanh gấp **5 lần** |
| **Hiệu suất** (`efficiency`) | Mỗi công nhân làm việc hiệu quả **bao nhiêu phần trăm** | 4 người mà chỉ nhanh gấp 3 lần $\Rightarrow$ hiệu suất $3/4 = 75\%$ |
| **Trung vị** (`median`) | Số nằm **chính giữa** khi xếp kết quả từ nhỏ đến lớn | Đo 5 lần: `4,1; 4,2; 4,2; 4,3; 9,9` $\Rightarrow$ lấy **`4,2`** (tránh bị 1 lần giật làm sai số) |
| **Độ lệch tứ phân vị** (`IQR`) | Độ rộng của 50% lần đo ở giữa | `IQR` càng nhỏ nghĩa là máy chạy càng đều, ít nhảy số |
| **Giới hạn băng thông bộ nhớ** (`memory-bound`) | Chậm vì **đường chở nguyên liệu nhỏ**, không phải vì thợ làm chậm | 12 đầu bếp đứng chờ 1 cái cửa kho nhỏ để lấy rau |
| **Giới hạn tính toán** (`compute-bound`) | Chậm vì **bản thân phép tính nặng**, nhiều thợ cùng tính sẽ nhanh hơn | 12 người cùng giải 12 bài toán khó |
| **Mất cân bằng tải** (`imbalance`) | Chia việc không đều: 1 người làm sấp mặt, mấy người kia ngồi chơi | Tổng có 100 thùng hàng mà dồn 90 thùng cho 1 người |
| **Chi phí điều phối** (`overhead`) | Thời gian **gọi người, phát việc, gom kết quả** | Mất 5 phút họp chia việc cho một việc làm có 1 phút |
| **Lượt xử lý trên GPU** | Một **đợt ra lệnh** cho hàng nghìn nhân nhỏ trên card màn hình (GPU) cùng chạy | Gửi 1 mẻ việc xuống phân xưởng phụ (card đồ họa) |

---

## Phần 1: Mở đầu và Môi trường đo (Trang 1 – 8)

### Trang 1 – 2: Trang bìa & Mở đầu
- **Slide này nói gì?** Giới thiệu tên đề tài ("Tính tích phân thích nghi trên miền 1-D"), mã môn `MI4364`, Nhóm 28, hai thành viên (Bùi Trần Hà Bình, Nguyễn Hải Đăng).
- **Nói gì khi trình bày:** *"Xin chào thầy và các bạn. Hôm nay nhóm 28 xin trình bày đồ án môn Tính toán song song về bài toán tính tích phân thích nghi trên miền một chiều, cùng bài toán chung là tích vô hướng hai vectơ."*

### Trang 3: Nội dung
- **Slide này nói gì?** Bản đồ 6 chặng của bài nói: (1) Mở đầu & máy đo $\to$ (2) Bài chung A1 $\to$ (3) Thuật toán tích phân A2 $\to$ (4) Thiết kế & cài đặt song song A2 $\to$ (5) Thực nghiệm A2 & mở rộng GPU $\to$ (6) Tổng kết & Phụ lục.

### Trang 4: Thành viên & phân công
- **Slide này nói gì?** Bảng ghi ai làm phần nào, đường dẫn kho mã nguồn Git và khai báo có sử dụng công cụ AI hỗ trợ (ghi trong `AI_USAGE.md`).
- **Lưu ý:** Nhớ điền nốt các ô chữ màu đỏ trước giờ báo cáo.

### Trang 5: Đặt vấn đề
- **Slide này nói gì?** Đề bài yêu cầu nhóm làm 2 việc:
  1. **Bài chung (A1):** Tính tích vô hướng hai danh sách số dài $N$ phần tử: $s = \sum a_i b_i$. Mục đích là thử xem khi nhiều luồng cùng cộng dồn vào **1 biến tổng chung**, dùng cơ chế đồng bộ nào nhanh, cách nào chậm.
  2. **Bài riêng (Chủ đề 2):** Tính tích phân $\int_a^b f(x)\,dx$ bằng cách **chia nhỏ thích nghi** (chỗ nào hàm thay đổi gắt thì chia thật mịn, chỗ nào phẳng thì chia thưa), rồi so sánh với cách **chia đều** từ đầu đến cuối.
- **Nói gì khi trình bày:** *"Đồ án gồm hai phần: bài chung A1 so sánh các cách cộng dồn song song khi tính tích vô hướng, và bài riêng chủ đề 2 so sánh tích phân chia đều với chia thích nghi trên bốn hàm thử."*

### Trang 6: Mục tiêu
- **Slide này nói gì?** Đặt ra **4 câu hỏi lớn** để toàn bộ phần sau trả lời đúng 4 câu này:
  1. Chạy nhiều luồng có ra kết quả **đúng** như chạy 1 luồng không?
  2. Chia thích nghi **tiết kiệm** được bao nhiêu phép tính so với chia đều?
  3. Khi công việc bị dồn vào một góc (lệch tải), cách chia việc nào (**A, B hay C**) nhanh và cân bằng nhất?
  4. Máy tính thật có những **nút cổ chai** nào làm tốc độ không tăng mãi theo số người?

### Trang 7: Môi trường đo
- **Slide này nói gì?** Khai báo chiếc laptop dùng để đo (`Core i5-12450H`, RAM `15,7 GB`, Windows 11, trình biên dịch GCC 13.2). Cách đo chuẩn: mỗi cấu hình chạy 5 lần (có chạy nháp 1 lần cho ấm máy), lấy **trung vị** (`median`), và chỉ tính thời gian tính toán (không tính thời gian chuẩn bị mảng).
- Hai công thức ở cột phải rất đơn giản:
  - $S_p = T_s / T_p$: lấy thời gian **1 người làm** chia cho thời gian **$p$ người làm** $\Rightarrow$ ra số lần nhanh hơn.
  - $E_p = S_p / p$: lấy số lần nhanh hơn chia cho số người $\Rightarrow$ biết mỗi người đóng góp được bao nhiêu phần trăm.

### Trang 8: Cấu trúc CPU lai P/E-core (Bài học đo đạc cực quan trọng)
- **Slide này nói gì?** Chip Intel đời mới không giống nhau hết: nó có **4 nhân khỏe** (P-core, mỗi nhân giả lập được 2 luồng $\Rightarrow$ tổng 8 luồng khỏe) và **4 nhân tiết kiệm điện yếu hơn khoảng 3 lần** (E-core, từ luồng 9 đến 12).
- **Chuyện gì đã xảy ra khi đo lần đầu?** Khi chưa ghim luồng, hệ điều hành có thể đẩy bài chạy 1 luồng sang nhân tiết kiệm điện yếu hơn ~3 lần, làm thời gian vọt lên **11,4–12,7 giây**.
- **Cách khắc phục:** Nhóm ghim các cấu hình $\le 8$ luồng vào nhân khỏe và nâng độ ưu tiên tiến trình $\Rightarrow$ cùng bài toán đó chạy ổn định chỉ còn **4,19–4,33 giây**, và ở 12 luồng độ phân tán giữa các lần đo chỉ còn **1,1%** trên các bài chạy lâu ($\ge 10$ ms; 6,3% nếu tính cả bài siêu ngắn). Vì vậy nhóm loại bỏ toàn bộ số đo cũ chưa ghim và chỉ dùng dữ liệu đã ghim luồng làm kết quả chính thức.
- **Nói gì khi trình bày:** *"Một phát hiện thực tế rất quan trọng là chip i5-12450H có nhân khỏe và nhân yếu lệch nhau khoảng 3 lần. Khi chưa ghim luồng, cùng một bài chạy 1 luồng vọt lên 11 đến 12 giây; khi ghim vào nhân khỏe thì chỉ còn khoảng 4,2 giây. Vì vậy nhóm bỏ hết số đo chưa ghim và chỉ dùng bộ số liệu đã ghim chuẩn."*

---

## Phần 2: Bài chung A1 — Tích vô hướng hai vector (Trang 9 – 12)

### Trang 9: A1: Thuật toán tuần tự (trước PCAM)
- **Slide này nói gì?** Theo chuẩn trình bày thuật toán song song (nêu bài toán, giả mã tuần tự và độ phức tạp, rồi mới phân tích khả năng song song hóa, sau đó mới đến 4 bước PCAM):
  - **Đầu vào / Đầu ra:** hai mảng số dài $N$; kết quả là tổng các tích $a_i b_i$.
  - **Giả mã:** đặt $s=0$, duyệt $i$ từ $0$ đến $N-1$, cộng $a_i \times b_i$ vào $s$. Độ phức tạp $O(N)$.
  - **Phân tích khả năng song song hóa:**
    - **Vùng tính toán chính:** toàn bộ vòng lặp `for`.
    - **Phụ thuộc dữ liệu:** các tích $a_i b_i$ độc lập nhau; chỉ biến $s$ bị cập nhật liên tục $\Rightarrow$ là phép cộng dồn (có tính kết hợp), song song hóa được.
    - **Tỉ lệ tính / đọc:** mỗi phần tử chỉ làm 2 phép tính (1 nhân + 1 cộng) nhưng phải đọc 16 byte từ RAM.
    - **Thời gian tuần tự ($N=10^8$):** `75,4 ms`.
- **Nói gì khi trình bày:** *"Trước khi chia việc, nhóm viết lại thuật toán một người làm bằng giả mã: chỉ là một vòng lặp cộng dồn. Các phép nhân độc lập nhau, chỉ có biến tổng chung cần được xử lý khéo, nên bước thiết kế tiếp theo tập trung vào cách cập nhật biến tổng."*

### Trang 10: A1: Thiết kế PCAM
- **PCAM là gì?** Là 4 bước thiết kế khi chuyển bài toán 1 người sang nhiều người (**P**artitioning – **C**ommunication – **A**gglomeration – **M**apping):
  - **P — Phân hoạch (*Partitioning*):** Mỗi phép nhân $a_i \times b_i$ là một tác vụ độc lập.
  - **C — Giao tiếp (*Communication*):** Mỗi luồng tính tổng riêng phần, sau đó cộng gộp lại ở bước cuối.
  - **A — Tích tụ (*Agglomeration*):** Gom nhiều phần tử liên tiếp thành từng đoạn lớn để tăng tính địa phương bộ nhớ.
  - **M — Ánh xạ (*Mapping*):** Chia đều tĩnh (`schedule(static)`) vì chi phí mỗi phần tử như nhau.
- **4 chế độ cập nhật tổng đúng đem so sánh:**
  1. `omp_reduction`: Mỗi người cầm một quyển sổ nháp riêng cộng cho xong, hết giờ mới cộng 1 lần vào sổ cái $\Rightarrow$ **nhanh nhất**.
  2. `omp_local_critical`: Giống cách trên, nhưng lúc cuối tự mở khóa `critical` cộng vào sổ cái.
  3. `omp_atomic`: Hễ nhân xong 1 cặp số là cộng thẳng vào biến chung bằng lệnh phần cứng không bị đè.
  4. `omp_critical`: Hễ nhân xong 1 cặp số là phải **xếp hàng qua một cánh cửa khóa** để cộng vào biến chung $\Rightarrow$ **chậm khủng khiếp**.

### Trang 11 – 12: A1: Số liệu thực nghiệm & Biểu đồ hiệu năng
- **Vì sao tách 2 kích thước dữ liệu ($N=10^8$ cho `reduction`/`local_critical`, còn $N=10^7$ cho `atomic`/`critical`)?**
  - Vì `atomic` và `critical` khóa biến tổng ở từng phần tử nên chậm hơn bản tuần tự tới 13–64 lần. Nếu chạy ở $N=10^8$, mỗi lần chạy sẽ mất khoảng 4,6 giây, không cần thiết để thấy độ chậm nên nhóm đo ở $N=10^7$ (vẫn giữ nguyên bản chất nghẽn khóa).
- **Kết quả chính:**
  - Ở $N=10^8$ (tuần tự `75,4 ms`): `omp_reduction` ở 12 luồng còn `37,9 ms` (**`1,99×`**), `omp_local_critical` đạt **`1,88×`** ở 8 luồng. Mới 2 luồng đã đạt `1,48×`, tăng tiếp lên 12 luồng chỉ nhích lên `1,99×` vì mỗi phần tử chỉ làm 2 phép tính nhưng phải đọc 16 byte từ RAM $\Rightarrow$ **nghẽn băng thông bộ nhớ**.
  - Ở $N=10^7$ (tuần tự `7,3 ms`): ngay ở 1 luồng, `atomic` đã chậm `12,6×` (`91,7 ms`) và `critical` chậm `15,6×` (`114,0 ms`) do chi phí lệnh khóa; lên 8 luồng càng tranh chấp dữ dội nên vọt lên `458,9 ms` và `467,2 ms` (**chậm hơn tuần tự `63–64×`**).
- **Nói gì khi trình bày:** *"Ở bài tích vô hướng, reduction và local_critical nhanh nhất nhưng cũng chỉ đạt khoảng 2 lần vì nghẽn băng thông RAM. Ngược lại, atomic hay critical ở từng phần tử bị chậm tới 13–64 lần ngay cả khi đo ở cỡ nhỏ hơn 10 lần, do chi phí khóa và tranh chấp giữa các luồng."*

---

## Phần 3: Thuật toán tích phân thích nghi (Trang 13 – 16)

### Trang 13: Quy tắc Simpson
- **Slide này nói gì?**
  - Muốn tính diện tích dưới đường cong $f(x)$ trên đoạn $[a,b]$, quy tắc Simpson lấy **3 điểm** đầu, giữa, cuối ($a, m, b$) để uốn một đường parabol phủ lên: $S(a,b) = \frac{b-a}{6}[f(a)+4f(m)+f(b)]$.
  - Ta tính 2 lần: $S_1$ (1 đoạn thô) và $S_2$ (cộng hai nửa trái + phải).
  - **Mẹo tiết kiệm:** 3 điểm $a, m, b$ đã tính rồi thì **tái sử dụng**, mỗi lần chia đôi chỉ cần tính thêm đúng **2 điểm mới** ($l_m, r_m$).

### Trang 14: Ước lượng sai số và dừng (vì sao lại chia cho 15?)
- **Slide này nói gì?**
  - Sai số của Simpson giảm theo bậc 4 của độ rộng đoạn ($O(h^4)$). Khi chia đôi đoạn, sai số giảm đi $2^4 = \mathbf{16\text{ lần}}$.
  - Nếu nửa mịn $S_2$ sai là $E$, thì đoạn thô $S_1$ sai khoảng $16E$. Độ chênh $|\Delta| = |S_2 - S_1| \approx 15|E| \Rightarrow$ sai số hậu nghiệm của $S_2$ xấp xỉ **$\Delta / 15$** (nguyên lý Runge).
  - **Quy tắc dừng:** Nếu $|\Delta| \le 15\,\mathrm{tol}$ thì dừng và nhận giá trị chính xác hơn $S_2 + \Delta/15$ (ngoại suy Richardson). Nếu chưa đạt thì chia đôi tiếp, giao mỗi nửa mức dung sai $\mathrm{tol}/2$.

### Trang 15: Tính chất của chia thích nghi
- **Slide này nói gì?**
  - **3 điều kiện dừng** để không bị đệ quy vô tận: (1) đạt chuẩn $|\Delta| \le 15\,\mathrm{tol}$, (2) đạt độ sâu tối đa `maxdepth`, (3) đoạn quá hẹp ($m=a$ hoặc $m=b$ theo số thực máy tính).
  - **Kiểm soát sai số toàn miền:** dung sai giảm một nửa mỗi mức nên tổng sai số *ước lượng* $\le \mathrm{tol}$ (không phải chặn tuyệt đối: ví dụ $f_4$ với $\mathrm{tol}=10^{-3}$ quá thô nên sai số thật là $3{,}2\cdot10^{-3}$).
  - **Tính tất định của cây chia đoạn:** hình dạng cây chỉ phụ thuộc vào $f(x)$, $\mathrm{tol}$, $K$ và `maxdepth`, **không phụ thuộc số luồng** $\Rightarrow$ bản song song phải có **cùng số lần gọi hàm** với bản tuần tự (đây là tiêu chuẩn vàng để kiểm thử).
  - **Thách thức chính:** vùng biến thiên mạnh chia rất sâu $\Rightarrow$ khối lượng việc giữa các nhánh không đều.

### Trang 16: Bốn hàm thử
- **Slide này nói gì?** Nhóm chọn 4 hàm đại diện cho 4 tình huống khác nhau (đều có đáp án toán học chính xác để đo sai số thật):
  - $f_1 = x^2 e^{-x}$: **đường cong trơn đều** (đối chứng).
  - $f_2$: có **1 đỉnh nhọn cao vút** tại $x=0{,}3$ (cần chia thật dày quanh đỉnh).
  - $f_3 = \sin(1/x)/x^2$: **dao động lên xuống điên cuồng** khi tiến về sát $x=0{,}01$ (bài thử nặng nhất, công việc dồn hết về mép trái).
  - $f_4 = \sqrt{x}$: **dựng đứng ở đầu mút $x=0$** (cần chia mịn sát số 0).

---

## Phần 4: Thiết kế & Cài đặt song song cho bài tích phân (Trang 17 – 25)

### Trang 17: A2: Thuật toán tuần tự (trước PCAM)
- **Slide này nói gì?** Viết gọn bản 1 người làm của tích phân thích nghi dưới dạng giả mã:
  - **Đầu vào / Đầu ra:** hàm $f$, đoạn $[a,b]$, dung sai $\mathrm{tol}$; kết quả là giá trị gần đúng của tích phân.
  - **Giả mã:** lấy điểm giữa $m$; tính $S_1$ và $S_2$; đặt $\Delta=S_2-S_1$. Nếu $|\Delta| \le 15\,\mathrm{tol}$ hoặc chạm ngưỡng dừng thì trả về $S_2+\Delta/15$; ngược lại gọi đệ quy hai nửa với $\mathrm{tol}/2$ rồi cộng lại.
  - **Chia đều** chỉ là trường hợp đặc biệt: cố định $N$ đoạn, không kiểm tra sai số.
  - **Độ phức tạp:** tỉ lệ với số đoạn lá của cây chia; con số này phụ thuộc $f, \mathrm{tol}$ và không biết trước (ví dụ $f_3$, $\mathrm{tol}=10^{-12}$: $3{,}4$ triệu lần gọi hàm, `0,133 giây`).
  - **Phân tích khả năng song song hóa:** hai nửa $[a,m]$ và $[m,b]$ độc lập nhau, chỉ cộng lại ở cuối $\Rightarrow$ song song hóa được, nhưng độ sâu các nhánh lệch nhau nên khó ở bước chia việc cân bằng.

### Trang 18: A2: Thiết kế PCAM
- **Slide này nói gì?** Áp dụng 4 bước PCAM vào bài tích phân:
  - **Phân hoạch (*Partitioning*):** mỗi đoạn $[a,b]$ cần kiểm tra chia hay dừng là một tác vụ.
  - **Giao tiếp (*Communication*):** rất ít — chỉ cộng tổng tích phân và đếm tổng số lần gọi hàm.
  - **Tích tụ & Ánh xạ (*Agglomeration & Mapping*):** có 3 cách làm (**A, B, C**) để xử lý việc các nhánh có độ sâu không đều.

### Trang 19: Mất cân bằng tải
- **Slide này nói gì?** Giải thích vì sao chia đều $K$ khúc từ đầu trên hàm $f_3$ lại bị tắc: vì dao động dồn hết về gần $x=0{,}01$, nên khúc đầu tiên nặng gấp hàng trăm lần các khúc sau. Thước đo `imbalance` bằng $1$ là mọi người làm đều tăm tắp; bằng $p$ nghĩa là **chỉ 1 người làm, $p-1$ người còn lại ngồi chờ**.

### Trang 20: Ba cách A, B, C (Nhìn hình 3 ô là hiểu ngay)
- **Cách A (Chia trước $K$ đoạn):** Cắt sẵn miền tích phân thành $K$ khúc bằng nhau từ đầu, rồi phát cho các luồng tự giải tuần tự từng khúc với dung sai $\mathrm{tol}/K$. *Ưu:* đơn giản, ít chi phí điều phối. *Nhược:* khúc đầu quá nặng gây tắc, và ép $\mathrm{tol}/K$ làm tăng việc.
- **Cách B (Đệ quy giao việc động — `omp task`):** Khi gặp đoạn cần chia đôi, giao nửa trái vào "rổ việc chung" (`omp task`) để luồng rảnh nhặt, còn mình tự làm nửa phải. Khi đi sâu tới mức **`cutoff`** thì chuyển sang chạy tuần tự để tránh tạo quá nhiều task vụn.
- **Cách C (Làm theo từng tầng — `worklist`):** Duyệt cây theo từng tầng, xử lý xong hết tầng $d$ rồi mới sang tầng $d+1$. Cuối mỗi tầng, nén các đoạn chưa đạt chuẩn vào mảng mới bằng `exclusive_scan`, rồi chia đều cho các luồng ở tầng sau. *Ưu:* cân bằng đều mọi tầng. *Nhược:* tốn băng thông đọc/ghi mảng qua RAM.

### Trang 21: Phân hoạch đều (OpenMP)
- **Slide này nói gì?** Minh họa vòng lặp Simpson chia đều: dùng `reduction(+:s)` để mỗi luồng cộng vào bản sao riêng rồi gộp ở cuối, và `schedule(runtime)` để có thể đổi cách chia `static`/`dynamic`/`guided` lúc chạy mà không cần biên dịch lại.

### Trang 22: Cách A: Chia trước $K$ đoạn
- **Slide này nói gì?** Minh họa vòng lặp qua $K$ đoạn con, mỗi đoạn chạy hàm đệ quy tuần tự với dung sai $\mathrm{tol}/K$.
- **Mẹo kỹ thuật quan trọng:** mảng đếm thời gian bận của từng luồng đánh chỉ số `tid * 8` (tương ứng **64 byte**) để tránh hiện tượng *chia sẻ giả* (*false sharing*) khi hai luồng ghi vào cùng một đường cache của CPU.

### Trang 23: Cách B: OpenMP Task
- **Slide này nói gì?** Minh họa cách viết `omp task`: khởi động bằng vùng `parallel` + `single`; khi `depth < cutoff` thì đẩy nửa trái thành `omp task`, tự chạy nửa phải, rồi đợi ở `taskwait`; khi `depth >= cutoff` thì chuyển sang đệ quy tuần tự để chặn chi phí tạo task quá nhỏ.

### Trang 24: Cách C: Worklist
- **Slide này nói gì?** Giải thích rõ 3 bước lặp theo từng tầng (BFS) với 2 mảng luân phiên `curr` và `next`:
  1. Tính song song $S_2, \Delta$ cho mọi đoạn trong `curr`; đoạn chưa đạt chuẩn đánh dấu `flag[i] = 1`.
  2. Chạy `exclusive_scan` trên mảng `flag` để tìm vị trí ghi không xung đột `pos`.
  3. Ghi hai nửa con vào `next[2*pos[i]]` và `next[2*pos[i]+1]`.
- **Ví dụ minh họa trên slide:** `flag = [1, 0, 1, 1, 0]` $\Rightarrow$ `pos = [0, 1, 1, 2, 3]` (tổng 3 đoạn cần chia $\Rightarrow$ 6 đoạn con), giúp các luồng ghi thẳng vào mảng mới mà không giẫm chân lên nhau.

### Trang 25: Kiểm thử đúng đắn
- **Slide này nói gì?** Chạy bộ kiểm thử tự động `tests/test_all.cpp` gồm **696 phép kiểm tra, 0 lỗi**: kết quả khớp đáp án giải tích (sai số $\le 10^{-5}$ với thích nghi, $\le 10^{-7}$ với Simpson đều $N=4\cdot10^6$), và số lần gọi hàm của cả 3 cách A, B, C (1–12 luồng) khớp 100% với bản tuần tự. Bật cờ `-ffp-contract=off` để trình biên dịch không tự gộp phép nhân-cộng (FMA) làm sai khác kết quả làm tròn.

---

## Phần 5: Thực nghiệm A2 & Mở rộng GPU (Trang 26 – 34)

### Trang 26: Hiệu quả thích nghi (Vì sao không dùng chia đều cho rồi?)
- **Slide này nói gì?** So sánh trực tiếp số lần phải gọi hàm $f$ để đạt **cùng một độ chính xác**:
  - Hàm trơn $f_1$: thích nghi chỉ lợi **5 lần** (vì hàm đã dễ sẵn).
  - Hàm đỉnh nhọn $f_2$: tiết kiệm **120 lần**.
  - Hàm dao động $f_3$: tiết kiệm **24 lần** (nếu chia đều 1.000 điểm thì sai số tới `11,6` — hỏng hoàn toàn!).
  - Hàm dựng đứng $f_4=\sqrt{x}$: chia đều cần tới **10 triệu điểm**, trong khi thích nghi chỉ cần **553 điểm** $\Rightarrow$ tiết kiệm tới **18.000 lần**!

### Trang 27 – 28: Chia đều ($N=10^8$): Số liệu & Biểu đồ
- **Slide này nói gì?** Khi chia đều 100 triệu điểm:
  - Các hàm tính toán nặng ($f_1, f_3$, mỗi điểm mất ~40 phần tỷ giây) tăng tốc tốt nhất, đạt **`5,74×`** và **`7,63×`** ở 12 luồng.
  - Các hàm quá nhẹ ($f_2, f_4$, mỗi điểm chỉ ~1 phần tỷ giây) chỉ đạt **`4,54×`** và **`4,99×`**.
  - Nhìn biểu đồ trang 28 thấy rõ 3 đoạn dốc: từ **1–4 luồng** đường đi dốc nhất (4 nhân khỏe độc lập, hiệu suất ở 4 luồng khoảng `0,8–0,9`); từ **5–8 luồng** thoải dần (dùng siêu phân luồng trên nhân khỏe); lên **12 luồng** chậm lại nữa (dính thêm 4 nhân yếu).

### Trang 29: Ảnh hưởng của việc chia trước $K$ đoạn
- **Slide này nói gì?** Khi thử trên $f_3$ ($\mathrm{tol}=10^{-12}$):
  - Nếu để nguyên cây gốc ($K=1$), máy chỉ cần **`3,4 triệu`** lần gọi hàm (`0,133 giây`).
  - Nhưng nếu cắt sẵn $K=1024$ khúc từ đầu (như Cách A), mỗi khúc bị ép sẵn dung sai nhỏ hơn 1.024 lần ($\mathrm{tol}/1024$), khiến cả vùng phẳng bên phải cũng bị cắt vụn dư thừa $\Rightarrow$ số lần gọi hàm vọt lên **`56,3 triệu`** (**tăng gấp `16,6` lần** khối lượng việc, mất tới `2,157 giây`)!
  - Đồng thời, biểu đồ bên phải cho thấy Cách A chia tĩnh (`static`) có độ lệch tải bằng đúng số luồng (`12,00`), còn chia động (`dynamic`) vẫn bị lệch tới **`9,30`** ở 12 luồng vì khúc đầu tiên quá nặng.

### Trang 30 – 31: So sánh A, B, C & Biểu đồ
- **Cách đọc bảng trang 30 không bị nhầm:** Bảng tách làm **2 nhóm** theo đúng cây gốc của nó:
  - **Nhóm 1 (giữ nguyên cây $K=1$, chuẩn 1 người `0,133 s`):** **Cách C (`K=1`)** chạy hết **`0,068 giây`** (nhanh gấp **`1,98×`**), thắng Cách B (`0,091 giây`, `1,46×`).
  - **Nhóm 2 (chia trước $K=1024$, chuẩn 1 người `2,157 s`):** Cách C (`K=1024`) đạt `2,12×` nhưng mất tới **`1,02 giây`**; Cách A mất `1,69–2,20 giây`.
- **Điểm mấu chốt để nói với thầy:** *"Nếu chỉ nhìn con số tăng tốc 2,12 lần so với 1,98 lần thì rất dễ hiểu nhầm C (K=1024) tốt hơn. Nhưng nhìn thời gian chạy thật, C giữ nguyên cây K=1 chỉ mất 0,068 giây, nhanh hơn nhóm chia trước K=1024 tới hơn 10 lần."*
- Với các hàm nhẹ $f_1, f_2, f_4$: chạy tuần tự chỉ mất `0,02–2 ms` (vài phần nghìn giây), nên dùng nhiều luồng lại bị chậm hơn vì tốn công điều phối (`speedup < 1`).

### Trang 32 – 34: Mở rộng GPU (Card đồ họa RTX 4050)
- **Trang 32 (`Mở rộng GPU (CUDA)` — Cách triển khai & Chép dữ liệu):**
  - Triển khai thêm trên card đồ họa NVIDIA RTX 4050 Laptop (hỗ trợ số thực chính xác kép); bộ kiểm thử tự động trên GPU đạt **189/189** phép kiểm tra ($f_2, f_4$ khớp tuyệt đối cây chia đoạn; $f_1, f_3$ lệch $\le 0{,}1\%$ số lần gọi hàm do phần cứng GPU làm tròn `exp`/`sin` khác 1 bit cuối).
  - **3 bài toán trên GPU:** Simpson đều (mỗi luồng tính nhiều điểm rồi cộng thu gọn trong nhóm luồng), Simpson thích nghi (xử lý từng tầng giống Cách C, cộng dồn vị trí song song để gom đoạn cần chia tiếp sang mảng mới), và tích vô hướng (thử 3 cách cộng tương tự OpenMP: thu gọn nhiều tầng, cộng theo nhóm rồi gộp, và cộng nguyên tử trực tiếp).
  - **Thời gian tính toán vs Chép dữ liệu:** CPU (RAM) và GPU (VRAM) dùng bộ nhớ tách biệt, truyền qua khe PCIe.
    - **Tích phân:** chỉ gửi vài tham số nhỏ (`a, b, n, tol`) $\Rightarrow$ **thời gian chép không đáng kể**.
    - **Tích vô hướng ($N=10^8$):** chép **$1{,}6\text{ GB}$** từ RAM sang GPU mất **`158,2 ms`**, trong khi GPU tính xong chỉ mất **`8,8 ms`**!
- **Trang 33 (`GPU: So sánh hiệu năng` — Trung vị 10 lần đo):**
  - *Simpson đều ($N=10^8$):* GPU mất `16,6–40,4 ms`, nhanh hơn tuần tự (MSVC) **`9,53–17,2` lần**. *(Ghi chú nhỏ: bản OpenMP biên dịch bằng GCC/MinGW tính hàm `exp`/`sin` chậm hơn MSVC từ 4–8 lần, nên ở $f_1, f_3$ nhóm đối chiếu chính với bản tuần tự MSVC để không phóng đại sức mạnh của GPU).*
  - *Thích nghi đủ lớn ($f_3, \mathrm{tol}=10^{-12}, K=1$):* GPU chỉ mất **`5,24 ms`**, nhanh hơn tuần tự **`7,92` lần** và nhanh hơn OpenMP tốt nhất (`67,7 ms`) tới **`12,9` lần**.
  - *Thích nghi bài nhỏ ($f_2, \mathrm{tol}=10^{-9}, K=1$):* GPU mất `0,84 ms`, **thua** tuần tự (`0,036 ms`) vì mỗi tầng cây phải khởi chạy một lượt xử lý mới.
  - *Tích vô hướng ($N=10^8$):* chỉ tính trên GPU mất **`8,81 ms`** (**nhanh hơn tuần tự `8,21×`, hơn OpenMP `4,31×`**); nhưng nếu tính cả chép `158 ms` từ RAM thì tổng mất `167,0 ms` (**thua CPU `0,43×`**).
- **Trang 34 (`GPU: Khi nào nhanh, khi nào chậm?` & Lý do chọn Trung vị):**
  - **GPU nhanh hơn CPU & OpenMP** khi việc tính đủ lớn (Simpson đều $10^8$, thích nghi $f_3$ đủ lớn) hoặc dữ liệu đã nằm sẵn trên GPU.
  - **GPU chậm hơn CPU** khi bài thích nghi quá nhỏ (tốn phí điều phối mỗi tầng), khi tính tích vô hướng 1 lần từ RAM CPU (tốn 158,2 ms chép qua PCIe), hoặc khi cộng nguyên tử trực tiếp ở $N=10^7$ (hàng triệu luồng tranh chấp cùng biến tổng, mất 13,6 ms, thua tuần tự `0,55×`).
  - **Tại sao báo cáo dùng Trung vị (`median`) chứ không dùng Trung bình (`mean`)?** Kiểm chứng qua 10 lần đo cho thấy các bài GPU chạy $\ge 5$ ms rất ổn định (trung bình và trung vị lệch $\le 4\%$, còn bài nhỏ $\sim$1–2 ms lệch tới 18%); trong khi CPU đôi lúc bị nhiễu (bản tuần tự tích vô hướng từng vọt lên `153,4 ms`, kéo trung bình lên `83,2 ms` so với trung vị `72,3 ms`) $\Rightarrow$ dùng **trung vị** phản ánh đúng hiệu năng thực tế hơn.

---

## Phần 6: Tổng kết & Phụ lục (Trang 35 – 43)

### Trang 35: Giới hạn tăng tốc
5 lý do chính khiến 12 luồng không nhanh gấp 12 lần:
1. **Định luật Amdahl:** phần việc bắt buộc chạy 1 người (khởi tạo, gom tổng) chặn trần tốc độ.
2. **CPU lai:** luồng 5–8 dùng chung nhân khỏe (chỉ thêm ~20–30%), luồng 9–12 rơi vào nhân yếu chậm ~3 lần.
3. **Băng thông RAM:** bài tích vô hướng bị nghẽn đường truyền dữ liệu (bão hòa quanh `2×`).
4. **Chi phí điều phối:** bài nhỏ dưới vài mili-giây thì mở nhiều luồng chỉ tốn công vô ích.
5. **Mất cân bằng tải:** Cách A trên $f_3$ dồn việc vào khúc đầu.

### Trang 36: Khuyến nghị
- Hàm trơn, việc đều $\to$ **Chia đều + `reduction`**.
- Việc lệch vừa ($\mathrm{tol}\approx 10^{-9}$) $\to$ **Cách A ($K \approx 1024$) + `dynamic`**.
- Việc lệch rất nặng, đòi hỏi rất chính xác ($\mathrm{tol} \le 10^{-12}$) $\to$ **Cách C ($K=1$)** trên CPU, hoặc **GPU** nếu có card đồ họa.
- Việc chạy dưới vài mili-giây $\to$ **Chạy tuần tự 1 luồng** cho nhanh.

### Trang 37 – 39: Kết luận, Tài liệu tham khảo & Cảm ơn
- **Trang 37 (Kết luận):** Tóm tắt lại đúng 4 câu hỏi Q1–Q4 ở Trang 6.
- **Trang 38 (Tài liệu tham khảo):** 7 tài liệu tham khảo chuẩn (bài giảng MI4364, Phương pháp số MI3042, sách Giải tích số Phạm Kỳ Anh, Burden & Faires, và 3 sách lập trình song song Trobec, Chandra, Hager & Wellein).
- **Trang 39 (Cảm ơn):** Trang kết thúc bài trình bày.

### Trang 40 – 43: Phụ lục (chỉ mở khi thầy hỏi sâu)
- **Trang 40 (Ví dụ tính tay):** Tính tay từng con số cho $\sqrt{x}$ trên $[0,1]$ để chứng minh vì sao bước đầu tiên $|\Delta| = 0{,}018455 > 15\,\mathrm{tol} = 0{,}015$ nên phải cắt đôi tiếp.
- **Trang 41 (Nghiên cứu tham số $K$):** Thử thay đổi $K$ từ 4 đến 16.384 trên Cách A ($f_3, 10^{-9}, 8$ luồng) $\to$ tốt nhất ở $K=1024$ (`0,58 ms`).
- **Trang 42 (Nghiên cứu cutoff):** Thử thay đổi ngưỡng dừng `cutoff` từ 0 đến 20 trên Cách B $\to$ tối ưu ở `cutoff = 8` (`1,40 ms` trên $f_3$); còn trên $f_2$ mọi mức đều chậm hơn chạy 1 luồng (`0,026 ms`).
- **Trang 43 (Tái lập kết quả):** Toàn bộ các câu lệnh để người khác chạy lại y hệt mọi bảng biểu và hình vẽ từ đầu đến cuối.
