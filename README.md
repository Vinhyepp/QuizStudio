# QuizStudio — Đấu trường tri thức

Ứng dụng Windows phát quiz dọc lên YouTube, nhận đáp án từ chat, tính điểm theo mùa và quản lý tủ đồ nhân vật.

## Chạy trên Windows

Cài Google Chrome và Python 3.13 64 bit. Mở PowerShell trong thư mục dự án.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 make_music.py
.\.venv\Scripts\python.exe -X utf8 browser_chat.py
~~~

Chạy make_music.py một lần để tạo nhac-nen.wav trước khi mở ứng dụng. Dùng studio.py để thử giao diện cục bộ. Khi phát, kiểm tra kênh và quyền riêng tư trong YouTube Studio, nhập link live và khóa phát trong ứng dụng. Các script public_live.py và live_test.py dành riêng cho kênh đã cấu hình, có thể tạo sự kiện thật.

## Chơi qua chat

Mỗi mùa có 20 câu. Gõ đáp án trực tiếp, tối đa 3 lượt mỗi câu. Gõ điểm danh để nhận xu, mua 15 để mua và mặc, kho đồ để xem mã, mặc 15 để thay đồ hoặc tháo 15 để cất. Sau tổng kết có 60 giây mua sắm.

## Kiểm tra ngoại tuyến

~~~powershell
.\.venv\Scripts\python.exe check_shop_minute.py
.\.venv\Scripts\python.exe check_footer.py
.\.venv\Scripts\python.exe check_spotlight.py
.\.venv\Scripts\python.exe check_wardrobe.py
~~~

Dữ liệu người chơi, lịch sử câu hỏi, khóa phát, âm thanh tạo cục bộ và nhật ký được giữ trên máy. Sao lưu cơ sở dữ liệu riêng trước khi chuyển máy.
