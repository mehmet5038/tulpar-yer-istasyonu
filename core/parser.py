import struct

# Uydunun HATA baytındaki bitler; ARAS kodundaki sırayla (soldan sağa 4 bit)
HATA_AYRILMA = 0b0010
HATA_ACIL_PARASUT = 0b0001

def xor_crc(data: bytes) -> int:
    crc = 0
    for b in data:
        crc ^= b
    return crc

def parse_packet(packet_bytes: bytes) -> dict | None:
    try:
        if len(packet_bytes) < 70:
            print(f"Paket çok kısa: {len(packet_bytes)} bayt")
            return None

        header = struct.unpack_from("<H", packet_bytes, 0)[0]
        if header != 0xABCD:
            print(f"Geçersiz header: 0x{header:04X}, beklenen 0xABCD")
            return None

        packet_length = packet_bytes[2]
        if len(packet_bytes) != packet_length:
            print(f"Paket uzunluğu eşleşmedi: beklenen {packet_length}, var olan {len(packet_bytes)}")
            return None

        crc_received = packet_bytes[-1]
        crc_calculated = xor_crc(packet_bytes[:-1])
        if crc_received != crc_calculated:
            print(f"CRC eşleşmedi: alınan 0x{crc_received:02X}, hesaplanan 0x{crc_calculated:02X}")
            return None

        # 2026 formatı: BASINC2/YUK2/FARK/IOT1/IOT2 kaldırıldı, RHRHRH 6s oldu
        format_str = "<H B H B B B B B B B B f f f f f f f f f f f 6s I H"
        unpacked = struct.unpack(format_str, packet_bytes[:-1])

        finish = unpacked[24]
        if finish != 0xBADE:
            print(f"Geçersiz finish: 0x{finish:04X}, beklenen 0xBADE")
            return None

        return {
            "HEADER":   unpacked[0],
            "LENGTH":   unpacked[1],
            "PAKET":    unpacked[2],
            "STATU":    unpacked[3],
            "HATA":     unpacked[4],
            "GUN":      unpacked[5],
            "AY":       unpacked[6],
            "YIL":      unpacked[7],
            "SAAT":     unpacked[8],
            "DAK":      unpacked[9],
            "SAN":      unpacked[10],
            "BASINC":   unpacked[11],
            "YUK":      unpacked[12],
            "INIS_HIZI": unpacked[13],
            "SICAKLIK": unpacked[14],
            "PIL":      unpacked[15],
            "LAT":      unpacked[16],
            "LON":      unpacked[17],
            "ALT":      unpacked[18],
            "PITCH":    unpacked[19],
            "ROLL":     unpacked[20],
            "YAW":      unpacked[21],
            "RHRHRH":   unpacked[22].decode("ascii", errors="replace"),
            "TAKIM":    unpacked[23],
            "FINISH":   unpacked[24],
            "CRC":      crc_received,
        }

    except Exception as e:
        print("Parse error:", e)
        return None
