🚦 Hệ Thống Dự Báo Lưu Lượng Giao Thông (Big Data & Machine Learning)

Dự án này ứng dụng công nghệ Dữ liệu lớn (Big Data) và Trí tuệ Nhân tạo (AI) để lưu trữ, phân tích và dự báo lưu lượng xe cộ trên đường cao tốc. Hệ thống sử dụng dữ liệu lịch sử kết hợp với các yếu tố thời gian và thời tiết để đưa ra cảnh báo ùn tắc theo thời gian thực thông qua một Web Dashboard trực quan.

🛠️ Công nghệ sử dụng

Hạ tầng: Docker, Windows Subsystem for Linux (WSL 2).

Cơ sở dữ liệu: Apache HBase (Triển khai qua Docker Container).

Xử lý dữ liệu: Python, Pandas, HappyBase.

Machine Learning: Scikit-Learn (Thuật toán Random Forest Regressor), Joblib.

Giao diện Web: Streamlit.

📂 Cấu trúc Dự án

Metro_Interstate_Traffic_Volume.csv: Tập dữ liệu thô (Dataset).

docker-compose.yml: File cấu hình để khởi tạo cụm Apache HBase.

push_all_data.py: Script đọc file CSV và nạp dữ liệu hàng loạt vào HBase.

train_ai_weather.py: Script trích xuất dữ liệu, tiền xử lý và huấn luyện mô hình AI, xuất ra file .pkl.

traffic_model_v2.pkl: "Bộ não" AI đã được huấn luyện thành công.

app.py: Mã nguồn của Giao diện Web Dashboard (Streamlit).

requirements.txt: Danh sách các thư viện Python cần thiết.

🚀 Hướng dẫn Cài đặt và Chạy thử nghiệm

Bước 1: Khởi động Cơ sở dữ liệu (HBase)

Đảm bảo Docker Desktop đang chạy, mở Terminal tại thư mục dự án và gõ:

docker-compose up -d


Truy cập http://localhost:16010 để xem giao diện quản trị của HBase Master.

Bước 2: Cài đặt thư viện Python

pip install -r requirements.txt


Bước 3: Nạp dữ liệu và Huấn luyện AI

Nếu chạy lần đầu tiên, bạn cần bơm dữ liệu vào CSDL và cho AI học:

python push_data.py
python train_ai_weather.py


Bước 4: Khởi chạy Web Dashboard

Khởi động giao diện người dùng để tương tác với mô hình AI:

python -m streamlit run app.py

Trình duyệt sẽ tự động mở trang Web tại địa chỉ http://localhost:8501.

🧠 Tính năng nổi bật của Web App

Dự báo tự động lưu lượng giao thông cho toàn bộ 24 giờ trong ngày được chọn.

Tích hợp Business Logic: Phân tích yếu tố thời tiết (Quang đãng, Mưa, Tuyết/Bão) tác động trực tiếp đến biểu đồ lưu lượng.

Hiển thị cảnh báo trực quan bằng màu sắc khi phát hiện khung giờ có nguy cơ cao xảy ra ùn tắc.