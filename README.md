# 🛵 Geospatial Clustering (Food Delivery Zones & Hub Optimization)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://anil08by-geospatial-food-delivery.streamlit.app/)
[![Hugging Face Models](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-Model%20Hub-yellow)](https://huggingface.co/Anl08By/Geospatial_Clustering_Food_Delivery_Project/tree/main)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repository-181717?logo=github)](https://github.com/ANIL08BY/Geospatial_Clustering_Food_Delivery_Project)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Geospatial%20Clustering-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)

Yemek siparişi teslimatlarındaki restoran ve müşteri GPS koordinatlarını (`Latitude`, `Longitude`) ve küresel teslimat mesafesini analiz ederek kurye dağıtım bölgelerini (hub/zone) ve filo planlamasını optimize eden uçtan uca bir **Coğrafi Kümeleme (Geospatial Clustering)** projesidir.

---

## 🔗 Canlı Bağlantılar

- 🚀 **Canlı Streamlit Uygulaması:** [https://anil08by-geospatial-food-delivery.streamlit.app/](https://anil08by-geospatial-food-delivery.streamlit.app/)
- 🤗 **Hugging Face Model Deposu:** [https://huggingface.co/Anl08By/Geospatial_Clustering_Food_Delivery_Project/tree/main](https://huggingface.co/Anl08By/Geospatial_Clustering_Food_Delivery_Project/tree/main)
- 💻 **GitHub Kaynak Kodu:** [https://github.com/ANIL08BY/Geospatial_Clustering_Food_Delivery_Project](https://github.com/ANIL08BY/Geospatial_Clustering_Food_Delivery_Project)

---

## 📌 Proje Özeti ve Metodoloji

1. **Veri Seti ve Hatalı GPS Sensör Temizliği:** Kaggle (`rajatkumar30/food-delivery-time`) üzerinden çekilen **45.593 siparişlik** veri setinde yapılan incelemede, gerçek operasyon coğrafyası dışındaki `(0.0, 0.0)` (Null Island) ve negatif (`-30°`) bozuk GPS sensör kayıtları tespit edilmiştir.
2. **Coğrafi Alan Bilgisine Uygun Outlier Filtrelemesi:** Coğrafi koordinatlarda başka bir yarımküredeki hatalı GPS verisini IQR ile sınıra baskılamak (`clip`) harita sınırında sahte bir sipariş şehri yaratacağından, alan bilgisine uygun olarak geçerli coğrafi sınır filtrelemesi (`Enlem: 8°–37° K`, `Boylam: 68°–98° D`) ve şehir içi teslimat üst sınırı (`<= 50 km`) uygulanarak **41.522 geçerli sipariş** elde edilmiştir.
3. **Özellik Mühendisliği (Vektörel Haversine Küresel Mesafe):** Dünya'nın küresel yapısını dikkate alan **Haversine Formülü** ile restoran ve teslimat noktası arasındaki gerçek kuş uçuşu mesafe (`Distance_km`) kilometre cinsinden hesaplanarak kümeleme uzayına dahil edilmiştir.
4. **Ölçeklendirme ve Modelleme:** `StandardScaler` ile ölçeklendirilen coğrafi özellikler (`Delivery_location_latitude`, `Delivery_location_longitude`, `Distance_km`) üzerinde **Elbow Method** ve **Silhouette Score** analizleriyle **`k = 5`** ana lojistik dağıtım bölgesi kurulmuştur. `KMeans` (`Silhouette: 0.3783`), örneklem tabanlı `AgglomerativeClustering (Ward)` (`Silhouette: 0.3576`) ve `DBSCAN` (`Silhouette: 0.2091`) karşılaştırılmış; modeller Hugging Face Hub'a kaydedilmiştir.

---

## 🗺️ Lojistik Teslimat Bölgeleri (`k = 5`)

|    Bölge    | Lojistik Bölge / Koridor Tanımı                            | Sipariş Hacmi | Merkez Koordinat (Enlem, Boylam) | Ort. Mesafe  | Ort. Teslimat Süresi | Ort. Kurye Puanı | Operasyon & Filo Önerisi                                   |
| :---------: | :--------------------------------------------------------- | :-----------: | :------------------------------: | :----------: | :------------------: | :--------------: | :--------------------------------------------------------- |
| **Bölge 0** | ⚡ **Güney Metropolleri - Kısa Mesafe Hızlı Teslimat**     |     9,252     |       `13.33° K, 77.80° D`       |   5.43 km    |     **23.25 dk**     |     **4.67**     | Elektrikli scooter ve hafif şehir içi hızlı kurye filosu   |
| **Bölge 1** | 🛣️ **Batı ve Merkez Koridoru - Uzak Mesafe Çevre Halkası** |     9,646     |       `22.76° K, 74.76° D`       | **14.88 km** |       29.82 dk       |       4.59       | Yüksek performanslı motosiklet kurye ve esnek ETA tamponu  |
| **Bölge 2** | 🏙️ **Batı ve Merkez Koridoru - Şehir İçi Dağıtım Merkezi** |  **10,810**   |       `22.39° K, 74.54° D`       | **5.27 km**  |     **23.25 dk**     |     **4.67**     | Mikro-dağıtım merkezi (hub) ve çoklu sipariş birleştirme   |
| **Bölge 3** | 🧭 **Doğu Bölgesi - Orta Mesafe Bölgesel Koridor**         |     4,195     |       `23.89° K, 84.91° D`       |   9.43 km    |       26.48 dk       |       4.64       | Dengeli motosiklet ve elektrikli scooter karma kurye planı |
| **Bölge 4** | 🛵 **Güney Metropolleri - Uzak Mesafe Çevre Halkası**      |     7,619     |       `13.41° K, 77.88° D`       |   14.87 km   |     **29.86 dk**     |       4.59       | Uzun menzilli motosiklet kurye önceliklendirmesi           |

---

## 🗂️ Proje Dizin Yapısı

```text
Geospatial_Clustering_Food_Delivery_Project/
├── app.py                                                       # Haversine ve harita destekli Streamlit uygulaması
├── Geospatial_Clustering_Food_Delivery_Project_Solution.ipynb   # Coğrafi veri temizliği, analiz ve modelleme Notebook'u
├── requirements.txt                                             # Uygulama bağımlılıkları
├── .gitignore                                                   # Git takip dışı dosya kuralları
└── README.md                                                    # Proje dokümantasyonu
```

---

## ⚙️ Yerel Kurulum ve Çalıştırma

Projeyi kendi bilgisayarınızda çalıştırmak için:

```bash
git clone [https://github.com/ANIL08BY/Geospatial_Clustering_Food_Delivery_Project.git](https://github.com/ANIL08BY/Geospatial_Clustering_Food_Delivery_Project.git)
cd Geospatial_Clustering_Food_Delivery_Project
pip install -r requirements.txt
streamlit run app.py
```

Uygulama üzerinden hazır örnek şehir rotalarını seçebilir veya manuel GPS koordinatı girerek Haversine mesafesini, atanan lojistik bölgeyi ve harita konumlarını canlı inceleyebilirsiniz.

---

## 👤 Geliştirici

**Anıl Bilgehan Yüzgeç**

- GitHub: [@ANIL08BY](https://github.com/ANIL08BY)
- Hugging Face: [@Anl08By](https://huggingface.co/Anl08By)
