# Tulpar Yer İstasyonu

Tulpar takımının Model Uydu yarışması (Takım ID: 295272) için geliştirilmiş masaüstü yer istasyonu arayüzü. Seri port üzerinden gelen ikili telemetri paketlerini gerçek zamanlı olarak görselleştirir ve CSV olarak kaydeder.

![Tulpar Yer İstasyonu arayüzü](assets/arayuz.png)

*Mock uydunun simüle verileriyle alınmış ekran görüntüsü (kamera kapalı).*

## Gereksinimler

- [Miniconda](https://docs.conda.io/en/latest/miniconda.html) veya Anaconda
- Windows (Qt/OpenGL bağımlılıkları nedeniyle)

## Kurulum

```bash
conda env create -f environment.yml
conda activate tulpar-yer-istasyonu
```

> Python 3.11, PyQt5 5.15.11 ve PyQtWebEngine 5.15.7 sürümleri sabittir — Qt uyumluluğu için tam sürüm gereklidir.

## Çalıştırma

```bash
python main.py
```

Uygulama açıldıktan sonra port alanına uydu bağlı seri port adını (örn. `COM3`) girin ve bağlan butonuna basın.

## Geliştirme Ortamında Simülasyon

Gerçek donanım olmadan test etmek için:

```bash
python mock_satellite_bin.py
```

Bu script `127.0.0.1:5000` adresinde bir TCP sunucusu başlatır ve tam bir uçuş profili simüle eder (bekliyor → tırmanma → 2000 m → iniş). Bağlanmak için port alanına `127.0.0.1:5000` yazın.

> **Not:** TCP desteği yalnızca bu geliştirme amaçlı geçici çözüm içindir — seri port emülasyonu mümkün olmadığından TCP kullanıldı. Yarışmada bağlantı yalnızca seri port üzerinden kurulur.

## Arayüz Özellikleri

| Bileşen | Açıklama |
|---------|----------|
| Gerçek Zamanlı Grafikler | Basınç, irtifa, iniş hızı, konum (lat/lon), GPS irtifası, perde/yatış/sapma (6 grafik) |
| Telemetri Tablosu | 17 sütunlu canlı paket görünümü + CSV kaydı (`csv_logs/`) |
| Harita | GPS koordinatlarına göre güncellenen interaktif folium haritası |
| Kamera | Gerçek zamanlı webcam görüntüsü ve AVI kaydı |
| Attitude Göstergesi | Perde/yatış/sapma değerlerinden hesaplanan 2B pusula |
| ARAS Durumu | 4 bitlik hata maskesi (iniş hızı, GPS kaybı, ayrılma, acil paraşüt) |
| Telekomut | 3 kanallı R/G/B komut gönderimi (6 ASCII bayt, örn. `1R0G2B`) |

## Paket Formatı

70 baytlık ikili yapı, `0xABCD` başlık ve XOR-CRC doğrulaması içerir:

```
Başlık (0xABCD) | uzunluk | paket_id | durum | hata_bayrakları
Zaman damgası: gün/ay/yıl/saat/dakika/saniye
Sensörler: basınç | irtifa | iniş_hızı | sıcaklık | batarya
GPS: enlem | boylam | gps_irtifası
Yönelim: perde | yatış | sapma
Komut: RHRHRH (6 ASCII bayt)
Takım No: 295272
Bitiş (0xBADE) | XOR sağlama
```

`durum` alanı uçuş evresini kodlar: `0` = bekliyor, `5` = iniş.
