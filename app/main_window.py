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

        self.load_and_plot_telemetry("assets/telemetri_ornekleri.csv")

        self.label_logo_etu_1.setPixmap(QPixmap("assets/logo_etu.png").scaled(
            self.label_logo_etu_1.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

        self.label_logo_tulpar.setPixmap(QPixmap("assets/logo_tulpar_2.png").scaled(
            self.label_logo_tulpar.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

        self.button_send_command.clicked.connect(self.send_telecommand)

        self.serial_thread = None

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
        self.label_connection_time_2.setText("Süre: 00:00")

    def update_connection_timer(self):
        self.connection_seconds += 1
        minutes, seconds = divmod(self.connection_seconds, 60)
        self.label_connection_time_2.setText(f"{minutes:02d}:{seconds:02d}")

    def load_and_plot_telemetry(self, path):
        with open(path, newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            headers = next(reader)
            rows = [row for row in reader]

        for row in rows:
            add_telemetry_row(self.telemetry_table, row)
            append_to_csv(self.csv_filename, row)
            hata_kodu = evaluate_aras_status(self, row)
            update_attitude_display(
                self,
                pitch=float(row[15]),
                roll=float(row[16]),
                yaw=float(row[17])
            )

        plot_telemetry_graphs(self, rows)

    def send_telecommand(self):
        bits = []
        for i in range(8):
            combo = getattr(self, f"combo_bit_{i}")
            bits.append(combo.currentText())

        bit_string = ''.join(bits)
        self.label_command_status.setText(f"Komut: {bit_string}")

        try:
            komut_byte = int(bit_string, 2)
            yanma_suresi = komut_byte >> 3
            renk_kodu = komut_byte & 0b111

            if renk_kodu == 0 and yanma_suresi > 0:
                self.label_led_output.setStyleSheet("background-color: blue; border: 1px solid black;")
                self.kalan_sure = yanma_suresi
                self.label_countdown.setText(f"Kalan: {self.kalan_sure} s")

                # Geri sayım başlat
                self.countdown_timer = QTimer()
                self.countdown_timer.timeout.connect(self.countdown_telecommand)
                self.countdown_timer.start(1000)
            else:
                self.label_countdown.setText("Kalan: -")
                print("Desteklenmeyen renk veya süre 0.")

        except ValueError:
            self.label_command_status.setText("Hatalı bit dizisi!")
    
    def countdown_telecommand(self):
        self.kalan_sure -= 1
        if self.kalan_sure > 0:
            self.label_countdown.setText(f"Kalan: {self.kalan_sure} s")
        else:
            self.label_countdown.setText("Kalan: 0")
            self.label_led_output.setStyleSheet("background-color: lightgray; border: 1px solid black;")
            self.countdown_timer.stop()

    def process_telemetry_line(self, raw_bytes):
        print(f"Processing packet: {len(raw_bytes)} bytes")
        parsed = parse_packet(raw_bytes)
        if not parsed:
            print("Geçersiz paket")
            return

        row = [
            parsed["PAKET"], parsed["STATU"], parsed["HATA"],
            f"{int(parsed['GUN']):02d}/{int(parsed['AY']):02d}/{int(parsed['YIL']):02d} {int(parsed['SAAT']):02d}:{int(parsed['DAK']):02d}:{int(parsed['SAN']):02d}",
            parsed["BASINC1"], parsed["BASINC2"],
            parsed["YUK1"], parsed["YUK2"],
            parsed["FARK"], parsed["INIS_HIZI"], parsed["SICAKLIK"],
            parsed["VOLTAJ"], parsed["LAT"], parsed["LON"], parsed["ALT"],
            parsed["PITCH"], parsed["ROLL"], parsed["YAW"],
            f"{int(parsed['RHRH']):04X}", parsed["IOT1"], parsed["IOT2"], parsed["TAKIM"]
        ]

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
        self.start_connection_timer()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_connection_timer)
        self.start_connection_timer()
