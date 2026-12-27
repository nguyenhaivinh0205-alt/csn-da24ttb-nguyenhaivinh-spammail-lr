# Tìm hiểu mô hình Logistic Regression (LR) và ứng dụng
## Sản phẩm: SpamMail LR – Phân loại email Spam/Không Spam

Đồ án cơ sở ngành theo đề cương: xây dựng chương trình nhập nội dung **email** và dự đoán hai lớp bằng Logistic Regression. Không gửi email, không đăng nhập Gmail, không lưu email đã nhập. Chạy cục bộ.

## Cách chạy ngay trên Windows / VS Code

1. Giải nén file ZIP. Mở thư mục chứa `main.py`.
2. Nhấp đúp `CHAY_NGAY.bat`. File này ưu tiên Python 3.12 trong thư mục cài đặt mặc định của người dùng, kể cả khi chưa thêm PATH.
3. Hoặc trong VS Code: mở đúng thư mục này, vào Terminal và dán:
   
   ```powershell
   & "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" main.py
   ```

   Nếu PATH đã được thiết lập: `python main.py`.
4. Truy cập http://127.0.0.1:8766 nếu trình duyệt không tự mở. Dừng bằng Ctrl+C. Cổng 8766 khác với dự án tín dụng trước, không cần xóa dự án cũ.
5. Chọn email mẫu hoặc nhập email của mình; bấm Phân loại email. Chuyển sang Đánh giá mô hình và Dữ liệu & phương pháp để trình bày.

Không cần cài thư viện hoặc Internet để chạy bản đi kèm. Mô hình được huấn luyện bằng scikit-learn và đã xuất trọng số, IDF và từ vựng sang JSON nén (không pickle). Python triển khai đúng phép tính suy luận TF-IDF và sigmoid.

## Đối chiếu 6 nội dung nghiên cứu của đề cương

| Nội dung | Cách thực hiện trong sản phẩm |
|---|---|
| 1. Học máy, học có giám sát và phân loại | Hai nhãn 0 (ham) và 1 (spam); tập huấn luyện có nhãn. |
| 2. Logistic Regression, sigmoid và xác suất | z = β₀ + Σβᵢxᵢ; P(Spam) = 1/(1+e⁻ᶻ); ngưỡng mặc định 0,5. |
| 3. Xử lý dữ liệu văn bản | Chuẩn hóa Unicode, chữ thường, HTML, URL, email, số; TF-IDF unigram/bigram. |
| 4. Thu thập và tiền xử lý email | SpamAssassin Public Mail Corpus: đọc nội dung MIME, bỏ đính kèm, nội dung quá ngắn và trùng chính xác, kể cả trùng mâu thuẫn nhãn. |
| 5. Huấn luyện Logistic Regression bằng Python | train.py sử dụng scikit-learn LogisticRegression; chỉ fit TF-IDF trên tập train; xuất mô hình đã học. |
| 6. Kiểm thử và đánh giá | Tập test 20%, Accuracy, Precision, Recall, F1, Confusion Matrix, ROC-AUC; kiểm tra bằng email mới. |

## Dữ liệu và kết quả thực nghiệm

Nguồn chính thức: Apache SpamAssassin Public Mail Corpus, https://spamassassin.apache.org/old/publiccorpus/readme.html. Năm kho 20030228: easy_ham, easy_ham_2, hard_ham, spam và spam_2.

Tổng 6.047 email gốc. Sau tiền xử lý còn **5.626** email (4.083 ham, 1.543 spam); train 4.500 và test 1.126. Chia theo nhãn, seed 42. Đặc trưng TF-IDF tối đa 20.000, min_df=3; Logistic Regression C=3, max_iter=1000. Các tham số được ấn định trước; không tối ưu bằng tập test.

Kết quả thực nghiệm (ngưỡng 0,5):

- Accuracy: 97,07%
- Precision: 96,94%
- Recall: 92,23%
- F1-score: 94,53%
- ROC-AUC: 0,9964
- Ma trận nhầm lẫn (hàng thực tế, cột dự đoán; thứ tự 0,1): [[808,9],[24,285]].

Kết quả nằm trong `ket_qua_thuc_nghiem.json`. Các email mẫu trong `email_mau_kiem_thu.csv` do tác giả ứng dụng soạn để thử giao diện, không được đưa vào tập huấn luyện. Mẫu "Ca khó" có nhãn ham nhưng có thể bị dự đoán spam, giúp minh họa dương tính giả. Kết quả này không phải đảm bảo hiệu năng trên email mới hay tiếng Việt. Corpus chủ yếu là tiếng Anh đời cũ; split ngẫu nhiên loại trùng chính xác nhưng vẫn có nguy cơ tồn tại thư gần trùng giữa hai tập. Cần đánh giá ngoài tập dữ liệu nếu triển khai thực tế.

## Tái lập hoặc thay dữ liệu

Tập email gốc được cung cấp công khai cho mục đích thử nghiệm; bản quyền nội dung thuộc các tác giả gốc nên sản phẩm không phân phối lại nguyên văn. `train.py` tải trực tiếp kho chính thức vào thư mục corpus, đọc nội dung file mà không giải nén tệp đính kèm, loại HTML (không thực thi), huấn luyện và cập nhật `model_lr.json.gz`.

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m pip install -r requirements.txt
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" train.py
```

Muốn xuất CSV đã làm sạch về máy để nghiên cứu:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" train.py --export-csv email_thuc_nghiem.csv
```

Thay corpus bằng CSV hợp pháp của mình (hai cột text,label; nhãn 0/1 hoặc ham/spam); dùng `train.py --csv du_lieu.csv`. Cần ít nhất 20 mẫu mỗi lớp sau xử lý. Nên giữ bản sao mô hình gốc trước khi train lại. README ghi kết quả bản gốc; kết quả ứng dụng sẽ phản ánh bản model mới.

## Tệp mã nguồn

- `main.py`: máy chủ web cục bộ, giao diện và API dự đoán.
- `model.py`: chuẩn hóa văn bản, tính TF-IDF, sigmoid, đóng góp đặc trưng và chỉ số.
- `train.py`: thu thập corpus, MIME, tiền xử lý, chia tập và huấn luyện bằng scikit-learn.
- `model_lr.json.gz`: trọng số, IDF, từ vựng, điểm và nhãn test đã xuất.
- `static/`: giao diện HTML/CSS/JavaScript (không tải tài nguyên bên ngoài).
- `tests.py`: kiểm thử logic và giao diện API.
- `CHAY_NGAY.bat`: chạy trên Windows bằng hai lần bấm chuột.

Kiểm thử bằng `python -m unittest -v tests.py`. 
