import streamlit as st
import numpy as np
import pandas as pd
import joblib
from huggingface_hub import hf_hub_download

st.set_page_config(
    page_title="Coğrafi Teslimat Bölgesi Segmentasyonu",
    page_icon="🛵",
    layout="centered"
)

REPO_ID = "Anl08By/Geospatial_Clustering_Food_Delivery_Project"

CLUSTER_PROFILES = {
    0: {
        "name": "Güney Metropolleri - Kısa Mesafe Hızlı Teslimat Bölgesi",
        "icon": "⚡",
        "description": (
            "Güney koridorundaki (Bangalore, Chennai, Coimbatore hattı) yoğun şehir merkezi "
            "siparişlerini kapsayan kısa mesafeli (~5.4 km) yüksek hızlı dağıtım bölgesidir."
        ),
        "logistics_note": "Beklenen Teslimat Süresi: ~23 dk | Elektrikli scooter ve hafif kurye filosu için idealdir."
    },
    1: {
        "name": "Batı ve Merkez Koridoru - Uzak Mesafe Çevre Teslimat Halkası",
        "icon": "🛣️",
        "description": (
            "Batı ve Kuzey-Merkez metropollerinin (Mumbai, Pune, Indore, Jaipur hattı) "
            "merkez dışındaki çeperlerine uzanan uzun mesafeli (~14.9 km) teslimat bölgesidir."
        ),
        "logistics_note": "Beklenen Teslimat Süresi: ~30 dk | Yüksek performanslı motosiklet kurye ve esnek ETA tamponu önerilir."
    },
    2: {
        "name": "Batı ve Merkez Koridoru - Şehir İçi Kısa Mesafe Dağıtım Merkezi",
        "icon": "🏙️",
        "description": (
            "Batı ve Merkez şehirlerinin en yoğun sipariş alan çekirdek bölgelerini (~5.3 km) "
            "kapsayan ana lojistik hub bölgesidir."
        ),
        "logistics_note": "Beklenen Teslimat Süresi: ~23 dk | Mikro-dağıtım merkezi (hub) ve çoklu sipariş birleştirme için en verimli bölgedir."
    },
    3: {
        "name": "Doğu Bölgesi - Orta Mesafe Bölgesel Dağıtım Koridoru",
        "icon": "🧭",
        "description": (
            "Doğu hattındaki şehir merkezlerini (Ranchi, Kolkata koridoru) kapsayan "
            "orta mesafeli (~9.4 km) bölgesel teslimat kümesidir."
        ),
        "logistics_note": "Beklenen Teslimat Süresi: ~26.5 dk | Dengeli motosiklet ve scooter karma kurye planlaması uygundur."
    },
    4: {
        "name": "Güney Metropolleri - Uzak Mesafe Çevre Teslimat Halkası",
        "icon": "🛵",
        "description": (
            "Güney metropollerinin banliyö ve uzak mahallelerine (~14.9 km) hizmet veren "
            "geniş çaplı dış teslimat halkasıdır."
        ),
        "logistics_note": "Beklenen Teslimat Süresi: ~30 dk | Uzun menzilli motosiklet kurye önceliklendirmesi önerilir."
    }
}

PRESET_ROUTES = {
    "Bangalore - Şehir İçi Kısa Mesafe": (12.9142, 77.6784, 12.9442, 77.7084),
    "Bangalore - Çevre Banliyö Uzak Mesafe": (12.9130, 77.6832, 13.0430, 77.8132),
    "Mumbai / Pune - Şehir İçi Kısa Mesafe": (18.5691, 73.7747, 18.5991, 73.8047),
    "Indore / Jaipur - Uzak Mesafe Çevre Hattı": (22.7450, 75.8924, 22.8750, 76.0224),
    "Ranchi - Doğu Koridoru Orta Mesafe": (23.3510, 85.3257, 23.4210, 85.3957)
}


