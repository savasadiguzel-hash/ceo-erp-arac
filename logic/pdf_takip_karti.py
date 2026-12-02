"""UR-FR-01 İş Emri / Üretim Takip Kartı (Router) — yatay A4 PDF.

Düzen müşteri numunesi `UR-FR-01 IS EMRI URETIM TAKIP KARTI_R00` Excel'inden
alınmıştır; Excel gerektirmeden fpdf2 ile çizilir. Kart verisi
logic.takip_karti.kart_olustur() ile hazırlanır.
"""

from __future__ import annotations

from fpdf import FPDF

from logic.pdf_is_emri import _sec_font, _logo_yolu
from logic.takip_karti import URETIM_TIPLERI, GIZLILIK

DOK_ADI   = "İŞ EMRİ / ÜRETİM TAKİP KARTI"
DOK_KODU  = "UR-FR-01"
REV_NO    = "00"
REV_TARIH = "-"
YAYIN     = "28.09.2026"

NOT_TIP   = ("Üretim Tipi kodları:   P Prototip / Geliştirme  ·  N Nitelendirme (Qualification)  ·  "
             "İ İlk Üretim (proje kapsamı, FAI zorunlu)  ·  T Tekrarlı Üretim (Delta FAI koşullu)  ·  "
             "S Servis / Tamir  ·  R Rework")
NOT_ROTA  = ("Her operasyon tamamlandığında operatör tarafından tarih ve imza ile kapatılır. Sonuç sütununa "
             "U (uygun) / UD (uygun değil) yazılır. UD durumunda Bölüm 8'e uygunsuzluk (NCR) kaydı işlenir ve "
             "karar alınmadan sonraki operasyona geçilmez.")
NOT_MALZ  = ("Üretime verilen hammadde ve yarı mamul kayıtlarını içerir. Raf ömürlü malzemelerde (yapıştırıcı, "
             "dolgu, lehim pastası, kaplama) son kullanma tarihi zorunludur; süresi geçmiş malzeme kullanılamaz. "
             "Kutu/magazin boşaldığında tamamlanma kutusu işaretlenir.")
NOT_KAYIT = ("Kayıt türü:  Uygunsuzluk (NCR)  ·  Rework Talimat Kartı  ·  Redline / Prototip Sapma  ·  "
             "Sapma / Feragat (Concession)  ·  Değişiklik Talebi (MDT)  ·  Müşteri Onaylı Sapma")
NOT_DHR   = ("Bu kart ürünün refakat dokümanıdır; üretim boyunca ürünle birlikte hareket eder ve kapanışta "
             "Ürün Kayıt Dosyası (DHR) içine alınarak ürün ömrü + 10 yıl süreyle saklanır.")
ALT_YAZI  = ("Lütfen basım tarihinden sonraki kullanımlar için doküman revizyonunun güncelliğini kontrol ediniz. "
             "Bu doküman GEMPA ELEKTRO MEKANİK'in malıdır, bu dokümanın tamamı veya bir kısmı GEMPA ELEKTRO "
             "MEKANİK'in yazılı izni olmadan kopyalanamaz, kullanılamaz, alıntı yapılamaz. Bütün hakları saklıdır.")

KAPANIS_ROLLERI = [
    "İş Emrini Açan  (Üretim Planlama)",
    "Üretime Başlama Onayı  (Üretim Müdürü)",
    "İmalat Tamamlandı  (Üretim Sorumlusu)",
    "Son Muayene ve Test Tamamlandı  (Kalite Kontrol)",
    "Ürün Serbest Bırakma / Uygunluk Beyanı  (Kalite Müdürü)",
    "İş Emri Kapanış ve Adet Mutabakatı  (Üretim Müdürü)",
]

# Renkler
NAVY     = (26, 35, 126)
CIZGI    = (90, 90, 90)
BASLIK_BG = (242, 242, 242)
BOLUM_BG = (26, 35, 126)
NOT_RENK = (80, 80, 80)

M   = 10            # kenar boşluğu
W   = 297 - 2 * M   # 277 mm
HDR = 24            # başlık kutusu yüksekliği
ALT = 12            # alt yazı alanı
SATIR = 7           # elle doldurulacak satır yüksekliği

KUTU = "\x00KUTU\x00"   # hücre içinde onay kutusu işareti


