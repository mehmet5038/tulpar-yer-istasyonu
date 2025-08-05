from PyQt5.QtCore import QThread, pyqtSignal
import serial

class SerialReader(QThread):
    data_received = pyqtSignal(str)
    connection_failed = pyqtSignal(str)
    connection_successful = pyqtSignal()

    def __init__(self, port, baudrate=9600):
        super().__init__()
        self.port = port
        self.baudrate = baudrate
        self.running = True

    def run(self):
        try:
            with serial.Serial(self.port, self.baudrate, timeout=1) as ser:
                while self.running:
                    self.connection_successful.emit()  # Başarılı bağlantı sinyali
                    line = ser.readline().decode('utf-8', errors='ignore').strip()
                    if line:
                        self.data_received.emit(line)
        except Exception as e:
            self.connection_failed.emit(str(e))  # Hata durumunu sinyalle bildir

    def stop(self):
        self.running = False
        self.quit()
        self.wait()