from PyQt5 import uic, QtCore
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap
import os
import cv2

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

        # Kamera
        self.cap = None
        self.timer = QTimer()
        self.recording = False
        self.video_writer = None

        self.button_camera_start.clicked.connect(self.start_camera)
        self.button_camera_stop.clicked.connect(self.stop_camera)
        self.button_camera_record.clicked.connect(self.toggle_recording)

        self.timer.timeout.connect(self.update_frame)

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

    def start_camera(self):
        self.cap = cv2.VideoCapture(0)
        self.timer.start(30)

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb.shape
            qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)

            # QLabel boyutuna orantılı şekilde sığdır
            scaled_pixmap = QPixmap.fromImage(qimg).scaled(
                self.label_camera.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.label_camera.setPixmap(scaled_pixmap)

            if self.recording and self.video_writer is not None:
                self.video_writer.write(frame)

    def stop_camera(self):
        self.timer.stop()
        if self.cap:
            self.cap.release()
        self.label_camera.clear()

    def toggle_recording(self):
        if not self.recording:
            self.recording = True
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            self.video_writer = cv2.VideoWriter("output.avi", fourcc, 20.0, (640, 480))
            self.button_camera_record.setText("Durdur Kaydı")
        else:
            self.recording = False
            self.video_writer.release()
            self.video_writer = None
            self.button_camera_record.setText("Kayda Al")
