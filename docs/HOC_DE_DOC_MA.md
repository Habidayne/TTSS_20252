# Học để đọc hiểu mã nguồn đồ án (dành cho người chưa biết C++)

Tài liệu này dẫn bạn đi từ con số 0 về C++ đến chỗ tự đọc và giải thích được từng hàm trong `src/`.
Mọi đoạn mã trích đều lấy đúng từ dự án, nên đọc song song với tệp thật.

**Cách dùng:** học theo thứ tự Phần 1 → 6. Mỗi phần có (a) cần biết gì, (b) giải thích, (c) ví dụ lấy từ mã,
(d) "tự kiểm tra". Đừng bỏ qua phần ví dụ tính tay: đó là chỗ hiểu thật sự xảy ra.

Mục lục
1. C++ tối thiểu để đọc mã
2. Toán: Simpson và Simpson thích nghi
3. OpenMP cơ bản: song song hóa vòng lặp
4. OpenMP cho ba cách song song thích nghi (A, B, C) và PCAM
5. Đo hiệu năng: speedup, efficiency, Amdahl, phần cứng
6. Python và Windows trong script đo
7. Lộ trình đọc mã, bài tập, đáp án 6 câu tự kiểm tra, bảng thuật ngữ

---

## Phần 1. C++ tối thiểu để đọc mã

### 1.1 Chương trình C++ được tạo ra thế nào

C++ là ngôn ngữ **biên dịch**: bạn viết văn bản (mã nguồn), một chương trình tên *trình biên dịch* (`g++`)
dịch nó thành tệp chạy được (`.exe`). Khác Python, không có chuyện "chạy thẳng tệp .cpp".

Có hai loại tệp:

| Đuôi | Là gì | Chạy được không |
|---|---|---|
| `.hpp` (header) | Khai báo hoặc cài đặt hàm, kiểu dữ liệu để **tái sử dụng** | Không. Chỉ được "dán" vào tệp khác bằng `#include` |
| `.cpp` | Cài đặt hàm. Tệp nào có hàm `main` thì tạo ra chương trình | Có (sau khi biên dịch) |

`#include "../common/funcs.hpp"` nghĩa là "chèn nội dung tệp đó vào đây". `#include <cmath>` là thư viện có sẵn
(dấu `<>` cho thư viện chuẩn, dấu `""` cho tệp của dự án).

Vì sao có lỗi `undefined reference` bạn từng gặp? Mỗi `.cpp` được dịch riêng. Khi `test_all.cpp` gọi hàm
`dot_run` mà ai đó chỉ **khai báo** trong `dot_kernels.hpp` còn phần **cài đặt** nằm ở `dot_kernels.cpp`,
bước cuối ("liên kết", link) phải được đưa cả hai tệp `.cpp`. Nút Run chỉ đưa một tệp nên thiếu. `Makefile`
liệt kê đủ tệp (`SRCS_LIB`), nên dùng `mingw32-make`.

Sơ đồ:

```
funcs.hpp ─┐
adaptive.hpp ─┼─(#include)→ integrate_seq.cpp ─┐
                            integrate_omp.cpp ─┼─(link)→ test_all.exe
                            dot_kernels.cpp  ──┤
                            test_all.cpp ──────┘ (có main)
```

### 1.2 Các từ khóa và ký hiệu bạn sẽ gặp

**Kiểu dữ liệu**

| Viết | Nghĩa |
|---|---|
| `int` | số nguyên (khoảng ±2 tỉ) |
| `long long` | số nguyên lớn (đến ~9·10¹⁸), dùng cho đếm số lần gọi hàm, N = 10⁸ |
| `double` | số thực 64-bit (~15 chữ số đúng) |
| `bool` | đúng/sai (`true`/`false`) |
| `const` | "không được sửa" (`const double h = ...;` là hằng) |
| `size_t` | số nguyên không âm dùng cho chỉ số mảng |

**Khai báo biến**: `kiểu tên = giá_trị;`. Ví dụ `double s = 0.0;`.

**Hàm**:

```cpp
inline double simpson_rule(double a, double b, double fa, double fm, double fb) {
    return (b - a) / 6.0 * (fa + 4.0 * fm + fb);
}
```
Đọc là: "hàm `simpson_rule` nhận 5 số thực, trả về một số thực". `inline` chỉ là gợi ý cho trình biên dịch
(và cho phép đặt hàm trong `.hpp`); bạn có thể bỏ qua.

**Vòng lặp**:
```cpp
for (long long i = 1; i < n; i++) s += F.f(F.a + (double)i * h);
```
= "cho i chạy từ 1 đến n−1, mỗi lần cộng vào `s`". `s += x` là `s = s + x`. `(double)i` là ép kiểu i sang số thực.

**Toán tử khác**

- `i & 1`: lấy bit cuối của i, bằng 1 nếu i lẻ. `(i & 1) ? 4.0 : 2.0` = "nếu i lẻ thì 4.0, ngược lại 2.0".
- `%`: phần dư. `n % 2` là 1 khi n lẻ.
- `&&`, `||`, `!`: và, hoặc, phủ định.
- `a ? b : c`: toán tử điều kiện.

**struct**: gom nhiều dữ liệu thành một kiểu. Trong `funcs.hpp`:

```cpp
struct Func {
    const char* name;   // chuỗi tên: "f1"
    const char* desc;
    FuncPtr f;          // chính hàm toán học
    double a, b;        // cận tích phân
    double exact;       // giá trị chính xác
};
```
Truy cập thành phần bằng dấu chấm: `F.a`, `F.b`, `F.f(x)`.
`struct Acc { double v; long long ev; };` gom "giá trị tích phân" và "số lần gọi hàm" để một hàm trả về cả hai:
`return {left + right + delta / 15.0, 2};` nghĩa là Acc có v = ..., ev = 2.

