import select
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

def generate_packet(packet_id: int, rhrhrh: bytes = b"0R0G0B") -> bytes:
    HEADER  = 0xABCD
    FINISH  = 0xBADE
    TEAM_NO = 295272
    now     = datetime.datetime.now()

    # Uçuş senaryosu
    # 0–30 s : bekleme
    # 30–90 s: yükselme (2000 m)
    # 90–120 s: iniş başlangıcı (600 m'ye)
    # 120–150 s: ayrılma
    # 150–270 s: görev yükü inişi
    # 270–300 s: kurtarma

    t = packet_id
    if t < 30:
        altitude, status = 0, 0
    elif t < 90:
        altitude, status = (t - 30) / 60 * 2000, 1
    elif t < 120:
        altitude, status = 2000 - (t - 90) / 30 * 1400, 2
    elif t < 150:
        altitude, status = 600, 3
    elif t < 270:
        altitude, status = 600 - (t - 150) / 120 * 600, 4
    else:
        altitude, status = 0, 5

    def f(lo, hi): return float(random.uniform(lo, hi))

    day,  month,  year   = now.day,    now.month,  now.year % 100
    hour, minute, second = now.hour,   now.minute, now.second

    # 2026 formatı: tek basınç, tek yükseklik, PIL, RHRHRH=6s
    format_str = "<H B H B B B B B B B B f f f f f f f f f f f 6s I H"

    values = (
        HEADER, 0, packet_id, status, 0,
        day, month, year,
        hour, minute, second,
        f(95000, 101000),          # BASINC
        altitude,                   # YUK (yükseklik)
        f(6, 14),                   # INIS_HIZI
        f(5, 25),                   # SICAKLIK
        f(7.4, 8.4),                # PIL
        f(37.52, 37.54),            # LAT
        f(33.21, 33.23),            # LON
        altitude + f(0, 10),        # ALT (GPS)
        f(-10, 10),                 # PITCH
        f(25, 45),                  # ROLL
        f(340, 360),                # YAW
        rhrhrh,                     # RHRHRH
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
            rhrhrh = b"0R0G0B"
            while True:
                try:
                    # Gelen telekomutu al; sonraki paketlerde geri yansıt
                    if select.select([conn], [], [], 0)[0]:
                        command = conn.recv(256)
                        if not command:
                            print("Bağlantı kesildi.")
                            break
                        print(f"Telekomut alındı: {command!r}")
                        rhrhrh = command[-6:]
                    packet = generate_packet(packet_id, rhrhrh)
                    conn.sendall(packet)
                    print(f"Paket {packet_id} gönderildi ({len(packet)} byte)")
                except ConnectionError:
                    print("Bağlantı kesildi.")
                    break
                packet_id += 1
                time.sleep(1)

if __name__ == "__main__":
    main()
