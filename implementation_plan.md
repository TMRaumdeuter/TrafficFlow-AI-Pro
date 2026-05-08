# Tích hợp Bản đồ Định vị vào Hệ thống Phân tích Giao thông

Bản kế hoạch này mô tả các bước để tích hợp tính năng định vị tuyến đường trên bản đồ (nhập Điểm đi, Điểm đến) vào ứng dụng Streamlit hiện tại và kết hợp nó với dự báo của mô hình AI.

> [!TIP]
> Thay vì dùng Google Maps API (yêu cầu phải có thẻ tín dụng để đăng ký API Key), hệ thống sẽ sử dụng **OSRM (Open Source Routing Machine) dựa trên OpenStreetMap**. Giải pháp này **hoàn toàn miễn phí, không cần đăng ký khóa API**, vẫn cung cấp bản đồ và vẽ tuyến đường giống hệt Google Maps, rất phù hợp cho mục đích đồ án môn học.

## Các thay đổi dự kiến

### 1. Cập nhật thư viện

#### [MODIFY] [requirements.txt](file:///c:/Users/hajim/Desktop/TrafficFlow/requirements.txt)
Sẽ thêm các thư viện cần thiết để vẽ bản đồ và gọi API định vị:
- `folium`: Dùng để tạo bản đồ tương tác.
- `streamlit-folium`: Để hiển thị bản đồ folium lên giao diện Streamlit.
- `requests`: Để gọi API lấy thông tin định vị (OSRM).

### 2. Nâng cấp Giao diện Web (Streamlit)

#### [MODIFY] [app.py](file:///c:/Users/hajim/Desktop/TrafficFlow/app.py)
* **Giao diện chia làm 2 cột chính:**
  * **Cột trái:** Hiển thị Bản đồ, nhập Điểm Đi, Điểm Đến.
  * **Cột phải:** Hiển thị kết quả Phân tích của AI (biểu đồ lưu lượng hiện tại).
* **Tính năng Bản đồ:**
  * Thêm ô nhập văn bản cho "Từ" (Origin) và "Đến" (Destination).
  * Chuyển đổi địa chỉ sang tọa độ (Geocoding) bằng Nominatim API (Miễn phí).
  * Gọi OSRM Routing API để lấy tuyến đường và thời gian dự kiến lý tưởng.
  * Dùng `folium` để vẽ bản đồ và tuyến đường lên UI.
* **Tính năng Kết hợp AI (Business Logic):**
  * Mô hình AI dự báo lưu lượng tại khung giờ hiện tại (dựa vào thời tiết, thứ, giờ).
  * Tỷ lệ Trễ (Delay Factor): Nếu lượng xe AI dự báo vượt ngưỡng bình thường (ví dụ > 3000), hệ thống sẽ cộng thêm thời gian vào dự kiến của bản đồ.
  * Hiển thị cảnh báo trực quan: *"Bản đồ dự kiến 30 phút. Nhưng AI phân tích lưu lượng xe đang cực kỳ cao (5200 xe). Thời gian di chuyển thực tế cảnh báo là: 45 phút."*

## Open Questions
> [!IMPORTANT]
> **Câu hỏi 1**: Để tránh việc bạn bị Google yêu cầu nhập thông tin thanh toán (thẻ Visa) khi tạo API Key, tôi sẽ dùng dịch vụ bản đồ nguồn mở OSRM (OpenStreetMap). Giao diện bản đồ và chức năng dẫn đường vẫn rất đẹp và đầy đủ. Bạn có đồng ý dùng OSRM thay thế cho Google Maps API không?
> 
> **Câu hỏi 2**: Tôi sẽ chia giao diện Web thành 2 bên. Bên trái chuyên để tìm đường và xem bản đồ, bên phải để xem biểu đồ AI dự báo. Cấu trúc này có phù hợp với mong muốn của bạn không?

## Verification Plan
### Kiểm tra thủ công:
- Mở `app.py` bằng lệnh `streamlit run app.py`.
- Nhập điểm xuất phát (vd: "Hanoi") và điểm đến (vd: "Hai Phong").
- Kiểm tra xem bản đồ có tự động vẽ tuyến đường màu xanh không.
- Kiểm tra thông báo thay đổi thời gian dựa trên kết quả biểu đồ của AI.
