# 📑 BÁO CÁO CHI TIẾT DỰ ÁN: TRAFFICFLOW AI PRO
## Hệ Thống Dự Báo & Phân Tích Giao Thông Thông Minh

### 1. Giới Thiệu Tổng Quan
Dự án **TrafficFlow AI Pro** là một giải pháp công nghệ hiện đại nhằm giải quyết bài toán ùn tắc giao thông thông qua việc kết hợp sức mạnh của **Dữ liệu lớn (Big Data)** và **Trí tuệ nhân tạo (AI)**. Hệ thống cung cấp khả năng dự báo lưu lượng xe theo thời gian thực, gợi ý đa tuyến đường và phân tích sâu các yếu tố ảnh hưởng như thời tiết, nhiệt độ và khung giờ.

---

### 2. Kiến Trúc Hệ Thống (Technical Stack)
Hệ thống được xây dựng trên một nền tảng vững chắc với 4 lớp công nghệ:
*   **Lớp Lưu Trữ (Big Data):** Sử dụng **Apache HBase** (chạy trên Docker) để lưu trữ hàng vạn dòng dữ liệu giao thông lịch sử.
*   **Lớp Xử Lý & AI:** Sử dụng **Python (Pandas, Scikit-learn)** với thuật toán **Random Forest Regressor**.
*   **Lớp Kết Nối (APIs):**
    *   **Open-Meteo API**: Lấy dữ liệu thời tiết Real-time.
    *   **OSRM (Open Source Routing Machine)**: Tìm kiếm đa tuyến đường thay thế.
    *   **Nominatim**: Chuyển đổi địa danh thành tọa độ.
*   **Lớp Giao Diện (Frontend):** **Streamlit Premium** với thiết kế Light Theme hiện đại.

---

### 3. Các Tính Năng Cốt Lõi (Core Features)
1.  **Dự Báo Đa Yếu Tố (Multi-factor Prediction):** Phân tích tác động của Nhiệt độ, Độ ẩm và Thời tiết đến lưu lượng xe.
2.  **Định Vị Đa Tuyến Đường (Multi-Route Suggestions):** Hiển thị nhiều tuyến đường thay thế (Primary & Alternatives).
3.  **Phân Tích Hệ Số Trễ (Delay Factor Analysis):** Tự động tính toán thời gian di chuyển thực tế dựa trên ùn tắc.

---

### 4. Các Bước Triển Khai (Implementation Journey)

#### Giai đoạn 1: Hạ tầng & Dữ liệu
- Thiết lập HBase trên Docker.
- Xây dựng Pipeline nạp dữ liệu `push_data.py`.

#### Giai đoạn 2: Huấn luyện AI
- Xử lý dữ liệu và huấn luyện mô hình `Random Forest`.
- Xuất khẩu mô hình `traffic_model_v2.pkl`.

#### Giai đoạn 3: Phát triển Dashboard
- Tích hợp API thời tiết và bản đồ.
- Xây dựng giao diện Streamlit ban đầu.

#### Giai đoạn 4: Nâng cấp Premium
- Chuyển đổi sang Light Theme.
- Hỗ trợ đa tuyến đường và Lịch sử tìm kiếm.

---

### 5. Kết Quả & Kế Hoạch Tương Lai
Dự án đã đạt được mục tiêu tạo ra một hệ thống dự báo thông minh, trực quan và dễ sử dụng. Định hướng tương lai sẽ tích hợp thêm dữ liệu thực tế từ camera giao thông và phát triển ứng dụng di động.