def download_artifact(repo_id, filename, subfolder):
    try:
        file_path = hf_hub_download(repo_id=repo_id, filename=filename)
    except Exception:
        file_path = hf_hub_download(repo_id=repo_id, filename=f"{subfolder}/{filename}")
    return joblib.load(file_path)


@st.cache_resource
def load_models():
    scaler = download_artifact(REPO_ID, "scaler.pkl", "saved_models_geospatial")
    kmeans_model = download_artifact(REPO_ID, "kmeans_model.pkl", "saved_models_geospatial")
    return scaler, kmeans_model


def calculate_haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    lat1_rad, lon1_rad = np.radians(lat1), np.radians(lon1)
    lat2_rad, lon2_rad = np.radians(lat2), np.radians(lon2)
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2.0) ** 2
    c = 2.0 * np.arcsin(np.sqrt(a))
    return float(r * c)


st.title("🛵 Yemek Teslimatı Coğrafi Bölge (Hub) Segmentasyonu")
st.markdown(
    "Restoran ve teslimat noktalarının GPS koordinatlarını girerek siparişin hangi "
    "**lojistik dağıtım bölgesine (zone/hub)** atandığını ve kuş uçuşu teslimat mesafesini hesaplayabilirsiniz."
)

scaler, kmeans_model = load_models()

selected_preset = st.selectbox("Örnek Teslimat Rotası Seçin (İsteğe Bağlı)", list(PRESET_ROUTES.keys()))
default_r_lat, default_r_lon, default_d_lat, default_d_lon = PRESET_ROUTES[selected_preset]

col1, col2 = st.columns(2)

with col1:
    st.subheader("🍽️ Restoran Konumu")
    rest_lat = st.number_input("Restoran Enlemi (Latitude)", min_value=8.0, max_value=37.0, value=default_r_lat, format="%.6f")
    rest_lon = st.number_input("Restoran Boylamı (Longitude)", min_value=68.0, max_value=98.0, value=default_r_lon, format="%.6f")

with col2:
    st.subheader("📍 Teslimat Konumu")
    deliv_lat = st.number_input("Teslimat Enlemi (Latitude)", min_value=8.0, max_value=37.0, value=default_d_lat, format="%.6f")
    deliv_lon = st.number_input("Teslimat Boylamı (Longitude)", min_value=68.0, max_value=98.0, value=default_d_lon, format="%.6f")

distance_km = calculate_haversine_km(rest_lat, rest_lon, deliv_lat, deliv_lon)

if st.button("🗺️ Lojistik Teslimat Bölgesini Belirle", use_container_width=True):
    if distance_km > 50.0:
        st.warning(
            f"Hesaplanan kuş uçuşu mesafe ({distance_km:.2f} km), şehir içi yemek teslimatı üst sınırı olan "
            "50 km'nin üzerindedir. Lütfen aynı şehir içerisindeki koordinatları kontrol edin."
        )

    input_df = pd.DataFrame([{
        "Delivery_location_latitude": float(deliv_lat),
        "Delivery_location_longitude": float(deliv_lon),
        "Distance_km": float(distance_km)
    }])

    x_scaled = scaler.transform(input_df)
    cluster_id = int(kmeans_model.predict(x_scaled)[0])
    zone = CLUSTER_PROFILES[cluster_id]

    st.divider()
    st.subheader("Atanan Lojistik Bölge")
    st.success(f"{zone['icon']} **{zone['name']}**")
    st.write(zone["description"])
    st.info(f"**Operasyon Planlaması:** {zone['logistics_note']}")

    m_col1, m_col2, m_col3 = st.columns(3)
    m_col1.metric("Haversine Mesafesi", f"{distance_km:.2f} km")
    m_col2.metric("Teslimat Koordinatı", f"{deliv_lat:.2f}°, {deliv_lon:.2f}°")
    m_col3.metric("Bölge Kodu", f"Bölge {cluster_id}")

    map_points = pd.DataFrame([
        {"lat": float(rest_lat), "lon": float(rest_lon)},
        {"lat": float(deliv_lat), "lon": float(deliv_lon)}
    ])
    st.map(map_points)