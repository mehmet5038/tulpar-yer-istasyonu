from PyQt5.QtCore import QThread, pyqtSignal
import serial

class SerialReader(QThread):
    data_received = pyqtSignal(bytes)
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
                self.connection_successful.emit()
                buffer = bytearray()

                while self.running:
                    if ser.in_waiting > 0:
                        byte = ser.read(1)
                        if byte:
                            buffer += byte

                            # HEADER kontrolü - en az 2 byte varsa kontrol et
                            if len(buffer) >= 2:
                                if buffer[0:2] != b'\xCD\xAB':
                                    # Header bulunamadı, buffer'ı temizle ve devam et
                                    buffer = buffer[1:]
                                    continue

                            # LENGTH alanı geldiyse (3. byte), paketin tamamı hesaplanabilir
                            if len(buffer) >= 3:
                                length = buffer[2]
                                if length > 0 and len(buffer) >= length:
                                    packet = bytes(buffer[:length])
                                    buffer = buffer[length:]
                                    print(f"Received packet: {len(packet)} bytes")
                                    self.data_received.emit(packet)

        except Exception as e:
            self.connection_failed.emit(str(e))

    def stop(self):
        self.running = False
        self.quit()
        self.wait()
