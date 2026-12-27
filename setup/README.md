# Cài đặt và chạy

1. Cài Python 3.12 (máy đã cài Python 3.12.10).
2. VS Code → File → Open Folder → chọn thư mục `scr`.
3. Terminal → New Terminal. Chạy:
```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" main.py
```
Nếu python --version đã chạy được, dùng `python main.py`. Hoặc nhấp đúp CHAY_NGAY.bat.
4. Truy cập http://127.0.0.1:8766. Chọn email mẫu, hoặc nhập email và phân loại.
5. Dừng chương trình bằng Ctrl+C.

## Kiểm thử

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m unittest -v tests.py
```

## Huấn luyện lại (chỉ khi cần, cần Internet và thư viện)

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m pip install -r requirements.txt
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" train.py
```

Nên sao lưu model_lr.json.gz và kết quả trước khi train lại; số liệu có thể thay đổi theo dữ liệu hoặc phiên bản thư viện.
