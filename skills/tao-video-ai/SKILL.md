---
name: tao-video-ai
description: Làm video AI ngắn từ một mô tả. Claude viết kịch bản, giao ChatGPT (Codex CLI) tạo ảnh nhân vật / khung hình, giao agent Muse trên muse.ai (muse-cli) dựng video, rồi tải về và kiểm tra. Dùng khi người dùng nói "làm video ...", "tạo video ...", "video 10 giây về ...", hoặc mô tả một cảnh muốn thành video.
---

# Tạo video AI: Claude → ChatGPT → Muse

Scripts nằm ở `${CLAUDE_PLUGIN_ROOT}/scripts`. Mẫu kịch bản: `references/mau-kich-ban.md`.

## 0. Chuẩn bị
- Chạy `powershell -ExecutionPolicy Bypass -File "${CLAUDE_PLUGIN_ROOT}/scripts/kiem-tra.ps1"`. Nếu có mục THIẾU, chuyển sang skill `thiet-lap-video` trước.
- Mặc định: **9:16, 10 giây, màu tự nhiên, chân thực**. Chỉ hỏi lại người dùng khi mô tả thiếu điều quan trọng, ví dụ không rõ nhân vật chính là ai. Những chi tiết khác thì tự chọn rồi nói ra các lựa chọn đó.
- Tạo thư mục dự án `video-ai/<ten-ngan-khong-dau>/` trong thư mục làm việc hiện tại.
- Nếu người dùng gửi **ảnh của chính họ** và muốn làm video về mình, copy ảnh đó vào thư mục dự án thành `anh-goc.jpg` (hoặc .png). `tao-anh.ps1` sẽ tự đính kèm ảnh cho Codex để giữ đúng khuôn mặt. Trong prompt ảnh, mô tả đúng trang phục và đồ vật có trong ảnh gốc (kính, micro...) và chọn một hai món làm chi tiết nhận diện đi theo nhân vật. Chỉ làm khi đó là ảnh của chính người dùng hoặc của người đã đồng ý.

## 1. Viết kịch bản
Viết `kich-ban.md` theo mẫu trong `references/mau-kich-ban.md`: bảng phân cảnh theo giây (hình ảnh + âm thanh), nhân vật và chi tiết nhận diện (đồ vật đi theo nhân vật xuyên suốt). Kịch bản 10 giây thường có 2–3 nhịp.

Viết thêm các file prompt **bằng tiếng Anh** (AI tạo hình hiểu chính xác hơn), mã hóa UTF-8:
- `prompt-anh-A.txt`: khung đầu. Mô tả đầy đủ nhân vật (tuổi, dân tộc, tóc, trang phục, đồ vật), bối cảnh, ánh sáng.
- `prompt-anh-B.txt` (và C... nếu cần): các khung sau. Bắt đầu bằng "Use the same man/woman from the reference image (same face, same hairstyle)".
- `prompt-video.txt`: prompt cho Muse. Gồm:
  1. Dòng đầu: `Please generate ONE video file (mp4): <N> seconds, VERTICAL 9:16, photorealistic, natural true-to-life colors. If you cannot generate video, reply exactly KHONG TAO DUOC VIDEO and explain why.`
  2. Đoạn **Character** chép lại y nguyên mô tả nhân vật trong prompt-anh-A. Script tự gửi kèm ảnh, phần mô tả này để Muse đối chiếu thêm.
  Ở mốc đầu ghi "Start exactly on the first reference image"; ở cảnh cuối ghi "reveal the second reference image".
  3. Từng mốc thời gian (0-3s, 3-5s...), kèm chuyển động máy quay.
  4. Audio, rồi `No subtitles, no text, no logos, no watermark.`

Quy tắc viết prompt:
- Màu sắc: nêu rõ nguồn sáng và tông màu thật (ví dụ đèn vàng ấm 3200K, da tự nhiên). Hiệu ứng ma thuật chỉ là điểm nhấn: "NOT an all-blue image".
- Bối cảnh Việt Nam: ghi cụ thể (ví dụ "Vietnamese Nguyen-dynasty, Thai Hoa palace style"), thêm "not Chinese style" để tránh ra kiểu Trung Quốc.
- Không đưa tên thương hiệu hay người thật vào prompt. Thêm "no brand logos".

Cho người dùng xem kịch bản tóm tắt (bảng phân cảnh) rồi làm tiếp luôn. Chỉ dừng lại chờ nếu người dùng đã dặn muốn duyệt kịch bản trước.

