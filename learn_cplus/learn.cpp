// ==============================================================================
//                    HƯỚNG DẪN CƠ BẢN LẬP TRÌNH C++ CHO NGƯỜI MỚI BẮT ĐẦU
// ==============================================================================

// 1. THƯ VIỆN (LIBRARY):
// Dấu '#' báo cho trình biên dịch (compiler) biết đây là chỉ thị tiền xử lý.
// 'include' nghĩa là "nhúng / nạp thêm".
// '<iostream>' là thư viện chuẩn dùng để nhập/xuất dữ liệu (Input/Output Stream)
// như in ra màn hình hoặc nhận dữ liệu từ bàn phím.
#include <iostream>

// Thư viện hỗ trợ kiểu chuỗi ký tự (chữ viết, văn bản).
#include <string>

// 2. KHÔNG GIAN TÊN (NAMESPACE):
// 'using namespace std;' giúp bạn không phải gõ 'std::' trước mỗi lệnh như 'cout', 'cin', 'endl'.
// 'std' là viết tắt của 'standard' (chuẩn).
using namespace std;

// 3. HÀM CHÍNH (MAIN FUNCTION):
// Mọi chương trình C++ ĐỀU PHẢI BẮT ĐẦU chạy từ hàm 'main()'.
// 'int' nghĩa là hàm này sẽ trả về một số nguyên (integer) khi kết thúc.
int main() {
    // Dấu ngoặc nhọn mở '{' đánh dấu nơi bắt đầu nội dung của hàm main.

    // --------------------------------------------------------------------------
    // A. IN RA MÀN HÌNH (OUTPUT):
    // 'cout' (viết tắt của Console Output): lệnh dùng để in dữ liệu ra màn hình.
    // Toán tử '<<' (dấu mũi tên trỏ sang trái): đẩy dữ liệu vào màn hình console.
    // "Xin chao! ..." là một chuỗi văn bản (được đặt trong cặp dấu nháy kép "").
    // 'endl' (viết tắt của End Line): lệnh xuống dòng tiếp theo.
    // Dấu chấm phẩy ';' BẮT BUỘC ở cuối mỗi câu lệnh trong C++.
    // --------------------------------------------------------------------------
    cout << "Xin chao! Day la chuong trinh C++ dau tien cua ban." << endl;

    // In thêm một dòng trống để giao diện thoáng hơn
    cout << "--------------------------------------------------" << endl;

    // --------------------------------------------------------------------------
    // B. KHAI BÁO BIẾN (VARIABLES) VÀ CÁC KIỂU DỮ LIỆU CƠ BẢN:
    // Biến là một "chiếc hộp" để lưu trữ dữ liệu trong bộ nhớ máy tính.
    // Cú pháp: <Kiểu_dữ_liệu> <Tên_biến> = <Giá_trị_ban_đầu>;
    // --------------------------------------------------------------------------

    // Kiểu 'int' (Integer): dùng để lưu số nguyên (không có phần thập phân)
    int tuoi = 20;

    // Kiểu 'double': dùng để lưu số thực (số có dấu phẩy/chấm thập phân)
    double diemTrungBinh = 8.5;

    // Kiểu 'char' (Character): lưu 1 ký tự duy nhất, đặt trong dấu nháy đơn ''
    char hangXepLoai = 'A';

    // Kiểu 'bool' (Boolean): lưu giá trị logic, chỉ có 2 trạng thái: true (đúng) hoặc false (sai)
    bool daTotNghiep = false;

    // Kiểu 'string': dùng để lưu chuỗi ký tự (từ ngữ, câu văn), đặt trong dấu nháy kép ""
    string hoTen = "Nguyen Van A";

    // In các giá trị biến này ra màn hình:
    cout << "Ho va ten: " << hoTen << endl;
    cout << "Tuoi: " << tuoi << endl;
    cout << "Diem trung binh: " << diemTrungBinh << endl;
    cout << "Xep loai: " << hangXepLoai << endl;
    cout << "Da tot nghiep chua (0 la Chua, 1 la Roi): " << daTotNghiep << endl;

    cout << "--------------------------------------------------" << endl;

    // --------------------------------------------------------------------------
    // C. NHẬP DỮ LIỆU TỪ BÀN PHÍM (INPUT):
    // 'cin' (Console Input): lệnh dừng màn hình chờ người dùng nhập dữ liệu rồi Enter.
    // Toán tử '>>' (mũi tên trỏ sang phải): đẩy dữ liệu từ bàn phím vào biến.
    // --------------------------------------------------------------------------
    int soThuNhat; // Khai báo biến chưa gán giá trị
    int soThuHai;

    cout << "Moi ban nhap so thu nhat: ";
    cin >> soThuNhat; // Chờ người dùng nhập số và lưu vào biến 'soThuNhat'

    cout << "Moi ban nhap so thu hai: ";
    cin >> soThuHai;  // Chờ người dùng nhập số và lưu vào biến 'soThuHai'

    // Thực hiện phép cộng toán học:
    int tong = soThuNhat + soThuHai;
    cout << "=> Tong cua 2 so vua nhap la: " << tong << endl;

    cout << "--------------------------------------------------" << endl;

    // --------------------------------------------------------------------------
    // D. CÂU LỆNH ĐIỀU KIỆN (IF - ELSE):
    // Cho phép máy tính ra quyết định dựa trên điều kiện đúng/sai.
    // --------------------------------------------------------------------------
    if (tong > 10) {
        // Khối lệnh này sẽ chạy nếu điều kiện (tong > 10) là ĐÚNG
        cout << "Tong lon hon 10!" << endl;
    } else if (tong == 10) {
        // Khối lệnh này chạy nếu tong bang 10
        // Lưu ý: So sánh bằng nhau dùng hai dấu '==' (một dấu '=' là phép gán giá trị).
        cout << "Tong dung bang 10!" << endl;
    } else {
        // Khối lệnh này chạy nếu tất cả các điều kiện trên đều SAI (tức là tong < 10)
        cout << "Tong nho hon 10!" << endl;
    }

    cout << "--------------------------------------------------" << endl;

    // --------------------------------------------------------------------------
    // E. VÒNG LẶP (LOOPS) - VÍ DỤ VÒNG LẶP 'FOR':
    // Dùng khi bạn muốn lặp đi lặp lại một hành động nhiều lần.
    // Cấu trúc vòng lặp for:
    // for (khởi tạo biến đếm; điều kiện lặp; tăng biến đếm sau mỗi vòng)
    // --------------------------------------------------------------------------
    cout << "Dem tu 1 den 5 bang vong lap for:" << endl;
    for (int i = 1; i <= 5; i++) {
        // 'i++' tương đương với 'i = i + 1' (tăng i lên 1 đơn vị sau mỗi vòng)
        cout << "So thu: " << i << endl;
    }

    cout << "--------------------------------------------------" << endl;

    // --------------------------------------------------------------------------
    // 4. KẾT THÚC CHƯƠNG TRÌNH:
    // 'return 0;' báo cho hệ điều hành biết rằng chương trình đã chạy thành công
    // và kết thúc mà không xảy ra lỗi gì (mã lỗi 0 = OK).
    // --------------------------------------------------------------------------
    return 0;

    // Dấu ngoặc nhọn đóng '}' đánh dấu nơi kết thúc hàm main.
}