**Con trỏ hàm**: `typedef double (*FuncPtr)(double);` định nghĩa kiểu "con trỏ tới hàm nhận double, trả double".
Nhờ đó có thể truyền **hàm toán học** như một tham số: `adaptive_rec(f, a, b, ...)` rồi gọi `f(lm)`.
Đây là cách để cùng một thuật toán tích phân dùng cho f1, f2, f3, f4.

**Tham chiếu và con trỏ**

- `const Func& F`: truyền `F` **không sao chép**, và không được sửa. Dấu `&` sau kiểu = tham chiếu.
- `double& ai` (xem `chunk_bounds`): hàm **ghi kết quả ra** biến của người gọi.
- `const double* a`: con trỏ tới mảng số thực; `a[i]` là phần tử thứ i (từ 0).

**std::vector**: mảng động. `std::vector<Item> cur((size_t)K);` tạo K phần tử. `cur[i]`, `cur.resize(m)`, `cur.swap(next)`.

**enum class**: danh sách tên. `enum class Sched { Static, Dynamic, Guided };`; dùng như `Sched::Dynamic`.

**namespace**: nhóm tên để khỏi trùng. Mọi thứ nằm trong `namespace tp { ... }` (viết tắt của "tích phân/tính toán song song").
`using namespace tp;` ở đầu `test_all.cpp` nghĩa là "khỏi phải gõ `tp::` mỗi lần".

**`#pragma once`**: đầu header, bảo "tệp này chỉ chèn một lần".

**Chú thích**: `// ...` đến hết dòng.

**`static` trước hàm**: hàm chỉ dùng trong tệp đó.

**Điều khiển**: `if (...) {...} else {...}`, `switch (m) { case ...: ... break; }`, `return`.

**`main`**: điểm bắt đầu của chương trình. `int main() { ... return 0; }`.

### 1.3 Những dòng đặc biệt trong `test_all.cpp`

```cpp
#define CHECK(cond, ...) do { if (cond) { g_pass++; } else { g_fail++; printf("FAIL: "); ... } } while (0)
```
`CHECK(điều_kiện, "thông điệp")` là một **macro**: nó đếm số kiểm tra đúng/sai. Cuối chương trình in tổng.
Bạn chỉ cần hiểu: mỗi `CHECK(...)` là một phép thử, kết quả dự kiến là "0 FAIL".

### 1.4 Tự kiểm tra Phần 1

1. `.hpp` và `.cpp` khác nhau thế nào? Vì sao bấm Run trên `test_all.cpp` lỗi?
2. `const Func& F` nghĩa là gì? Vì sao không viết `Func F`?
3. Trong `accept_interval` có `!(m > a && m < b)`. Nếu `m` trùng `a` (khoảng quá hẹp) thì biểu thức này là gì? (Gợi ý: nó dừng chia để tránh chia mãi.)
4. `(i & 1) ? 4.0 : 2.0` với i = 1, 2, 3, 4 cho giá trị nào?

(Đáp án: 1) xem 1.1; 2) tham chiếu hằng, tránh sao chép struct và tránh sửa nhầm; 3) `!(false)` = true, nghĩa là chấp nhận khoảng này; 4) 4, 2, 4, 2.)

---

## Phần 2. Toán: Simpson và Simpson thích nghi

### 2.1 Bài toán

Tính $I = \int_a^b f(x)\,dx$, tức diện tích dưới đồ thị. Máy tính không tích phân giải tích được mọi hàm, nên **xấp xỉ**
bằng cách chia [a, b] thành nhiều đoạn nhỏ và thay đồ thị bằng đường đơn giản.

### 2.2 Hình thang (`trapezoid_seq`)

Chia [a, b] thành n đoạn đều, độ rộng $h = (b-a)/n$. Mỗi đoạn xấp xỉ bằng hình thang:

$$I \approx h\left[\tfrac12 f(a) + f(x_1) + \dots + f(x_{n-1}) + \tfrac12 f(b)\right]$$

Đây đúng là đoạn mã:
```cpp
double s = 0.5 * (F.f(F.a) + F.f(F.b));
for (long long i = 1; i < n; i++) s += F.f(F.a + (double)i * h);
r.value = h * s;
```
Sai số tỉ lệ $h^2$.

### 2.3 Simpson (`simpson_seq`)

Thay đường thẳng bằng **parabol** đi qua 3 điểm (đầu, giữa, cuối) của mỗi cặp đoạn. Với một đoạn [a, b], gọi
$m$ là trung điểm:

$$S(a,b) = \frac{b-a}{6}\bigl[f(a) + 4f(m) + f(b)\bigr]$$

Chính là hàm `simpson_rule(a, b, fa, fm, fb)`. Tổng quát cho n đoạn (n chẵn): $\frac h3[f_0 + 4f_1 + 2f_2 + 4f_3 + \dots + f_n]$,
nên trong mã có `(i & 1) ? 4.0 : 2.0`. Sai số tỉ lệ $h^4$, chính xác hơn hình thang nhiều.

### 2.4 Vấn đề của chia đều và ý tưởng thích nghi

Nếu hàm trơn (f1) thì chia đều tốt. Nhưng f2 có **đỉnh nhọn** quanh x = 0,3, f3 **dao động rất nhanh** gần x = 0,01,
f4 = √x có đạo hàm vô hạn tại 0. Chia đều phải dùng h rất nhỏ **ở khắp nơi** chỉ để phục vụ một vùng khó, rất phí.

**Thích nghi:** chỉ chia nhỏ **ở nơi sai số còn lớn**. Làm sao biết sai số mà không biết đáp án? Dùng mẹo:

- $S_1$ = Simpson trên cả đoạn [a, b] (biến `whole`).
- $S_2$ = Simpson trên hai nửa [a, m] và [m, b] cộng lại (`left + right`).
- $\Delta = S_2 - S_1$ (biến `delta`).

