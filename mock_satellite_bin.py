import socket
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
    HEADER = 0xABCD
    FINISH = 0xBADE
    TEAM_NO = 295272
    now = datetime.datetime.now()

    # --- Uçuş senaryosu ---
    # 0–30 sn: uçuşa hazır (bekleme)
    # 30–90 sn: yükselme (2000 m’ye kadar)
    # 90–120 sn: taşıyıcı inişi (600 m’ye kadar)
    # 120–150 sn: ayrılma (yük taşıyıcıdan ayrılır)
    # 150–270 sn: görev yükü inişi (600 → 0 m)
    # 270–300 sn: yere temastan sonra kurtarma

    # Yükseklik senaryosu (2km’ye kadar yükselme, sonra azalan)
    time_sec = packet_id
    if time_sec < 30:
        altitude = 0
        status = 0
    elif time_sec < 90:
        altitude = (time_sec - 30) / 60 * 2000
        status = 1
    elif time_sec < 120:
        altitude = 2000 - ((time_sec - 90) / 30 * 1400)
        status = 2
    elif time_sec < 150:
        altitude = 600
        status = 3
    elif time_sec < 270:
        altitude = 600 - ((time_sec - 150) / 120 * 600)
        status = 4
    else:
        altitude = 0
        status = 5

    def f(lo, hi): return float(random.uniform(lo, hi))

    data = dict(
        pressure1=f(95000, 101000),
        pressure2=f(95000, 101000),
        height1=altitude,
        height2=altitude + f(0, 5),  # ±5 m fark
        descent_speed=f(6, 14),
        temp=f(5, 25),  # İç Anadolu - Eylül
        voltage=f(7.4, 8.4),
        lat=f(37.52, 37.54),  # İç Anadolu enlemi
        lon=f(33.21, 33.23),  # İç Anadolu boylamı
        alt=altitude + f(0, 10),
        pitch=f(-10, 10),
        roll=f(25, 45),
        yaw=f(340, 360),
        iot1=f(22, 28),
        iot2=f(22, 28),
    )

    diff = abs(data["height1"] - data["height2"])
    rhrh = 0x0000
    error_code = 000000

    day, month, year = now.day, now.month, now.year % 100
    hour, minute, second = now.hour, now.minute, now.second

    format_str = "<H B H B B B B B B B f f f f f f f f f f f f f f f H f f I H"
    values = (
        HEADER, 0, packet_id, status, error_code,
        day, month, year,
        hour, minute, second,
        data["pressure1"], data["pressure2"],
        data["height1"], data["height2"],
        diff,
        data["descent_speed"],
        data["temp"],
        data["voltage"],
        data["lat"], data["lon"], data["alt"],
        data["pitch"], data["roll"], data["yaw"],
        rhrh,
        data["iot1"], data["iot2"],
        TEAM_NO, FINISH
    )

    packet_without_crc = struct.pack(format_str, *values)
    length = len(packet_without_crc) + 1
    packet_with_length = bytearray(packet_without_crc)
    packet_with_length[2] = length

    crc = xor_crc(packet_with_length)
    packet_with_length.append(crc)

    return bytes(packet_with_length)

def main():
    host = "127.0.0.1"
    port = 5000
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen(1)
        print(f"TCP sunucu {host}:{port} üzerinde dinliyor, yer istasyonu bekleniyor...")
        conn, addr = server.accept()
        with conn:
            print(f"{addr} bağlandı. Veri gönderimi başlıyor...")
            packet_id = 0
            while True:
                packet = generate_packet(packet_id)
                try:
                    conn.sendall(packet)
                    print(f"Paket {packet_id} gönderildi ({len(packet)} byte)")
                except BrokenPipeError:
                    print("Bağlantı kesildi.")
                    break
                packet_id += 1
                time.sleep(1)

if __name__ == "__main__":
    main()