class _KartPDF(FPDF):
    def __init__(self, kart: dict, fn: str, fb: str, logo: str | None):
        super().__init__(orientation="L", unit="mm", format="A4")
        self.kart = kart
        self._logo = logo
        self.add_font("Ana", fname=fn)
        self.add_font("Ana", style="B", fname=fb)
        self.set_margins(M, M + HDR + 3, M)
        self.set_auto_page_break(auto=False)
        self.alias_nb_pages("{nb}")
        self.set_line_width(0.2)
        self.set_draw_color(*CIZGI)

    # Sayfa sınırı (alt yazı alanı hariç)
    @property
    def alt_sinir(self) -> float:
        return self.h - M - ALT

    def header(self):
        self.set_draw_color(*CIZGI)
        self.set_line_width(0.4)
        x0, y0 = M, M
        w_logo, w_bilgi = 50, 80
        w_ad = W - w_logo - w_bilgi
        self.rect(x0, y0, W, HDR)
        self.line(x0 + w_logo, y0, x0 + w_logo, y0 + HDR)
        self.line(x0 + w_logo + w_ad, y0, x0 + w_logo + w_ad, y0 + HDR)
        if self._logo:
            try:
                self.image(self._logo, x=x0 + 3, y=y0 + 3, h=HDR - 6)
            except Exception:
                pass
        # Doküman adı
        self.set_text_color(90, 90, 90)
        self.set_font("Ana", "", 7)
        self.set_xy(x0 + w_logo, y0 + 1.5)
        self.cell(w_ad, 4, "Doküman Adı", align="C")
        self.set_text_color(*NAVY)
        self.set_font("Ana", "B", 14)
        self.set_xy(x0 + w_logo, y0 + 7)
        self.cell(w_ad, 7, DOK_ADI, align="C")
        self.set_font("Ana", "B", 10)
        self.set_xy(x0 + w_logo, y0 + 14)
        self.cell(w_ad, 5, "(Router)", align="C")
        # Sağ bilgi tablosu
        self.set_line_width(0.2)
        bx = x0 + w_logo + w_ad
        satirlar = [("Doküman Kodu", DOK_KODU), ("Revizyon No", REV_NO),
                    ("Revizyon Tarihi", REV_TARIH), ("Yayın Tarihi", YAYIN),
                    ("İş Emri No", self.kart["emir_no"]),
                    ("Sayfa", f"{self.page_no()} / {{nb}}")]
        h = HDR / len(satirlar)
        for i, (e, v) in enumerate(satirlar):
            y = y0 + i * h
            if i:
                self.line(bx, y, bx + w_bilgi, y)
            self.set_xy(bx, y)
            self.set_text_color(60, 60, 60)
            self.set_font("Ana", "", 7)
            self.cell(32, h, "  " + e)
            self.set_text_color(0, 0, 0)
            self.set_font("Ana", "B", 7.5)
            self.cell(w_bilgi - 32, h, v)
        self.line(bx + 32, y0, bx + 32, y0 + HDR)
        self.set_text_color(0, 0, 0)
        self.set_xy(M, M + HDR + 3)

    def footer(self):
        self.set_xy(M, self.h - M - ALT + 2)
        self.set_text_color(*NOT_RENK)
        self.set_font("Ana", "", 6)
        self.multi_cell(W, 2.8, ALT_YAZI, align="C")
        self.set_text_color(0, 0, 0)

    # ── yardımcılar ───────────────────────────────────────────────────────────
    def yer_ac(self, h: float):
        if self.get_y() + h > self.alt_sinir:
            self.add_page()

    def satir_yuksekligi(self, hucreler, genislikler, font_size, min_h, satir_h):
        self.set_font("Ana", "", font_size)
        n = 1
        for t, w in zip(hucreler, genislikler):
            if not t or t == KUTU:
                continue
            n = max(n, len(self.multi_cell(w - 1.6, satir_h, str(t), dry_run=True,
                                           output="LINES")))
        return max(min_h, n * satir_h + 1.4)

    def satir(self, hucreler, genislikler, hizalar=None, font="", size=7.5, min_h=SATIR,
              dolgu=None, satir_h=3.4):
        hizalar = hizalar or ["L"] * len(hucreler)
        h = self.satir_yuksekligi(hucreler, genislikler, size, min_h, satir_h)
        y = self.get_y()
        x = M
        self.set_font("Ana", font, size)
        for t, w, a in zip(hucreler, genislikler, hizalar):
            if dolgu:
                self.set_fill_color(*dolgu)
            self.rect(x, y, w, h, "DF" if dolgu else "D")
            if t == KUTU:
                k = 3.2
                self.rect(x + (w - k) / 2, y + (h - k) / 2, k, k)
            elif t:
                n = len(self.multi_cell(w - 1.6, satir_h, str(t), dry_run=True, output="LINES"))
                self.set_xy(x + 0.8, y + (h - n * satir_h) / 2)
                self.multi_cell(w - 1.6, satir_h, str(t), align=a)
            x += w
        self.set_xy(M, y + h)
        return h

    def bolum(self, metin: str, sonra: float = 20):
        self.yer_ac(7 + sonra)
        self.ln(2)
        self.set_fill_color(*BOLUM_BG)
        self.set_text_color(255, 255, 255)
        self.set_font("Ana", "B", 8.5)
        self.cell(W, 6, "  " + metin, fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)

    def not_yaz(self, metin: str):
        self.set_font("Ana", "", 6.5)
        self.set_text_color(*NOT_RENK)
        self.multi_cell(W, 3, metin, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)

    def tablo(self, basliklar, genislikler, satirlar, hizalar=None, min_h=SATIR, size=7.5):
        def bas():
            self.satir(basliklar, genislikler, ["C"] * len(basliklar), font="B", size=6.5,
                       min_h=8, dolgu=BASLIK_BG, satir_h=3)
        hb = self.satir_yuksekligi(basliklar, genislikler, 6.5, 8, 3)
        ilk_h = self.satir_yuksekligi(satirlar[0], genislikler, size, min_h, 3.4) if satirlar else min_h
        self.yer_ac(hb + ilk_h)
        bas()
        for s in satirlar:
            h = self.satir_yuksekligi(s, genislikler, size, min_h, 3.4)
            if self.get_y() + h > self.alt_sinir:
                self.add_page()
                bas()
            self.satir(s, genislikler, hizalar, size=size, min_h=min_h)