Lý thuyết (ngoại suy Richardson): sai số của $S_2$ xấp xỉ $\Delta/15$. Vậy:

- Nếu $|\Delta| \le 15\cdot tol$: đoạn đã đủ chính xác. Lấy $S_2 + \Delta/15$ (giá trị đã "sửa").
- Ngược lại: chia đôi, xử lý từng nửa với dung sai **một nửa** (`0.5 * tol`).

Đây là `adaptive_rec`:

```cpp
const double m = 0.5*(a+b), lm = 0.5*(a+m), rm = 0.5*(m+b);
const double flm = f(lm), frm = f(rm);               // chỉ 2 lần gọi hàm mới
const double left  = simpson_rule(a, m, fa, flm, fm);
const double right = simpson_rule(m, b, fm, frm, fb);
const double delta = left + right - whole;
if (accept_interval(delta, tol, depth, maxdepth, a, m, b))
    return {left + right + delta / 15.0, 2};          // dừng, ev = 2
Acc l = adaptive_rec(f, a, m, fa, flm, fm, left,  0.5*tol, depth+1, maxdepth);  // nửa trái
Acc r = adaptive_rec(f, m, b, fm, frm, fb, right, 0.5*tol, depth+1, maxdepth);  // nửa phải
return {l.v + r.v, l.ev + r.ev + 2};
```

Vì sao `tol` giảm một nửa mỗi lần chia? Nếu mỗi nửa sai tối đa tol/2 thì tổng hai nửa sai tối đa tol: sai số **tổng**
được kiểm soát. Nếu không giảm, hai nửa mỗi nửa sai tol thì tổng có thể lên 2·tol, rồi 4·tol... mất bảo đảm.

Ba điều kiện dừng trong `accept_interval`: (1) đủ chính xác; (2) đã chia quá `maxdepth` mức (chặn chia vô hạn,
cần với f4 và f3); (3) khoảng quá hẹp nên trung điểm trùng đầu mút.

### 2.5 Ví dụ tính tay (f4 = √x trên [0, 1], tol = 10⁻³)

Giá trị đúng: 2/3 ≈ 0,666667.

- $f(0) = 0$, $f(0{,}5) = 0{,}707107$, $f(1) = 1$.
- $S_1 = \frac{1}{6}(0 + 4\cdot 0{,}707107 + 1) = 0{,}638071$.
- Nửa trái [0, 0,5]: $f(0{,}25) = 0{,}5$. $S_L = \frac{0{,}5}{6}(0 + 4\cdot0{,}5 + 0{,}707107) = 0{,}225592$.
- Nửa phải [0,5, 1]: $f(0{,}75) = 0{,}866025$. $S_R = \frac{0{,}5}{6}(0{,}707107 + 4\cdot0{,}866025 + 1) = 0{,}430934$.
- $S_2 = 0{,}656526$, $\Delta = S_2 - S_1 = 0{,}018455$.
- Ngưỡng: $15\cdot tol = 0{,}015$. Vì $0{,}018455 > 0{,}015$ nên **phải chia tiếp**.
  (Nếu dừng ngay: $S_2 + \Delta/15 = 0{,}657756$, còn lệch ~0,009 so với 0,666667.)

Bạn hãy tự làm bước kế tiếp cho nửa trái [0, 0,5] với `tol/2`: chỗ gần 0 sẽ còn phải chia nhiều lần vì √x cong gắt
ở đó, trong khi nửa phải sẽ dừng sớm. Đó chính là "thích nghi".

### 2.6 `adaptive_chunk` và `K`

Hàm gom bước khởi tạo: tính $f(a), f(b), f(m)$ và `whole`, rồi gọi `adaptive_rec`; tổng cộng thêm 3 lần gọi hàm.
Tham số `K` (số đoạn chia trước, xem `adaptive_seq`) chia [a, b] thành K đoạn đều, **mỗi đoạn dùng `tol / K`**
(vì cùng nguyên lý "tổng sai số ≤ tol"). `chunk_bounds` tính hai đầu mút đoạn thứ i; đoạn cuối lấy đúng `b`
để tránh lệch do làm tròn.

### 2.7 Bốn hàm thử (`funcs.hpp`)

| Hàm | Khoảng | Đặc điểm | Vì sao chọn |
|---|---|---|---|
| f1 = x²e^(−x) | [0, 10] | trơn | nền so sánh |
| f2 = 1/(10⁻⁴ + (x−0,3)²) | [0, 1] | đỉnh nhọn | cần chia mịn quanh 0,3 |
| f3 = sin(1/x)/x² | [0,01, 1] | dao động mạnh | công việc dồn về gần 0,01 → mất cân bằng tải |
| f4 = √x | [0, 1] | kỳ dị đạo hàm ở 0 | cần chia mịn ở đầu mút |

Mỗi hàm có **nghiệm giải tích** (`exact`) để đo sai số thật.

### 2.8 Tự kiểm tra Phần 2

1. Vì sao ngưỡng là `15 * tol` mà không phải `tol`?
2. Một đoạn đã chia quá `maxdepth` thì hàm làm gì? Kết quả đó có còn đảm bảo sai số không?
3. Vì sao số lần gọi hàm của bản song song phải **bằng** bản tuần tự (đây cũng là cách test kiểm tra)?
4. Tính tay: nếu tol = 10⁻² thì ví dụ 2.5 có dừng ở mức đầu không? (Đáp án: 0,15 > 0,018 → có, dừng ngay.)

---

## Phần 3. OpenMP cơ bản: song song hóa vòng lặp

### 3.1 Ý tưởng

