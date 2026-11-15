# Weather AI Backend (Python + Groq)

Backend nhận câu hỏi và dữ liệu thời tiết từ ứng dụng Android, gọi Groq và trả JSON `{ "answer": "..." }`. API key chỉ nằm ở backend, không đưa vào APK.

## 1. Chuẩn bị

- Python 3.10 trở lên.
- Tạo API key tại https://console.groq.com/keys.
- Mở PowerShell tại thư mục `ai_backend`.

## 2. Cài đặt và cấu hình

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Điền `GROQ_API_KEY`. Mặc định model là `openai/gpt-oss-20b`; có thể đổi `GROQ_MODEL` sang model mà tài khoản Groq của bạn được phép sử dụng. Không gửi API key cho người khác và không đưa file `.env` vào ZIP/Git.

## 3. Chạy backend

```powershell
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

- Health: http://127.0.0.1:8000/health
- Swagger: http://127.0.0.1:8000/docs
- Chat: `POST /api/chat`

Request mẫu:

```json
{
  "question": "Thời tiết 30 độ thì nên mặc gì?",
  "weather_context": "Nhiệt độ 30°C, trời nhiều mây, độ ẩm 75%."
}
```

Response mẫu:

```json
{ "answer": "Bạn nên mặc ..." }
```

## 4. Kết nối Android Emulator

Project mặc định cấu hình `http://10.0.2.2:8000/`, là địa chỉ từ Android Emulator tới máy tính đang chạy FastAPI. Chỉ cần giữ Uvicorn chạy trên máy tính và chạy ứng dụng bằng Android Emulator. Bản debug cho phép HTTP để thử backend local; bản release vẫn chặn cleartext và cần URL HTTPS.

Địa chỉ backend và token tùy chọn được đọc từ `local.properties` ở thư mục gốc Android (file này do Android Studio tạo, không được đưa lên Git). Có thể thêm:

```properties
AI_BASE_URL=http://10.0.2.2:8000/
AI_CLIENT_TOKEN=
```

Nếu dùng điện thoại thật, thay `10.0.2.2` bằng IPv4 LAN của máy tính (ví dụ `http://192.168.x.x:8000/`), đảm bảo điện thoại và máy tính cùng mạng Wi-Fi, Uvicorn bind `0.0.0.0`, và Windows Firewall cho phép cổng 8000.

## 5. Xác thực tùy chọn

Mặc định `APP_CLIENT_TOKEN` để trống, không yêu cầu header. Nếu đặt token trong backend `.env`, cần đặt cùng giá trị ở `AI_CLIENT_TOKEN` trong `local.properties`. Android sẽ gửi header `X-Client-Token`. Token được đóng gói vào APK nên có thể bị trích xuất; đây chỉ là rào chắn cho demo, không phải xác thực mạnh cho ứng dụng công khai. Khi triển khai thực tế, dùng HTTPS và cơ chế xác thực người dùng ở server.

## 6. Chẩn đoán lỗi

- Không thấy log `Android/API chat request received`: request chưa tới FastAPI; kiểm tra `AI_BASE_URL`, emulator, cổng 8000 và firewall.
- HTTP 401: token hai phía không khớp.
- HTTP 404: URL/path sai; endpoint chính xác là `/api/chat`.
- HTTP 502: FastAPI nhận request nhưng Groq lỗi; xem log Uvicorn.
- HTTP 503: thiếu `GROQ_API_KEY`.

Log backend chỉ ghi nhận model và thời gian, không ghi câu hỏi hay API key.

## Lưu ý an toàn

AI chỉ đưa lời khuyên tham khảo dựa trên dữ liệu được ứng dụng gửi. Không dùng AI làm nguồn cảnh báo khẩn cấp duy nhất.