def _bilgi_bolumu(pdf: _KartPDF, k: dict):
    pdf.bolum("1.  İŞ EMRİ VE SİPARİŞ BİLGİLERİ", 30)
    L, V = 32, (W - 3 * 32) / 3
    gen = [L, V, L, V, L, V]
    tip_kod = k["uretim_tipi"]
    tip_ad = dict(URETIM_TIPLERI).get(tip_kod, "")
    satirlar = [
        ("İş Emri No", k["emir_no"], "İş Emri Açılış Tarihi", k["acilis"],
         "Gizlilik Derecesi", None),
        ("Proje Kodu / Adı", k["proje"], "Müşteri / Son Kullanıcı", k["musteri"],
         "Üretim Tipi", None),
        ("Sipariş No", k["siparis_no"], "ERP Fiş No", k["erp_fis"],
         "Planlanan Bitiş Tarihi", k["bitis"]),
    ]
    for i, s in enumerate(satirlar):
        y = pdf.get_y()
        x = M
        for j, (t, w) in enumerate(zip(s, gen)):
            etiket = j % 2 == 0
            pdf.set_fill_color(*BASLIK_BG)
            pdf.rect(x, y, w, SATIR + 1, "DF" if etiket else "D")
            pdf.set_xy(x + 1, y)
            pdf.set_font("Ana", "B" if etiket else "", 7 if etiket else 8)
            if t is None:
                # onay kutulu seçim alanları
                if i == 0:
                    _kutular(pdf, x + 1.5, y, [(g, g == k["gizlilik"]) for g in GIZLILIK])
                else:
                    _kutular(pdf, x + 1.5, y, [(kod, kod == tip_kod) for kod, _ in URETIM_TIPLERI])
            else:
                pdf.cell(w - 2, SATIR + 1, pdf_kes(pdf, str(t), w - 2))
            x += w
        pdf.set_xy(M, y + SATIR + 1)
    if tip_ad:
        pdf.set_font("Ana", "B", 7)
        pdf.cell(W, 4, f"Seçilen üretim tipi: {tip_kod} – {tip_ad}", new_x="LMARGIN", new_y="NEXT")
    pdf.not_yaz(NOT_TIP)