CPU của bạn có nhiều **lõi**. Một chương trình thường chỉ dùng một. **OpenMP** cho phép bạn viết thêm một dòng chỉ thị
`#pragma omp ...` trước vòng lặp để trình biên dịch tạo nhiều **luồng** (thread) và chia việc. Biên dịch cần cờ `-fopenmp`
(có sẵn trong Makefile). Nếu không có cờ, các dòng `#pragma omp` bị bỏ qua và chương trình chạy tuần tự.

Mô hình **fork–join**: một luồng chính chạy; gặp `#pragma omp parallel` thì "rẽ nhánh" (fork) thành nhiều luồng;
hết khối thì các luồng "nhập lại" (join) và chỉ luồng chính chạy tiếp.

### 3.2 `parallel for` và vòng lặp chia việc

```cpp
#pragma omp parallel for reduction(+ : s) schedule(runtime) num_threads(threads)
for (long long i = 1; i < n; i++) s += F.f(F.a + (double)i * h);
```

Từng mệnh đề:

- `parallel for`: tạo nhóm luồng và **chia các giá trị i** cho chúng. Điều kiện: các vòng lặp **độc lập** nhau.
- `num_threads(threads)`: số luồng.
- `reduction(+ : s)`: xem 3.3.
- `schedule(...)`: cách chia i cho luồng (3.4).

### 3.3 Race condition và `reduction`

Nếu bạn bỏ `reduction` và để mọi luồng cùng làm `s += ...`:

```
Luồng 1 đọc s = 10          Luồng 2 đọc s = 10
Luồng 1 cộng 3, ghi s = 13  Luồng 2 cộng 5, ghi s = 15   ← mất phần 3!
```
Hai luồng đọc cùng giá trị cũ rồi ghi đè nhau → **kết quả sai và thay đổi mỗi lần chạy**. Đó là **race condition**.
Tệp `dot_kernels.cpp` có chế độ `omp_racy` cố ý giữ lỗi này để bạn **tận mắt thấy**: chạy lặp
`build/dot --mode omp_racy` sẽ thấy kết quả khác nhau và khác đáp án đúng.

Có bốn cách sửa, được cài đặt đủ trong `dot_run`:

| Chế độ | Cách | Nhận xét |
|---|---|---|
| `omp_reduction` | mỗi luồng giữ **bản sao riêng** của s, cuối cùng cộng các bản sao lại | nhanh nhất, nên dùng |
| `omp_atomic` | `#pragma omp atomic` trước phép cộng: cộng nguyên tử, không bị chen | chậm (mọi luồng xếp hàng) |
| `omp_critical` | `#pragma omp critical`: chỉ **một luồng** vào khối tại một thời điểm | rất chậm |
| `omp_local_critical` | mỗi luồng cộng vào biến cục bộ `loc`, **chỉ một lần cuối** vào khối `critical` | gần bằng reduction |

Vì sao `reduction` nhanh hơn `critical`/`atomic`: với reduction, phần lớn công việc là cộng vào bản sao riêng
(không tranh chấp); với `critical`/`atomic`, **mỗi phần tử** phải qua cổng khóa, làm các luồng đứng đợi nhau
(không còn song song thật).

### 3.4 `schedule`: chia vòng lặp cho luồng như thế nào

Giả sử 12 vòng lặp, 3 luồng:

- `static`: chia sẵn thành các khối bằng nhau: luồng 0 lấy i = 0–3, luồng 1 lấy 4–7, luồng 2 lấy 8–11. Ít chi phí nhưng
  **tệ nếu các vòng lặp có thời gian khác nhau** (luồng nào nhận phần nặng thì kéo dài cả nhóm).
- `dynamic, chunk`: ai rảnh thì lấy `chunk` vòng lặp kế tiếp. Cân bằng tải tốt hơn, nhưng mỗi lần lấy việc tốn
  một ít chi phí điều phối; nếu `chunk` quá nhỏ (ví dụ 1) thì chi phí này thành chủ đạo.
- `guided`: như dynamic nhưng khối to dần rồi nhỏ dần.
- `runtime`: quyết định lúc chạy bằng `omp_set_schedule(...)`. Hàm `set_sched` trong mã đặt kiểu và chunk, nhờ đó
  một đoạn mã so sánh được cả ba kiểu.

### 3.5 Các lệnh đồng bộ

| Lệnh | Ý nghĩa |
|---|---|
| `#pragma omp barrier` | mọi luồng đứng đợi nhau tại đây |
| `#pragma omp single` | chỉ **một** luồng chạy khối này (các luồng khác đợi ở cuối khối, trừ khi có `nowait`) |
| `nowait` | bỏ việc đợi ở cuối `for`/`single` |
| `omp_get_thread_num()` | số hiệu luồng hiện tại (0, 1, ...) |
| `omp_set_dynamic(0)` | cấm hệ thống tự đổi số luồng (để thí nghiệm chính xác) |

Trong `OmpLocalCritical`, `nowait` trên vòng `for` an toàn vì ngay sau đó là `critical` không phụ thuộc việc
các luồng khác đã xong vòng lặp hay chưa.

### 3.6 Sơ đồ chia việc của `simpson_omp`

Mỗi giá trị i độc lập: $f(a + i\cdot h)$ cộng vào tổng. Mỗi luồng tính tổng riêng cho phần i của mình
(reduction), cuối cùng các tổng riêng được cộng lại. Đó là toàn bộ chương trình song song cho chia đều.
Hình thang và Simpson giống hệt nhau chỉ khác trọng số.

### 3.7 Tự kiểm tra Phần 3

1. Vì sao `omp_racy` có thể cho kết quả đúng ở một vài lần chạy nhưng sai ở lần khác?
2. Vì sao `schedule(static)` tốt cho tích vô hướng nhưng không tốt cho f3?
3. Nếu bỏ `reduction(+ : s)` trong `simpson_omp`, chuyện gì xảy ra?
4. `#pragma omp parallel for` có tự đảm bảo "không race condition" không? (Không: người viết phải tự đảm bảo.)

