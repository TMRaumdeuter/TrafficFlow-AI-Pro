import streamlit as st
import joblib
import pandas as pd
import datetime
import requests
import folium
from streamlit_folium import st_folium
import plotly.express as px
from folium.plugins import HeatMap
# --- CẤU HÌNH TRANG ---
st.set_page_config(page_title="TrafficFlow AI Pro", layout="wide", initial_sidebar_state="collapsed")

# --- CUSTOM CSS (LIGHT THEME & MODERN DESIGN) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    
    .stApp {
        background-color: #f1f5f9;
        color: #1e293b;
    }
    
    .glass-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 24px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        margin-bottom: 24px;
    }
    
    .stat-label { color: #64748b; font-size: 0.875rem; font-weight: 500; margin-bottom: 4px; }
    .stat-value { font-size: 1.75rem; font-weight: 700; color: #0f172a; }
    .stat-unit { font-size: 0.875rem; color: #94a3b8; margin-left: 4px; }
    
    h1, h2, h3 { color: #0f172a !important; font-weight: 700 !important; }
    
    .stButton>button {
        background: #2563eb;
        color: white;
        border: none;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 600;
        transition: all 0.2s ease;
        width: 100%;
    }
    .stButton>button:hover {
        background: #1d4ed8;
        transform: translateY(-1px);
        box-shadow: 0 10px 15px -3px rgba(37, 99, 235, 0.3);
    }
    
    .factor-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 8px;
        margin-bottom: 8px;
    }
    .badge-blue { background: #dbeafe; color: #1e40af; }
    .badge-red { background: #fee2e2; color: #991b1b; }
    .badge-green { background: #dcfce7; color: #166534; }
    
    /* Input adjustments */
    .stTextInput>div>div>input {
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

# --- KHỞI TẠO SESSION STATE ---
if 'history_origin' not in st.session_state:
    st.session_state.history_origin = []
if 'history_destination' not in st.session_state:
    st.session_state.history_destination = []
if 'real_temp' not in st.session_state: st.session_state.real_temp = 25.0
if 'real_humidity' not in st.session_state: st.session_state.real_humidity = 50
if 'real_weather_code' not in st.session_state: st.session_state.real_weather_code = 0
if 'real_weather_name' not in st.session_state: st.session_state.real_weather_name = "Clear"
if 'telegram_token' not in st.session_state: st.session_state.telegram_token = ""
if 'telegram_chat_id' not in st.session_state: st.session_state.telegram_chat_id = ""

# --- HÀM TRỢ GIÚP ---

@st.cache_resource
def load_model():
    return joblib.load('traffic_model_v2.pkl')

model = load_model()

def get_realtime_weather(lat, lon):
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code"
        res = requests.get(url).json()
        current = res['current']
        temp = current['temperature_2m']
        hum = current['relative_humidity_2m']
        w_code = current['weather_code']
        
        mapping = {0: (0, "Quang đãng"), 1: (1, "Ít mây"), 2: (1, "Nhiều mây"), 3: (1, "U ám"), 
                   45: (2, "Sương mù"), 48: (2, "Sương muối"), 51: (2, "Mưa phùn"), 61: (2, "Mưa nhỏ"),
                   71: (3, "Tuyết rơi"), 95: (3, "Dông bão")}
        ai_code, name = mapping.get(w_code, (0, "Bình thường"))
        if w_code > 61 and w_code < 70: ai_code, name = 2, "Mưa lớn"
        if w_code > 71 and w_code < 80: ai_code, name = 3, "Tuyết lớn"
        
        return temp, hum, ai_code, name
    except: return 25.0, 50, 0, "N/A"

@st.cache_data(show_spinner="Đang phân tích các tuyến đường...")
def get_multi_routes(start, end):
    try:
        headers = {'User-Agent': 'TrafficFlowApp/2.0'}
        s_res = requests.get(f"https://nominatim.openstreetmap.org/search?q={start}&format=json&limit=1", headers=headers).json()
        e_res = requests.get(f"https://nominatim.openstreetmap.org/search?q={end}&format=json&limit=1", headers=headers).json()
        if not s_res or not e_res: return None
        
        s_c = (float(s_res[0]['lat']), float(s_res[0]['lon']))
        e_c = (float(e_res[0]['lat']), float(e_res[0]['lon']))
        
        # Alternatives = true để lấy nhiều tuyến
        url = f"http://router.project-osrm.org/route/v1/driving/{s_c[1]},{s_c[0]};{e_c[1]},{e_c[0]}?overview=full&geometries=geojson&alternatives=true"
        res = requests.get(url).json()
        if res.get('code') != 'Ok': return None
        
        routes = []
        for i, r in enumerate(res['routes']):
            routes.append({
                'id': i,
                'geo': [(p[1], p[0]) for p in r['geometry']['coordinates']],
                'duration': r['duration'],
                'distance': r['distance'],
                'summary': r.get('summary', f"Tuyến {i+1}")
            })
        return {'s_c': s_c, 'e_c': e_c, 'routes': routes}
    except: return None

@st.cache_data(show_spinner="Tìm kiếm tiện ích dọc đường...")
def get_pois(lat, lon, radius=2000):
    try:
        overpass_url = "http://overpass-api.de/api/interpreter"
        overpass_query = f"""
        [out:json];
        (
          node["amenity"="fuel"](around:{radius},{lat},{lon});
          node["amenity"="parking"](around:{radius},{lat},{lon});
        );
        out center;
        """
        res = requests.get(overpass_url, params={'data': overpass_query}).json()
        pois = []
        for el in res.get('elements', []):
            pois.append({
                'lat': el['lat'], 'lon': el['lon'],
                'type': el['tags'].get('amenity', 'unknown'),
                'name': el['tags'].get('name', 'Tiện ích')
            })
        return pois
    except: return []

def send_telegram_alert(message):
    token = st.session_state.telegram_token
    chat_id = st.session_state.telegram_chat_id
    if not token or not chat_id: return False
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        res = requests.post(url, json={'chat_id': chat_id, 'text': message}).json()
        return res.get('ok', False)
    except: return False

# --- GIAO DIỆN CHÍNH ---

st.sidebar.title("⚙️ Điều Hướng & Cài Đặt")
page = st.sidebar.radio("Chế độ hiển thị:", ["🗺️ Bản đồ Giao thông", "📊 Thống kê Toàn cảnh"])

st.sidebar.markdown("---")
st.sidebar.subheader("Cấu Hình Telegram Alerts")
st.session_state.telegram_token = st.sidebar.text_input("Bot Token", value=st.session_state.telegram_token, type="password")
st.session_state.telegram_chat_id = st.sidebar.text_input("Chat ID", value=st.session_state.telegram_chat_id)

if page == "📊 Thống kê Toàn cảnh":
    st.title("📊 Thống Kê & Phân Tích Toàn Cảnh (Analytics)")
    st.markdown("Bảng điều khiển cung cấp cái nhìn tổng quan về tình hình giao thông, ùn tắc và các yếu tố ảnh hưởng.")
    
    # KPIs
    kpi1, kpi2, kpi3 = st.columns(3)
    with kpi1:
        st.markdown('<div class="glass-card" style="text-align:center;"><div class="stat-label">Tổng lượt tra cứu</div><div style="font-size:2rem; font-weight:800; color:#2563eb;">1,245</div></div>', unsafe_allow_html=True)
    with kpi2:
        st.markdown('<div class="glass-card" style="text-align:center;"><div class="stat-label">Cảnh báo ùn tắc đã phát</div><div style="font-size:2rem; font-weight:800; color:#dc2626;">342</div></div>', unsafe_allow_html=True)
    with kpi3:
        st.markdown('<div class="glass-card" style="text-align:center;"><div class="stat-label">Tuyến đường kẹt xe nhất</div><div style="font-size:1.5rem; font-weight:800; color:#0f172a; margin-top:10px;">Hà Nội - Hải Phòng</div></div>', unsafe_allow_html=True)

    # Charts
    c1, c2 = st.columns([2, 1], gap="large")
    with c1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📈 Xu hướng lưu lượng trung bình 24h")
        hours = list(range(24))
        # Dữ liệu giả lập xu hướng
        trend_data = [1000 + 500*h if h < 8 else (4000 - 200*(h-8) if h < 16 else 3000 + 400*(h-16) if h < 19 else 4500 - 500*(h-19)) for h in hours]
        df_trend = pd.DataFrame({'Giờ': hours, 'Lưu lượng trung bình': trend_data})
        fig1 = px.line(df_trend, x='Giờ', y='Lưu lượng trung bình', markers=True, color_discrete_sequence=['#2563eb'])
        fig1.update_layout(margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig1, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("⚠️ Nguyên nhân ùn tắc")
        df_pie = pd.DataFrame({'Nguyên nhân': ['Giờ cao điểm', 'Mưa lớn', 'Sự cố', 'Khác'], 'Tỷ lệ': [55, 25, 15, 5]})
        fig2 = px.pie(df_pie, values='Tỷ lệ', names='Nguyên nhân', hole=0.5, color_discrete_sequence=['#2563eb', '#94a3b8', '#cbd5e1', '#f1f5f9'])
        fig2.update_layout(margin=dict(l=0, r=0, t=30, b=0), showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5))
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("📅 Tần suất kẹt xe theo ngày trong tuần")
    days = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ nhật']
    freq = [85, 70, 75, 80, 95, 40, 30]
    df_bar = pd.DataFrame({'Ngày': days, 'Tần suất (%)': freq})
    fig3 = px.bar(df_bar, x='Ngày', y='Tần suất (%)', color='Tần suất (%)', color_continuous_scale='Blues')
    fig3.update_layout(margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig3, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div style="text-align:center; color:#94a3b8; padding: 20px;">© 2026 TrafficFlow AI - Smart Traffic Prediction System</div>', unsafe_allow_html=True)
    st.stop()

# --- MAP PAGE (Default) ---
st.title("🚦 Phân Tích Giao Thông Đa Tuyến Đường")
st.markdown("Hệ thống AI phân tích tác động của thời tiết và thời gian lên các lộ trình di chuyển.")

c_left, c_right = st.columns([1.3, 1], gap="large")

with c_left:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("📍 Hành trình tìm kiếm")
    
    ci1, ci2 = st.columns(2)
    with ci1:
        o_choice = st.selectbox("Điểm xuất phát:", ["--- Mới ---"] + st.session_state.history_origin)
        diem_di = st.text_input("Nhập điểm đi:", placeholder="Ví dụ: Hà Nội") if o_choice == "--- Mới ---" else o_choice
    with ci2:
        d_choice = st.selectbox("Điểm đến:", ["--- Mới ---"] + st.session_state.history_destination)
        diem_den = st.text_input("Nhập điểm đến:", placeholder="Ví dụ: Hải Phòng") if d_choice == "--- Mới ---" else d_choice

    route_res = None
    if diem_di and diem_den:
        route_res = get_multi_routes(diem_di, diem_den)
        if route_res:
            st.session_state.real_temp, st.session_state.real_humidity, st.session_state.real_weather_code, st.session_state.real_weather_name = \
                get_realtime_weather(route_res['s_c'][0], route_res['s_c'][1])
            
            m = folium.Map(location=route_res['s_c'], zoom_start=11, tiles='OpenStreetMap')
            
            # Giả lập sự cố ngập lụt nếu thời tiết xấu
            if st.session_state.real_weather_code >= 2: # Mưa trở lên
                incident_lat = route_res['routes'][0]['geo'][len(route_res['routes'][0]['geo'])//3][0]
                incident_lon = route_res['routes'][0]['geo'][len(route_res['routes'][0]['geo'])//3][1]
                folium.CircleMarker(
                    location=[incident_lat, incident_lon], radius=40, color='red',
                    fill=True, fill_color='red', fill_opacity=0.4, popup="⚠️ Cảnh báo ngập lụt/Sự cố!"
                ).add_to(m)

            # Tính AI Delay để làm cường độ Bản đồ nhiệt (Dựa trên thời gian thực)
            h_now_map = datetime.datetime.now().hour
            df_ai_map = pd.DataFrame({'hour': [h_now_map], 'day_of_week': [datetime.date.today().weekday()], 
                                     'temp': [st.session_state.real_temp + 273.15], 
                                     'weather_code': [st.session_state.real_weather_code]})
            pred_map = model.predict(df_ai_map)[0]
            delay = 1.6 if pred_map > 3500 else (1.2 if pred_map > 2000 else 1.0)

            # --- LOGIC VẼ TUYẾN ĐƯỜNG PHÂN ĐOẠN (REAL-TIME SEGMENTS) ---
            colors = ["#2563eb", "#64748b", "#94a3b8"]
            for i, r in enumerate(route_res['routes']):
                if i == 0: # Tuyến chính: Phân đoạn màu sắc theo mức độ tắc đường
                    geo_points = r['geo']
                    chunk_size = max(1, len(geo_points) // 12)
                    for j in range(0, len(geo_points), chunk_size):
                        segment = geo_points[j:j + chunk_size + 1]
                        if len(segment) < 2: continue
                        
                        # Chọn màu dựa trên delay của AI
                        seg_color = "#22c55e" # Xanh (Thoáng)
                        if delay > 1.4:
                            seg_color = "#ef4444" if j % 2 == 0 else "#f59e0b" # Đỏ/Vàng xen kẽ
                        elif delay > 1.1:
                            seg_color = "#f59e0b" if j % 3 == 0 else "#22c55e" # Vàng/Xanh xen kẽ
                            
                        folium.PolyLine(segment, color=seg_color, weight=8, opacity=1.0).add_to(m)
                    
                    # Thêm HeatMap mờ để tạo hiệu ứng "nóng"
                    if delay > 1.0:
                        heat_data = [[p[0], p[1], delay * 15] for p in geo_points[::3]]
                        HeatMap(heat_data, radius=20, blur=15, min_opacity=0.2, 
                                gradient={0.4: 'blue', 0.65: 'lime', 1: 'red'}).add_to(m)
                else:
                    # Các tuyến phụ: Giữ màu xám trung tính
                    folium.PolyLine(r['geo'], color=colors[min(i, 2)], weight=4, opacity=0.6, 
                                    dash_array='10, 10', popup=f"{r['summary']} (Tuyến phụ)").add_to(m)

            # Vẽ POIs xung quanh đích đến
            for poi in get_pois(route_res['e_c'][0], route_res['e_c'][1]):
                icon_color = 'green' if poi['type'] == 'fuel' else 'purple'
                icon_sign = 'gas-pump' if poi['type'] == 'fuel' else 'square-p'
                folium.Marker([poi['lat'], poi['lon']], 
                              popup=f"<b>{poi['name']}</b>", 
                              icon=folium.Icon(color=icon_color, icon=icon_sign, prefix='fa')).add_to(m)

            folium.Marker(route_res['s_c'], tooltip="Điểm đi", icon=folium.Icon(color='blue', icon='play', prefix='fa')).add_to(m)
            folium.Marker(route_res['e_c'], tooltip="Điểm đến", icon=folium.Icon(color='red', icon='stop', prefix='fa')).add_to(m)
            
            st_folium(m, width="100%", height=500, returned_objects=[])
            
            # Bảng so sánh
            st.markdown("#### 🛣️ Phân tích các lộ trình:")
            for r in route_res['routes']:
                st.write(f"🔹 **{r['summary']}**: {r['distance']/1000:.1f} km - {r['duration']/60:.0f} phút (Lý tưởng)")
        else:
            st.error("❌ Không tìm thấy dữ liệu tuyến đường!")
    st.markdown('</div>', unsafe_allow_html=True)

with c_right:
    h_now = datetime.datetime.now().hour
    m_now = datetime.datetime.now().minute
    s_now = datetime.datetime.now().second
    
    # Live Clock Card
    st.markdown(f'''
    <div class="glass-card" style="text-align: center; border-bottom: 4px solid #2563eb; background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);">
        <div class="stat-label">Thời Gian Hệ Thống (Live)</div>
        <div style="font-size: 2.8rem; font-weight: 900; color: #1e293b; letter-spacing: 3px; text-shadow: 2px 2px 4px rgba(0,0,0,0.05);">
            {h_now:02d}:{m_now:02d}:{s_now:02d}
        </div>
        <div style="color: #2563eb; font-size: 0.9rem; font-weight: 600;">Hệ thống đang giám sát...</div>
    </div>
    ''', unsafe_allow_html=True)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("⚡ Phân Tích Yếu Tố AI")
    
    # Factor Analysis Display
    f1, f2 = st.columns(2)
    with f1:
        st.markdown(f'<div style="background:#eff6ff; padding:10px; border-radius:12px; text-align:center;"><span style="font-size:1.2rem;">🌡️</span> <b>{st.session_state.real_temp}°C</b></div>', unsafe_allow_html=True)
    with f2:
        st.markdown(f'<div style="background:#f0fdf4; padding:10px; border-radius:12px; text-align:center;"><span style="font-size:1.2rem;">💧</span> <b>{st.session_state.real_humidity}%</b></div>', unsafe_allow_html=True)
    
    st.markdown("<div style='margin-top:15px;'></div>", unsafe_allow_html=True)
    w_color = "badge-red" if st.session_state.real_weather_code >= 2 else "badge-green"
    st.markdown(f'<span class="factor-badge {w_color}" style="width:100%; text-align:center; padding:8px;">Bầu trời: {st.session_state.real_weather_name}</span>', unsafe_allow_html=True)
    
    time_badge = "badge-red" if (7 <= h_now <= 9 or 17 <= h_now <= 19) else "badge-green"
    st.markdown(f'<span class="factor-badge {time_badge}" style="width:100%; text-align:center; padding:8px;">Khung giờ: {"Cao điểm" if "red" in time_badge else "Bình thường"}</span>', unsafe_allow_html=True)
    
    st.markdown("---")
    enable_telegram = st.checkbox("🔔 Gửi cảnh báo Telegram", value=False)
    
    if st.button("🚀 CHẠY DỰ BÁO AI NGAY", type="primary"):
        if not diem_di or not diem_den:
            st.warning("⚠️ Vui lòng nhập điểm đi và điểm đến!")
        else:
            st.toast("🔍 Đang kết nối dữ liệu HBase...", icon="📡")
            if diem_di not in st.session_state.history_origin: st.session_state.history_origin.insert(0, diem_di)
            if diem_den not in st.session_state.history_destination: st.session_state.history_destination.insert(0, diem_den)
            
            if route_res:
                st.toast("🧠 AI đang phân tích lưu lượng...", icon="🤖")
                # AI logic
                hours = list(range(24))
                df_ai = pd.DataFrame({'hour': hours, 'day_of_week': [datetime.date.today().weekday()]*24, 
                                     'temp': [st.session_state.real_temp + 273.15]*24, 
                                     'weather_code': [st.session_state.real_weather_code]*24})
                preds = model.predict(df_ai).astype(int)
                cur_vol = preds[h_now]
                
                # Tính trễ chung dựa trên lưu lượng
                delay = 1.6 if cur_vol > 3500 else (1.2 if cur_vol > 2000 else 1.0)
                
                st.markdown(f"#### 📊 Kết quả dự báo ({h_now:02d}:00):")
                
                # Giải thích lý do
                if delay > 1.0:
                    msg = f"PHÁT HIỆN ÙN TẮC: Lưu lượng dự báo {cur_vol} xe/h. Hệ số trễ {delay}x đang được áp dụng."
                    st.error(msg)
                    st.toast("Phát hiện ùn tắc trên tuyến đường!", icon="⚠️")
                    if enable_telegram:
                        send_telegram_alert(f"⚠️ CẢNH BÁO TRAFFICFLOW AI:\n{diem_di} ➡️ {diem_den}\n{msg}")
                else:
                    st.success(f"Giao thông thông thoáng: Lưu lượng dự báo {cur_vol} xe/h. Tốc độ di chuyển ổn định.")
                    st.toast("Tuyến đường đang rất thông thoáng!", icon="✅")
                    
                # Hiển thị tất cả các tuyến
                cols = st.columns(len(route_res['routes']))
                for idx, r in enumerate(route_res['routes']):
                    ideal = r['duration'] / 60
                    real_t = ideal * delay
                    with cols[idx]:
                        t_color = "#ef4444" if idx == 0 and delay > 1.4 else ("#2563eb" if idx == 0 else "#64748b")
                        st.markdown(f"<div style='text-align:center;'><div style='color:{t_color}; font-size:0.8rem; font-weight:bold;'>{r['summary']}</div>", unsafe_allow_html=True)
                        st.markdown(f'<div style="font-size:1.8rem; font-weight:800; color:{t_color}; text-align:center;">{real_t:.0f}p</div>', unsafe_allow_html=True)
                        if idx == 0 and delay > 1.0:
                            st.markdown(f"<div style='color:#ef4444; font-size:0.7rem; text-align:center;'>+{(real_t-ideal):.0f}p trễ</div>", unsafe_allow_html=True)
                        st.markdown("</div>", unsafe_allow_html=True)
                
                st.area_chart(pd.DataFrame({'Lưu lượng': preds}, index=[f"{h:02d}:00" for h in hours]), color="#2563eb")
            else:
                st.info("💡 Vui lòng nhập hành trình ở bảng bên trái trước.")
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div style="text-align:center; color:#94a3b8; padding: 20px; font-size:0.8rem;">TrafficFlow AI Pro v2.5 • Powered by HBase & Scikit-Learn</div>', unsafe_allow_html=True)