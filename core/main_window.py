from PyQt5 import uic, QtCore
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTableWidgetItem
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap
import os
import cv2
import csv
from datetime import datetime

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

        self.telemetry_headers = [
            "PAKET", "STATÜ", "HATA", "ZAMAN", "BASINÇ1", "BASINÇ2",
            "YÜKSEKLİK1", "YÜKSEKLİK2", "FARK", "İNİŞ HIZI", "SICAKLIK",
            "PİL", "LAT", "LON", "GPS ALT", "PITCH", "ROLL", "YAW",
            "RHRH", "IoT1", "IoT2", "TAKIM"
        ]

        self.setup_telemetry_table()

        os.makedirs("csv_logs", exist_ok=True)
        self.csv_filename = os.path.join("csv_logs", f"telemetri_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        with open(self.csv_filename, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(self.telemetry_headers)

        self.height_legend = self.height_plot.addLegend()
        self.pressure_legend = self.pressure_plot.addLegend()
        self.speed_legend = self.speed_plot.addLegend()
        self.lat_long_legend = self.lat_long_plot.addLegend()
        self.alt_legend = self.alt_plot.addLegend()
        self.iot_temp_legend = self.iot_temp_plot.addLegend()

        self.load_and_plot_telemetry("assets/telemetri_ornekleri.csv")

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

    def setup_telemetry_table(self):
        self.telemetry_table.setColumnCount(len(self.telemetry_headers))
        self.telemetry_table.setHorizontalHeaderLabels(self.telemetry_headers)

    def add_telemetry_row(self, data_list):
        row_position = self.telemetry_table.rowCount()
        self.telemetry_table.insertRow(row_position)

        for col_index, value in enumerate(data_list):
            self.telemetry_table.setItem(row_position, col_index, QTableWidgetItem(str(value)))

    def append_to_csv(self, data_list):
        with open(self.csv_filename, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(data_list)

    def load_and_plot_telemetry(self, path):
        with open(path, newline='') as file:
            reader = csv.reader(file)
            headers = next(reader)
            rows = [row for row in reader]

        for row in rows:
            self.add_telemetry_row(row)
            self.append_to_csv(row)
            hata_kodu = self.evaluate_aras_status(row)

        self.plot_telemetry_graphs(rows)

    def plot_telemetry_graphs(self, data):
        x = list(range(len(data)))

        h1 = [float(row[6]) for row in data]  # YÜKSEKLİK1 – Görev Yükü
        h2 = [float(row[7]) for row in data]  # YÜKSEKLİK2 – Taşıyıcı
        p1 = [float(row[4]) for row in data]  # BASINÇ1 – Görev Yükü
        p2 = [float(row[5]) for row in data]  # BASINÇ2 – Taşıyıcı
        speed = [float(row[9]) for row in data]  # İNİŞ HIZI
        lat = [float(row[12]) for row in data]  # GPS LAT
        lon = [float(row[13]) for row in data]  # GPS LON
        alt = [float(row[14]) for row in data]  # GPS ALTITUDE
        iot1 = [float(row[19]) for row in data]  # IoT S1 DATA
        iot2 = [float(row[20]) for row in data]  # IoT S2 DATA

        # --- YÜKSEKLİK ---
        self.height_plot.clear()
        self.height_legend.clear()
        c1 = self.height_plot.plot(x, h1, pen='r')
        c2 = self.height_plot.plot(x, h2, pen='b')
        self.height_legend.addItem(c1, "Yükseklik – Görev Yükü")
        self.height_legend.addItem(c2, "Yükseklik – Taşıyıcı")
        self.height_plot.setTitle("Yükseklik (metre)")
        self.height_plot.setLabel('left', "Yükseklik", units="m")
        self.height_plot.setLabel('bottom', "", units="")

        # --- BASINÇ ---
        self.pressure_plot.clear()
        self.pressure_legend.clear()
        c3 = self.pressure_plot.plot(x, p1, pen='g')
        c4 = self.pressure_plot.plot(x, p2, pen='y')
        self.pressure_legend.addItem(c3, "Basınç – Görev Yükü")
        self.pressure_legend.addItem(c4, "Basınç – Taşıyıcı")
        self.pressure_plot.setTitle("Basınç (Pascal)")
        self.pressure_plot.setLabel('left', "Basınç", units="Pa")
        self.pressure_plot.setLabel('bottom', "", units="")

        # --- İNİŞ HIZI ---
        self.speed_plot.clear()
        self.speed_legend.clear()
        c5 = self.speed_plot.plot(x, speed, pen='c')
        self.speed_legend.addItem(c5, "İniş Hızı")
        self.speed_plot.setTitle("İniş Hızı (m/s)")
        self.speed_plot.setLabel('left', "İniş Hızı", units="m/s")
        self.speed_plot.setLabel('bottom', "", units="")

        # --- KONUM (LAT + LON) ---
        self.lat_long_plot.clear()
        self.lat_long_legend.clear()
        c6 = self.lat_long_plot.plot(x, lat, pen='r')
        c7 = self.lat_long_plot.plot(x, lon, pen='b')
        self.lat_long_legend.addItem(c6, "Latitude (enlem)")
        self.lat_long_legend.addItem(c7, "Longitude (boylam)")
        self.lat_long_plot.setTitle("Konum Bilgisi (°)")
        self.lat_long_plot.setLabel('left', "Açı", units="°")
        self.lat_long_plot.setLabel('bottom', "", units="")

        # --- GPS ALTITUDE ---
        self.alt_plot.clear()
        self.alt_legend.clear()
        c8 = self.alt_plot.plot(x, alt, pen='w')
        self.alt_legend.addItem(c8, "GPS Yüksekliği")
        self.alt_plot.setTitle("GPS Yüksekliği (metre)")
        self.alt_plot.setLabel('left', "GPS Yükseklik", units="m")
        self.alt_plot.setLabel('bottom', "", units="")

        # --- IoT SICAKLIK ---
        self.iot_temp_plot.clear()
        self.iot_temp_legend.clear()
        c9 = self.iot_temp_plot.plot(x, iot1, pen='orange')
        c10 = self.iot_temp_plot.plot(x, iot2, pen='purple')
        self.iot_temp_legend.addItem(c9, "IoT Sıcaklık 1")
        self.iot_temp_legend.addItem(c10, "IoT Sıcaklık 2")
        self.iot_temp_plot.setTitle("IoT Sıcaklık Verileri (°C)")
        self.iot_temp_plot.setLabel('left', "IoT Sıcaklık", units="°C")
        self.iot_temp_plot.setLabel('bottom', "", units="")

    def update_aras_bits(self, hata_kodu):
        for i, bit in enumerate(hata_kodu):
            try:
                label = getattr(self, f"aras_bit_{i}")
                if bit == "1":
                    label.setText("🔴")
                else:
                    label.setText("🟢")
                label.setAlignment(Qt.AlignCenter)
                label.setStyleSheet("font-size: 18pt; border: none;")
            except AttributeError:
                print(f"ARAS bit label aras_bit_{i} bulunamadı.")

    def evaluate_aras_status(self, row):
        hata_bits = ["0"] * 6

        try:
            carrier_speed = float(row[9])  # INIS HIZI (taşıyıcı gibi okunuyor)
            payload_speed = float(row[9])  # aynı alan, yarışma formatı ayırt etmiyor gibi
            pressure2 = float(row[5])  # BASINÇ2
            lat = float(row[12])
            lon = float(row[13])

            ayrilma_durumu = True  # Gerçekleşip gerçekleşmediği ayrı sistemden alınmalı
            multispektral_aktif = True  # Aynı şekilde

            # 1- Taşıyıcı iniş hızı (12–14)
            if carrier_speed < 12 or carrier_speed > 14:
                hata_bits[0] = "1"

            # 2- Görev yükü iniş hızı (6–8)
            if payload_speed < 6 or payload_speed > 8:
                hata_bits[1] = "1"

            # 3- Taşıyıcı basınç alınamıyor
            if pressure2 <= 0:
                hata_bits[2] = "1"

            # 4- Görev yükü konumu alınamıyor
            if lat == 0 or lon == 0:
                hata_bits[3] = "1"

            # 5- Ayrılma gerçekleşmedi
            if not ayrilma_durumu:
                hata_bits[4] = "1"

            # 6- Multi-spektral sistem çalışmıyor
            if not multispektral_aktif:
                hata_bits[5] = "1"

        except (ValueError, IndexError):
            hata_bits = ["1"] * 6

        hata_kodu = "".join(hata_bits)

        # Görsel durum
        if hata_kodu == "000000":
            self.label_aras_status.setText("🟢 Sistem Durumu: Normal")
            self.label_aras_status.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.label_aras_status.setText(f"🔴 HATA KODU: <{hata_kodu}>")
            self.label_aras_status.setStyleSheet("color: red; font-weight: bold;")

        # Bit LED'lerini güncelle
        self.update_aras_bits(hata_kodu)

        return hata_kodu
