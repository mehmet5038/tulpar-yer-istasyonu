import struct

def xor_crc(data: bytes) -> int:
    crc = 0
    for b in data:
        crc ^= b
    return crc

def parse_packet(packet_bytes: bytes) -> dict | None:
    try:
        if len(packet_bytes) < 89:
            print(f"Paket çok kısa: {len(packet_bytes)} bayt")
            return None  # Geçersiz uzunluk

        header = struct.unpack_from("<H", packet_bytes, 0)[0]
        if header != 0xABCD:
            print(f"Geçersiz header: 0x{header:04X}, beklenen 0xABCD")
            return None

        # Paket uzunluğunu paketin kendisinden al
        packet_length = packet_bytes[2]
        if len(packet_bytes) != packet_length:
            print(f"Paket uzunluğu eşleşmedi: beklenen {packet_length}, var olan {len(packet_bytes)}")
            return None

        crc_received = packet_bytes[-1]
        crc_calculated = xor_crc(packet_bytes[:-1])
        if crc_received != crc_calculated:
            print(f"CRC eşleşmedi: alınan 0x{crc_received:02X}, hesaplanan 0x{crc_calculated:02X}")
            return None

        # Format string' i CRC hariç bütün alanları içerir
        format_str = "<H B H B B B B B B B f f f f f f f f f f f f f f f H f f I H"
        unpacked = struct.unpack(format_str, packet_bytes[:-1])  # CRC hariç son 1 byte
        
        # Parse edilmiş data'dan FINISH alanını kontrol et
        finish = unpacked[29]  # FINISH 30'uncu alan (indeks 29)
        if finish != 0xBADE:
            print(f"Geçersiz finish: 0x{finish:04X}, beklenen 0xBADE")
            return None

        return {
            "HEADER": unpacked[0],
            "LENGTH": unpacked[1],
            "PAKET": unpacked[2],
            "STATU": unpacked[3],
            "HATA": unpacked[4],
            "GUN": unpacked[5],
            "AY": unpacked[6],
            "YIL": unpacked[7],
            "SAAT": unpacked[8],
            "DAK": unpacked[9],
            "SAN": unpacked[10],
            "BASINC1": unpacked[11],
            "BASINC2": unpacked[12],
            "YUK1": unpacked[13],
            "YUK2": unpacked[14],
            "FARK": unpacked[15],
            "INIS_HIZI": unpacked[16],
            "SICAKLIK": unpacked[17],
            "VOLTAJ": unpacked[18],
            "LAT": unpacked[19],
            "LON": unpacked[20],
            "ALT": unpacked[21],
            "PITCH": unpacked[22],
            "ROLL": unpacked[23],
            "YAW": unpacked[24],
            "RHRH": unpacked[25],
            "IOT1": unpacked[26],
            "IOT2": unpacked[27],
            "TAKIM": unpacked[28],
            "FINISH": unpacked[29],
            "CRC": crc_received
        }

    except Exception as e:
        print("Parse error:", e)
        return None
