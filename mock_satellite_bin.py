import serial
import struct
import time
import random
import datetime

def xor_crc(data: bytes) -> int:
    crc = 0
    for b in data:
        crc ^= b
    return crc

def generate_packet(packet_id: int) -> bytes:
    HEADER = int(0xABCD)
    FINISH = int(0xBADE)
    TEAM_NO = int(450212345)

    now = datetime.datetime.now()

    uydu_status = int(4)
    error_code = int(0)
    day, month, year = int(now.day), int(now.month), int(now.year % 100)
    hour, minute, second = int(now.hour), int(now.minute), int(now.second)

    def f(lo, hi): return float(random.uniform(lo, hi))

    data = dict(
        pressure1=f(95000, 101000),
        pressure2=f(95000, 101000),
        height1=f(100, 400),
        height2=f(100, 400),
        descent_speed=f(6, 14),
        temp=f(-10, 40),
        voltage=f(6.5, 8.4),
        lat=f(38, 42),
        lon=f(26, 30),
        alt=f(100, 800),
        pitch=f(-90, 90),
        roll=f(-180, 180),
        yaw=f(-180, 180),
        iot1=f(20, 40),
        iot2=f(20, 40),
    )
    diff = float(abs(data["height1"] - data["height2"]))
    rhrh = int(0x7A2B)

    format_str = "<H B H B B B B B B B f f f f f f f f f f f f f f f H f f I H"
    values = (
        int(HEADER),
        int(0),  # Length placeholder
        int(packet_id),
        int(uydu_status),
        int(error_code),
        int(day), int(month), int(year),
        int(hour), int(minute), int(second),
        float(data["pressure1"]), float(data["pressure2"]),
        float(data["height1"]), float(data["height2"]),
        float(diff),
        float(data["descent_speed"]),
        float(data["temp"]),
        float(data["voltage"]),
        float(data["lat"]), float(data["lon"]), float(data["alt"]),
        float(data["pitch"]), float(data["roll"]), float(data["yaw"]),
        int(rhrh),
        float(data["iot1"]), float(data["iot2"]),
        int(TEAM_NO),
        int(FINISH)
    )

    packet_without_crc = struct.pack(format_str, *values)
    length = len(packet_without_crc) + 1
    packet_with_length = bytearray(packet_without_crc)
    packet_with_length[2] = length

    crc = xor_crc(packet_with_length)
    packet_with_length.append(crc)

    return bytes(packet_with_length)

def main():
    port = "COM4"  # Yer istasyonunun dinlediği portun eşleşeni
    baud = 9600
    try:
        ser = serial.Serial(port, baudrate=baud)
        print(f"{port} portuna bağlandı. Veri gönderimi başlıyor...")
        packet_id = 0
        while True:
            packet = generate_packet(packet_id)
            ser.write(packet)
            print(f"Paket {packet_id} gönderildi ({len(packet)} byte)")
            packet_id += 1
            time.sleep(1)
    except serial.SerialException as e:
        print(f"Seri port hatası: {e}")

if __name__ == "__main__":
    main()
