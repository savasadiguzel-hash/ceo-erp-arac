"""UR-FR-01 İş Emri / Üretim Takip Kartı — veri modeli.

ERP emrinden (db.sorgular.takip_karti_verisi) ve ürün–doküman kataloğundan
PDF'e verilecek kart sözlüğünü kurar. Veritabanına yazmaz.

Kurallar (2026-12-02 kullanıcı kararları):
  * Emir başına tek kart.
  * `KOD:NN` operasyon kartları (stok/masraf) malzeme listesine girmez, rotaya
    "Dış Kaynaklı Proses" olarak yazılır; hepsi dış kaynak (fason).
  * Operasyon sırası: Torna → Tel Erozyon → Isıl İşlem → Taşlama → Kaplama
    (Polisaj kaplamadan önce, Lazer kazıma kaplamadan sonra — varsayım).
  * Rota varsayılan dolu gelir; katalogda ürün rotası varsa montaj adımları oradan.
"""

from __future__ import annotations

import os
import re
import sys
from datetime import datetime

URETIM_TIPLERI = [
    ("P", "Prototip / Geliştirme"),
    ("N", "Nitelendirme (Qualification)"),
    ("İ", "İlk Üretim (proje kapsamı, FAI zorunlu)"),
    ("T", "Tekrarlı Üretim (Delta FAI koşullu)"),
    ("S", "Servis / Tamir"),
    ("R", "Rework"),
]
GIZLILIK = ["Firmaya Özel", "Hizmete Özel", "Gizli"]

KATALOG_DOSYA = "urun_dokuman_katalogu.xlsx"

# Operasyon adı anahtar kelimesi → (sıra ağırlığı, standart ad). İlk eşleşen kazanır.
_OPERASYONLAR = [
    ("KESİM",    5, "Kesim"),
    ("TORNA",   10, "Torna"),
    ("FREZE",   15, "Freze"),
    ("CNC",     15, "CNC İşleme"),
    ("EROZYON", 20, "Tel Erozyon"),
    ("EREZYON", 20, "Tel Erozyon"),
    ("ISIL",    30, "Isıl İşlem"),
    ("TAŞLAMA", 40, "Taşlama"),
    ("POLİSAJ", 45, "Polisaj"),
    ("LAZER",   60, "Lazer Kazıma"),
    ("KAPLAMA", 50, "Kaplama"),
    ("ELOKSAL", 50, "Eloksal"),
    ("BOYA",    50, "Boya"),
    ("PERÇİN",  70, "Perçin Çakma"),
]

_OP_KOD = re.compile(r"^(?P<parca>.+):(?P<no>\d+)$")


def _buyuk(s: str) -> str:
    return (s or "").replace("i", "İ").replace("ı", "I").upper()


def operasyon_mu(kod: str) -> bool:
    return bool(_OP_KOD.match((kod or "").strip()))


def _operasyon_bilgi(kod: str, adi: str) -> tuple[int, str]:
    a = _buyuk(adi)
    for anahtar, agirlik, ad in _OPERASYONLAR:
        if anahtar in a:
            return agirlik, ad
    return 90, (adi or kod).strip()


def _sayi(x: float) -> str:
    return f"{x:,.4f}".rstrip("0").rstrip(".").replace(",", "X").replace(".", ",").replace("X", ".")


def _tarih(d) -> str:
    if isinstance(d, datetime):
        return d.strftime("%d.%m.%Y")
    return str(d or "")


# ── Katalog ────────────────────────────────────────────────────────────────────

def katalog_yolu() -> str | None:
    """Exe'nin yanındaki ya da proje kökündeki sablonlar/ klasöründe aranır."""
    adaylar = []
    if getattr(sys, "frozen", False):
        adaylar.append(os.path.join(os.path.dirname(sys.executable), "sablonlar", KATALOG_DOSYA))
    if getattr(sys, "_MEIPASS", None):
        adaylar.append(os.path.join(sys._MEIPASS, "sablonlar", KATALOG_DOSYA))
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    adaylar.append(os.path.join(kok, "sablonlar", KATALOG_DOSYA))
    return next((p for p in adaylar if os.path.isfile(p)), None)


