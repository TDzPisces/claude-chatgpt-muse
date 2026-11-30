# video-giao-viec: Claude giao việc cho Muse (plugin Claude Code)

Mô tả ý tưởng là có video. Claude lên kịch bản và prompt, giao agent Muse trên muse.ai dựng video, rồi tải về và kiểm tra. Quy trình chỉ dùng Muse.

| Bước | Ai làm | Công cụ |
|---|---|---|
| Viết kịch bản + prompt | **Claude** | skill `tao-video-ai` |
| Dựng video | **Muse** (agent trên muse.ai) | muse-cli |
| Kiểm tra, bàn giao | **Claude** | ffmpeg |

## Yêu cầu
- Windows 10/11, Claude Code (app desktop hoặc CLI).
- **Python 3.10+** (python.org, tick "Add to PATH").
- **Tài khoản muse.ai** có agent tạo được video.
- ffmpeg (không bắt buộc): `winget install Gyan.FFmpeg`.

## Cài đặt
Trong Claude Code, gõ (thay `TEN_CUA_BAN` bằng tên tài khoản GitHub chứa bản fork này):
```
/plugin marketplace add TEN_CUA_BAN/claude-chatgpt-muse
/plugin install video-giao-viec@video-giao-viec
```
Cài muse-cli đúng phiên bản đã rà soát:
```powershell
python -m pip install --user muse-cli==0.3.16
```
Cài xong, khởi động lại Claude Code rồi nói: **"thiết lập video"**.

## Sử dụng
Chỉ cần mô tả, ví dụ:
> Làm video 10 giây: một cô gái Sài Gòn bước qua cánh cửa và trở thành nữ tướng thời Trưng Vương.

Claude viết kịch bản, giao Muse dựng video, tải về `video-ai/<ten>/video/`, kiểm tra lại và báo kết quả.

Có ảnh của chính bạn hoặc khung hình tự chuẩn bị thì để vào thư mục dự án (`anh-goc.jpg`, `anh-A.png`, `anh-B.png`...). Script tải chúng lên Muse làm ảnh tham chiếu. Không có ảnh thì chỉ gửi chữ.

## Đăng nhập muse.ai (bạn tự làm, không dán vào chat)
1. Đăng nhập https://muse.ai trong trình duyệt → F12 → **Application** → **Cookies** → `https://muse.ai` → copy giá trị `hatch_sess`.
2. Chạy:
   ```powershell
   powershell -ExecutionPolicy Bypass -File "<thu muc plugin>\scripts\dang-nhap-muse.ps1"
   ```
   rồi chờ dòng nhắc hiện ra mới dán cookie. Cookie được lưu ở `%USERPROFILE%\.config\muse-cli\cookies.txt`, chỉ tài khoản Windows của bạn đọc được. Khi cookie hết hạn thì chạy lại lệnh này.

## Giới hạn
- Chỉ dùng chữ thì nhân vật có thể thay đổi giữa các cảnh. Có ảnh tham chiếu thì giống hơn nhưng đoạn chuyển cảnh vẫn có thể lệch.
- muse-cli ([nikships/muse-cli](https://github.com/nikships/muse-cli)) là client **không chính thức**, có thể hỏng khi muse.ai cập nhật.
- Mỗi video tính vào hạn mức tài khoản muse.ai của bạn.

## Cấu trúc
```
.claude-plugin/plugin.json        thông tin plugin
.claude-plugin/marketplace.json   để cài bằng /plugin marketplace add
skills/thiet-lap-video/           cài đặt + kiểm tra máy
skills/tao-video-ai/              quy trình chính + mẫu kịch bản
scripts/kiem-tra.ps1              kiểm tra Python, muse-cli, cookie, ffmpeg
scripts/gui_muse.py               (tải ảnh tham chiếu nếu có) + giao dựng video từ prompt-video.txt
scripts/dang-nhap-muse.ps1        lưu cookie muse.ai (người dùng tự chạy)
scripts/kiem_tra_video.py         thông số + 4 khung hình để kiểm tra
```
