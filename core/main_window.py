from PyQt5 import uic, QtCore
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import QTimer
import os

from core.map_generator import create_map


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        ui_path = os.path.join("ui", "main_widget.ui")
        uic.loadUi(ui_path, self)

        # UI öğelerine erişim örneği:
        self.button_connect.clicked.connect(self.connect_serial)
        self.button_disconnect.clicked.connect(self.disconnect_serial)

        self.connection_seconds = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_connection_time)

        # Haritayı oluştur ve göster
        self.load_map(39.92077, 32.85411)  # Örn: Ankara

    def connect_serial(self):
        self.label_connection_status.setText("Durum: Bağlı")
        self.connection_indicator.setStyleSheet("background-color: green; border-radius: 10px;")
        self.start_connection_timer()

    def disconnect_serial(self):
        self.label_connection_status.setText("Durum: Kesildi")
        self.connection_indicator.setStyleSheet("background-color: red; border-radius: 10px;")
        self.stop_connection_timer()

    def start_connection_timer(self):
        self.connection_seconds = 0
        self.timer.start(1000)

    def stop_connection_timer(self):
        self.timer.stop()
        self.label_connection_time.setText("Süre: 00:00")

    def update_connection_time(self):
        self.connection_seconds += 1
        minutes, seconds = divmod(self.connection_seconds, 60)
        self.label_connection_time.setText(f"Süre: {minutes:02}:{seconds:02}")

    def load_map(self, lat, lon):
        html_path = os.path.abspath("map.html")
        create_map(lat, lon, html_path)
        self.map_webview.setUrl(QtCore.QUrl.fromLocalFile(html_path))
