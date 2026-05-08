import happybase
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import joblib

print("1. Đang tải dữ liệu từ HBase (Bao gồm Thời Tiết)...")
connection = happybase.Connection('localhost', port=9090)
table = connection.table('traffic_data')

data_list = []
for key, data in table.scan(limit=10000): 
    date_time = key.decode().split('_')[1]
    volume = int(data[b'thongtin:volume'].decode())
    temp = float(data[b'thongtin:temp'].decode())
    
    # Lấy thêm cột thời tiết từ HBase
    weather = data[b'thongtin:weather'].decode() 
    
    data_list.append({'date_time': date_time, 'volume': volume, 'temp': temp, 'weather': weather})

connection.close()

print("2. Đang phiên dịch Thời Tiết sang Ngôn ngữ AI...")
df = pd.DataFrame(data_list)
df['date_time'] = pd.to_datetime(df['date_time'])
df['hour'] = df['date_time'].dt.hour
df['day_of_week'] = df['date_time'].dt.dayofweek

# Hàm phiên dịch chữ thành số
def ma_hoa_thoi_tiet(w):
    w = str(w).lower()
    if 'clear' in w: return 0      # Quang đãng
    elif 'cloud' in w: return 1    # Có mây
    elif 'rain' in w or 'drizzle' in w or 'mist' in w: return 2 # Mưa/Sương mù
    else: return 3                 # Tuyết hoặc Bão

# Áp dụng hàm phiên dịch để tạo ra cột mới
df['weather_code'] = df['weather'].apply(ma_hoa_thoi_tiet)

# Đưa 4 yếu tố vào làm đề bài cho AI
X = df[['hour', 'day_of_week', 'temp', 'weather_code']] 
y = df['volume']

print("3. Bắt đầu huấn luyện bộ não Version 2...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = RandomForestRegressor(n_estimators=50, random_state=42)
model.fit(X_train, y_train)

print("4. Xuất khẩu thành file 'traffic_model_v2.pkl'...")
joblib.dump(model, 'traffic_model_v2.pkl')
print("✅ Nâng cấp AI thành công!")