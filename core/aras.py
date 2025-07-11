from PyQt5.QtCore import Qt


def evaluate_aras_status(self, row):
    hata_bits = ["0"] * 6

    try:
        carrier_speed = float(row[9])
        payload_speed = float(row[9])  # Aynı alandan okunuyor, yarışma formatına göre ayrıştırılabilir
        pressure2 = float(row[5])
        lat = float(row[12])
        lon = float(row[13])

        ayrilma_durumu = True  # Bu değer, ayrılma komutunun sonucu olarak güncellenmeli
        multispektral_aktif = True  # Bu değer de sistemden alınmalı

        #if carrier_speed < 12 or carrier_speed > 14:
        if False:
            hata_bits[0] = "1"
        #if payload_speed < 6 or payload_speed > 8:
        if False:
            hata_bits[1] = "1"
        if pressure2 <= 0:
            hata_bits[2] = "1"
        if lat == 0 or lon == 0:
            hata_bits[3] = "1"
        if not ayrilma_durumu:
            hata_bits[4] = "1"
        if not multispektral_aktif:
            hata_bits[5] = "1"

    except (ValueError, IndexError):
        hata_bits = ["1"] * 6

    hata_kodu = "".join(hata_bits)

    if hata_kodu == "000000":
        self.label_aras_status.setText("🟢 Sistem Durumu: Normal")
        self.label_aras_status.setStyleSheet("color: green; font-weight: bold; font-size: 13pt;")
    else:
        self.label_aras_status.setText(f"🔴 HATA KODU: <{hata_kodu}>")
        self.label_aras_status.setStyleSheet("color: red; font-weight: bold; font-size: 13pt;")

    update_aras_bits(self, hata_kodu)
    return hata_kodu


def update_aras_bits(self, hata_kodu):
    for i, bit in enumerate(hata_kodu):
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
