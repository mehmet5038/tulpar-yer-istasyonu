from PyQt5.QtCore import QThread, pyqtSignal
import serial
import serial.tools.list_ports

def get_available_ports():
    """Sistemde mevcut olan COM portlarını listeler"""
    ports = []
    for port in serial.tools.list_ports.comports():
        ports.append(port.device)
    return ports

class SerialReader(QThread):
    data_received = pyqtSignal(str)

    def __init__(self, port, baudrate=9600):
        super().__init__()
        self.port = port
        self.baudrate = baudrate
        self.running = True

    def run(self):
        try:
            with serial.Serial(self.port, self.baudrate, timeout=1) as ser:
                while self.running:
                    line = ser.readline().decode('utf-8', errors='ignore').strip()
                    if line:
                        self.data_received.emit(line)
        except Exception as e:
            print(f"Seri port bağlantı hatası: {e}")

    def stop(self):
        self.running = False
        self.quit()
        self.wait()