---

## Phần 4. OpenMP cho ba cách song song thích nghi và PCAM

### 4.1 PCAM là gì và liên hệ với mã thế nào

**PCAM** (Partitioning – Communication – Agglomeration – Mapping) là **quy trình thiết kế** thuật toán song song.
Nó trả lời "vì sao thiết kế như vậy"; còn OpenMP (`task`, `scan`, `schedule`...) là **công cụ cài đặt**.

| Bước | Câu hỏi | Áp dụng cho tích phân thích nghi |
|---|---|---|
| **P**artitioning | chia bài toán thành việc nhỏ nhất thế nào? | một **đoạn** tích phân (cần $S_1, S_2$) là một việc |
| **C**ommunication | các việc cần trao đổi gì? | chỉ gộp **tổng** riêng phần (và đếm số lần gọi hàm) |
| **A**gglomeration | gom việc nhỏ thành việc lớn để bớt chi phí | gom thành K đoạn lớn (cách A) hoặc ngưỡng độ sâu cutoff (cách B) |
| **M**apping | gán việc cho luồng thế nào? | `schedule` static/dynamic (A), bộ lập lịch task (B), `parallel for` trên danh sách (C) |

(Xem thêm `docs/PCAM.md`.)

### 4.2 Điểm khó: công việc **không đều**

Với f3, hầu hết các lần chia nhỏ dồn về đoạn gần x = 0,01. Nếu chia sẵn K đoạn bằng nhau thì **đoạn đầu rất nặng, các đoạn khác rất nhẹ**:
một luồng làm mãi trong khi luồng khác xong sớm và ngồi chờ. Đo bằng
`imbalance = (thời gian bận lớn nhất của một luồng) / (thời gian bận trung bình)`; càng gần 1 càng cân bằng.
Ba cách A, B, C là ba cách xử lý chuyện này.

### 4.3 Cách A – chia trước K đoạn (`adaptive_presplit_omp`)

Ý tưởng: chia [a, b] thành K đoạn (ví dụ K = 1024), mỗi đoạn chạy **thích nghi tuần tự** (`adaptive_chunk`), rồi
`schedule(dynamic)` cho luồng nào rảnh thì lấy đoạn tiếp theo.

```cpp
#pragma omp parallel num_threads(threads)
{
    const int tid = omp_get_thread_num();
#pragma omp for schedule(runtime) reduction(+ : sum, ev)
    for (int i = 0; i < K; i++) {
        const double s0 = now();
        ...
        Acc c = adaptive_chunk(F.f, ai, bi, tolk, maxdepth);
        sum += c.v;  ev += c.ev;
        busy[(size_t)tid * 8] += now() - s0;     // thời gian bận của luồng này
    }
}
```

Điểm cần hiểu:
- `sum` và `ev` dùng `reduction` như Phần 3.
- Mảng `busy` nhân chỉ số với 8: mỗi luồng ghi vào ô cách nhau 8 số thực = 64 byte, bằng một "dòng cache".
  Nếu hai luồng ghi vào hai ô **kề nhau** trong cùng dòng cache, phần cứng phải đồng bộ chúng liên tục
  (**false sharing**) làm chậm bất ngờ. Đệm thêm để mỗi luồng có dòng cache riêng.
- Hạn chế: một đoạn nặng vẫn do **một luồng** làm tuần tự. Với f3 và K = 1024, đoạn đầu vẫn chiếm phần lớn thời gian ⇒ mất cân bằng; speedup chỉ khoảng 1,3× trong số liệu của bạn.

### 4.4 Cách B – `omp task` (`adaptive_task_omp`, `rec_task`)

Ý tưởng: giữ nguyên thuật toán đệ quy, nhưng **mỗi lần chia đôi**, nửa trái được giao cho một *task* để luồng khác
nhận, nửa phải do luồng hiện tại làm.

```cpp
if (depth < cutoff) {
#pragma omp task shared(l) firstprivate(f, a, m, fa, flm, fm, left, tol, depth, maxdepth, cutoff)
    l = rec_task(f, a, m, fa, flm, fm, left, 0.5*tol, depth+1, maxdepth, cutoff);   // task
    rr = rec_task(f, m, b, fm, frm, fb, right, 0.5*tol, depth+1, maxdepth, cutoff);  // làm luôn
#pragma omp taskwait                                                                  // đợi task xong
} else {
    l  = adaptive_rec(...);      // quá sâu: chạy tuần tự, không tạo task nữa
    rr = adaptive_rec(...);
}
```

Các từ khóa:
- `task`: gói câu lệnh ngay dưới thành một việc, đặt vào hàng đợi; luồng rảnh nào cũng có thể lấy ra chạy.
- `firstprivate(...)`: task nhận **bản sao** các biến tại thời điểm tạo (vì khi task chạy, biến gốc có thể đã đổi).
- `shared(l)`: task ghi kết quả vào `l` của hàm gọi; phải `taskwait` trước khi đọc `l`.
- `taskwait`: đợi các task con do hàm này tạo ra. Thiếu dòng này sẽ đọc `l` khi chưa tính xong ⇒ race condition.
- `cutoff`: nếu `depth >= cutoff` thì **không** tạo task nữa mà chạy `adaptive_rec` tuần tự. Lý do: tạo/điều phối một task
  tốn thời gian (cỡ micro giây); nếu đoạn việc nhỏ hơn chi phí đó thì song song hóa làm chậm thêm. Đây là bước **A** (Agglomeration) của PCAM.
- Phần gọi ngoài cùng:
  ```cpp
  #pragma omp parallel num_threads(threads)
  #pragma omp single
  { res = rec_task(...); }
  ```
  Tạo nhóm luồng, nhưng chỉ **một** luồng khởi động đệ quy; các luồng còn lại đứng chờ nhận task.