def _kutular(pdf: _KartPDF, x: float, y: float, secenekler):
    k = 3.2
    pdf.set_font("Ana", "", 7.5)
    for ad, secili in secenekler:
        yk = y + (SATIR + 1 - k) / 2
        pdf.rect(x, yk, k, k)
        if secili:
            pdf.set_line_width(0.4)
            pdf.line(x + 0.5, yk + 0.5, x + k - 0.5, yk + k - 0.5)
            pdf.line(x + 0.5, yk + k - 0.5, x + k - 0.5, yk + 0.5)
            pdf.set_line_width(0.2)
        pdf.set_xy(x + k + 0.8, y)
        pdf.set_font("Ana", "B" if secili else "", 7.5)
        tw = pdf.get_string_width(ad) + 1
        pdf.cell(tw, SATIR + 1, ad)
        x += k + tw + 4


def pdf_kes(pdf: FPDF, metin: str, max_mm: float) -> str:
    if pdf.get_string_width(metin) <= max_mm - 1:
        return metin
    while metin and pdf.get_string_width(metin + "…") > max_mm - 1:
        metin = metin[:-1]
    return metin + "…"


def takip_karti_pdf_olustur(dosya_yolu: str, kart: dict) -> None:
    fn, fb = _sec_font()
    pdf = _KartPDF(kart, fn, fb, _logo_yolu())
    pdf.add_page()

    # 1
    _bilgi_bolumu(pdf, kart)

    # 2
    pdf.bolum("2.  KONFİGÜRASYON VE ADET BİLGİSİ")
    gen2 = [30, 62, 24, 20, 16, 22, 24, 17, 17, 15, 15, 15]
    bas2 = ["Konfigürasyon Numarası", "Konfigürasyon Adı",
            "Ait Olduğu Anahat (Baseline) / Effectivity", "Yazılım Yürütülebilir Kod No",
            "Yazılım Versiyonu", "Yazılım Sağlama Toplamı (Checksum)",
            "Üretici / Tedarikçi (hazır tedarik ise)", "Planlanan Adet", "Gerçekleşen Adet",
            "Fire / Hurda Adedi", "Rework Adedi", "Ölçü Birimi"]
    sat2 = [[c["kod"], c["ad"], "", "", "", "", "", c["adet"], "", "", "", c["birim"]]
            for c in kart["konfig"]] or [[""] * 12]
    pdf.tablo(bas2, gen2, sat2, ["L", "L"] + ["C"] * 10)

    # 3
    pdf.bolum("3.  ÜRETİMİ YÖNLENDİREN DOKÜMANLAR  (talimat, çizim, şema, test prosedürü, kontrol planı)")
    gen3 = [10, 40, 15, 85, 37, 30, 60]
    bas3 = ["Sıra", "Doküman No", "Rev.", "Doküman Adı", "Doküman Tipi",
            "Geçerli Revizyon Teyit Edildi", "Teyit Eden (Ad Soyad / Tarih)"]
    sat3 = [[str(i), d["no"], d["rev"], d["ad"], d["tip"], KUTU, ""]
            for i, d in enumerate(kart["dokumanlar"], 1)]
    while len(sat3) < max(4, len(kart["dokumanlar"]) + 2):
        sat3.append([str(len(sat3) + 1), "", "", "", "", KUTU, ""])
    pdf.tablo(bas3, gen3, sat3, ["C", "L", "C", "L", "L", "C", "L"])

    # 4
    pdf.bolum("4.  ÜRETİM ROTASI VE OPERASYON KAYITLARI")
    pdf.not_yaz(NOT_ROTA)
    gen4 = [10, 78, 35, 35, 20, 20, 15, 35, 29]
    bas4 = ["Sıra", "Üretim Adımı (Operasyon)", "Uygulanan Doküman No / Rev.",
            "Operatör (Ad Soyad / İmza)", "Başlama Tarihi", "Bitiş Tarihi", "Sonuç (U / UD)",
            "Muayene / Onay (Ad Soyad / İmza)",
            "Açıklama · NCR / Redline / Sapma Kayıt No"]
    sat4 = [[str(i), r["adim"], r["dokuman"], "", "", "", "", "", r["aciklama"]]
            for i, r in enumerate(kart["rota"], 1)]
    for _ in range(3):
        sat4.append([str(len(sat4) + 1)] + [""] * 8)
    pdf.tablo(bas4, gen4, sat4, ["C", "L", "L", "L", "C", "C", "C", "L", "L"], size=7)

    # 5
    pdf.bolum("5.  MALZEME VE İZLENEBİLİRLİK KAYDI")
    pdf.not_yaz(NOT_MALZ)
    gen5 = [10, 83, 24, 22, 25, 20, 22, 18, 15, 12, 12, 14]
    bas5 = ["Sıra", "Malzeme Kodu / Adı", "Parti / Lot No", "Kutu / Magazin (ESD) No",
            "Tedarikçi Lot / Tarih Kodu", "Son Kullanma Tarihi (raf ömürlü)", "Verilen Miktar",
            "Kullanılan Miktar", "İade / Artan", "Fire", "Tamam", "Açıklama"]
    sat5 = [[str(i), f"{m['kod']}  –  {m['ad']}", "", "", "", "", m["miktar_str"], "", "", "",
             KUTU, "YM" if m.get("ym") else ""]
            for i, m in enumerate(kart["malzemeler"], 1)]
    for _ in range(3):
        sat5.append([str(len(sat5) + 1)] + [""] * 9 + [KUTU, ""])
    pdf.tablo(bas5, gen5, sat5, ["C", "L", "L", "L", "L", "C", "R", "R", "R", "R", "C", "C"],
              size=6.8)

    # 6
    pdf.bolum("6.  KULLANILAN CİHAZ, EKİPMAN VE APARAT")
    gen6 = [10, 40, 55, 35, 25, 30, 40, 42]
    bas6 = ["Sıra", "Cihaz / Ekipman / Aparat No", "Tanım",
            "Kalibrasyon / Doğrulama Geçerlilik Tarihi", "Geçerlilik Teyit Edildi",
            "Kullanıldığı Operasyon (rota sıra no)", "Kullanan (Ad Soyad)", "Açıklama"]
    pdf.tablo(bas6, gen6, [[str(i), "", "", "", KUTU, "", "", ""] for i in range(1, 7)])

    # 7
    pdf.bolum("7.  SERİ NUMARASI, AS-BUILT KONFİGÜRASYON VE SEVK KAYDI")
    gen7 = [10, 35, 25, 30, 30, 30, 22, 30, 25, 40]
    bas7 = ["Sıra", "Seri Numarası", "Yüklenen Yazılım Versiyonu",
            "As-Built Konfigürasyon Kaydı No", "ATP / Kabul Testi Kayıt No",
            "FAI Rapor No (AS9102)", "Muayene Sonucu (U / UD)", "Serbest Bırakma / CoC No",
            "Sevk Tarihi", "İrsaliye / Sevk Belgesi No"]
    pdf.tablo(bas7, gen7, [[str(i)] + [""] * 9 for i in range(1, kart["seri_satir"] + 1)],
              ["C"] * 10)

    # 8
    pdf.bolum("8.  SAPMA, UYGUNSUZLUK VE DEĞİŞİKLİK KAYITLARI")
    gen8 = [10, 45, 30, 20, 80, 50, 42]
    bas8 = ["Sıra", "Kayıt Türü", "Kayıt / Form No", "Tarih", "Konu / Tanım",
            "Verilen Karar", "Onaylayan (Ad Soyad / İmza)"]
    pdf.tablo(bas8, gen8, [[str(i)] + [""] * 6 for i in range(1, 6)])
    pdf.not_yaz(NOT_KAYIT)

    # 9
    pdf.bolum("9.  ÖZEL GEREKSİNİMLER / AÇIKLAMA", 26)
    y = pdf.get_y()
    pdf.rect(M, y, W, 24)
    if kart.get("ozel"):
        pdf.set_xy(M + 1, y + 1)
        pdf.set_font("Ana", "", 8)
        pdf.multi_cell(W - 2, 3.8, kart["ozel"])
    pdf.set_xy(M, y + 24)

    # 10
    pdf.bolum("10.  İŞ EMRİ KAPANIŞ VE ÜRÜN SERBEST BIRAKMA", 50)
    gen10 = [90, 65, 62, 60]
    pdf.tablo(["Rol / Sorumluluk", "Ad Soyad", "İmza", "Tarih"], gen10,
              [[r, "", "", ""] for r in KAPANIS_ROLLERI], min_h=8)
    pdf.yer_ac(8)
    pdf.ln(1.5)
    pdf.set_font("Ana", "B", 7)
    pdf.multi_cell(W, 3.4, NOT_DHR, new_x="LMARGIN", new_y="NEXT")

    pdf.output(dosya_yolu)
