"""Açık bir emrin kapanmamış hatlarından belirtilen stok kodlu girdi satırlarını siler (mükerrer girdi temizliği).
Kullanım: python mukerrer_girdi_sil.py <emir kodu> <stok kodu> [<stok kodu> ...] [--commit]   (--commit yoksa rollback = deneme)
Silinen satırlar mukerrer_girdi_yedek_<tarih>.json'a yazılır. Hat kapanmışsa ya da girdiye bağlı kayıt varsa satır silinmez."""
import sys, io, json
from datetime import datetime
from decimal import Decimal
sys.path.insert(0, r'C:\yeni-erp')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from config import DB_DEFAULTS
from db.baglanti import get_connection

COMMIT = '--commit' in sys.argv
args = [a for a in sys.argv[1:] if a != '--commit']
EMIR, KODLAR = args[0], args[1:]
c = get_connection(**DB_DEFAULTS); c.autocommit = False; cur = c.cursor()
cur.execute("SELECT Id, DurumId FROM UretimEmri WHERE Kodu=?", EMIR); ue = cur.fetchone()
if not ue: sys.exit(f'emir yok: {EMIR}')
print('emir', EMIR, 'Id', ue[0], 'DurumId', ue[1])
if ue[1] != 3: sys.exit('emir açık (3) değil, durduruldu')
cur.execute(f"""SELECT g.Id, hk.Kodu, sk.Kodu, LEFT(sk.Adi,40), g.TalepMiktar, g.Tipi, h.Id,
   (SELECT COUNT(*) FROM UretimEmriHatPlaniStokHareketleri x WHERE x.UretimEmriHatPlaniId=h.Id)
 FROM UretimEmriHatPlaniGirdi g JOIN UretimEmriHatPlani h ON h.Id=g.UretimEmriHatPlaniId
 JOIN StokKarti hk ON hk.Id=h.KartId JOIN StokKarti sk ON sk.Id=g.KartId
 WHERE h.UretimEmriId=? AND g.Tipi<>2 AND sk.Kodu IN ({','.join('?'*len(KODLAR))})""", ue[0], *KODLAR)
rows = cur.fetchall()
REF = [('UretimEmriHatPlaniDepoCikis', 'UretimEmriHatPlaniGirdiId'), ('UretimEmriGirdiStokHareketi', 'UretimEmriGirdiId'),
       ('StokHareketDetay', 'DepolarArasiTransferUretimGirdiId'), ('DepoTransferTalepDetay', 'UretimEmriGirdiId')]
cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='UretimEmriHatPlaniGirdiTeslimDetayi' AND COLUMN_NAME LIKE '%Girdi%Id'")
tc = cur.fetchone()
if tc: REF.append(('UretimEmriHatPlaniGirdiTeslimDetayi', tc[0]))
bulunan = {r[2] for r in rows}
for k in KODLAR:
    if k not in bulunan: print('UYARI: emirde girdi olarak yok:', k)
yedek = []
for gid, hk, kod, ad, t, tip, hid, hhar in rows:
    bag = [tbl for tbl, col in REF if (cur.execute(f"SELECT COUNT(*) FROM [{tbl}] WHERE [{col}]=?", gid) or True) and cur.fetchone()[0]]
    if hhar or bag:
        print(f'ATLANDI {kod} (hat {hk}) hat hareketi={hhar} bağlı={bag}'); continue
    cur.execute("SELECT * FROM UretimEmriHatPlaniGirdi WHERE Id=?", gid); cols = [d[0] for d in cur.description]; r = cur.fetchone()
    yedek.append({k: (str(v) if v is not None and not isinstance(v, (int, float, str, bool)) else v) for k, v in zip(cols, r)})
    cur.execute("DELETE FROM UretimEmriHatPlaniGirdi WHERE Id=?", gid)
    print(f'silindi: girdi Id {gid}  hat {hk}  {kod} {ad}  miktar {float(t or 0):g}')
print('toplam silinen:', len(yedek))
if COMMIT:
    c.commit()
    fn = rf'C:\yeni-erp\mukerrer_girdi_yedek_{datetime.now():%Y%m%d_%H%M%S}.json'
    json.dump(yedek, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('COMMIT edildi. Yedek:', fn)
else: c.rollback(); print('ROLLBACK (deneme)')