### 4.5 Cách C – theo từng mức (`adaptive_worklist_omp`)

Ý tưởng: bỏ đệ quy. Giữ **danh sách các đoạn chưa xong** ở mức hiện tại. Mỗi mức:

1. Song song: với từng đoạn, tính $S_2$ và $\Delta$. Nếu đủ chính xác thì cộng vào tổng và đặt `flag[i] = 0`;
   nếu không thì `flag[i] = 1` và ghi hai nửa vào `child[2i]`, `child[2i+1]`.
2. Cần gom các đoạn có `flag = 1` thành danh sách liền mạch cho mức sau ⇒ dùng **tổng tiền tố loại trừ** (`exclusive_scan`)
   để biết mỗi đoạn "cần chia" nằm ở vị trí thứ mấy.
3. Song song: chép các đoạn con vào `next` đúng vị trí. Hoán đổi `cur` và `next`. Lặp đến khi danh sách rỗng.

Vì sao cách C cân bằng hơn: **mỗi mức** có rất nhiều đoạn độc lập chia đều cho luồng, không còn "một luồng mắc kẹt
với một đoạn nặng". Đánh đổi: phải ghi/đọc mảng lớn nên tốn băng thông bộ nhớ; do đó bản 1 luồng chậm hơn bản đệ quy
(0,63× trong số liệu của bạn).

**`std::ldexp(1.0, level)`** là $2^{level}$, dùng để tính `tol_l = (tol/K) / 2^level` (dung sai giảm nửa mỗi mức).

**`if (n >= MINPAR)`** trong `#pragma omp parallel for ... if (...)`: nếu danh sách ngắn (dưới 256 đoạn) thì **không** tạo luồng
(chi phí tạo luồng lớn hơn việc cần làm).

#### Tổng tiền tố loại trừ (exclusive scan)

Cho mảng `flag`; kết quả `pos[i]` = tổng các `flag` đứng **trước** vị trí i. Ví dụ:

```
flag = [1, 0, 1, 1, 0]
pos  = [0, 1, 1, 2, 3]      tổng = 3
```
Ý nghĩa: ba đoạn có flag = 1 (vị trí 0, 2, 3) sẽ ghi vào vị trí 0, 1, 2 của danh sách mới (đó là `pos[0]=0`, `pos[2]=1`, `pos[3]=2`).
Mỗi đoạn được chia thành hai nửa nên hai ô `next[2·pos]` và `next[2·pos + 1]`.

Cách tính song song theo khối (xem `exclusive_scan`): mảng chia cho các luồng thành các khối liên tiếp.

```
Bước 1: mỗi luồng tính tiền tố bên trong khối của mình (bắt đầu từ 0) và ghi tổng khối vào bs[t+1].
         #pragma omp barrier          ← bắt buộc: mọi luồng phải xong bước 1
Bước 2: #pragma omp single            ← chỉ một luồng cộng dồn bs để ra "độ lệch" của từng khối
Bước 3: mỗi luồng cộng "độ lệch" của khối mình vào mọi pos trong khối.
```
Ví dụ 2 luồng, `flag = [1,0,1,1]`: luồng 0 giữ [1,0] → pos cục bộ [0,1], tổng khối 1; luồng 1 giữ [1,1] → pos cục bộ [0,1], tổng khối 2.
Độ lệch luồng 0 = 0, luồng 1 = 1 → `pos = [0,1,1,2]`, tổng = 3.

Vì sao cần `barrier` rồi `single`: trước khi cộng dồn `bs`, **mọi** luồng phải đã ghi xong tổng khối của nó;
`barrier` đảm bảo điều đó. `single` để chỉ một luồng cộng dồn (nếu để mọi luồng cùng sửa `bs` sẽ gây race). Có
`single` thì các luồng khác đợi ở cuối khối (có barrier ngầm), rồi mới đọc `bs[t]`.

### 4.6 Vì sao ba cách cho **cùng** số lần gọi hàm

Cả ba đều dùng chính `accept_interval` và cùng phép tính $S_1, S_2$ cho từng đoạn. Cây chia đoạn do **hàm quyết định, không phụ thuộc số luồng**.
Chỉ **thứ tự cộng** các giá trị khác nhau, nên giá trị cuối có thể lệch ở chữ số rất nhỏ (do phép cộng số thực không có tính kết hợp tuyệt đối), nhưng **số lần gọi hàm** thì bằng nhau.
Mã dùng `-ffp-contract=off` để trình biên dịch không tự gộp phép nhân-cộng (FMA), vì việc đó thay đổi phép làm tròn
và có thể làm đổi quyết định `accept_interval` ở sát ngưỡng.

Chú ý: cách B với `K = 1` có `tol` không chia cho K nên cây khác cách A với K = 1024; muốn so sánh phải so với `adaptive_seq` cùng `K`.

### 4.7 Bảng so sánh nhanh

| | Cách A | Cách B | Cách C |
|---|---|---|---|
| Mẫu thiết kế | chia theo dữ liệu, gán động | chia để trị với task | song song dữ liệu theo từng mức |
| Cân bằng tải | phụ thuộc K | tốt nếu cutoff vừa | tốt (nhiều đoạn mỗi mức) |
| Chi phí | thấp | tạo/điều phối task | ghi/đọc mảng, scan |
| Rủi ro | một đoạn nặng làm tắc | cutoff sai → chậm | tốn băng thông |

### 4.8 Tự kiểm tra Phần 4

1. Trong cách B, nếu xóa `#pragma omp taskwait` thì lỗi gì? (Đọc `l` khi chưa xong.)
2. Vì sao `busy[tid * 8]` mà không phải `busy[tid]`?
3. Cách C: nếu `flag = [0, 1, 1, 0, 1]`, hãy tính `pos` và tổng. (Đáp án: pos = [0,0,1,2,2], tổng 3.)
4. Hãy chỉ ra hàm nào ứng với bước P, C, A, M của mỗi cách.

