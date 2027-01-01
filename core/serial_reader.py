from PyQt5.QtCore import QThread, pyqtSignal
import queue
import socket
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
        self.connected = False
        self.outgoing = queue.Queue()

    def _is_tcp(self):
        return ":" in self.port

    def run(self):
        try:
            if self._is_tcp():
                self._run_tcp()
            else:
                self._run_serial()
        finally:
            self.connected = False

    def send(self, data: bytes) -> bool:
        """Veriyi gönderim kuyruğuna ekler; yazma işlemini okuyucu thread yapar."""
        if not self.connected:
            return False
        self.outgoing.put(data)
        return True

    def _flush_outgoing(self, write):
        while not self.outgoing.empty():
            write(self.outgoing.get_nowait())

    def _run_tcp(self):
        host, port_str = self.port.rsplit(":", 1)
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.connect((host, int(port_str)))
                sock.settimeout(0.1)
                self.connected = True
                self.connection_successful.emit()
                buffer = bytearray()
                while self.running:
                    self._flush_outgoing(sock.sendall)
                    try:
                        chunk = sock.recv(256)
                    except socket.timeout:
                        continue
                    if not chunk:
                        break
                    buffer += chunk
                    buffer = self._process_buffer(buffer)
        except Exception as e:
            self.connection_failed.emit(str(e))

    def _run_serial(self):
        try:
            with serial.Serial(self.port, self.baudrate, timeout=1) as ser:
                self.connected = True
                self.connection_successful.emit()
                buffer = bytearray()
                while self.running:
                    self._flush_outgoing(ser.write)
                    if ser.in_waiting > 0:
                        byte = ser.read(1)
                        if byte:
                            buffer += byte
                            buffer = self._process_buffer(buffer)
        except Exception as e:
            self.connection_failed.emit(str(e))

    def _process_buffer(self, buffer: bytearray) -> bytearray:
        if len(buffer) >= 2 and buffer[0:2] != b'\xCD\xAB':
            return self._process_buffer(buffer[1:])
        if len(buffer) >= 3:
            length = buffer[2]
            if length > 0 and len(buffer) >= length:
                packet = bytes(buffer[:length])
                buffer = buffer[length:]
                print(f"Received packet: {len(packet)} bytes")
                self.data_received.emit(packet)
        return buffer

    def stop(self):
        self.running = False
        self.quit()
        self.wait()
