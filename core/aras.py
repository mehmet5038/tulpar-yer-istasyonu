from PyQt5.QtCore import Qt

def evaluate_aras_status(self, row):
    error_bits = ["0"] * 6

    try:
        carrier_speed = float(row[9])
        payload_speed = float(row[9])  # Aynı alandan okunuyor, yarışma formatına göre ayrıştırılabilir
        pressure2 = float(row[5])
        lat = float(row[12])
        lon = float(row[13])

        split_state = getattr(self, "split_state", True)
        multispectral_active = getattr(self, "multispectral_active", True)


        #if carrier_speed < 12 or carrier_speed > 14:
        if False:
            error_bits[0] = "1"
        #if payload_speed < 6 or payload_speed > 8:
        if False:
            error_bits[1] = "1"
        if pressure2 <= 0:
            error_bits[2] = "1"
        if lat == 0 or lon == 0:
            error_bits[3] = "1"
        if not split_state:
            error_bits[4] = "1"
        if not multispectral_active:
            error_bits[5] = "1"

    except (ValueError, IndexError):
        error_bits = ["1"] * 6

    error_code = "".join(error_bits)

    if error_code == "000000":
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
            if bit == "1":
                label.setText("🔴")
            else:
                label.setText("🟢")
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("font-size: 18pt; border: none;")
        except AttributeError:
            print(f"ARAS bit label aras_bit_{i} bulunamadı.")
