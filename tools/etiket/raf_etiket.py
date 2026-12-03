"""Raf / konum etiketi: A1, A2 … B1, B2 … şeklinde sıralı etiket basar (Zebra ZD220t, ZPL).

ERP'ye hiç bağlanmaz. Solda QR (içerik = etiket metni), sağda büyük kalın yazı.

Örnekler:
  python tools\\etiket\\raf_etiket.py --harf A-C --sayi 1-10                (yalnız ZPL üret, basmaz)
  python tools\\etiket\\raf_etiket.py --harf A-C --sayi 1-10 --usb           (Zebra'ya bas)
  python tools\\etiket\\raf_etiket.py --harf A,D --sayi 1-5 --kopya 2 --usb   (A1-A5, D1-D5, her biri 2 adet)
  python tools\\etiket\\raf_etiket.py --liste A1,A7,B12 --usb               (tek tek seçilmiş etiketler)
"""
from __future__ import annotations

import argparse
import os
import sys

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if KOK not in sys.path:
    sys.path.insert(0, KOK)

from barkod.etiket import _zpl_kacis, usb_yazici_bul, usb_yaziciya_gonder, yaziciya_gonder  # noqa: E402


def harfleri_coz(metin: str) -> list[str]:
    """'A-C' → [A,B,C]; 'A,D,F' → [A,D,F]; 'A-C,F' karışık da olur."""
    out: list[str] = []
    for parca in metin.upper().replace(' ', '').split(','):
        if '-' in parca:
            a, b = parca.split('-', 1)
            out += [chr(c) for c in range(ord(a), ord(b) + 1)]
        elif parca:
            out.append(parca)
    return out


def sayilari_coz(metin: str) -> list[int]:
    """'1-10' → 1..10; '1,3,5' de olur."""
    out: list[int] = []
    for parca in metin.replace(' ', '').split(','):
        if '-' in parca:
            a, b = parca.split('-', 1)
            out += list(range(int(a), int(b) + 1))
        elif parca:
            out.append(int(parca))
    return out


def zpl_raf(metin: str, gen_mm: float, yuk_mm: float, dpi: int, qr: bool, kopya: int) -> str:
    dpm = dpi / 25.4
    W, H = round(gen_mm * dpm), round(yuk_mm * dpm)
    m = round(1.5 * dpm)
    p = ['^XA', '^CI28', f'^PW{W}', f'^LL{H}', '^LH0,0']
    x0 = m
    if qr:
        mag = max(2, min(10, (H - 2 * m) // 23))   # QR sürüm 1 = 21 modül (+ kenar)
        kenar = 21 * mag
        p.append(f'^FO{m},{(H - kenar) // 2}^BQN,2,{mag}^FDMA,{_zpl_kacis(metin)}^FS')
        x0 = m + kenar + round(2 * dpm)
    gen = W - x0 - m
    h = min(H - 2 * m, int(gen / (max(1, len(metin)) * 0.62)))   # yazıyı alana sığdır
    p.append(f'^FO{x0},{(H - h) // 2}^A0N,{h},{h}^FB{gen},1,0,C,0^FH\\^FD{_zpl_kacis(metin)}^FS')
    if kopya > 1:
        p.append(f'^PQ{kopya},0,1,Y')
    p.append('^XZ')
    return '\n'.join(p)


def main() -> None:
    ap = argparse.ArgumentParser(description='Raf/konum etiketi (A1, A2 … B1 …)')
    ap.add_argument('--harf', default='A', help="harfler: 'A-C' veya 'A,D,F'")
    ap.add_argument('--sayi', default='1-10', help="numaralar: '1-10' veya '1,3,5'")
    ap.add_argument('--liste', help="harf/sayı yerine doğrudan liste: 'A1,A7,B12'")
    ap.add_argument('--ayrac', default='', help="harf ile sayı arası, örn '-' → A-1")
    ap.add_argument('--hane', type=int, default=0, help='sayıyı sıfırla doldur, örn 2 → A01')
    ap.add_argument('--kopya', type=int, default=1, help='her etiketten kaç adet')
    ap.add_argument('--olcu', default='70x30', help='etiket ölçüsü mm (varsayılan 70x30)')
    ap.add_argument('--dpi', type=int, default=203, choices=[203, 300])
    ap.add_argument('--qr-yok', action='store_true', help='QR basma, yalnız yazı')
    ap.add_argument('--usb', nargs='?', const='', default=None,
                    help='USB Zebra\'ya bas (ad verilmezse otomatik bulunur)')
    ap.add_argument('--yazici', help='Zebra IP adresi (ağ üzerinden)')
    ap.add_argument('--cikti', default=os.path.join(os.path.dirname(__file__), 'cikti'))
    a = ap.parse_args()

    if a.liste:
        etiketler = [s.strip().upper() for s in a.liste.split(',') if s.strip()]
    else:
        etiketler = [f'{h}{a.ayrac}{str(n).zfill(a.hane)}'
                     for h in harfleri_coz(a.harf) for n in sayilari_coz(a.sayi)]
    if not etiketler:
        raise SystemExit('Etiket listesi boş.')

    gen, yuk = (float(x) for x in a.olcu.lower().split('x'))
    zpl = '\n'.join(zpl_raf(e, gen, yuk, a.dpi, not a.qr_yok, max(1, a.kopya)) for e in etiketler)

    os.makedirs(a.cikti, exist_ok=True)
    yol = os.path.join(a.cikti, 'raf_etiket.zpl')
    with open(yol, 'w', encoding='utf-8') as f:
        f.write(zpl)
    toplam = len(etiketler) * max(1, a.kopya)
    print(f'{len(etiketler)} etiket ({toplam} adet): {etiketler[0]} … {etiketler[-1]}')
    print(f'ZPL: {yol}')

    if a.usb is not None:
        yazici = usb_yazici_bul(a.usb or None)
        usb_yaziciya_gonder(yazici, zpl)
        print(f'Gönderildi → {yazici}')
    elif a.yazici:
        yaziciya_gonder(a.yazici, zpl)
        print(f'Gönderildi → {a.yazici}')
    else:
        print('Yazdırılmadı (önizleme). Basmak için --usb ekleyin. '
              'Görsel kontrol: ZPL içeriğini labelary.com/viewer.html\'e yapıştırabilirsiniz.')


if __name__ == '__main__':
    main()
