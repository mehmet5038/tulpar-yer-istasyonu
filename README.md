# Tulpar Yer İstasyonu
Bu repo Tulpar takımının Model Uydu yarışması için hazırladığı yer istasyonu arayüzü kodunu içerir.
## Çalıştırma
Bu proje Python 3.11'e ihtiyaç duyar.
```bash
  pip install -r requirements.txt
  python main.py
```
## Uydu Simülasyonu
Uydu mocklamak için adımlar:
- Com0Com ile seri port emüle edilir.
- Gerekli port ayarları yapılır.
```bash
  python mock_satellite_bin.py
```