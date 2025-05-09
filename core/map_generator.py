import folium


def create_map(latitude, longitude, output_path="map.html"):
    # Harita nesnesini oluştur
    m = folium.Map(location=[latitude, longitude], zoom_start=15)

    # İşaretçi ekle
    folium.Marker([latitude, longitude], tooltip="Konum").add_to(m)

    # HTML olarak kaydet
    m.save(output_path)
