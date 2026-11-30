---
name: thiet-lap-video
description: Cài đặt và kiểm tra máy cho quy trình video-giao-viec — Codex CLI (ChatGPT, tạo hình) và muse-cli (agent Muse trên muse.ai, dựng video). Dùng khi người dùng mới cài plugin, nói "thiết lập", "setup video", "kiểm tra máy", hoặc khi tao-video-ai báo thiếu công cụ / lỗi đăng nhập.
---

# Thiết lập video-giao-viec

Scripts nằm ở `${CLAUDE_PLUGIN_ROOT}/scripts`. Chỉ hỗ trợ **Windows** (PowerShell 5.1+).

## Bước 1: Kiểm tra

```powershell
powershell -ExecutionPolicy Bypass -File "${CLAUDE_PLUGIN_ROOT}/scripts/kiem-tra.ps1"
```

Trình bày kết quả thành một bảng ngắn, sau đó xử lý từng mục THIẾU theo Bước 2.

## Bước 2: Xử lý từng mục thiếu

| Mục | Cách xử lý |
|---|---|
| Codex CLI | Hướng dẫn người dùng cài app **Codex** từ Microsoft Store (hoặc chạy `npm i -g @openai/codex`). Script tự tìm cả hai bản. |
| Codex đăng nhập | Người dùng tự chạy `codex login` (đường dẫn đầy đủ lấy từ kết quả kiểm tra), đăng nhập trên trình duyệt. **Cần tài khoản ChatGPT trả phí** (Plus/Pro/Business): gói miễn phí không có công cụ tạo ảnh khi chạy `codex exec`. |
| Python | Cài Python 3.10 trở lên từ python.org, nhớ tick "Add to PATH". |
| muse-cli | Hỏi người dùng trước khi cài, rồi chạy `python -m pip install --user muse-cli`. Đây là client **không chính thức** (github.com/nikships/muse-cli, MIT); nói rõ điều này với người dùng. |
| Đăng nhập muse.ai | Xem Bước 3. |
| ffmpeg | Không bắt buộc, chỉ dùng để kiểm tra video. Gợi ý `winget install Gyan.FFmpeg`. |

## Bước 3: Đăng nhập muse.ai (người dùng tự làm)

muse-cli không dùng API key. Nó dùng cookie phiên `hatch_sess` của trình duyệt. Hướng dẫn người dùng:

1. Đăng nhập https://muse.ai trong Chrome.
2. Nhấn F12 → **Application** → **Cookies** → `https://muse.ai` → copy cột **Value** của `hatch_sess`.
3. Tự chạy lệnh dưới đây trong PowerShell **của họ**, rồi dán cookie khi được hỏi:
   ```powershell
   powershell -ExecutionPolicy Bypass -File "<đường dẫn đầy đủ>\scripts\dang-nhap-muse.ps1"
   ```
   Thay `${CLAUDE_PLUGIN_ROOT}` bằng đường dẫn thật trước khi đưa lệnh cho người dùng.

**Tuyệt đối không** yêu cầu người dùng dán cookie vào chat, và không đọc nội dung `cookies.txt`.

Sau khi người dùng báo đã đăng nhập, chạy `python -m muse_cli status`. Nếu lệnh in ra JSON có `vm_id` là đã kết nối thành công. PowerShell có thể trả mã thoát 255 vì có chữ ghi ra stderr; mã đó không có nghĩa là lỗi.

## Bước 4: Chạy thử (không bắt buộc)

Hỏi người dùng có muốn làm thử một video ngắn không. Nếu có, chuyển sang skill `tao-video-ai`.

## Lưu ý
- Sandbox của Claude Desktop có thể cài `pip --user` vào thư mục ảo của app. Vì vậy luôn gọi `python -m muse_cli` từ phía Claude, đừng dựa vào `muse-cli.exe` trên PATH.
- Đừng tự sửa quyền hay cấu hình duyệt của Codex (`--dangerously-bypass-approvals-and-sandbox`, `approval_mode`). Quy trình này không cần đến chúng.