## 2. Giao ChatGPT tạo hình
```powershell
powershell -ExecutionPolicy Bypass -File "${CLAUDE_PLUGIN_ROOT}/scripts/tao-anh.ps1" -Dir "<thu muc du an>" -Ratio 9:16
```
- Chạy ở chế độ nền (run_in_background). Mỗi ảnh mất khoảng 1–3 phút.
- Script giao cho Codex đọc từng `prompt-anh-*.txt` rồi lưu thành `anh-*.png`. Ảnh A được dùng làm ảnh tham chiếu để giữ khuôn mặt ở các ảnh sau.
- Xong thì **mở từng ảnh ra xem** (Read), gửi cho người dùng (SendUserFile) và nhận xét: có đúng kịch bản không, khuôn mặt có giữ nguyên không, màu sắc thế nào, có chữ hay logo lạ không.
- Nếu ảnh chưa đạt: sửa đúng file prompt của ảnh đó rồi chạy lại riêng ảnh đó bằng `-Only B` (hoặc `-Only B,C`). Script tự đổi tên ảnh cũ thành `anh-B-cu1.png` và giữ nguyên các ảnh còn lại.
- **Giữ khuôn mặt trong video:** ảnh khởi đầu của mỗi cảnh nên là ảnh **cận ngang ngực**, mặt to và rõ. Nếu mặt nhỏ trong khung rồi máy quay tiến lại gần, Muse sẽ phải tự vẽ khuôn mặt và bị trôi. Trong prompt video, bảo Muse giữ khung hình như ảnh, máy quay gần như đứng yên.
- Nếu Codex báo không có công cụ tạo ảnh: tài khoản ChatGPT chưa phải gói trả phí, xem `thiet-lap-video`. Nếu báo model không được hỗ trợ: chạy lại với `-Model <tên model>` lấy từ danh sách model của Codex.

## 3. Giao Muse dựng video
```powershell
python "${CLAUDE_PLUGIN_ROOT}/scripts/gui_muse.py" "<thu muc du an>" --wait 900
```
- Chạy ở chế độ nền. Trước khi gửi, script **tải các `anh-*.png` lên workspace của agent** (`workspace/claude-inputs/<du-an>/`, qua `fs.write`, mỗi khúc 40 KB) và tự thêm vào tin nhắn chỉ dẫn: ảnh đầu là nhân vật và khung đầu, các ảnh sau là khung sau. Ảnh có tên `*-cu.png` bị bỏ qua. Sau đó lệnh chờ tối đa 15 phút và tải video về `<du an>/video/<ten-du-an>.mp4`.
- Đọc câu trả lời của Muse: nó phải xác nhận đã dùng ảnh tham chiếu. Nếu nó nói công cụ không nhận ảnh, báo lại cho người dùng.
- Muốn chỉ gửi chữ thì thêm `--no-images`.
- Nếu Muse trả lời `KHONG TAO DUOC VIDEO` hoặc không có file: báo người dùng kèm câu trả lời của Muse, không tự thử cách khác.
- Nếu gặp lỗi auth hoặc cookie: phiên muse.ai đã hết hạn. Hướng dẫn người dùng chạy lại `dang-nhap-muse.ps1` (xem `thiet-lap-video`, Bước 3).

## 4. Kiểm tra và bàn giao
```powershell
python "${CLAUDE_PLUGIN_ROOT}/scripts/kiem_tra_video.py" "<file.mp4>"
```
- Đối chiếu thời lượng, tỉ lệ khung và có âm thanh hay không với yêu cầu.
- Mở `khung-hinh.jpg` (4 khung hình) để so với kịch bản.
- Gửi video cho người dùng (SendUserFile, display render). Báo rõ: thông số, nội dung từng nhịp, những điểm lệch so với kịch bản (logo thương hiệu, sai bối cảnh, nhân vật khác ảnh A/B), và những gì **chưa kiểm tra được** (ví dụ: không nghe được âm thanh).

## Giới hạn cần nói rõ với người dùng
- Ảnh được gửi bằng cách ghi file vào workspace của agent, không phải đính kèm trong chat. Muse dùng ảnh làm khung đầu và khung cuối nên khuôn mặt giống hơn nhiều, nhưng ở đoạn giữa (chuyển cảnh) trang phục và bối cảnh vẫn có thể lệch khỏi ảnh. Khi kiểm tra, so khung hình với ảnh A/B và nói rõ các điểm lệch.
- muse-cli là client không chính thức, có thể hỏng khi muse.ai cập nhật.
- Codex cần tài khoản ChatGPT trả phí. Muse cần tài khoản muse.ai mà agent có khả năng tạo video.

## Không được làm
- Không dùng `--dangerously-bypass-approvals-and-sandbox` hay tự sửa `approval_mode` của Codex.
- Không đọc hoặc in nội dung cookie, không yêu cầu người dùng dán cookie hay key vào chat.
- Không tạo video giả mạo người thật hay thương hiệu thật.