---

## Phần 5. Đo hiệu năng

### 5.1 Các chỉ số

Gọi $T_s$ là thời gian bản tuần tự, $T_p$ là thời gian khi dùng p luồng.

- **Speedup** $S = T_s / T_p$. Lý tưởng $S = p$.
- **Efficiency** $E = S / p$ (tối đa 1).
- **Amdahl:** nếu một phần $f$ của chương trình **chỉ chạy tuần tự được** thì
  $S \le \dfrac{1}{f + (1-f)/p}$ và $S < 1/f$ dù có bao nhiêu luồng.

Trong đồ án:
- `t_compute` đo riêng phần tính, không tính khởi tạo (đúng yêu cầu đề).
- Phải so sánh với **bản tuần tự tương ứng** (cùng hàm, cùng dung sai, cùng K).

### 5.2 Vì sao dùng median, IQR

Mỗi cấu hình chạy ≥ 5 lần. Thỉnh thoảng một lần bị chậm bất thường (hệ điều hành chạy việc khác).
**Median** (trung vị) ít bị ảnh hưởng bởi các điểm ngoại lai hơn trung bình. **IQR** (khoảng tứ phân vị)
đo độ phân tán; chia cho median được tỷ lệ so sánh được giữa các cấu hình. Bảng kết quả của bạn dùng chỉ số này.

### 5.3 Vì sao tích vô hướng chỉ đạt ~2×

Mỗi phần tử chỉ cần 1 phép nhân + 1 phép cộng nhưng phải **đọc 16 byte từ RAM**. Tốc độ bị chặn bởi băng thông bộ nhớ
(RAM→CPU), mà băng thông này **dùng chung** cho mọi lõi: thêm lõi chỉ giúp đến khi băng thông đã đầy. Đây là
chương trình **bị chặn bởi bộ nhớ** (memory-bound), khác với tích phân thích nghi **bị chặn bởi tính toán** (compute-bound).

### 5.4 CPU của bạn: P-core, E-core, siêu phân luồng (HT)

i5-12450H có 4 lõi hiệu năng cao (P) và 4 lõi tiết kiệm (E). Mỗi P-core có **siêu phân luồng (HT)**: 1 lõi vật lý
hiện ra như 2 CPU logic. Nên:

- CPU logic 0–7: 4 P-core × 2 (HT). CPU logic 8–11: 4 E-core. Tổng 12.
- 1–4 luồng: mỗi luồng một P-core riêng ⇒ speedup gần tuyến tính.
- 5–8 luồng: hai luồng dùng chung một P-core (HT) ⇒ mỗi luồng chỉ nhanh thêm ~20–30%.
- 12 luồng: thêm 4 E-core chậm hơn (~3 lần) ⇒ speedup không tuyến tính.

Việc hệ điều hành tự chuyển luồng qua lại giữa P-core và E-core từng làm thời gian đo dao động 3–4 lần. Cách khắc phục:
**ghim** (affinity) tiến trình vào đúng CPU logic và nâng độ ưu tiên (xem Phần 6). Hiện tượng đó và cách xử lý là
nội dung đáng nêu trong báo cáo.

### 5.5 Tự kiểm tra Phần 5

1. 8 luồng cho speedup 6,4 thì efficiency là bao nhiêu? (0,8)
2. Vì sao speedup f1, f2, f4 thích nghi có thể < 1? (Chỉ chạy 0,1–2 ms, chi phí tạo luồng và task lớn hơn việc.)
3. Nếu 10% chương trình là tuần tự, tối đa speedup bao nhiêu? (10.)

---

## Phần 6. Python và Windows trong script đo

Bạn chỉ cần **đọc hiểu ý**, không cần viết lại.

### 6.1 `scripts/run_experiments.py`

Việc của nó: lặp qua các cấu hình (hàm, N hoặc tol, số luồng, kiểu lịch...), với mỗi cấu hình gọi chương trình C++
(`build/integrate.exe`, `build/dot.exe`) nhiều lần (`--reps`), đọc kết quả in ra (một dòng CSV) và gom lại thành tệp
`results/raw_*.csv`. Các gói chính:

- `subprocess`: chạy một chương trình khác và lấy đầu ra. Đây là cầu nối Python ↔ C++.
- `argparse`: đọc tham số dòng lệnh (`--preset`, `--tag`, `--reps`, `--only`...).
- `csv`/`json`: ghi kết quả và thông tin môi trường (`env_*.json`).
- Các **preset** (smoke/check/n1e8/full) chỉ là bộ cấu hình định sẵn, đi từ nhỏ đến lớn.

### 6.2 Ghim luồng bằng Windows API

Hàm `_win_pin` và `affinity_mask` dùng thư viện `ctypes` để gọi hàm hệ điều hành:
- đặt **affinity mask** (một dãy bit, bit i = 1 nếu cho phép chạy trên CPU logic i): với ≤ 8 luồng chỉ cho phép CPU 0–7 (P-core);
- nâng độ ưu tiên tiến trình để hệ điều hành ít chen việc khác.
Hậu quả: thời gian các lần đo gần như ổn định (IQR/median thường dưới 5%).

### 6.3 `scripts/analyze.py`

Đọc CSV, dùng `pandas` để tính median/min/max/IQR/độ lệch chuẩn của mỗi cấu hình
(`groupby(...).median()`), tìm dòng bản tuần tự tương ứng để tính speedup và efficiency, rồi dùng `matplotlib` vẽ hình vào `results/figures_*`.
Chỗ cần chú ý: speedup luôn so với **bản tuần tự có cùng tham số**, đừng so với bản khác.

### 6.4 Tự kiểm tra Phần 6

