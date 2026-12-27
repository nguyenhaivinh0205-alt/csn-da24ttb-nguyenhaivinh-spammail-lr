# Tìm hiểu mô hình Logistic Regression (LR) và ứng dụng

**Sản phẩm:** SpamMail LR – phân loại email Spam / Không Spam.  
**Sinh viên:** Nguyễn Hải Vinh | MSSV 110124213 | Lớp DA24TTB  
**GVHD:** ThS. Ngô Thanh Huy

## Thư mục

- `scr/`: mã nguồn Python, giao diện, trọng số mô hình, kết quả thực nghiệm, dữ liệu kiểm thử minh họa.
- `setup/`: hướng dẫn chạy, kiểm thử và tái huấn luyện.
- `progress-report/`: trạng thái triển khai và hướng dẫn bổ sung báo cáo tiến độ thực tế.
- `thesis/doc/`: báo cáo Word.
- `thesis/pdf/`: báo cáo PDF.
- `thesis/abs/`: slide bảo vệ và tóm tắt.
- `thesis/html/`: bản tóm tắt HTML.
- `refs/`: nguồn dữ liệu và tài liệu tham khảo.

## Khởi động (Windows, VS Code)

Mở thư mục `scr`, nhấp đúp `CHAY_NGAY.bat` hoặc mở Terminal PowerShell tại `scr` và chạy:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" main.py
```

Nếu Python đã được thêm vào PATH: `python main.py`. Mở http://127.0.0.1:8766 nếu trình duyệt chưa tự mở. Dừng bằng Ctrl+C. Không cần cài thêm thư viện để chạy mô hình đã huấn luyện. Xem thêm [setup/README.md](setup/README.md).

## Thực nghiệm

Dữ liệu Apache SpamAssassin Public Mail Corpus: 6.047 email gốc, 5.626 sau làm sạch; train 4.500, test 1.126. TF-IDF unigram/bigram (20.000 đặc trưng), Logistic Regression C=3, random_state=42. Tại ngưỡng 0,5: Accuracy 97,07%, Precision 96,94%, Recall 92,23%, F1 94,53%, ROC-AUC 0,9964. Các con số lấy từ `scr/ket_qua_thuc_nghiem.json`. Corpus chủ yếu tiếng Anh, không đại diện chắc chắn cho thư hiện đại hoặc tiếng Việt. Mô hình có thể dự đoán sai.

## Kiểm tra trước khi nộp

1. Đọc lại báo cáo Word, đối chiếu đề cương đã được duyệt và bổ sung chữ ký/nhận xét thật. Không đăng thông tin riêng tư hoặc bản có chữ ký công khai.
2. Tạo repository tên `csn-da24ttb-nguyenhaivinh-spammail-lr` trên GitHub. Chọn quyền truy cập theo yêu cầu của Khoa; nếu được phép dùng private, mời GVHD làm Collaborator và bảo đảm người chấm có quyền truy cập.
3. Giải nén ZIP; upload nội dung **bên trong** thư mục repository, giữ các thư mục con. Commit và kiểm tra mở từng file.
4. Dán link repository vào https://forms.gle/9KYPLe8phyHrCyw57 trước khi nộp bản in.
5. Bổ sung báo cáo tiến độ và đề cương được duyệt theo yêu cầu thực tế; không tạo lịch sử commit hoặc nhật ký không có thật.

Tập email gốc không được phân phối lại trong repository. Dùng script train.py để tải từ nguồn công khai chính thức khi cần tái lập.