def katalog_oku(yol: str | None = None) -> dict:
    """{"dokumanlar": {urun_kodu: [..]}, "rota": {urun_kodu: [..]}} — dosya yoksa boş."""
    sonuc = {"dokumanlar": {}, "rota": {}}
    yol = yol or katalog_yolu()
    if not yol:
        return sonuc
    import openpyxl
    wb = openpyxl.load_workbook(yol, read_only=True, data_only=True)
    if "Dokumanlar" in wb.sheetnames:
        for r in list(wb["Dokumanlar"].iter_rows(values_only=True))[1:]:
            if not r or not r[0]:
                continue
            kod = str(r[0]).strip()
            sonuc["dokumanlar"].setdefault(kod, []).append({
                "no": str(r[1] or "").strip(), "rev": str(r[2] or "").strip(),
                "ad": str(r[3] or "").strip(), "tip": str(r[4] or "").strip(),
            })
    if "Rota" in wb.sheetnames:
        for r in list(wb["Rota"].iter_rows(values_only=True))[1:]:
            if not r or not r[0] or not r[2]:
                continue
            kod = str(r[0]).strip()
            sonuc["rota"].setdefault(kod, []).append({
                "sira": float(r[1] or 0), "adim": str(r[2]).strip(),
                "dokuman": str(r[3] or "").strip(), "aciklama": str(r[4] or "").strip()
                if len(r) > 4 else "",
            })
    wb.close()
    for lst in sonuc["rota"].values():
        lst.sort(key=lambda x: x["sira"])
    return sonuc


# ── Kart kurulumu ─────────────────────────────────────────────────────────────

def _siparis_musteri(dipnot: str, aciklama: str) -> tuple[str, str]:
    m = re.search(r"#\s*(\d+)", dipnot or "")
    siparis = f"#{m.group(1)}" if m else ""
    musteri = ""
    if " - " in (dipnot or ""):
        musteri = dipnot.split(" - ", 1)[1].strip()
    elif " - " in (aciklama or ""):
        musteri = aciklama.rsplit(" - ", 1)[1].strip()
    return siparis, musteri


