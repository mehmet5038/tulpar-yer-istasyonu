import sys

from PySide2.QtWidgets import (
    QWidget, QLabel, QComboBox, QPushButton, QLineEdit,
    QHBoxLayout, QApplication
)


class ConnectionPanel(QWidget):
    def __init__(self):
        super().__init__()

        # Port seçimi
        self.port_label = QLabel("Port:")
        self.port_combo = QComboBox()
        self.port_combo.addItems(["COM1", "COM2", "COM3"])  # Dinamik doldurulacak

        # Baudrate
        self.baud_label = QLabel("Baudrate:")
        self.baud_input = QLineEdit("9600")

        # Butonlar
        self.connect_btn = QPushButton("Bağlan")
        self.disconnect_btn = QPushButton("Kes")
        self.telecommand_btn = QPushButton("Telekomut Gönder")

        # Multi-spektral Komut
        self.multi_cmd_label = QLabel("Multi-spek. Komut:")
        self.multi_cmd_input = QLineEdit()
        self.multi_cmd_input.setMaxLength(4)
        self.multi_cmd_send_btn = QPushButton("Gönder")

        # Durum LED’leri
        self.status_label = QLabel("Durum:")

        self.connected_led = QLabel()
        self.connected_led.setFixedSize(20, 20)
        self.connected_led.setStyleSheet("background-color: gray; border-radius: 10px;")

        # Layout
        layout = QHBoxLayout()
        layout.addWidget(self.port_label)
        layout.addWidget(self.port_combo)
        layout.addWidget(self.baud_label)
        layout.addWidget(self.baud_input)
        layout.addWidget(self.connect_btn)
        layout.addWidget(self.disconnect_btn)
        layout.addWidget(self.telecommand_btn)
        layout.addWidget(self.multi_cmd_label)
        layout.addWidget(self.multi_cmd_input)
        layout.addWidget(self.multi_cmd_send_btn)
        layout.addWidget(self.status_label)
        layout.addWidget(self.connected_led)

        self.setLayout(layout)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    panel = ConnectionPanel()
    panel.show()
    sys.exit(app.exec_())
