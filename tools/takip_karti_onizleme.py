"""Emir açılmadan, reçeteden UR-FR-01 Takip Kartı önizlemesi üretir (SALT OKUMA).

Kullanım:
  python tools/takip_karti_onizleme.py GMP-101-230015 18 cikti.pdf [--tip T] [--haric YMB-V00R01-220017]

Ana reçete + reçetesi olan yarı mamuller (HatTipi=2 gibi) hat olarak kurulur;
girdiler adetle çarpılır. Bir YM'nin birden fazla aktif reçetesi varsa en çok
satırlı olan alınır (ör. 220014 → 11 satırlık). --haric ile YM çıkarılabilir
(ör. aküsüz model önizlemesi için Batarya Grubu).
"""
import argparse
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from config import DB_DEFAULTS
from db.baglanti import get_connection
from logic.takip_karti import kart_olustur
from logic.pdf_takip_karti import takip_karti_pdf_olustur

ap = argparse.ArgumentParser()
ap.add_argument("urun"); ap.add_argument("adet", type=float); ap.add_argument("cikti")
ap.add_argument("--tip", default="T"); ap.add_argument("--haric", nargs="*", default=[])
a = ap.parse_args()

cur = get_connection(**DB_DEFAULTS).cursor()


def kart(kod):
    cur.execute("""SELECT s.Id, s.Kodu, s.Adi, ISNULL(b.StokBirimAciklama,'') FROM StokKarti s
                   LEFT JOIN [CeoCommon].dbo.StokBirim b ON b.StokBirimID = s.StokBirim
                   WHERE s.Kodu = ?""", kod)
    r = cur.fetchone()
    if not r:
        sys.exit(f"Stok kartı yok: {kod}")
    return r


def recete_hat(kart_id):
    """Kartın aktif reçetedeki hat planı Id'si (en çok girdili)."""
    cur.execute("""SELECT h.Id, COUNT(g.Id) n FROM UretimRecete ur
                   JOIN UretimReceteHatPlani h ON h.UretimReceteId = ur.Id
                   LEFT JOIN UretimReceteHatPlaniGirdi g ON g.UretimReceteHatPlaniId = h.Id
                   WHERE h.KartId = ? AND ISNULL(ur.KullanimDisi,0) = 0
                   GROUP BY h.Id ORDER BY n DESC, h.Id DESC""", kart_id)
    r = cur.fetchone()
    return r[0] if r and r[1] else None


def girdiler(hat_id):
    cur.execute("""SELECT g.Tipi, COALESCE(s.Kodu, m.Kodu), COALESCE(s.Adi, m.Adi), g.Miktar,
                          ISNULL(b.StokBirimAciklama,''), s.Id
                   FROM UretimReceteHatPlaniGirdi g
                   LEFT JOIN StokKarti s       ON g.Tipi = 1 AND s.Id = g.KartId
                   LEFT JOIN StokMasrafKarti m ON g.Tipi = 2 AND m.Id = g.KartId
                   LEFT JOIN [CeoCommon].dbo.StokBirim b ON b.StokBirimID = s.StokBirim
                   WHERE g.UretimReceteHatPlaniId = ? ORDER BY g.Id""", hat_id)
    return cur.fetchall()


ana_id, ana_kod, ana_adi, ana_birim = kart(a.urun)
ana_hat = recete_hat(ana_id)
if not ana_hat:
    sys.exit(f"{a.urun} için aktif reçete yok")

hatlar = [{"sira": 1, "HatTipi": 1, "Kodu": ana_kod, "Adi": ana_adi, "Miktar": a.adet,
           "Birim": ana_birim}]
gird, recetesiz = [], []


def ekle(hat_id, hat_kodu, carpan, sira):
    for tipi, kod, adi, miktar, birim, sid in girdiler(hat_id):
        if kod in a.haric:
            continue
        gird.append({"HatSira": sira, "HatKodu": hat_kodu, "Tipi": tipi, "Kodu": kod,
                     "Adi": (adi or "").replace("\r", " ").replace("\n", " ").strip(),
                     "Miktar": float(miktar or 0) * carpan, "Birim": birim})
        if tipi == 1 and sid and kod.startswith("YM"):
            alt = recete_hat(sid)
            if alt:
                m = float(miktar or 0) * carpan
                s = len(hatlar) + 1
                hatlar.append({"sira": s, "HatTipi": 2, "Kodu": kod, "Adi": adi.strip(),
                               "Miktar": m, "Birim": birim})
                ekle(alt, kod, m, s)
            else:
                recetesiz.append(kod)


ekle(ana_hat, ana_kod, a.adet, 1)
veri = {"emir": {"Kodu": "ÖNİZLEME – emir açılmadı", "Aciklama": "",
                 "UretimEmriTarihi": datetime.now(), "PlanlananBitisTarih": None,
                 "SurecDipnot": ""},
        "hatlar": hatlar, "girdiler": gird}
k = kart_olustur(veri, {"uretim_tipi": a.tip})
takip_karti_pdf_olustur(a.cikti, k)
print(f"{a.cikti}: {len(hatlar)} hat, {len(k['rota'])} rota adımı, {len(k['malzemeler'])} malzeme")
if a.haric:
    print("Hariç tutulan:", ", ".join(a.haric))
if recetesiz:
    print("Reçetesiz YM (alt malzemesi karta gelmez):", ", ".join(recetesiz))
