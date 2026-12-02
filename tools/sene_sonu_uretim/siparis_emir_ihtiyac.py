"""Açık satış siparişleri → açılması gereken üretim emirleri (SALT OKUMA).
Kullanım: python siparis_emir_ihtiyac.py [başlangıç YYYYMMDD, vars. 20260101]
Her ürün için: açık sipariş miktarı − güncel bakiye − açık emirlerin kalan miktarı = net üretim ihtiyacı.
Net ihtiyaç > 0 olan reçeteli ürünler için reçete çok seviyeli patlatılır, malzeme sırayla düşülür, eksikler listelenir."""
import sys, io
from collections import defaultdict
sys.path.insert(0, r'C:\yeni-erp')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from config import DB_DEFAULTS
from db.baglanti import get_connection
from db.sorgular import stok_guncel_bakiyeleri

BAS = sys.argv[1] if len(sys.argv) > 1 else '20260101'
c = get_connection(**DB_DEFAULTS); cur = c.cursor()

cur.execute("SELECT DISTINCT Kodu FROM UretimRecete WHERE KullanimDisi IS NULL OR KullanimDisi=0")
receteli = {r[0] for r in cur.fetchall()}

# 1) Açık satış siparişi satırları (açık miktar: KalanMiktar, bağlanmamışsa sipariş sonrası aynı cari+ürün faturaları düşülür)
cur.execute("""SELECT s.SiparisNo, CONVERT(varchar(10),s.SiparisTarihi,104), s.SiparisTarihi, s.MusteriKartId, LTRIM(RTRIM(m.Unvani)),
   sk.Id, sk.Kodu, sk.Adi, sd.Miktar, sd.KalanMiktar
 FROM StokSiparis s JOIN StokSiparisDetay sd ON sd.StokSiparisId=s.Id JOIN StokKarti sk ON sk.Id=sd.KartId AND sd.Turu='Stok'
 LEFT JOIN CariMusteriKarti m ON m.Id=s.MusteriKartId LEFT JOIN StokSiparisDurum d ON d.Id=s.SiparisDurumuId
 WHERE s.Turu='1' AND s.SiparisTarihi>=? AND d.Aciklama=N'DEVAM EDİYOR' ORDER BY s.SiparisTarihi, s.SiparisNo""", BAS)
talep = defaultdict(list); ad = {}
for no, tars, tar, mid, unv, kid, kod, kadi, mik, kalan in cur.fetchall():
    mik, kalan = float(mik), float(kalan if kalan is not None else mik)
    if kalan < mik - 1e-9: acik = kalan
    else:
        cur.execute("""SELECT SUM(shd.Miktar-ISNULL(f.Miktar,0)) FROM StokHareketDetay shd JOIN StokHareket sh ON sh.Id=shd.HareketId
          LEFT JOIN StokHareketDetay f ON f.Id=shd.FaturaDetayId WHERE shd.Turu=1 AND shd.Aktif=1 AND sh.Aktif=1
          AND (sh.IslemKodu=2 OR (sh.IslemKodu=6 AND sh.FaturaId IS NULL)) AND sh.MusteriKartId=? AND shd.IslemKartId=? AND sh.BelgeTarihi>=?""", mid, kid, tar)
        acik = max(0.0, mik - float(cur.fetchone()[0] or 0))
    ad[kod] = kadi
    talep[kod].append((no, tars, (unv or '')[:28], mik, acik))

urunler = sorted(talep)
bak = stok_guncel_bakiyeleri(c, urunler, '2099-12-31')

# 2) Açık (tamamlanmamış) emirlerin ana hatları
acik_emir = defaultdict(list)
cur.execute("""SELECT e.Kodu, e.DurumId, CONVERT(varchar(10),e.UretimEmriTarihi,104), sk.Kodu, h.TalepMiktari, e.Aciklama
  FROM UretimEmri e JOIN UretimEmriHatPlani h ON h.UretimEmriId=e.Id AND h.HatTipi=1 JOIN StokKarti sk ON sk.Id=h.KartId
  WHERE e.DurumId NOT IN (5) AND NOT EXISTS (SELECT 1 FROM UretimEmriHatPlaniStokHareketleri x WHERE x.UretimEmriHatPlaniId=h.Id)""")
for kodu, durum, tar, kod, tm, acik in cur.fetchall():
    acik_emir[kod].append((kodu, durum, tar, float(tm or 0), (acik or '')[:40]))

