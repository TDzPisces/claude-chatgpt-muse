# Claude giao việc cho chatgpt và muse: plugin Claude Code

Mô tả ý tưởng là có video. Quy trình:

| Bước | Ai làm | Công cụ |
|---|---|---|
| Viết kịch bản + prompt | **Claude** | skill `tao-video-ai` |
| Tạo hình nhân vật / khung hình | **ChatGPT** | Codex CLI (`codex exec`) |
| Dựng video | **Muse** (agent trên muse.ai) | muse-cli |
| Kiểm tra, bàn giao | **Claude** | ffmpeg |

## Yêu cầu
- Windows 10/11, Claude Code (app desktop hoặc CLI).
- **Codex**: app Codex (Microsoft Store) hoặc `npm i -g @openai/codex`, đăng nhập bằng **tài khoản ChatGPT trả phí**. Gói miễn phí không có công cụ tạo ảnh.
- **Python 3.10+** (python.org, tick "Add to PATH").
- **Tài khoản muse.ai** có agent tạo được video.
- ffmpeg (không bắt buộc): `winget install Gyan.FFmpeg`.

## Cài đặt

**Cách 1: từ GitHub (khuyên dùng).** Trong Claude Code, gõ:
```
/plugin marketplace add nguyenvansuai/claude-chatgpt-muse
/plugin install video-giao-viec@video-giao-viec
```

**Cách 2: từ thư mục đã tải về** (`git clone https://github.com/nguyenvansuai/claude-chatgpt-muse` hoặc tải ZIP từ GitHub rồi giải nén):
```
/plugin marketplace add D:\duong\dan\toi\claude-chatgpt-muse
/plugin install video-giao-viec@video-giao-viec
```

Cài xong, khởi động lại Claude Code rồi nói: **"thiết lập video"**. Claude sẽ kiểm tra máy, cài muse-cli (sẽ hỏi bạn trước) và hướng dẫn bạn đăng nhập Codex và muse.ai.

## Sử dụng
Chỉ cần mô tả, ví dụ:
> Làm video 10 giây: một cô gái Sài Gòn bước qua cánh cửa và trở thành nữ tướng thời Trưng Vương.

Claude sẽ viết kịch bản, giao ChatGPT tạo ảnh rồi gửi bạn xem, giao Muse dựng video, tải video về `video-ai/<ten>/video/`, kiểm tra lại và báo kết quả.

## Đăng nhập muse.ai (bạn tự làm, không dán vào chat)
1. Đăng nhập https://muse.ai trong Chrome → F12 → **Application** → **Cookies** → `https://muse.ai` → copy giá trị `hatch_sess`.
2. Chạy:
   ```powershell
   powershell -ExecutionPolicy Bypass -File "<thu muc plugin>\scripts\dang-nhap-muse.ps1"
   ```
   rồi dán cookie khi được hỏi. Cookie được lưu ở `%USERPROFILE%\.config\muse-cli\cookies.txt`, chỉ tài khoản Windows của bạn đọc được. Khi cookie hết hạn thì chạy lại lệnh này.

## Giới hạn
- Ảnh ChatGPT tạo được tải lên workspace của agent Muse (`workspace/claude-inputs/`) để Muse dùng làm khung đầu và khung cuối. Ở đoạn chuyển cảnh, trang phục và bối cảnh vẫn có thể lệch một chút so với ảnh.
- muse-cli ([nikships/muse-cli](https://github.com/nikships/muse-cli)) là client **không chính thức**, có thể hỏng khi muse.ai cập nhật.
- Mỗi lần tạo ảnh hoặc video đều tính vào hạn mức tài khoản ChatGPT và muse.ai của bạn.

## Cấu trúc
```
.claude-plugin/plugin.json        thông tin plugin
.claude-plugin/marketplace.json   để cài bằng /plugin marketplace add
skills/thiet-lap-video/           cài đặt + kiểm tra máy
skills/tao-video-ai/              quy trình chính + mẫu kịch bản
scripts/kiem-tra.ps1              kiểm tra Codex, Python, muse-cli, cookie, ffmpeg
scripts/tao-anh.ps1               giao Codex tạo ảnh từ prompt-anh-*.txt
scripts/gui_muse.py               tải anh-*.png lên Muse + giao dựng video từ prompt-video.txt
scripts/dang-nhap-muse.ps1        lưu cookie muse.ai (người dùng tự chạy)
scripts/kiem_tra_video.py         thông số + 4 khung hình để kiểm tra
```