def kart_olustur(veri: dict, secim: dict | None = None, katalog: dict | None = None) -> dict:
    """veri: takip_karti_verisi() çıktısı. secim: diyalogdan gelen seçimler
    (uretim_tipi, gizlilik, bitis, proje, ozel). Döner: PDF için kart sözlüğü."""
    secim = secim or {}
    katalog = katalog if katalog is not None else katalog_oku()
    e, hatlar, girdiler = veri["emir"], veri["hatlar"], veri["girdiler"]

    siparis, musteri = _siparis_musteri(e.get("SurecDipnot", ""), e.get("Aciklama", ""))
    ana = [h for h in hatlar if h["HatTipi"] == 1] or list(hatlar)
    ym = [h for h in hatlar if h["HatTipi"] != 1 and h not in ana]
    hat_kodlari = {h["Kodu"] for h in hatlar}

    # 2. Konfigürasyon — ana ürünler
    konfig = [{"kod": h["Kodu"], "ad": h["Adi"], "adet": _sayi(h["Miktar"]),
               "birim": h["Birim"]} for h in ana]

    # 3. Dokümanlar — emirdeki ana/yarı mamul kodları için katalogdan
    dokumanlar, gorulen = [], set()
    for h in ana + ym:
        for d in katalog["dokumanlar"].get(h["Kodu"], []):
            anahtar = (d["no"], d["ad"])
            if anahtar not in gorulen:
                gorulen.add(anahtar)
                dokumanlar.append(d)
    ana_dok = next((f"{d['no']} / {d['rev']}".strip(" /") for d in dokumanlar
                    if d["no"]), "")

    # 4. Rota
    ops, op_gorulen = [], set()
    parca_sira: dict[str, int] = {}
    for g in girdiler:
        m = _OP_KOD.match((g["Kodu"] or "").strip())
        if not m or g["Kodu"] in op_gorulen:
            continue
        op_gorulen.add(g["Kodu"])
        parca = m.group("parca")
        parca_sira.setdefault(parca, len(parca_sira))
        agirlik, ad = _operasyon_bilgi(g["Kodu"], g["Adi"])
        ops.append((parca_sira[parca], agirlik, int(m.group("no")), parca, ad, g["Kodu"]))
    ops.sort()

    rota = [{"adim": "Depo Hammadde Temini / Kit Çekme", "dokuman": "", "aciklama": ""}]
    for _, _, _, parca, ad, kod in ops:
        rota.append({"adim": f"Dış Kaynaklı Proses – {ad}  ({kod})",
                     "dokuman": "", "aciklama": "Dış kaynak (fason)"})

    kat_rota = []
    for h in ana:
        kat_rota += katalog["rota"].get(h["Kodu"], [])
    if kat_rota:
        emirdeki = hat_kodlari | {g["Kodu"] for g in girdiler}
        for r in kat_rota:
            # Adımda parantez içinde kod geçiyor ve o kod emirde yoksa adım atlanır
            # (ör. aküsüz modelde Batarya Grubu).
            kodlar = re.findall(r"\(([A-ZÇĞİÖŞÜ0-9][^()\s]*-[^()\s]+)\)", r["adim"])
            if kodlar and not any(k in emirdeki for k in kodlar):
                continue
            rota.append({"adim": r["adim"], "dokuman": r["dokuman"] or ana_dok,
                         "aciklama": r["aciklama"]})
    else:
        for h in ym:
            rota.append({"adim": f"Alt Montaj – {h['Adi']}  ({h['Kodu']})",
                         "dokuman": ana_dok, "aciklama": ""})
        montaj_var = any(not operasyon_mu(g["Kodu"]) and g["Tipi"] == 1 for g in girdiler)
        if montaj_var:
            rota.append({"adim": "Mekanik Montaj, Tork ve Sızdırmazlık",
                         "dokuman": ana_dok, "aciklama": ""})
    if secim.get("uretim_tipi") in ("İ", "N"):
        rota.append({"adim": "İlk Ürün Muayenesi (FAI - AS9102)", "dokuman": "", "aciklama": ""})
    for adim in ("Son Kontrol (Kalite Muayenesi)",
                 "Etiketleme ve Muayene Durumu İşaretleme",
                 "Paketleme ve Koruyucu Ambalaj",
                 "Depoya Teslim"):
        rota.append({"adim": adim, "dokuman": "", "aciklama": ""})

    # 5. Malzemeler — operasyon kartları hariç, aynı kod toplanır
    malz: dict[str, dict] = {}
    for g in girdiler:
        if operasyon_mu(g["Kodu"]) or g["Tipi"] != 1:
            continue
        m = malz.setdefault(g["Kodu"], {"kod": g["Kodu"], "ad": g["Adi"], "miktar": 0.0,
                                        "birim": g["Birim"],
                                        "ym": g["Kodu"] in hat_kodlari})
        m["miktar"] += g["Miktar"]
    malzemeler = [dict(m, miktar_str=f"{_sayi(m['miktar'])} {m['birim']}".strip())
                  for m in malz.values()]

    toplam_adet = sum(h["Miktar"] for h in ana)
    return {
        "emir_no": e["Kodu"],
        "acilis": _tarih(e.get("UretimEmriTarihi")),
        "bitis": secim.get("bitis") or _tarih(e.get("PlanlananBitisTarih")),
        "siparis_no": siparis,
        "musteri": musteri,
        "proje": secim.get("proje", ""),
        "erp_fis": "",
        "gizlilik": secim.get("gizlilik", "Firmaya Özel"),
        "uretim_tipi": secim.get("uretim_tipi", "T"),
        "aciklama": e.get("Aciklama", ""),
        "konfig": konfig,
        "dokumanlar": dokumanlar,
        "rota": rota,
        "malzemeler": malzemeler,
        "seri_satir": int(max(8, min(toplam_adet, 50))) if toplam_adet else 8,
        "ozel": secim.get("ozel", ""),
    }
