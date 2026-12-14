# Ma Sói Online (Werewolf Multiplayer)

Ứng dụng web chơi **Ma Sói nhiều người chơi** chạy bằng Python thuần (không cần cài thêm thư viện ngoài), kèm thư viện xem **43 lá bài** từ `werewolf_roles-v2.json`.

## Cấu trúc thư mục

- `game.html`: Giao diện chơi Ma Sói Multiplayer (tạo phòng, vào phòng bằng ID, chat làng, chat Sói, bỏ phiếu, hành động đêm).
- `index.html`: Thư viện hiển thị 43 lá bài Ma Sói với kích thước thẻ đồng nhất.
- `game_engine.py`: Bộ xử lý luật chơi Ma Sói (ban đêm, ban ngày, bỏ phiếu, kỹ năng các vai trò, kiểm tra thắng/thua).
- `server.py`: Webserver Python & REST API quản lý phòng chơi nhiều người.
- `werewolf_roles-v2.json`: Dữ liệu 43 vai trò (`faction`, `image`, `description`) và `total_cards`.
- `img/`: Thư mục ảnh đại diện của các vai trò.

## Yêu cầu

- Python 3.8 trở lên (chỉ dùng thư viện chuẩn).

## Cách chạy

Mở terminal tại thư mục dự án và chạy:

```bash
python server.py
```

Trình duyệt sẽ tự mở tại `http://127.0.0.1:8000/game.html` (xem thư viện lá bài tại `http://127.0.0.1:8000/index.html`).

### Chơi cùng bạn bè trong mạng LAN / Wi-Fi

Chạy server với `--host 0.0.0.0`:

```bash
python server.py --host 0.0.0.0 --port 8000
```

Các máy khác cùng mạng Wi-Fi/LAN truy cập `http://<IP-máy-chủ>:8000/game.html` và nhập **ID phòng** (hoặc mở link mời `?room=<ID>`).

### Tùy chọn khác

- Đổi cổng: `python server.py --port 3000`
- Không tự mở trình duyệt: `python server.py --no-open`
- Nhấn `Ctrl + C` trong terminal để dừng server.

## Hướng dẫn chơi nhanh

1. Nhập tên của bạn và bấm **Tạo phòng mới** để nhận **ID phòng** (6 ký tự), hoặc nhập **ID phòng** của bạn bè để tham gia.
2. Chủ phòng có thể chọn nhanh bộ bài mẫu (**6 / 8 / 10 / 12 người**) hoặc tự chỉnh số lượng từng vai trò; có nút **+ Thêm Bot** nếu muốn test nhanh.
3. Khi tổng số lá bài bằng số người chơi (tối thiểu 4 người), bấm **Bắt đầu ván chơi**.
4. Hệ thống tự động chia bài, điều phối pha **Ban Đêm** (kỹ năng từng vai trò + Kênh Chat Ma Sói riêng), **Thảo Luận Ban Ngày**, **Bỏ Phiếu Treo Cổ**, **Thợ Săn bắn theo** và công bố phe chiến thắng.
