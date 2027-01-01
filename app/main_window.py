from PyQt5 import uic
from PyQt5.QtWidgets import QWidget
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
from core.parser import parse_packet, HATA_AYRILMA, HATA_ACIL_PARASUT


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        ui_path = os.path.join("ui", "main_widget.ui")
        uic.loadUi(ui_path, self)

        self.button_connect_1.clicked.connect(self.connect_serial)
        self.button_disconnect_1.clicked.connect(self.disconnect_serial)

        load_map(self, 39.92077, 32.85411)

        init_camera_system(self)

        # 2026 telemetri başlıkları
        self.telemetry_headers = [
            "PAKET", "STATÜ", "HATA", "ZAMAN",
            "BASINÇ", "YÜKSEKLİK", "İNİŞ HIZI", "SICAKLIK",
            "PİL", "LAT", "LON", "GPS ALT",
            "PITCH", "ROLL", "YAW", "RHRHRH", "TAKIM"
        ]

        setup_telemetry_table(self.telemetry_table, self.telemetry_headers)

        os.makedirs("csv_logs", exist_ok=True)
        self.csv_filename = os.path.join(
            "csv_logs", f"telemetri_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        with open(self.csv_filename, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(self.telemetry_headers)

        self.height_legend   = self.height_plot.addLegend()
        self.pressure_legend = self.pressure_plot.addLegend()
        self.speed_legend    = self.speed_plot.addLegend()
        self.lat_long_legend = self.lat_long_plot.addLegend()
        self.alt_legend      = self.alt_plot.addLegend()
        self.attitude_legend = self.iot_temp_plot.addLegend()

        self.label_logo_etu_1.setPixmap(QPixmap("assets/logo_etu.png").scaled(
            self.label_logo_etu_1.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

        self.label_logo_tulpar.setPixmap(QPixmap("assets/logo_tulpar_2.png").scaled(
            self.label_logo_tulpar.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

        self.button_send_command.clicked.connect(self.send_telecommand)

        self.serial_thread = None

        # Kameranın self.timer'ından bağımsız bağlantı süresi sayacı
        self.connection_seconds = 0
        self.connection_timer = QTimer(self)
        self.connection_timer.timeout.connect(self.update_connection_timer)

    # ------------------------------------------------------------------ serial

    def connect_serial(self):
        # Çalışan okuyucunun üzerine yenisini açma (QThread çökmesine yol açar)
        if self.serial_thread and self.serial_thread.isRunning():
            return

        port = self.combobox_port_2.currentText()
        baud = int(self.combobox_baud_2.currentText())

        try:
            self.serial_thread = SerialReader(port, baud)
            self.serial_thread.data_received.connect(self.process_telemetry_line)
            self.serial_thread.connection_failed.connect(self.handle_serial_error)
            self.serial_thread.connection_successful.connect(
                lambda: self.on_serial_connected(port)
            )
            self.serial_thread.start()

            self.label_connection_status_2.setText("Durum: Bağlı")
            self.connection_indicator_2.setStyleSheet(
                "background-color: green; border-radius: 10px;"
            )
        except Exception as e:
            self.label_connection_status_2.setText("Durum: Bağlantı hatası")
            self.connection_indicator_2.setStyleSheet(
                "background-color: red; border-radius: 10px;"
            )
            print(f"Bağlantı kurulurken hata: {e}")

    def disconnect_serial(self):
        if self.serial_thread:
            self.serial_thread.stop()
            self.serial_thread = None

        self.label_connection_status_2.setText("Durum: Kesildi")
        self.connection_indicator_2.setStyleSheet(
            "background-color: red; border-radius: 10px;"
        )
        self.stop_connection_timer()

    # ------------------------------------------------------------------ timer

    def start_connection_timer(self):
        self.connection_seconds = 0
        self.connection_timer.start(1000)

    def stop_connection_timer(self):
        self.connection_timer.stop()
        self.label_connection_time_2.setText("Süre: 00:00")

    def update_connection_timer(self):
        self.connection_seconds += 1
        minutes, seconds = divmod(self.connection_seconds, 60)
        self.label_connection_time_2.setText(f"{minutes:02d}:{seconds:02d}")

    # ------------------------------------------------------------------ telekomut

    def send_telecommand(self):
        r1 = self.combo_r1.currentText()
        h1 = self.combo_h1.currentText()
        r2 = self.combo_r2.currentText()
        h2 = self.combo_h2.currentText()
        r3 = self.combo_r3.currentText()
        h3 = self.combo_h3.currentText()

        command_str = f"{r1}{h1}{r2}{h2}{r3}{h3}"

        if not self.serial_thread or not self.serial_thread.send(command_str.encode("ascii")):
            self.label_command_status.setText("Komut gönderilemedi: bağlantı yok")
            return

        self.label_command_status.setText(f"Komut: {command_str}")

        # LED göstergesi: ilk "açık" kanalın rengi
        channel_colors = {"R": "red", "G": "lime", "B": "blue"}
        active_color = "lightgray"
        for r_val, h_val in [(r1, h1), (r2, h2), (r3, h3)]:
            if r_val != "0":
                active_color = channel_colors.get(h_val, "lightgray")
                break
        self.label_led_output.setStyleSheet(
            f"background-color: {active_color}; border: 1px solid black;"
        )

    # ------------------------------------------------------------------ telemetri

    def process_telemetry_line(self, raw_bytes):
        print(f"Processing packet: {len(raw_bytes)} bytes")
        parsed = parse_packet(raw_bytes)
        if not parsed:
            print("Geçersiz paket")
            return

        row = [
            parsed["PAKET"], parsed["STATU"], "------",
            (
                f"{int(parsed['GUN']):02d}/{int(parsed['AY']):02d}/{int(parsed['YIL']):02d} "
                f"{int(parsed['SAAT']):02d}:{int(parsed['DAK']):02d}:{int(parsed['SAN']):02d}"
            ),
            parsed["BASINC"], parsed["YUK"],
            parsed["INIS_HIZI"], parsed["SICAKLIK"],
            parsed["PIL"], parsed["LAT"], parsed["LON"], parsed["ALT"],
            parsed["PITCH"], parsed["ROLL"], parsed["YAW"],
            parsed["RHRHRH"], parsed["TAKIM"],
        ]

        self.split_state = not parsed["HATA"] & HATA_AYRILMA
        self.emergency_chute_active = bool(parsed["HATA"] & HATA_ACIL_PARASUT)
        row[2] = evaluate_aras_status(self, row)

        add_telemetry_row(self.telemetry_table, row)
        append_to_csv(self.csv_filename, row)

        update_attitude_display(
            self, pitch=parsed["PITCH"], roll=parsed["ROLL"], yaw=parsed["YAW"]
        )

        load_map(self, parsed["LAT"], parsed["LON"])

        if not hasattr(self, "telemetry_buffer"):
            self.telemetry_buffer = []
        self.telemetry_buffer.append(row)
        self.telemetry_buffer = self.telemetry_buffer[-30:]

        plot_telemetry_graphs(self, self.telemetry_buffer)

    # ------------------------------------------------------------------ hata / bağlantı

    def handle_serial_error(self, error_msg):
        print(f"Bağlantı hatası: {error_msg}")
        self.label_connection_status_2.setText("Durum: Bağlantı Hatası")
        self.connection_indicator_2.setStyleSheet(
            "background-color: red; border-radius: 10px;"
        )
        self.stop_connection_timer()
        if self.serial_thread:
            self.serial_thread.stop()
            self.serial_thread = None

    def on_serial_connected(self, port):
        print(f"{port} portuna başarıyla bağlanıldı.")
        self.label_connection_status_2.setText("Durum: Bağlı")
        self.connection_indicator_2.setStyleSheet(
            "background-color: green; border-radius: 10px;"
        )
        self.start_connection_timer()