# 3) Reçete patlatma
_rc = {}
def girdiler(kod):
    if kod not in _rc:
        cur.execute("""SELECT gk.Kodu, g.Miktar, h.Miktar, ISNULL(g.SabitMiktar,0) FROM UretimRecete r JOIN UretimReceteHatPlani h ON h.UretimReceteId=r.Id
          JOIN StokKarti hk ON hk.Id=h.KartId AND hk.Kodu=r.Kodu JOIN UretimReceteHatPlaniGirdi g ON g.UretimReceteHatPlaniId=h.Id AND g.Tipi=1
          JOIN StokKarti gk ON gk.Id=g.KartId WHERE r.Kodu=? AND (r.KullanimDisi IS NULL OR r.KullanimDisi=0)""", kod)
        rows = cur.fetchall(); grup = defaultdict(list)
        for gk, gm, hm, sabit in rows: grup[(gk, float(gm), bool(sabit))].append(float(hm or 1))
        out = defaultdict(float); ikikat = False
        for (gk, gm, sabit), lst in grup.items():
            if len(lst) > 1: ikikat = True
            out[gk] += gm / lst[0]        # aynı satır birden fazla kez yazılmışsa (iki kat reçete) bir kez say
        _rc[kod] = (dict(out), ikikat)
    return _rc[kod]

stok = {}
def bakiye(kod):
    if kod not in stok: stok[kod] = stok_guncel_bakiyeleri(c, [kod], '2099-12-31').get(kod, 0.0)
    return stok[kod]
def ihtiyac(kod, mik, eksik, d=0):
    for gk, gm in girdiler(kod)[0].items():
        lazim = gm * mik; kullan = min(max(bakiye(gk), 0.0), lazim)
        stok[gk] = bakiye(gk) - kullan; kalan = lazim - kullan
        if kalan > 1e-9:
            if gk in receteli and d < 4 and girdiler(gk)[0]: ihtiyac(gk, kalan, eksik, d + 1)
            else: eksik[gk] += kalan

# açık emirlerin girdileri stoktan önce rezerve edilir
for kod, lst in acik_emir.items():
    if kod in receteli:
        for e in lst: ihtiyac(kod, e[3], defaultdict(float))

print(f'Açık satış siparişleri (>= {BAS}, DEVAM EDİYOR): {sum(len(v) for v in talep.values())} satır, {len(urunler)} ürün\n')
sonuc = []
for kod in sorted(urunler, key=lambda k: min(t[1][-4:] + t[1][3:5] + t[1][:2] for t in talep[k])):
    acik_top = sum(t[4] for t in talep[kod]); b = bak.get(kod, 0.0)
    emir_top = sum(e[3] for e in acik_emir.get(kod, []))
    net = acik_top - max(b, 0.0) - emir_top
    print(f'■ {kod}  {ad[kod][:50]}')
    for no, tar, unv, mik, acik in talep[kod]:
        print(f'    #{no} {tar} {unv:<28} sipariş {mik:g}  açık {acik:g}')
    for e in acik_emir.get(kod, []): print(f'    açık emir {e[0]} (durum {e[1]}, {e[2]}) ×{e[3]:g}  {e[4]}')
    print(f'    bakiye {b:g} | açık sipariş {acik_top:g} | açık emir {emir_top:g} | NET İHTİYAÇ {max(net,0):g}')
    if net > 1e-9:
        if kod in receteli:
            eksik = defaultdict(float); ihtiyac(kod, net, eksik)
            ik = ' ⚠ reçetede tekrarlı satır (iki kat?)' if girdiler(kod)[1] else ''
            ops = {k: v for k, v in eksik.items() if ':' in k}; eksik = {k: v for k, v in eksik.items() if ':' not in k}
            if ops: print(f'    operasyon (fason/hizmet alımı): ' + ', '.join(f'{k} {v:g}' for k, v in sorted(ops.items())))
            if eksik: print(f'    → EMİR AÇILABİLİR, malzeme EKSİK ({len(eksik)}):{ik} ' + ', '.join(f'{k} {v:g}' for k, v in sorted(eksik.items())))
            else: print(f'    → EMİR AÇILABİLİR, malzeme TAMAM{ik}')
            sonuc.append((kod, net, len(eksik)))
        else:
            cur.execute("SELECT COUNT(*) FROM StokKarti WHERE Aktif=1 AND Kodu LIKE ? AND Kodu NOT LIKE ?", kod + ':%', kod + ':%:%')
            if cur.fetchone()[0]: print('    → REÇETE YOK, :XX operasyon kartları var (emir operasyonlarla açılabilir)'); sonuc.append((kod, net, -1))
            else: print('    → REÇETE YOK (emir açılamaz / ticari mal olabilir)'); sonuc.append((kod, net, None))
    print()
print('ÖZET — net üretim ihtiyacı olanlar:')
for kod, net, ek in sonuc:
    print(f'  {kod:<22} ×{net:g}  ' + ('reçete yok' if ek is None else 'operasyon kartlarıyla' if ek == -1 else ('malzeme tamam' if ek == 0 else f'{ek} kalem eksik')))
