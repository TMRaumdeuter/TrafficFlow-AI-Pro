import happybase
import pandas as pd

print("1. Đang đọc toàn bộ file CSV...")
# Lưu ý: File CSV phải nằm cùng thư mục với file này
df = pd.read_csv('Metro_Interstate_Traffic_Volume.csv')

print("2. Kết nối tới HBase trên Docker...")
connection = happybase.Connection('localhost', port=9090)
connection.open()

table_name = 'traffic_data'

# Tạo bảng nếu chưa tồn tại
if table_name.encode() not in connection.tables():
    print(f"-> Đang tạo bảng '{table_name}'...")
    connection.create_table(table_name, {'thongtin': dict()})

table = connection.table(table_name)

print(f"3. Bắt đầu nạp {len(df)} dòng dữ liệu (Sử dụng kỹ thuật Batch)...")
# Dùng cấu trúc 'with' để tự động gửi dữ liệu khi đủ 1000 dòng
with table.batch(batch_size=1000) as b:
    for index, row in df.iterrows():
        row_key = f"METRO_{row['date_time']}_{index}"
        
        b.put(row_key, {
            b'thongtin:volume': str(row['traffic_volume']).encode(),
            b'thongtin:temp': str(row['temp']).encode(),
            b'thongtin:weather': str(row['weather_main']).encode()
        })

print("-> Hoàn thành! Toàn bộ dữ liệu đã nằm an toàn trong HBase.")
connection.close()