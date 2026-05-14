# -*- coding: utf-8 -*-
"""
Slides 27-28-29 (sablon.pptx) doldurucu - 2025 stilinde
Calistir: python fill_pptx_slides.py
"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
import lxml.etree as etree
import copy

DESKTOP   = r"C:\Users\casper\Desktop"
INPUT_PATH  = os.path.join(DESKTOP, "şablon.pptx")
OUTPUT_PATH = os.path.join(DESKTOP, "TULPAR_PDR_yer_istasyonu.pptx")
SCREENSHOT  = r"C:\Users\casper\Pictures\Screenshots\Screenshot 2026-05-14 135003.png"

AUTHOR = "Mehmet KARATEKİN"


# ───────────────────────────────── helpers ────────────────────────────────────

def _clear_tf(text_frame):
    """Keep only the first paragraph, stripped of all runs."""
    for para in text_frame.paragraphs[1:]:
        p = para._p
        p.getparent().remove(p)
    first = text_frame.paragraphs[0]
    for r in first.runs:
        r._r.getparent().remove(r._r)
    return first


def set_author(slide, name):
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        ph = getattr(shape, "placeholder_format", None)
        if ph and ph.idx in (10, 13):
            first = _clear_tf(shape.text_frame)
            run = first.add_run()
            run.text = "Hazırlayan: " + name
            run.font.size = Pt(11)
            return


def add_lines(text_frame, lines, default_size=13):
    """
    Each line is either:
      - a plain str  →  normal bullet point
      - ("bold", str) → bold heading with no bullet indent
      - ("sub",  str) → indented sub-bullet
    """
    first = _clear_tf(text_frame)
    first_used = False

    for line in lines:
        if isinstance(line, tuple):
            style, text = line
        else:
            style, text = "normal", line

        if not first_used:
            para = first
            first_used = True
        else:
            para = text_frame.add_paragraph()

        run = para.add_run()
        run.text = text

        if style == "bold":
            run.font.bold = True
            run.font.size = Pt(default_size + 1)
            run.font.color.rgb = RGBColor(0x1F, 0x3E, 0x7A)
            para.level = 0
        elif style == "sub":
            run.font.bold = False
            run.font.size = Pt(default_size - 1)
            run.font.color.rgb = RGBColor(0x20, 0x20, 0x20)
            para.level = 2
        else:
            run.font.bold = False
            run.font.size = Pt(default_size)
            run.font.color.rgb = RGBColor(0x10, 0x10, 0x10)
            para.level = 1


def insert_image_to_placeholder(slide, img_path):
    """Replace the picture placeholder with the actual image."""
    from pptx.util import Emu
    for shape in slide.shapes:
        ph = getattr(shape, "placeholder_format", None)
        if ph and ph.idx == 10:
            left   = shape.left
            top    = shape.top
            width  = shape.width
            height = shape.height
            sp     = shape._element
            sp.getparent().remove(sp)
            pic = slide.shapes.add_picture(img_path, left, top, width, height)
            return


# ───────────────────────────────── slide 1 ───────────────────────────────────
# Yer İstasyonu Tasarımı – section divider with UI screenshot

def fill_slide1(prs):
    slide = prs.slides[0]
    if os.path.exists(SCREENSHOT):
        insert_image_to_placeholder(slide, SCREENSHOT)
        print("Slide 1: ekran goruntusu eklendi.")
    else:
        print("Slide 1: ekran goruntusu bulunamadi, bos birakildi.")
    set_author(slide, AUTHOR)


# ───────────────────────────────── slide 2 ───────────────────────────────────
# Yer İstasyonu Yazılımı

SLIDE2_LINES = [
    ("bold", "Genel Mimari"),
    ("normal",
     "Geliştirilen yer istasyonu arayüzü, TCP/IP veya seri port üzerinden gelen "
     "ikili (binary) telemetri paketlerini alıp işler. Ayrıştırma, görselleştirme, "
     "alarm değerlendirmesi ve CSV kaydı her paket için sıralı olarak gerçekleştirilir."),
    ("bold", "Yazılım Dili ve Araç Zinciri"),
    ("normal",
     "Kullanıcı arayüzünün geliştirilmesinde Python dili tercih edilmiştir. "
     "Arayüz bileşenleri Qt Designer ile tasarlanmış, işlevsellik PyQt5 kütüphanesiyle sağlanmıştır. "
     "Modüler yapı sayesinde sistem bağımsız bileşenler halinde genişletilebilmektedir."),
    ("bold", "Kullanılan Kütüphaneler"),
    ("sub",  "PyQt5 & Qt Designer — Kullanıcı arayüzü çerçevesi"),
    ("sub",  "PyQtGraph             — Gerçek zamanlı grafik çizimi (6 bağımsız panel)"),
    ("sub",  "folium + QWebEngineView — HTML tabanlı dinamik harita (OpenStreetMap)"),
    ("sub",  "struct                — İkili telemetri paketi ayrıştırma"),
    ("sub",  "pyserial / socket     — Seri port ve TCP/IP bağlantı desteği"),
    ("sub",  "csv, datetime, QTimer — CSV kayıt, zaman damgası ve bağlantı sayacı"),
    ("bold", "Arayüz Panelleri"),
    ("sub",  "17 sütunlu telemetri tablosu (PAKET → YAW → RHRHRH → TAKIM)"),
    ("sub",  "6 gerçek zamanlı grafik: Basınç, Yükseklik, Pitch/Roll/Yaw, "
             "Konum (LAT+LON), GPS Yüksekliği, İniş Hızı"),
    ("sub",  "2B yönelim gösterimi — ok simgesi Yaw açısına göre döner, "
             "Pitch/Roll/Yaw sayısal olarak gösterilir"),
    ("sub",  "Canlı harita — her telemetri paketindeki koordinatla otomatik güncellenir"),
    ("sub",  "Telekomut Paneli — RHRHRH: 3 × (R∈{0,1,2}) × (H∈{R,G,B}) S2D LED kontrolü"),
    ("sub",  "Bağlantı paneli — COM port / baud hızı seçimi, durum göstergesi, süre sayacı"),
    ("sub",  "Otomatik CSV kaydı — her paket, zaman damgalı dosyaya append_to_csv() ile yazılır"),
]

def fill_slide2(prs):
    slide = prs.slides[1]
    for shape in slide.shapes:
        ph = getattr(shape, "placeholder_format", None)
        if ph and ph.idx == 1:
            add_lines(shape.text_frame, SLIDE2_LINES, default_size=11)
            break
    set_author(slide, AUTHOR)
    print("Slide 2: icerik dolduruldu.")


# ───────────────────────────────── slide 3 ───────────────────────────────────
# Arayüz Alarm Sistemi (ARAS)

SLIDE3_LINES = [
    ("bold", "ARAS 2026 — 4 Bitlik Hata Kodu Yapısı"),
    ("normal",
     "Arayüz Alarm Sistemi (ARAS), sistem performansını etkilemeyecek biçimde "
     "tasarlanmıştır. Her telemetri paketi alındığında 4 koşul anlık olarak değerlendirilir "
     "ve ilgili hata bitleri güncellenir. Bu sayede operatör gerçek zamanlı uyarı alır."),
    ("bold", "Değerlendirilen Koşullar"),
    ("sub",  "Bit 0 — İniş Hızı    : İniş hızı 8–10 m/s aralığı DIŞINDAYSA → 1"),
    ("sub",  "Bit 1 — GPS Konum    : LAT = 0 veya LON = 0 ise (konum yok) → 1"),
    ("sub",  "Bit 2 — Ayrılma      : Görev yükü ayrılması gerçekleşmediyse → 1"),
    ("sub",  "Bit 3 — Acil Paraşüt : Acil paraşüt aktif durumdaysa → 1"),
    ("bold", "Hata Kodu Formatı"),
    ("normal",
     "4 karakterlik ikili dize: <B0 B1 B2 B3>. "
     "\"0000\" → tüm koşullar normal. "
     "Herhangi bir bit 1 ise ilgili alarm tetiklenir."),
    ("bold", "Arayüzdeki Görsel Çıktılar"),
    ("sub",  "Durum etiketi: \"Sistem Durumu: Normal\" (yeşil) veya \"HATA KODU: <XXXX>\" (kırmızı)"),
    ("sub",  "4 adet LED bit göstergesi (aras_bit_0 … aras_bit_3): yeşil = 0, kırmızı = 1"),
    ("sub",  "Göstergeler her pakette evaluate_aras_status() tarafından anlık güncellenir"),
    ("bold", "Yazılım Akışı"),
    ("normal",
     "SerialReader thread'i → parse_packet() → evaluate_aras_status() → "
     "update_aras_bits(). Tüm adımlar PyQt5 sinyal mekanizmasıyla ana iş parçacığına "
     "iletilir; böylece GUI thread güvenliği sağlanır."),
]

def fill_slide3(prs):
    slide = prs.slides[2]
    for shape in slide.shapes:
        ph = getattr(shape, "placeholder_format", None)
        if ph and ph.idx == 1:
            add_lines(shape.text_frame, SLIDE3_LINES, default_size=11)
            break
    set_author(slide, AUTHOR)
    print("Slide 3: icerik dolduruldu.")


# ───────────────────────────────── main ──────────────────────────────────────

def main():
    prs = Presentation(INPUT_PATH)
    fill_slide1(prs)
    fill_slide2(prs)
    fill_slide3(prs)
    prs.save(OUTPUT_PATH)
    print(f"\nKaydedildi: {OUTPUT_PATH!r}")


if __name__ == "__main__":
    main()
