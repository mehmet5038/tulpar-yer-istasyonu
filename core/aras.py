from PyQt5.QtCore import Qt

def evaluate_aras_status(self, row):
    # 2026 ARAS: 4 koşul
    error_bits = ["0"] * 4

    try:
        inis_hizi = float(row[6])
        lat       = float(row[9])
        lon       = float(row[10])

        split_state    = getattr(self, "split_state", True)
        emergency_chute = getattr(self, "emergency_chute_active", False)

        # Koşul 1: İniş hızı 8–10 m/s aralığı dışında
        if inis_hizi < 8 or inis_hizi > 10:
            error_bits[0] = "1"
        # Koşul 2: GPS konum verisi yok
        if lat == 0 or lon == 0:
            error_bits[1] = "1"
        # Koşul 3: Ayrılma gerçekleşmedi
        if not split_state:
            error_bits[2] = "1"
        # Koşul 4: Acil paraşüt aktif
        if emergency_chute:
            error_bits[3] = "1"

    except (ValueError, IndexError):
        error_bits = ["1"] * 4

    error_code = "".join(error_bits)

    if error_code == "0000":
        self.label_aras_status.setText("🟢 Sistem Durumu: Normal")
        self.label_aras_status.setStyleSheet("color: green; font-weight: bold; font-size: 13pt;")
    else:
        self.label_aras_status.setText(f"🔴 HATA KODU: <{error_code}>")
        self.label_aras_status.setStyleSheet("color: red; font-weight: bold; font-size: 13pt;")

    update_aras_bits(self, error_code)
    return error_code


def update_aras_bits(self, error_code):
    for i, bit in enumerate(error_code):
        try:
            label = getattr(self, f"aras_bit_{i}")
            label.setText("🔴" if bit == "1" else "🟢")
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("font-size: 18pt; border: none;")
        except AttributeError:
            print(f"ARAS bit label aras_bit_{i} bulunamadı.")