1. `affinity mask = 0b11111111` cho phép những CPU logic nào? (0–7.)
2. Vì sao phải ghim luồng khi đo?
3. Số liệu nào trong báo cáo lấy từ `pinned2`, số liệu nào không dùng? (Dùng `pinned2`; `full` và `n1e8` không ghim nên không dùng.)

---

## Phần 7. Lộ trình đọc mã, bài tập, đáp án, thuật ngữ

### 7.1 Thứ tự đọc

| Bước | Tệp | Mục tiêu |
|---|---|---|
| 1 | `README.md`, `docs/PCAM.md` | bức tranh chung |
| 2 | `src/common/funcs.hpp` | bốn hàm và `struct Func` |
| 3 | `src/common/adaptive.hpp` | trái tim thuật toán (Phần 2) |
| 4 | `src/seq/integrate_seq.cpp` | ba hàm tuần tự |
| 5 | `src/omp/integrate_omp.cpp` (phần chia đều) | Phần 3 |
| 6 | cùng tệp, cách A → B → C | Phần 4 |
| 7 | `src/dot/dot_kernels.cpp` | các cách cập nhật tổng, race condition |
| 8 | `tests/test_all.cpp` | test cho biết mỗi hàm phải cho gì |
| 9 | `src/main_integrate.cpp`, `main_dot.cpp` | cách chương trình nhận tham số, in CSV |
| 10 | `scripts/*.py` | Phần 6 |

Mẹo: với mỗi hàm tự hỏi bốn câu: **đầu vào là gì, đầu ra là gì, biến nào nhiều luồng cùng đụng tới, chỗ nào phải đồng bộ?**

### 7.2 Bài tập thực hành (làm trong IDE, không cần sửa mã)

1. Chạy `mingw32-make test`; đọc dòng cuối (tổng số kiểm tra, số lỗi).
2. Chạy `build/dot --mode omp_racy --n 1e7 --threads 8 --reps 5 --header` rồi so với cùng lệnh với `--mode omp_reduction`.
   Mỗi lần in 5 dòng; xem hai cột `value` và `ref` (đáp án đúng), cột cuối `rel_err` là sai số tương đối. Ghi lại và giải thích.
   (Lưu ý: `--threads` mặc định là 1; với 1 luồng sẽ không có race.)
3. Tính tay vòng thích nghi tiếp theo cho nửa trái trong ví dụ 2.5.
4. Đổi `--sched static` thành `dynamic` khi chạy cách A với f3, quan sát `imbalance` trong CSV (cột cuối).
5. Vẽ tay cây chia đoạn (3–4 mức) cho f4 trên [0, 1] với tol cỡ 10⁻³ rồi so với số lần gọi hàm in ra.

### 7.3 Đáp án 6 câu tự kiểm tra trong `docs/TODO_nhom.md`

1. Cả ba cách dùng chung `accept_interval` và cùng phép tính trên từng đoạn nên cùng cây chia ⇒ cùng số lần gọi hàm. Có thể khác nếu phép làm tròn đổi (ví dụ FMA khi bỏ `-ffp-contract=off`) khiến `delta` nằm lệch một chút quanh ngưỡng.
2. Với f3 phần việc dồn vào các đoạn gần x = 0,01 nên một vài đoạn rất nặng; K nhỏ thì đoạn nặng càng lớn. Cách C chia đều việc ở **mỗi mức**; đổi lại tốn băng thông bộ nhớ và bản 1 luồng chậm hơn.
3. `dynamic` với chunk quá nhỏ: mỗi lần lấy việc tốn chi phí điều phối, làm vòng lặp rất ngắn bị chậm. `reduction` mỗi luồng cộng vào bản sao riêng, còn `critical`/`atomic` buộc từng phần tử xếp hàng.
4. `exclusive_scan`: xem 4.5. `barrier` đảm bảo mọi luồng đã ghi tổng khối, `single` để chỉ một luồng cộng dồn rồi các luồng mới đọc độ lệch.
5. Giảm một nửa để tổng sai số hai nửa không vượt tol cha. Nếu không giảm, sai số tổng có thể lên 2·tol rồi lớn dần theo số mức, mất bảo đảm.
6. Việc chỉ cỡ 0,1–2 ms, bằng hoặc nhỏ hơn chi phí khởi tạo luồng và điều phối ⇒ speedup < 1. Cách xử lý: dùng dung sai khắt khe hơn hoặc hàm nặng hơn, và nêu rõ lý do trong báo cáo.

### 7.4 Bảng thuật ngữ

| Thuật ngữ | Nghĩa ngắn |
|---|---|
| luồng (thread) | một dòng thực thi; nhiều luồng chạy đồng thời trên nhiều lõi |
| race condition | nhiều luồng ghi cùng biến không đồng bộ ⇒ kết quả sai, thay đổi |
| reduction | mỗi luồng giữ bản sao riêng của biến tổng, cuối cùng gộp lại |
| barrier | điểm hẹn: mọi luồng đợi nhau |
| critical / atomic | chỉ một luồng thực hiện tại một thời điểm |
| schedule | cách chia vòng lặp cho luồng |
| task | một đơn vị việc đặt vào hàng đợi cho luồng rảnh |
| cutoff | ngưỡng để ngừng tạo task |
| imbalance | mức mất cân bằng tải (≥ 1) |
| false sharing | hai luồng ghi vào hai biến kề nhau trong cùng dòng cache, gây chậm |
| prefix sum / scan | mảng tổng tiền tố |
| speedup, efficiency | $T_s/T_p$ và $S/p$ |
| compute-bound / memory-bound | bị chặn bởi tốc độ tính / bởi băng thông bộ nhớ |
| HT (siêu phân luồng) | một lõi vật lý hiện thành 2 CPU logic |
| affinity | ràng buộc luồng chạy trên CPU nào |
| PCAM | quy trình thiết kế song song: chia, giao tiếp, gom, gán |
