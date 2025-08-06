from PyQt5 import uic
from PyQt5.QtWidgets import QWidget, QMenu
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QPixmap
import os
import csv
from datetime import datetime

from core.map_generator import load_map
from core.telemetry import setup_telemetry_table, add_telemetry_row, append_to_csv
from core.graphs import plot_telemetry_graphs
from core.aras import evaluate_aras_status
from core.camera import init_camera_system
from core.model import update_attitude_display
from core.serial_reader import SerialReader
from core.parser import parse_packet


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        ui_path = os.path.join("ui", "main_widget.ui")
        uic.loadUi(ui_path, self)

        # UI öğelerine erişim örneği:
        self.button_connect_1.clicked.connect(self.connect_serial)
        self.button_disconnect_1.clicked.connect(self.disconnect_serial)

        # Haritayı oluştur ve göster
        load_map(self, 39.92077, 32.85411)  # Örn: Ankara

        # Kamera
        init_camera_system(self)

        self.telemetry_headers = [
            "PAKET", "STATÜ", "HATA", "ZAMAN", "BASINÇ1", "BASINÇ2",
            "YÜKSEKLİK1", "YÜKSEKLİK2", "FARK", "İNİŞ HIZI", "SICAKLIK",
            "PİL", "LAT", "LON", "GPS ALT", "PITCH", "ROLL", "YAW",
            "RHRH", "IoT1", "IoT2", "TAKIM"
        ]

        setup_telemetry_table(self.telemetry_table, self.telemetry_headers)

        os.makedirs("csv_logs", exist_ok=True)
        self.csv_filename = os.path.join("csv_logs", f"telemetri_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        with open(self.csv_filename, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(self.telemetry_headers)

        self.height_legend = self.height_plot.addLegend()
        self.pressure_legend = self.pressure_plot.addLegend()
        self.speed_legend = self.speed_plot.addLegend()
        self.lat_long_legend = self.lat_long_plot.addLegend()
        self.alt_legend = self.alt_plot.addLegend()
        self.iot_temp_legend = self.iot_temp_plot.addLegend()

        self.label_logo_etu_1.setPixmap(QPixmap("assets/logo_etu.png").scaled(
            self.label_logo_etu_1.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

        self.label_logo_tulpar.setPixmap(QPixmap("assets/logo_tulpar_2.png").scaled(
            self.label_logo_tulpar.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

        self.button_send_command.clicked.connect(self.send_telecommand)

        self.serial_thread = None

        self.latest_rhrh = 0x00
        self.latest_rhrh_bits = "00000000"

    def connect_serial(self):
        port = self.combobox_port_2.currentText()
        baud = int(self.combobox_baud_2.currentText())

        try:
            self.serial_thread = SerialReader(port, baud)
            self.serial_thread.data_received.connect(self.process_telemetry_line)
            self.serial_thread.connection_failed.connect(self.handle_serial_error)
            self.serial_thread.connection_successful.connect(lambda: self.on_serial_connected(port))

            self.serial_thread.start()

            self.label_connection_status_2.setText("Durum: Bağlı")
            self.connection_indicator_2.setStyleSheet("background-color: green; border-radius: 10px;")
            self.start_connection_timer()
        except Exception as e:
            self.label_connection_status_2.setText("Durum: Bağlantı hatası")
            self.connection_indicator_2.setStyleSheet("background-color: red; border-radius: 10px;")
            print(f"Bağlantı kurulurken hata: {e}")

    def disconnect_serial(self):
        if self.serial_thread:
            self.serial_thread.stop()
            self.serial_thread = None

        self.label_connection_status_2.setText("Durum: Kesildi")
        self.connection_indicator_2.setStyleSheet("background-color: red; border-radius: 10px;")
        self.stop_connection_timer()

    def start_connection_timer(self):
        self.connection_seconds = 0
        self.timer.start(1000)

    def stop_connection_timer(self):
        self.timer.stop()
        self.timer.timeout.disconnect()
        self.label_connection_time_2.setText("Süre: 00:00")

    def update_connection_timer(self):
        self.connection_seconds += 1
        minutes, seconds = divmod(self.connection_seconds, 60)
        self.label_connection_time_2.setText(f"{minutes:02d}:{seconds:02d}")

    def send_telecommand(self):
        r1 = self.combo_r1.currentText()
        h1 = self.combo_h1.currentText()
        r2 = self.combo_r2.currentText()
        h2 = self.combo_h2.currentText()

        command_str = f"{r1}{h1}{r2}{h2}"
        self.latest_rhrh_string = command_str

        try:
            encoded = (ord(r1) << 24) | (ord(h1) << 16) | (ord(r2) << 8) | ord(h2)
            self.rhrh_to_write = encoded
        except Exception:
            self.label_command_status.setText("Komut kodlama hatası!")
            return

        self.label_command_status.setText(f"Komut: {command_str}")
        
        try:
            self.time1 = int(r1)
            self.time2 = int(r2)
        except ValueError:
            self.label_countdown.setText("Geçersiz süre")
            return

        self.filter1 = h1
        self.filter2 = h2
        self.label_countdown.setText(f"{self.time1}s: {h1} filtresi")

        self.filter_active_index = 1
        self.remaining_time = self.time1
        self.countdown_timer = QTimer()
        self.countdown_timer.timeout.connect(self.countdown_filter)
        self.countdown_timer.start(1000)
        
        self.set_filter_color(h1)

    def countdown_telecommand(self):
        self.remaining_time -= 1
        if self.remaining_time > 0:
            self.label_countdown.setText(f"Kalan: {self.remaining_time} s")
        else:
            # Süre bitti
            self.label_countdown.setText("Kalan: 0")
            self.label_led_output.setStyleSheet("background-color: lightgray; border: 1px solid black;")
            self.countdown_timer.stop()

            # Komut etiketi temizlensin
            self.label_command_status.setText("Komut: ----")

    def process_telemetry_line(self, raw_bytes):
        print(f"Processing packet: {len(raw_bytes)} bytes")
        parsed = parse_packet(raw_bytes)
        if not parsed:
            print("Geçersiz paket")
            return

        # RHRH değeri korunur ama sadece süredeyken gösterilir
        is_active_left = getattr(self, "remaining_time", 0) > 0 or getattr(self, "filter_active_index", 0) == 2

        rhrh_str = self.latest_rhrh_string if is_active_left else "----"

        row = [
            parsed["PAKET"], parsed["STATU"], "------",
            f"{int(parsed['GUN']):02d}/{int(parsed['AY']):02d}/{int(parsed['YIL']):02d} {int(parsed['SAAT']):02d}:{int(parsed['DAK']):02d}:{int(parsed['SAN']):02d}",
            parsed["BASINC1"], parsed["BASINC2"],
            parsed["YUK1"], parsed["YUK2"],
            parsed["FARK"], parsed["INIS_HIZI"], parsed["SICAKLIK"],
            parsed["VOLTAJ"], parsed["LAT"], parsed["LON"], parsed["ALT"],
            parsed["PITCH"], parsed["ROLL"], parsed["YAW"],
            rhrh_str, parsed["IOT1"], parsed["IOT2"], parsed["TAKIM"]
        ]

        # ARAS analizi sonrası hata kodunu satıra yaz
        row[2] = evaluate_aras_status(self, row)


        # Tabloya ekle
        add_telemetry_row(self.telemetry_table, row)

        # CSV'ye kaydet
        append_to_csv(self.csv_filename, row)

        # ARAS güncelle
        evaluate_aras_status(self, row)

        # PRY yönelim simülasyonu
        update_attitude_display(self, pitch=parsed["PITCH"], roll=parsed["ROLL"], yaw=parsed["YAW"])

        # Harita
        load_map(self, parsed["LAT"], parsed["LON"])

        # Grafikler (son 30 kayıt üzerinden)
        if not hasattr(self, "telemetry_buffer"):
            self.telemetry_buffer = []
        self.telemetry_buffer.append(row)
        self.telemetry_buffer = self.telemetry_buffer[-30:]

        plot_telemetry_graphs(self, self.telemetry_buffer)


    def handle_serial_error(self, error_msg):
        print(f"Bağlantı hatası: {error_msg}")

        # Bağlantı başarısız olduğu için GUI'yi eski haline döndür
        self.label_connection_status_2.setText("Durum: Bağlantı Hatası")
        self.connection_indicator_2.setStyleSheet("background-color: red; border-radius: 10px;")
        self.stop_connection_timer()

        # Thread'i sonlandır
        if self.serial_thread:
            self.serial_thread.running = False
            self.serial_thread = None

    def on_serial_connected(self, port):
        print(f"{port} portuna başarıyla bağlanıldı.")  # Sadece gerçekten bağlandıysa yazılır
        self.label_connection_status_2.setText("Durum: Bağlı")
        self.connection_indicator_2.setStyleSheet("background-color: green; border-radius: 10px;")

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_connection_timer)
        self.start_connection_timer()
    
    def countdown_filter(self):
        self.remaining_time -= 1
        if self.remaining_time > 0:
            active = self.filter1 if self.filter_active_index == 1 else self.filter2
            self.label_countdown.setText(f"Kalan: {self.remaining_time}s ({active})")
        else:
            if self.filter_active_index == 1:
                # İkinci filtreye geç
                self.filter_active_index = 2
                self.remaining_time = self.time2
                self.label_countdown.setText(f"{self.remaining_time}s: {self.filter2} filtresi")
                self.set_filter_color(self.filter2)
            else:
                # Süre bitti
                self.label_countdown.setText("Kalan: 0")
                self.label_led_output.setStyleSheet("background-color: lightgray; border: 1px solid black;")
                self.countdown_timer.stop()

                # Durumları sıfırla
                self.remaining_time = 0
                self.filter_active_index = 0
                self.latest_rhrh_string = "----"
                self.label_command_status.setText("Komut: ----")

    def set_filter_color(self, f):
        color_map = {
            "M": "maroon",
            "F": "darkgreen",
            "N": "navy",
            "R": "lightcoral",
            "G": "lightgreen",
            "B": "lightskyblue",
            "P": "purple",
            "Y": "goldenrod",
            "C": "cyan"
        }

        if self.filter_active_index == 1:
            kod = self.filter1
        else:
            kod = self.filter2

        renk = color_map.get(kod, "gray")
        self.label_led_output.setStyleSheet(f"background-color: {renk}; border: 1px solid black;")