---
name: thiet-lap-video
description: Cài đặt và kiểm tra máy cho quy trình video-giao-viec, chỉ dùng muse-cli (agent Muse trên muse.ai). Dùng khi người dùng mới cài plugin, nói "thiết lập", "setup video", "kiểm tra máy", hoặc khi tao-video-ai báo thiếu công cụ / lỗi đăng nhập.
---

# Thiết lập video-giao-viec

Scripts nằm ở `${CLAUDE_PLUGIN_ROOT}/scripts`. Chỉ hỗ trợ **Windows** (PowerShell 5.1+). Quy trình chỉ dùng Muse.

## Bước 1: Kiểm tra

```powershell
powershell -ExecutionPolicy Bypass -File "${CLAUDE_PLUGIN_ROOT}/scripts/kiem-tra.ps1"
```

Trình bày kết quả thành một bảng ngắn, sau đó xử lý từng mục THIẾU theo Bước 2.

## Bước 2: Xử lý từng mục thiếu

| Mục | Cách xử lý |
|---|---|
| Python | Cài Python 3.10 trở lên từ python.org, nhớ tick "Add to PATH". |
| muse-cli | Hỏi người dùng trước khi cài, rồi chạy `python -m pip install --user muse-cli==0.3.16` (phiên bản đã được rà soát). Đây là client **không chính thức** (github.com/nikships/muse-cli, MIT); nói rõ điều này với người dùng. |
| Đăng nhập muse.ai | Xem Bước 3. |
| ffmpeg | Không bắt buộc, chỉ dùng để kiểm tra video. Gợi ý `winget install Gyan.FFmpeg`. |

## Bước 3: Đăng nhập muse.ai (người dùng tự làm)

muse-cli không dùng API key. Nó dùng cookie phiên `hatch_sess` của trình duyệt. Hướng dẫn người dùng:

1. Đăng nhập https://muse.ai trong trình duyệt (Chrome hoặc Edge).
2. Nhấn F12 → **Application** → **Cookies** → `https://muse.ai` → copy cột **Value** của `hatch_sess`.
3. Tự chạy lệnh dưới đây trong PowerShell **của họ**. Chờ dòng nhắc hiện ra rồi mới dán cookie (không dán chung với lệnh):
   ```powershell
   powershell -ExecutionPolicy Bypass -File "<đường dẫn đầy đủ>\scripts\dang-nhap-muse.ps1"
   ```
   Thay `${CLAUDE_PLUGIN_ROOT}` bằng đường dẫn thật trước khi đưa lệnh cho người dùng.

**Tuyệt đối không** yêu cầu người dùng dán cookie vào chat, không đọc nội dung `cookies.txt`. Nếu cookie lỡ lộ, bảo người dùng đăng xuất rồi đăng nhập lại muse.ai để lấy cookie mới.

Sau khi người dùng báo đã đăng nhập, chạy `python -m muse_cli status`. Nếu lệnh in ra JSON có `vm_id` là đã kết nối thành công. PowerShell có thể trả mã thoát 255 vì có chữ ghi ra stderr; mã đó không có nghĩa là lỗi.

## Bước 4: Chạy thử (không bắt buộc)

Hỏi người dùng có muốn làm thử một video ngắn không. Nếu có, chuyển sang skill `tao-video-ai`.

## Lưu ý
- Sandbox của Claude Desktop có thể cài `pip --user` vào thư mục ảo của app. Vì vậy luôn gọi `python -m muse_cli` từ phía Claude, đừng dựa vào `muse-cli.exe` trên PATH.
