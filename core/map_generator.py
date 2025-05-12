import folium
import os
from PyQt5 import QtCore


def create_map(latitude, longitude, output_path="map.html"):
    # Harita nesnesini oluştur
    m = folium.Map(location=[latitude, longitude], zoom_start=15)

    # İşaretçi ekle
    folium.Marker([latitude, longitude], tooltip="Konum").add_to(m)

    # HTML olarak kaydet
    m.save(output_path)


def load_map(self, lat, lon):
    """
    Belirtilen enlem ve boylam ile haritayı oluşturur ve webview'de gösterir.
    """
    html_path = os.path.abspath("map.html")
    create_map(lat, lon, html_path)
    self.map_webview.setUrl(QtCore.QUrl.fromLocalFile(html_path))
