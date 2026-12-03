# CEO ERP Araçları

**GitHub:** https://github.com/savasadiguzel-hash/ceo-erp-arac  
**Dağıtım:** `dist/CEO-ERP-Araclar.exe` · `dist/CEO-ERP-Kurulum.exe` (Inno Setup)  
**Son güncelleme:** 2026-09-17 (Mamül Ağacı — toplu reçete bağlama)

---

## Sekmeler

| Sekme | Ne yapar |
|---|---|
| Mamül Ağacı | Alış belgeli, reçeteye bağlı olmayan stok ve masraf kartlarını tespit eder; mevcut mamül reçetesine bağlar |
| Maliyet | LIFO / FIFO / Ağırlıklı Ortalama maliyet raporu (Excel); ayrıca ERP'ye işlenmemiş taslak mamül ağaçlarını Excel'den okuyup maliyetlendirme |
| SW Kodlama | SolidWorks montaj → AI sınıflandırma → GEM/YMB kodu |
| Stok Kartı Aktar | SW sonrası CEO ERP'ye otomatik stok kartı açar |
| Satış Faturaları | Tarih aralığına göre satış fatura/irsaliye listesi + Excel |
| Üretim Eksik Stok | "Devam Ediyor" emirlerinde hat planı malzemeleri için eksik stok raporu |
| Fatura Eşleştir | Gelen e-fatura kalemlerini stok kartlarıyla bulanık eşleştirme; satınalma notu üretir |
| Reçete Sorgula | Stok kodunu hangi mamül ağaçlarında bileşen olarak kullandığını bulur (BFS) |
| Stok Hazırlık | BOM ağacı oluşturma / yükleme / düzenleme + CEO ERP'ye yazma |
| İş Emri Formu | Tüm durumlardaki üretim emirlerini listeler; checkbox seçim + toplu PDF çıktısı; boş doldurulabilir Excel formu (A4) |

---

## Mamül Ağacı Sekmesi

**Tarama — Kesişim Kümesi:** Seçilen dönemde alış faturası veya henüz faturalaşmamış alış irsaliyesi bulunan, reçeteye bağlı olmayan **stok ve masraf kartlarını** bulur. Stok ve masraf aynı kodu taşısa bile ayrı aday olarak tutulur. Masrafın fiziksel stok bakiyesi olmadığından Güncel Miktar alanı boş kalır.

**Fiyat yöntemi:** FIFO / LIFO / Ağırlıklı Ortalama — tarama başlamadan seçilir.

**Excel çıktısı — 2 sayfa:**
- `Kesişim Kümesi` — kart bazında özet (11 sütun: Kart Türü / Kart Kodu / Kart Adı / Kart Adı-2 / Birim / Güncel Miktar / Fatura Sayısı / Birim Fiyat / İlk Fatura / Son Fatura / Tedarikçi)
- `Fatura Detayları` — her alış belgesi satırı ayrı (10 sütun, ilk sütun Kart Türü)

**Kritik filtreler:**
- Stok: `StokKarti` ve `shd.Turu = 1`; mevcut `UretimReceteHatPlani`, `UretimReceteHatPlaniGirdi` ve `UrunAgaciDetay` bağlantıları elenir.
- Masraf: `StokMasrafKarti` ve `shd.Turu = 3`; `UretimReceteHatPlaniGirdi.Tipi = 2` bağlantıları elenir. Bu sayede stok ve masraf kartlarının aynı sayısal Id değerleri karışmaz.
- Alış belgesi: `IslemKodu = 1` veya `IslemKodu = 5 AND FaturaId IS NULL`; pozitif miktar ve birim fiyat aranır.

**Bilinen sorun:** Bazı `sk.Adi` değerleri sonda `\n\n` içerir; `kesisim_excel_kaydet` `.strip()` uygular.

**Eşleştirme sayfası:** Tüm tarama sonuçları tek tabloda gösterilir. "Güncel Stok" sütunu tarama sırasında CEO ERP'den hesaplanan stok bakiyesini gösterir; masraf kartında fiziksel stok bulunmadığından boş gösterilir. Başlıklara tıklayarak artan/azalan sıralama yapılır; güncel stok, fatura sayısı, birim fiyat ve reçete miktarı sayısal sıralanır. Kod, ad ve tedarikçiye göre arama; stok/masraf ve bekleyen/bağlanan filtreleri; görünen bekleyenleri topluca seçme vardır. Kartlar fareyle tek tek veya birlikte işaretlenir; klavyede ok tuşlarıyla satıra gelip Boşluk tuşuyla işaret açılıp kapatılır. Reçete miktarı her satırda ayrı düzenlenir (varsayılan 1). Sağ tarafta mamül ve mevcut reçete grubu seçilir. Varsayılan görünüm yalnızca bekleyenleri gösterir: başarılı kayıttan hemen sonra bağlanan stok/masraf satırları işlem listesinden düşer ve tekrar seçilemez. "Bağlananlar" veya "Tüm durumlar" filtresiyle kayıtlar kontrol edilebilir. Rapor istendiği anda tüm tarama sonuçlarını, bağlanan ve bekleyen durumlarıyla birlikte gösterir. Mamul listesi `db/sorgular.py::mamul_agaci_listesi()`'nden gelir — bu fonksiyon 2026-09-14'te düzeltildi (çok-hatlı montaj reçeteli ürünler eskiden listeden düşüyordu, bkz. "Satılıp Üretilmemiş Ürünler Raporu" bölümü).

**Eşleştirme listesi Excel çıktısı:** "Listeyi Excel'e Aktar" düğmesi iki sayfalı `.xlsx` oluşturur. `Görünen Liste` etkin arama, tür/durum filtresi ve başlık sıralamasındaki satırları ekrandaki sırayla içerir; `Tüm Tarama` aynı oturumdaki tüm kartları içerir. Her iki sayfada seçim işareti, kart türü/kodu/adı, birim, güncel stok, fatura sayısı, birim fiyat, düzenlenmiş reçete miktarı, bağlama durumu, fatura tarihleri, tedarikçi ve varsa mamül/grup bilgileri bulunur. Yalnızca yerel dosya yazılır; CEO ERP verileri değiştirilmez.

**Bağlama düzeltmesi (2026-09-17):** `kartlari_receteye_toplu_bagla()` yeni `UretimReceteHatPlani` veya üretim emri satırı oluşturmaz; seçilen aktif reçetenin **mevcut grubuna** `UretimReceteHatPlaniGirdi` bileşenleri ekler (`Tipi=1` stok, `Tipi=2` masraf). Tek gruplu reçetede grup otomatik seçilir, çok gruplu reçetede kullanıcı seçer. Birim ilgili karttan, depo mevcut gruptan alınır. Aktif reçete ve grup ilişkisi doğrulanır; aynı kart mamül reçetesinde zaten varsa tekrar eklenmez. Toplu işlem tek transaction'dır: bir satırda hata olursa bütün seçilen satırlar geri alınır. Kayıt arka thread'de yürür; yalnızca başarılı commit sonrasında ekrandaki durumlar bağlandı olarak güncellenir. `karti_receteye_bagla()` tek kart çağrıları için aynı işlevi kullanır. 16 sütunlu Excel raporu grup, miktar ve bekleyen/bağlanan durumlarını gösterir. Tarama sonucuna dönmek kaydedilmiş bağlantıları geri almaz.

**Canlı doğrulama:** 01.01.2026–17.09.2026 taramasında 534 stok alış satırı / 463 aday stok, 1.354 masraf alış satırı / 313 aday masraf bulundu. Eski kod `GMP-200-240921` → `GMP-101-230008` denemesinde yalnızca hat planına satır ekliyor, gerçek reçete girdisi oluşturmuyordu. Yeni kod `0010541600500011` stokunu aynı mamül reçetesine 2,5 METRE olarak gerçek girdi tablosuna ekledi. Çok gruplu `GMP-101-230022` reçetesinde stok girdisi seçilen grupta ve reçete okuyucusunda göründü. `079` masraf kartı aynı reçeteye `Tipi=2` olarak eklendi ve reçete okuyucusunda Masraf düğümü olarak göründü. Bütün denemeler transaction içinde geri alındı; kalıcı deneme kaydı bırakılmadı.

**Toplu bağlama doğrulaması (2026-09-17):** `GMP-101-230022` reçetesinin `110238` grubuna `0010541600500011` stok ve `079` masraf kartları tek transaction içinde farklı miktarlarla eklendi; tür ve miktarlar sorguyla doğrulandı. Commit kapatılarak deneme sonunda rollback yapıldı. İkinci kart geçersiz olduğunda ilk kartın eklemesi de geri alındı. 776 satırlık tablo ve çoklu seçim arayüz testi ile `main.py` açılış testi başarılı oldu. Deneme kayıtları kalıcı bırakılmadı.

---

## Maliyet Sekmesi

- Bağlan → DB bağlantısı arka thread'de kurulur, pencere donmaz
- **Fiyat kaynağı:** `IslemKodu IN (1, 5)` — alış faturası + alış irsaliyesi
- **Performans:** `stok_fiyatlari_toplu()` ile N bileşen için tek SQL sorgusu
- **Çok seviyeli BOM:** alt bileşen de mamülse maliyet özyinelemeli hesaplanır; döngü korumalı (`_visiting` frozenset)
- **Stok Miktarı sütunu (en sağ):** Excel çıktısında son sütun. `stok_guncel_bakiyeleri()` ile **rapor bitiş tarihi** itibarıyla hesaplanır (Üretim Eksik Stok'taki bakiye formülünün aynısı — tarih parametreli). MAMÜL satırında mamülün kendi stoğu, BİLEŞEN satırında bileşenin stoğu gelir; MASRAF / İşçilik / Toplam satırları boş bırakılır (masrafın fiziksel stoğu yoktur).

### Masraf / Operasyon Kartları (StokMasrafKarti — reçetede Tipi=2)

Reçetedeki masraf bileşenleri (FREZE, KAPLAMA, TORNA vb. `:XX` kodları) `bom_listesi()` içinde ayrı sorguyla `tip="masraf"` olarak eklenir; maliyetleri **`masraf_birim_maliyet()`** ile hesaplanır. İki kritik kural:

1. **Turu filtresi YOK.** Masraf faturaları stoktan farklı olarak `Turu=3` kullanır (stok `Turu=1`). Bu yüzden `masraf_fiyat_gecmisi()` sorgusunda `Turu` filtrelenmez — aksi hâlde masraf faturalarının %99'u elenir, maliyet sıfır çıkar.
2. **StokKarti fallback.** Operasyon maliyeti çoğunlukla aynı `:XX` kodun **StokKarti** tarafına işlenir. `masraf_birim_maliyet()` önce masrafa bakar, fatura yoksa aynı kodu StokKarti'de arar (seçilen FIFO/LIFO/WA korunur). Bileşen mükerrer sayılmaz — yalnızca *fiyat kaynağı* değişir.

Metod (FIFO/LIFO/WA) hesabı tek yerde: `logic/maliyet.py::_metod_uygula()`.

**Sıfır maliyetli bileşen = veri boşluğu:** Hiç fatura/reçete/operasyon kodu olmayan parça 0 gösterir (kod hatası değil, ERP veri girişi eksiği). Örn. reçeteye kolonsuz girilen `GMP-200-24044060` (doğrusu `GMP-200-240440:60`) fatura eşleşmez.

### Excel'den Maliyet Hesapla (taslak mamül ağaçları)

CEO ERP'ye henüz işlenmemiş (reçetesi yüklenmemiş) taslak mamül ağaçlarını Excel'den okuyup aynı 13 sütunlu rapor formatıyla maliyetlendiren buton. "Bağlan ve Mamülleri Yükle" ile DB bağlantısı kurulduktan sonra kullanılabilir (fiyat sorguları için gerekli); mevcut tarih aralığı/yöntem alanları paylaşılır, ayrıca tek bir işçilik tutarı sorulur.

- **Okuyucu:** `logic/mamul_agaci_excel_oku.py::excel_dosyasindan_bom_oku()` — Excel'i `db.sorgular.bom_listesi()` ile **aynı şekildeki** bir `bom` dict'ine çevirir, böylece `mamul_maliyet_hesapla()` değişmeden çalışır.
- **Format tespiti başlık adına göre** (pozisyona göre değil): "Miktar" sütunu bulunursa gerçek adetlerle düz/hiyerarşik liste; "Tip" + "Seviye" sütunları da varsa çok seviyeli ağaç (Mamül/Yarımamül/Reçete düğümleri özyinelemeli). Sadece "Stok Kodu" varsa (gerçek ADLASMKE şekli, miktar bilgisi yok) tüm adetler 1 varsayılır. Hiçbir başlık tanınmazsa Stok Hazırlık'ın pozisyonel tespiti (Seviye-Tip / girintili Tip / düz kod-ad) tekrarlanır.
- **Kategori başlığı satırları** (kod dolu, miktar boş — ör. "ELEKTRONİK") otomatik atlanır.
- **Aynı kod birden fazla kez geçerse** (düzleştirilmiş listede farklı alt-montajlardan gelen aynı parça) miktarlar **toplanır** — ilk değeri kullanıp atlamak yanlış (düşük) maliyete yol açar.
- **Miktar "20M"/"100M" gibi birim ekli metinse** baştaki sayısal kısım alınır (uyarı olarak raporun sonuna eklenir).
- **Stok/masraf ayrımı bilinmiyorsa** (Tip sütunu yoksa ya da satır düz listede): `birim_maliyet_oto()` önce StokKarti fatura fiyatına bakar, bulamazsa StokMasrafKarti'ye düşer — mevcut `masraf_birim_maliyet()`'in tersi sıralı fallback'i (`logic/maliyet.py`, `tip="stok_oto"`).
- **`:XX` operasyon kodu otomatik tarama** (`db/sorgular.py::bom_operasyon_kodlarini_tamamla()`): Excel'deki her ana parça kodu için CEO ERP'de (StokKarti **veya** StokMasrafKarti) `ana_kod:XX` formatında kayıtlı bir alt kod varsa — Excel'de hiç yazılmamış olsa bile — otomatik bulunup **ana parçanın hemen altına**, miktar olarak ana parçanın miktarı kullanılarak eklenir. Rapor tipinde `"MASRAF (OTO)"` etiketiyle elle eklenmiş masraf satırlarından (`"MASRAF"`) ayırt edilir. Bulunan kodlar ayrıca rapor sonunda bilgi listesi olarak da özetlenir.
- **UI:** `ui/maliyet.py::ExcelBomMaliyetThread` — mevcut `MaliyetHesaplamaThread` ile aynı sinyal deseni (`ilerleme`/`bitti`/`hata`), aynı `_ui_kilitle`/`_ui_serbest_birak` kilidini paylaşır (iki hesaplama aynı anda çalışamaz).

### Üretim Emri Masraf Maliyetleri

Maliyet sekmesindeki **"🔧 Üretim Emri Masraflarını Doldur"** butonu, girilen
üretim emrinin `Tipi=2` masraf satırlarını önce satır bazında ön izler. Fiyat
kaynağı, üretim emri tarihine kadar olan son aktif masraf alış hareketidir
(`Turu=3`, `IslemKodu=1` veya faturalaşmamış `IslemKodu=5`). Alış irsaliyesi
faturaya dönüştüyse `FaturaId` dolu irsaliye tekrar sayılmaz.

- Önerilen toplam: `TalepMiktar × kaynak BirimFiyat`.
- Mevcut `Tutar` değeri sıfır olmayan satırlar korunur.
- Üretim emri tarihinden önce fiyatı bulunmayan satırlar değiştirilmez ve
  ön izlemede açıkça gösterilir.
- Uygulama yalnızca `UretimEmriHatPlaniGirdi.Tutar` alanına yapılır; fatura,
  irsaliye ve stok hareketleri değişmez.
- Uygulama öncesi satır değerleri `%LOCALAPPDATA%\CEO ERP Araclar\yedekler`
  altında `masraf_maliyet_yedek_*.json` dosyasına yazılır.

Veri erişimi `db/sorgular.py::uretim_emri_masraf_maliyet_onizle()` ve
`uretim_emri_masraf_maliyet_uygula()` fonksiyonlarındadır; uygulama transaction
ile çalışır. CEO ERP'de güncel üretim maliyet hareketlerinin oluşması için
aktarımı yaptıktan sonra native **İşlemler → Maliyetlendir** işlemi ayrıca
çalıştırılmalıdır.

### Proje Fiili Satınalma Karşılaştırması (Teorik BOM vs Fiili Alım)

Maliyet sekmesinde, seçilen mamül(ler)in BOM'dan hesaplanan **teorik** maliyetini, belirli bir CEO ERP proje koduna fiilen kesilmiş alış faturalarıyla (**fiili** satınalma) kalem bazında karşılaştıran ayrı bir buton: "📊 Proje Fark Raporu (Excel)".

- **Proje kodu şeması:** CEO ERP'de proje kodu **belge başlığında değil, satır bazında** tutulur — `StokHareketDetay.ProjeId` → `Proje.Id` (`Proje.ProjeKodu` / `Proje.ProjeAdi`). Aynı faturanın bazı satırları bir projeye, bazıları başka bir projeye/hiçbir projeye ait olmayabilir. Sorgu: `db/sorgular.py::proje_satinalma_hareketleri()`.
- **Kapsam:** Hem stok (`StokKarti`, `shd.Turu = 1`) hem masraf/operasyon (`StokMasrafKarti`) tarafı `UNION ALL` ile tek listede birleştirilir — CEO'nun kendi "Stok Hareketleri Raporu"ndaki "Detay İşlem Türü" (Stok/Masraf) ayrımıyla aynı.
- **Alış iadeleri:** `IslemKodu=3` CEO ERP'de alış iadesidir. Miktar ve tutar ERP'de pozitif saklansa da `proje_satinalma_hareketleri()` bunları `-ABS(...)` olarak döndürür. Böylece `proje_fiili_maliyet()` net satınalma hesabında iadeleri düşer; `Satınalma Detayı` sayfasında işlem türü `Alış İadesi` ve miktar/tutar negatif görünür.
- **Sabit Kıymet HARİÇ:** `StokHareketDetay.SabitKiymetId` ile işaretli demirbaş/ekipman alımları bu rapora dahil edilmez (BOM'a girmeyen kalemler, kasıtlı dışlama).
- **⚠ Faturalaşan irsaliye — mükerrer sayım düzeltmesi:** Bir irsaliye (`IslemKodu=5`) sonradan faturaya dönüştüğünde CEO ERP `StokHareket.FaturaId` alanını doldurur; hem irsaliye hem faturası ayrı satır olarak durur. Sadece `IslemKodu=1` (Alış Faturası) VE `FaturaId`'si BOŞ olan `IslemKodu=5` (henüz faturalaşmamış irsaliye) satırları toplanır — aksi hâlde aynı alım iki kez sayılır. Aynı desen (2026-09-14) `stok_fiyat_gecmisi()`, `masraf_fiyat_gecmisi()`, `stok_fiyatlari_toplu()`, `recetesiz_stok_hareketleri()`, `recetesiz_masraf_hareketleri()`, `son_alis_fiyati_toplu()` ve satış tarafında `satis_faturalari()` (`IslemKodu = 2 OR (IslemKodu = 6 AND FaturaId IS NULL)`) fonksiyonlarına da uygulandı.
- **Doğrulama:** ADLAS-MKE projesi için CEO ERP'nin kendi "Stok Hareketleri Raporu" Excel çıktısıyla satır satır karşılaştırıldı — düzeltme sonrası **Stok: 542 satır / 4.475.809,98 ₺** ve **Masraf: 128 satır / 588.592,95 ₺** birebir eşleşti (toplam 5.064.402,93 ₺).
- **Fark hesaplama:** `logic/maliyet.py::proje_fiili_maliyet()` satırları `bil_kod` bazında gruplar; `proje_fark_raporu()` bunu teorik BOM satırlarıyla (`bil_kod` birleşimi/union) eşleştirip miktar/tutar farkını ve durumu (`"Sadece Satınalmada"` / `"Sadece BOM'da"` / `"Miktar Farkı"` / `"Eşleşiyor"`) üretir.
- **1 birim üretim varsayımı:** Uygulamanın geri kalanındaki BOM hesaplama mantığıyla tutarlı — her seçili mamül için 1 adet üretim varsayılır, adet çarpanı yoktur.
- **Excel çıktısı** (`logic/excel.py::_proje_fark_workbook_yaz()`, ortak) 3 sayfa (+ uyarı varsa 4.): **Özet** (proje kodu, dönem, teorik/fiili toplam, fark ₺ ve %), **Fark Detayı** (kod bazında karşılaştırma, durum renk kodlu), **Satınalma Detayı** (ham fatura satırları — belge no, tarih, tedarikçi), **Uyarılar** (opsiyonel).
- **UI:** `ui/maliyet.py::ProjeFarkThread` — mevcut thread deseniyle aynı (`ilerleme`/`bitti`/`hata`), `_ui_kilitle`/`_ui_serbest_birak` kilidini paylaşır.
- **İkinci varyant — Excel taslak BOM ile:** "📄 Excel BOM ile Fark Raporu" butonu, "Excel'den Maliyet Hesapla" ile aynı mantıkla (`excel_dosyasindan_bom_oku()` + `bom_operasyon_kodlarini_tamamla()`) CEO ERP'ye **henüz işlenmemiş** bir taslak mamül ağacını okuyup aynı proje koduyla karşılaştırır. Fonksiyon: `logic/excel.py::proje_fark_excel_bom_kaydet()` (`ui/maliyet.py::ProjeFarkExcelBomThread`). İşçilik **sorulmaz** (satınalma tarafının işçilik kalemi yok). Uçtan uca doğrulandı: sentetik tek satırlık taslak + "ADLAS-MKE" ile fiili taraf, ERP-BOM varyantıyla birebir aynı toplamı (5.064.402,93 ₺) verdi — iki fonksiyon aynı `_proje_fark_workbook_yaz()` yardımcısını paylaştığı için beklenen davranış.
- **⚠ Proje kodu serbest metin — yazım hatası riski ve otomatik tamamlama:** Proje kodu kutusu serbest metindir; gerçek `Proje.ProjeKodu` değeriyle birebir uyuşmazsa (ör. kullanıcı "ADLAS MKE" yazdı, gerçek kod tire ile "ADLAS-MKE") sorgu **sessizce 0 satır** döner ve rapor yanıltıcı biçimde "%100 fark, hiç satınalma yok" gösterir — bu canlı kullanımda bizzat yaşandı. İki katmanlı önlem: (1) "Bağlan ve Mamülleri Yükle" sonrası `proje_kodlari_listele()` ile CEO ERP'deki tüm gerçek proje kodları çekilip proje kodu kutusuna `QCompleter` (case-insensitive, `MatchContains`) olarak bağlanır; (2) `fiili` toplam tam 0 çıkarsa sonuç mesajına açık bir uyarı eklenir.

### LRF 6001 Maliyet Çalışması (`tools/lrf6001_maliyet/`, 2026-10-30)

CEO ERP'de reçetesi olmayan **LRF 6001 (Lazer Mesafe Ölçer)** ürününün malzeme maliyeti, kullanıcının `LRF 6001 ÜRÜN BOM.xlsx` dosyasından **son alış fiyatı + kur farkı** ile hesaplandı. Standalone script seti (UI'da buton yok); yalnızca okuma yapar.

- **`bom_oku.py`** — Excel'i okur: "Urun BOM" sayfası (bölüm başlıkları ELEKTRONİK / AKSESUAR / KABLAJ / MEKANİK / OPTİK, kod önceliği KONFİGÜRASYON NO → ESKİ KOD, `(revizyon olacak)` eki atılır) + 6 elektronik kart sayfası (`Comment`=MPN, `Quantity`).
- **`maliyet_hesapla.py`** — her kalem için ERP'deki **en son** alış (`IslemKodu=1` veya faturalaşmamış `5`, tarih sınırı yok; stok `Turu=1` + masraf kartı). Kur farkı:
  - USD/EUR faturalı satır: `StokHareketDetay.DovizBirimFiyati × bugünkü kur` (EUR faturada EUR kuru — USD'ye çevirmek yanlış olurdu)
  - TL faturalı satır: `TL ÷ alış günü USD × bugünkü USD`
  - Kur kaynağı: `GunlukKur.Kur1` (döviz alış), `DovizBirimId` USD `93F5D195-…`, EUR `6F454FBD-…`; tarihte kayıt yoksa öncesindeki son kayıt. ⚠ Tarih parametresi **datetime nesnesi** olarak geçilmeli — `'2021-02-12'` string'i Türkçe locale'de YYYY-DD-MM okunuyor. ⚠ Tabloda ileri tarihli (2026-12-31) hatalı bir USD satırı var; sorgu `Tarih <= bugün` ile süzer.
  - Mekanik parçalar: maliyet = parçanın `:XX` operasyon kodlarının (StokKarti veya StokMasrafKarti) son alışlarının toplamı (+ varsa parçanın kendi alışı).
  - Elektronik kartlar: Excel kart sayfaları esas; ERP'deki LRF 6001 kart reçetelerinden (`GMP-300-230015…019`) yalnızca çıplak PCB (`GMP-301-23002x`) eklenir. Excel'deki kart kodları (`GMP-300-230007…012`) ERP'de YOK.
  - `ESLESME` sözlüğü: Excel kodu → ERP kodu (ör. `NOPTEL LRF 221` → `OEM-LRF-NP`, `MICROOLED MDP05A` → `MDP05APRMRO`, kısaltılmış MPN'ler).
  - Çıktı: 4 sayfalı rapor (Özet / Fiyatı Olmayanlar / Detay / Kontrol Edilecekler) + `<çıktı>.json` (satır bazında hesap).
- **`bom_fiyat_isle.py`** — orijinal BOM'un **kopyasına** fiyatları kodların karşısına yazar (ana sayfa J–S, kart sayfaları E–N; kart toplamı formülle ana sayfaya bağlı; toplamlar formül). Orijinal dosyaya dokunmaz.
- **`fiyatsiz.py`** — fiyatı bulunamayan (0 ₺) kalemler sayfası, neden + yapılacak iş.

**Sonuç (30.10.2026, USD 49,6997 / EUR 55,4243):** alış günü 52.707,09 ₺ → güncel kur **93.028,62 ₺ (1.871,81 $)**, BC300 çanta (`GMP-110-230004`, kullanıcı bilgisi) dahil. 20 kalem fiyatsız (MTi-3 IMU, pil kartı PCB, 18 mekanik). Dahil değil: işçilik, SMT dizgi, montaj, test, tripod/omuz çantası/boyun askısı.

**Açık konu:** OEM modül `OEM-LRF-NP` son alışı 24.10.2025 NPT12167 (LRF 6002 projesi) 263,92 EUR/adet — 2021'de 2.311 EUR idi. Teknik resimdeki modül **QS42753BE**, ERP kartı adında QS42526AE yazıyor; QS42753BE ERP'de hiç geçmiyor. Fatura doğrulanmadan sonuç kesin değil (2021 fiyatıyla toplam ≈ 203.000 ₺).

---

## Satış Faturaları Sekmesi

- `IslemKodu = 2 OR (IslemKodu = 6 AND FaturaId IS NULL)` — satış faturası + henüz faturalaşmamış irsaliye; `shd.Turu = 1`
- 9 kolonlu tablo + anlık arama (müşteri, stok kodu, belge no)
- Excel çıktısı: biçimlendirilmiş xlsx, son satırda toplam tutar
- **Filtre:** `shd.Miktar > 0` — miktarsız satırlar hariç; `BirimFiyat = 0` olan (ücretsiz) kalemler dahil edilir
- **⚠ Faturalaşan irsaliye — mükerrer sayım düzeltmesi (2026-09-14):** Bir satış irsaliyesi (`IslemKodu=6`) sonradan faturaya dönüştüğünde CEO ERP `StokHareket.FaturaId` alanını doldurur; hem irsaliye hem faturası ayrı satır olarak durur. Eskiden sorgu `IslemKodu IN (2, 6)` deseniyle ikisini birden sayıyordu — aynı satış iki kez raporlanıyordu. `proje_satinalma_hareketleri()`'ndeki alış tarafı düzeltmesinin satış aynası uygulandı (bkz. `db/sorgular.py::satis_faturalari()`).

### Birim ana verisi ve geçmiş birim hataları

CEO ERP'nin birim sözlüğü şirket veritabanında değil, ortak `CeoCommon.dbo.StokBirim` tablosunda tutulur. `StokKarti.StokBirim`, `StokHareketDetay.StokBirimId`, `UretimReceteHatPlaniGirdi.BirimId` ve `UretimEmriHatPlaniGirdi.StokBirim` alanları bu sözlükteki GUID'lere bağlanır. Raporlar ortak tabloyu kullanmalı; şirket DB'sinde bulunmayan `StokBirim` tablosu nedeniyle bilinmeyen GUID'leri `ADET` göstermek hatalıdır.

2026-09-15 incelemesinde kullanıcı tarafından verilen Kardağ ve Tek-El belgelerinin canlı kayıtları doğrulandı: `HMGMKBL0040` hareketi `METRE`, `HMALMÇBK114` ve `HMALMDRT003` hareketleri `KG` birim GUID'leriyle kayıtlıdır. Bu üç satır için mevcut hareket miktarı fiziksel birimle uyumludur; önceki rapordaki `ADET` etiketi veri tabanından değil, uygulamanın yanlış fallback'inden kaynaklanmıştır.

Geçmişte ADET GUID'iyle kesirli miktar girilmiş 21 alış/alış irsaliyesi satırı tespit edilmiştir. Bu kayıtlar otomatik olarak başka birime çevrilmemelidir: hedef birim fatura/irsaliye, stok kartı, reçete ve üretim hareketleri birlikte incelenerek belirlenmeli; miktarın fiziksel birim mi yoksa dönüşüm sonrası değer mi olduğu doğrulanmalıdır. Vergi belgesi ve muhasebe kayıtları için düzeltme CEO ERP'nin resmi iade/düzeltme akışıyla yapılmalı, doğrudan SQL güncellemesi son seçenek olarak transaction ve ön izleme ile ele alınmalıdır.

**Bu olay için önerilen düzeltme sırası:**

1. Önce `CeoCommon.dbo.StokBirim` üzerinden denetim raporu alınır; her satırda kart birimi, reçete birimi, üretim emri birimi, belge birimi ve miktar birlikte gösterilir. ADET ile KG/METRE farkı otomatik aday olarak işaretlenir, ancak hedef birim insan onayı olmadan yazılmaz.
2. Bu incelemede aktif reçetelerde kart birimi ile reçete satırı birimi arasında **50 uyumsuzluk** bulundu: **29 KG**, **21 METRE** satırı reçetede ADET kayıtlı. `GMP-101-230134` ve `GMP-101-230136` altındaki alüminyum ve kablo satırları bu kümededir. Reçete satırlarının `BirimId` değeri, miktarlar fiziksel temel birimde tutuluyorsa kartın doğru birim GUID'iyle eşleştirilmelidir.
3. Üretim emri oluşturulurken reçete birimi emre kopyalandığı için mevcut emirler ayrıca kontrol edilir. Canlı kontrolde `ŞİRKET.1092026-2` emrinde 5 KG ve 2 METRE satırının `StokBirim` alanı ADET, `TalepMiktari` ise sırasıyla 15,49 KG ve 2 METRE karşılığıdır. Bu emir için resmi CEO ERP ekranından birimlerin yenilenmesi veya emrin doğru reçeteden yeniden oluşturulması gerekir; yalnız reçeteyi düzeltmek mevcut emir satırını geriye dönük değiştirmeyebilir.
4. Fatura/irsaliye hareketi ile kart birimi de yanlışsa ilgili belge CEO ERP'nin resmi iade/düzeltme akışıyla düzeltilir. İncelenen Kardağ ve Tek-El belgelerinde hareket birimleri zaten doğru olduğundan bu iki belge için hareket miktarı değiştirilmemelidir.
5. Düzeltme sonrasında aynı denetim tekrar çalıştırılır; açık üretim emri ihtiyaçları, stok bakiyeleri, malzeme düşümleri ve maliyet raporları karşılaştırılır. Doğrudan SQL yazımı uygulanmaz; zorunlu kalırsa önce yalnızca ön izleme çıktısı ve geri alınabilir transaction hazırlanır.

**Uygulama aracı:** `tools/birim_tutarlilik_duzelt.py` varsayılan olarak yalnızca ön izleme yapar. `--recete-kodu KOD --sadece-recete --uygula` ile tek reçete, `--uygula` ile tanımlı tüm reçete ve devam eden emir adayları transaction içinde düzeltilebilir. Her gerçek çalıştırmada işlem öncesi değerler `birim_duzeltme_yedek_*.json` dosyasına alınır; miktar/fiyat ve fatura/irsaliye hareketleri değiştirilmez. Kullanıcı onayıyla 2026-09-15 tarihinde üç reçetedeki toplam **50 satır** düzeltildi (`GMP-101-230134`: 7, `GMP-101-230136`: 41, `MMSBIŞIK002`: 2). İşlem sonrası aktif reçete birim uyumsuzluğu **0** kaldı; devam eden üretim emirlerindeki **7** uyumsuz satır sonraki aşamaya bırakıldı.

### Satılıp Üretilmemiş Ürünler Raporu (`tools/satilip_uretilmemis.py`, 2026-09-14)

Bağımsız script — UI'da buton yok, `python tools/satilip_uretilmemis.py [--bas GG.AA.YYYY] [--bit GG.AA.YYYY] [--dosya DOSYA.xlsx]` ile çalıştırılır (varsayılan aralık `01.01.2026` → bugün). Kullanım amacı: kullanıcı bu raporla eksik kalan mamulleri CEO ERP'nin "Üretim Emri Hareketi" ekranından üretime alarak kapatıyor.

- **"Ürün" tanımı:** `mamul_agaci_listesi()`'nin döndürdüğü küme — aktif reçetesi (`UretimRecete`) olan StokKarti'ler. StokKarti'de Mamul/Yarımamül/Hammadde ayrımı için ayrı bir DB alanı **yok**; bu, reçete ilişkisinden türetilen tek DB-tabanlı tanım.
- **⚠ `mamul_agaci_listesi()` düzeltmesi (2026-09-14):** Fonksiyon eskiden `UretimReceteHatPlani.KartId = StokKarti.Id` eşleşmesine bakıyordu — bu YANLIŞ'tı. `UretimReceteHatPlani.KartId`, ürünün kendisini değil, o reçetenin bir **alt-montaj/bileşen GRUBUNU** temsil eder (bkz. `UretimRecete → UretimReceteHatPlani → UretimReceteHatPlaniGirdi` hiyerarşisi altında, "Stok Hazırlık Sekmesi" bölümü). Tek-hatlı "basit" reçetelerde bu hat tesadüfen ürünün kendi kartına eşitti (self-reference), ama çok-hatlı montaj reçetelerinde (ör. `GMP-101-230022` — 5 ayrı hat grubu, "OKÜLER LENS GRUBU" / "BORESİGHTER SP AKSESUAR" vb., hiçbiri kendi kartına referans vermiyor) ürün tamamen listeden düşüyordu — canlı kullanımda 12,4M ₺'lik bir satışın kaçırılmasına yol açtı. Doğrusu (artık uygulanan): `UretimRecete.Kodu = StokKarti.Kodu` eşleşmesi — `uretim_emir_bom_patlat()`'ın zaten kullandığı doğru desenle aynı. Düzeltme sonrası mamul sayısı 261 → **217** (eskiden bazı "bileşen grubu" kartları yanlışlıkla ürün sayılıyordu). Bu fonksiyon aynı zamanda `ui/eslestirme.py`'nin (Mamül Ağacı → Eşleştirme sayfası) mamul dropdown'ını besliyor — düzeltme orayı da iyileştirdi.
- **"Üretilmedi" tespiti:** CEO ERP'de `UretimEmri` ile üretilen ürün/miktar arasında sorgulanabilir bir bağlantı (JOIN/FK) kod tabanında yok. Bunun yerine mevcut bakiye formülü (`stok_guncel_bakiyeleri()`) kullanılır — IslemKodu=16 (Üretimden Giriş) bu formülün giriş tarafında zaten hesaba katılı; bir ürünün bugünkü ERP bakiyesi negatifse, satışın üretim + mevcut stokla karşılanamadığı anlamına gelir (Üretim Eksik Stok sekmesindeki "eksik" mantığıyla birebir aynı).
- **Kapsam:** yalnızca bakiyesi negatif (gerçekten eksik) ürünler rapora girer; stoktan karşılanmış satışlar listelenmez.
- Mevcut hiçbir bakiye/depo sorgu fonksiyonu değiştirilmedi (`satis_faturalari`, `stok_guncel_bakiyeleri` olduğu gibi kullanıldı) — bu rapor bakiye/depo mantığına dokunmuyor, `tools/mutabakat.py` gerektirmiyor. (`mamul_agaci_listesi()` düzeltildi ama bu bir bakiye/depo formülü değil, "hangi StokKarti mamul sayılır" tanımıdır.)
- **Sayfa 1 — "Üretilmesi Gereken":** Stok Kodu / Stok Adı / Satılan Miktar / Satış Tutarı / Güncel ERP Bakiyesi / Üretilmesi Gereken Miktar / İlk-Son Satış Tarihi / Belge Sayısı, eksik miktara göre azalan sıralı, toplam satırlı.
- **Sayfa 2 — "Alt Parça İhtiyacı" (`db/sorgular.py::ihtiyac_bom_patlat()`):** Sayfa 1'deki her ürünün eksik miktarını `bom_listesi()` reçetesiyle en alt kademeye kadar (max 8 seviye) recursive patlatır — Üretim Eksik Stok sekmesindeki `_patlat()` ile aynı net/mahsuplu mantık (bir alt montajın kendi bakiyesi ihtiyacı karşılıyorsa onun altına inilmez). Stok kodları (yalnızca eksik > 0 olanlar, azalan sıralı) + masraf/operasyon kalemleri (`:XX` kodlar dahil, bilgi amaçlı — stok bakiyesi kavramı yok) tek sayfada, "Hangi Ürün(ler) İçin" sütunuyla kaynağı gösterilir.
- **Son Alım Fiyatı sütunu (`db/sorgular.py::son_alis_fiyati_toplu()`):** Hem stok hem masraf kodları için, **tarih sınırı olmadan** (kaydın bulunduğu en eski tarihe kadar) geriye giderek en son alım fiyatını bulur — `stok_fiyat_gecmisi()`/`masraf_fiyat_gecmisi()`'nin aksine `bas` parametresi almaz. Aynı faturalaşan-irsaliye mükerrer sayım düzeltmesini kullanır (`IslemKodu=1 OR (IslemKodu=5 AND FaturaId IS NULL)`). Hiç alım bulunamayan kodlar sonuç sözlüğünde yer almaz → Excel'de hücre boş bırakılır (canlı DB'de doğrulandı: `GMP-200-240570` örneğinde gerçekten sıfır hareket satırı var, "veri boşluğu" iddiası tahmini değil).
- **Açık Üretim Emri İhtiyacı sütunu (`db/sorgular.py::acik_uretim_emri_ihtiyaclari()`):** `DurumId=3` (Devam Ediyor) durumundaki üretim emirlerinde, `UretimEmriHatPlaniGirdi.TalepMiktar` değerleri stok kodu bazında toplanır. `HatTipi IN (1,2)` kapsamı kullanılır. Bu değer reçetedeki birimlik `Miktar` alanından farklıdır; açık üretim emirlerinin ilgili stoktan talep ettiği toplam miktarı gösterir. Masraf/operasyon satırlarında boş bırakılır.
- **Reçeteli (yarı mamül) alt parçalar için hesaplanan maliyet (2026-09-14):** Bir alt parça (ör. `GMP-200-240506`) CEO ERP'de hiç satın alınmamışsa (sadece üretiliyorsa) "Son Alım Fiyatı" doğal olarak boştu. Artık böyle kodlar için (`kod in bom`) kendi bileşenlerinin (miktar × bileşen fiyatı, gerektiğinde özyinelemeli) toplamı hesaplanıp aynı sütuna yazılıyor — `logic/maliyet.py::mamul_maliyet_hesapla()` ile aynı mantık, farkı tarih aralığı sınırı olmaması (`son_alis_fiyati_toplu()`'nun tarihsiz arama mantığını kullanır). Excel'de "Son Alım Tarihi" sütununda **"Hesaplanan (alt bileşenlerden)"** notuyla ve mavi italik yazı tipiyle gerçek alım fiyatlarından ayrıştırılır. Fiyatı hiç bulunamayan alt bileşenler 0 katkı yapar (Maliyet sekmesinde zaten dokümante edilmiş "veri boşluğu" davranışıyla tutarlı); hiçbir bileşeninde veri yoksa hücre yine boş kalır. Fonksiyon: `tools/satilip_uretilmemis.py::_hesapla_maliyet()` (rapora özel, `db/sorgular.py`'ye taşınmadı — sadece bu script tarafından kullanılıyor).
- **⚠ Operasyon kodu StokKarti tarafında girilmişse `:XX` sonekiyle yakalanır (2026-09-14 düzeltmesi):** `ihtiyac_bom_patlat()` bir bileşeni `tip='masraf'` olarak `UretimReceteHatPlaniGirdi.Tipi` alanından belirliyordu — ama Maliyet sekmesinde zaten belgelenen alışkanlık burada da geçerli: bazı operasyonlar (ör. `GMP-200-230609:110` ÇAPAK ALMA, `:20` FREZE, `:60` KAPLAMA) `StokMasrafKarti` yerine `StokKarti` tarafına `Tipi=1` ile girilmiş. Düzeltme öncesi bunlar "gerçek stok" sayılıp eksik-filtresine giriyor, bakiyeleri yeterli göründüğü için raporda **sessizce kayboluyordu** — reçeteli bir alt parçanın (`GMP-200-230609`) kendi bileşenleri hiç görünmüyordu. Artık `kod.count(':') == 1` kontrolüyle (Tipi alanından bağımsız) StokKarti tarafındaki operasyon kodları da masraf/operasyon olarak sınıflandırılıp eksik-filtresi dışında, kaynak ürünüyle birlikte gösteriliyor.

---

## Üretim Eksik Stok Sekmesi

- Aç → DB'ye otomatik bağlanır; "Devam Ediyor" emirler sol panelde listelenir
- Emir seç → **Analiz Et** → sağ panelde eksik malzemeler BOM patlatmalı ağaç görünümünde
- **Hat filtresi:** `HatTipi IN (1, 2)` (ana üretim hattı + aksesuar grubu)

### Bakiye Formülü (CEO `fnStokBakiyeGetir` inline — tarih filtreli)

```sql
SUM(CASE
    WHEN sh.IslemKodu IN (1,4,5,8,15,16,20,22,26,29)
        THEN (shd.Miktar - ISNULL(shd_f.Miktar, 0))   -- GirenMiktar
    WHEN sh.IslemKodu IN (2,3,6,7,17,18,19,21,24,28)
        THEN -(shd.Miktar - ISNULL(shd_f.Miktar, 0))  -- CikanMiktar
    ELSE 0
END)
FROM StokHareketDetay shd
JOIN StokHareket sh ON sh.Id = shd.HareketId
LEFT JOIN StokHareketDetay shd_f ON shd_f.Id = shd.FaturaDetayId
WHERE shd.Turu = 1 AND shd.Aktif = 1
  AND sh.Aktif = 1
  AND sh.FaturaId IS NULL
  AND sh.IslemKodu NOT IN (9,10,11,12,13,14,25,27,23)
  AND CAST(sh.BelgeTarihi AS DATE) <= CAST(? AS DATE)
```

**Üç kilit kural:**
1. `sh.FaturaId IS NULL` — faturalaşmış irsaliyeler (k5/k6) otomatik hariç, çift sayım engellenir
2. `NOT IN (9..27,23)` — konsinye hareketler + k23 (Depolar Arası Giriş) hariç; k23 toplam stoğu değiştirmez
3. `FaturaDetayId` deduction — kısmi ödenen irsaliyeler için

**Not:** k23 (Depolar Arası Giriş) ÇIKIŞ sayılır — CEO `StokHareketIsGiris(23)=0` mantığıyla örtüşür.

**Tarih filtresi:** `BelgeTarihi <= UretimEmriTarihi`

### BOM Patlatma

- Hat planında alt montaj varsa bileşenleri ağaç görünümünde gösterilir (max 8 seviye)
- Aynı kart_id birden fazla yoldan geliyorsa talep toplanır
- Net gereksinim: alt montaj için `üretilecek = max(0, talep − emri_tarihi_bakiyesi)`
- **Excel'e Aktar** — tek emir, hiyerarşik xlsx (`└─` öneki)
- **Tüm Emirleri Excel'e Aktar** (turuncu) — tüm açık emirler tek sayfada, progress bar ile

**Fonksiyonlar:** `db/sorgular.py` → `uretim_emir_bom_patlat()`, `tum_emirler_eksik_stok()`  
**UI:** `ui/tab_uretim_raporu.py:UretimRaporuTab`

### Muhasebe Eksik Raporu (ATP destekli)

**Muhasebe Eksik Raporu (Excel)** butonu (mor, üst sağ):

- Emirler `UretimEmriTarihi ASC` — eski → yeni
- Düz (flat) BOM: yarı mamüller + tüm recursive bileşenler ayrı satırlar, brüt talep
- **Depo bazlı hibrit bakiye:** hedef depo bakiyesi < 0 ise depo bakiyesi esas alınır; aksi hâlde toplam şirket bakiyesi
- **ATP kümülatif rezervasyon:** eski emirlerin talebi yeni emirlerin net bakiyesinden düşülür
- Net Eksik = ERP Bakiyesi − İhtiyaç − Önceki Rezervasyon (yalnızca > 0 satırlar yazılır)
- 9 sütun: İş Emri Tarihi / No / Açıklama / Stok Kodu / Adı / İhtiyaç / ERP Bakiyesi / Önceki Rezervasyon / Net Eksik

**Fonksiyon:** `db/sorgular.py:muhasebe_eksik_raporu_olustur()`

### Bakiye Formülü Doğrulaması

CEO `fnStokBakiyeGetir` inline formülü 932 kartlık ekstrede ~%92 eşleşme sağlar (eski v1 formülü %60-70'di).

Kalan uyumsuzluğun kök nedeni: CEO stok kartı ekstresi **depo+period spesifik** gösterir; bizim formülümüz **toplam şirket all-time** bakiyesi hesaplar.

---

## Veritabanı

| Parametre | Değer |
|---|---|
| Sunucu | `WIN-3FATBI9RQAA\CEO1` |
| Firma | 504 (`DATABASE=504`) |
| Auth | SQL Server (`sa`), şifre `dist/config.json`'da base64 |
| Kural | **SADECE OKUMA** — yazma yalnızca Stok Kartı Aktar akışında |

---

## Kurulum

### Geliştirici Ortamı

```
git clone https://github.com/savasadiguzel-hash/ceo-erp-arac
pip install -r requirements.txt
python main.py
```

`.env` (SW Kodlama + Stok Kartı için):
```
GEMINI_API_KEY=...
CEO_SQL_CONN=DRIVER={SQL Server};SERVER=WIN-3FATBI9RQAA\CEO1;UID=sa;PWD=...
```

Exe derleme: `build.bat` → `dist/CEO-ERP-Araclar.exe` + `copy config.json dist\config.json`

### Şirket İçi Dağıtım (Yeni PC)

**Gereksinim:** Inno Setup 6 ([jrsoftware.org/isdl.php](https://jrsoftware.org/isdl.php) veya `winget install --id JRSoftware.InnoSetup -e`) — yalnızca paketi derleyen makinede.
`create_installer.bat`, ISCC.exe'yi hem Program Files hem de winget'in kurduğu `%LOCALAPPDATA%\Programs\Inno Setup 6\` altında arar.

```
build.bat              ← önce exe derle (kaynak exe'den yeniyse)
create_installer.bat   ← ardından kurulum paketi oluştur
```

Çıktı: `dist\CEO-ERP-Kurulum.exe` (~72 MB, her şey dahil)

**Önemli:** `setup.iss` artık `dist\config.sablon.json` (boş şablon) yerine gerçek `dist\config.json`'ı paketliyor —
şirket içi tüm PC'ler aynı CEO ERP veritabanına (`WIN-3FATBI9RQAA\CEO1`) bağlandığı için kurulumda bağlantı
bilgileri/şifre sorulmaz, otomatik gelir. `dist\config.json`'ın güncel/doğru olduğundan emin olmadan
`create_installer.bat` çalıştırma — şifre base64 ile gizlenmiş, şifreleme değil; bu exe'yi şirket dışına
veya güvenilmeyen bir yere paylaşma.

**Program Files yazma izni hatası (2026-07-30 düzeltildi):** Kurulum `{autopf}\CEO ERP Araclar\` altına
yapıldığından (varsayılan Inno Setup davranışı), normal kullanıcı bu klasöre yazamaz →
`PermissionError: ceo_erp.log` ile açılış anında çöküyordu. Düzeltme:
- `main.py`: log dosyası artık `%LOCALAPPDATA%\CEO ERP Araclar\ceo_erp.log`'a yazılıyor.
- `config.py`: yazılabilir `config.json` artık `%LOCALAPPDATA%\CEO ERP Araclar\config.json`'da tutuluyor;
  kurulumun `{app}\config.json`'a koyduğu gerçek bağlantı bilgileri yalnızca **ilk çalıştırmada tohum
  (seed) olarak** oraya kopyalanır. Ayarlar sekmesinden yapılan değişiklikler de artık bu yazılabilir
  kopyaya kaydedilir — Program Files'a yazma denenmez.

**Hedef PC'de kurulum:**
1. `CEO-ERP-Kurulum.exe` çalıştır → sihirbaz `Program Files\CEO ERP Araclar\` altına kurar
2. Başlat Menüsü + isteğe bağlı masaüstü kısayolu otomatik oluşur
3. `config.json` (gerçek bağlantı bilgileriyle) otomatik gelir — ilk çalıştırmada şifre sorulmaz
4. Güncelleme kurulumlarında mevcut `config.json` korunur (üzerine yazılmaz)

**Ekstra bağımlılık yok** — Windows yerleşik `DRIVER={SQL Server}` sürücüsü yeterli.

---

## CEO Barkod (ayrı program — `barkod_app.py` + `barkod/`)

ERP Araçları'ndan bağımsız; yalnız `config.py` ve `db/` ortak. Modlar: Sorgula, Sayım, Giriş/Çıkış/Transfer fişi, Etiket, Reçeteye ekle.

- **Barkod içeriği:** `S` + StokKarti.Id (6 hane). Okuyucu Enter göndermezse `S######` yazılınca 150 ms sonra otomatik gönderilir.
- **Yetki (`barkod/yetki.py`):** Giriş/Çıkış/Transfer/Reçete sekmeleri yalnız yetkili kullanıcıda açık (diğerlerinde soluk). Sorgula/Sayım/Etiket herkese açık. Yetkili kullanıcı şifre ile doğrulanır (PBKDF2 özeti). Dosya okunamazsa **en kısıtlı mod**. Yönetici "Yetkiler…" penceresinden yetki/şifre verir. Arayüz kilididir, DB güvenliği değildir.
- **Yetki dosyası:** `barkod_yetki.json` — `config.json`'da `barkod_yetki_yolu` varsa orası, yoksa varsayılan `\\WIN-3FATBI9RQAA\ceo`. Dosya git'e girmez.
- **Log:** `barkod.log` kullanıcı veri klasöründe (`%LOCALAPPDATA%\CEO ERP Araclar`), `force=True` ile kurulur (config.py import'ta log yazarsa kök logger önceden kurulur).
- **Bağlantı dayanıklılığı (2026-11-30):** Tekil DB bağlantısı saatlerce boşta kalınca düşüyor (log: `ConnectionWrite (send()). (10054)`); Sayım/Etiket/Hareket/Reçete sekmeleri `self.p.conn` ile UI iş parçacığında kullandığından pencere "yanıt vermiyor"a düşüyordu. Düzeltme: `db/baglanti.py` `canli_baglanti()` (SELECT 1 ile yoklar, kopmuşsa yeniden kurar) + bağlantıya 20 sn sorgu zaman aşımı; `BarkodPencere.conn` property'si her erişimde `canli_baglanti` çağırır. Log'da "Baglanti bayat/kopuk, yeniden kuruluyor" satırı görülürse toparlama çalışmıştır.
- **Marka:** logo `assets/logo.jpeg` (exe'ye gömülü), simge `assets/barkod.ico`, "Hakkında" penceresi; `SURUM/FIRMA/GELISTIRICI` sabitleri `barkod/__init__.py`'de.
- **Derleme:** `build_barkod.bat` → `dist/CEO-Barkod.exe`; kurulum: `create_installer_barkod.bat` (`setup_barkod.iss`, Inno Setup) → `dist/CEO-Barkod-Kurulum.exe`. Paylaşım kopyası: `\\192.168.1.156\fileserver\ORTAKALAN\Barkod_Soft`.
- **Açık iş:** Zebra ZD220t gerçek baskı/kalibrasyon testi (etiketler 26.11.2026'da gelecek); test sonrası son derleme + paket + paylaşıma yeniden kopya.

## Klasör Yapısı

```
main.py / config.py / config.json / build.bat / setup.iss / create_installer.bat
db/      baglanti.py, sorgular.py
logic/   maliyet.py, excel.py, excel_is_emri.py, pdf_is_emri.py, mamul_agaci_excel_oku.py
tools/   fatura_eslestir.py, mutabakat.py, satilip_uretilmemis.py
         etiket/etiket.py (Zebra ZPL stok etiketi + PNG önizleme; cikti/ git dışı)
ui/      ana_pencere.py, maliyet.py, mamul_agaci_tab.py, tarama.py, eslestirme.py, rapor.py
         tab_satis_faturalari.py, tab_erp_aktar.py, tab_sw.py, tab_uretim_raporu.py
         tab_fatura_eslestir.py, tab_recete_sorgula.py, tab_stok_hazirla.py
         tab_is_emri_formu.py, baglanti.py, stil.py
sw/      classifier, pipeline, renamer, erp_handler, vision_handler
referans/faturalar/  test_kalemleri.json
dist/    CEO-ERP-Araclar.exe, config.json
kanban/  Siparis_Takip_Kartlari.pdf (ANONS · VHF ALICI stok takip kartları), yedek/
```

---

## Fatura Eşleştir Sekmesi

Gelen e-fatura kalemlerini CEO ERP stok kartlarıyla **bulanık eşleştirme** yapar; satınalma sorumlusuna iletilecek metin bloğunu üretir.

**Giriş:** JSON dosyası (QFileDialog) veya "Örnek Yükle" (`referans/faturalar/test_kalemleri.json`)

**Akış:**
1. **Bağlan ve Stok Yükle** → `StokKarti WHERE Aktif=1` (arka plan, UI donmaz)
2. **JSON Yükle** → kalem listesi renk badge'li: GÜÇLÜ / GÖZDEN GEÇİR / KART YOK / İŞÇİLİK / MUHTELİF
3. **Eşleştir** → `adaylar_bul()` (`token_set_ratio`, üst 5 aday) + `operasyon_mu()` + `kova_ayir()`
4. Kalem seçince sağ üstte aday listesi; muhtelif seçilince dağıtım tablosu aktif
5. **Dağıtım** — Eşit / Ağırlık / Miktar / Elle
6. **Satınalma Metni Üret** → QTextEdit; Kopyala / Dosyaya Kaydet

**Eşleştirme mantığı (`tools/fatura_eslestir.py`):**
- Türkçe normalize: `İŞĞÜÇÖ` → büyük harf
- Ölçü token çıkarımı: CAP_ / KESIT_ / KAL_ / FORM_
- Eleme tavanı: çakışan token → 59.9; eksik token → 84.9
- Eşik: GÜÇLÜ ≥ 85, GÖZDEN GEÇİR ≥ 60

**UI:** `ui/tab_fatura_eslestir.py:FaturaEslestirTab`

---

## Reçete Sorgula Sekmesi

Girilen stok / masraf kodlarının hangi mamül ağaçlarında **bileşen** olarak kullanıldığını bulur.

**Akış:** Kodları yaz (veya Excel'den yükle) → **Sorgula** → BFS ile tüm üst seviyeleri tarar → renkli tablo (Direkt / Dolaylı / Bağlantısız) → Excel çıktısı (5 sütun)

**Masraf desteği:** `StokMasrafKarti` (Tipi=2) de sorgulanır.

**Fonksiyon:** `db/sorgular.py:bilesen_mamul_bul()`  
**UI:** `ui/tab_recete_sorgula.py:ReceteSorgulaTab`

---

## Stok Hazırlık Sekmesi

BOM ağacı oluşturma, yükleme, düzenleme ve CEO ERP'ye yazma.

### Ağaç Yapısı

QTreeWidget — 7 sütun: **Tip | Stok Kodu | Stok Adı | Stok Adı-2 | Miktar | Birim | Durum**

Tip seçenekleri: `Hammadde / Yarımamül / Mamül / Reçete / Masraf`

### BOM Görsel Diyagram

**BOM Diyagramı** butonu (mor) — reçete veya Excel yüklendikten sonra aktif olur. Her açılışta QTreeWidget'taki **güncel** ağaç verisi kullanılır (eski Excel verisi değil).

| Eylem | Davranış |
|---|---|
| Fare tekerleği | Zoom in / out |
| Sol tık + sürükle | Kaydırma (pan) |
| CTRL + sol tık | Çoklu seçim (turuncu çerçeve) |
| Sağ tık → seçim YOK | "Ebeveynini Değiştir" context menu |
| Sağ tık → seçim VAR | "Seçilileri Buraya Bağla (N düğüm)" |
| **Kaydet** | Diyagram değişiklikleri QTreeWidget'a yansır |
| **Sıfırla** | Orijinal yüklü hâle döner |

**Düğüm renkleri:** Mamül (indigo) / Reçete (açık mavi) / Hammadde (yeşil) / Yarımamül (mor) / Masraf (turuncu)

**Teknik:** `_ReceteHaritaWidget(QGraphicsView)` + `_DugumItem(QGraphicsPathItem)`. Context menu VIEW seviyesinde yakalanır; sahne yeniden çizimi `QTimer.singleShot(0, ...)` ile ertelenir.

### Reçete Yükleme

**Reçete Yükle** → `recete_yukle()` recursive ağacı çeker:
- `Tipi=1` → `StokKarti` (hammadde / yarı mamül)
- `Tipi=2` → `StokMasrafKarti` (masraf / işlem — `GMP-xxx:NN` formatı)
- Max 8 seviye, döngü korumalı; birim GUID → isim çözümü thread'de yapılır

### Excel Aktar / Yükle

**Excel'e Aktar** → 7 sütun (Seviye / Tip / Stok Kodu / Stok Adı / Stok Adı-2 / Miktar / Birim), derinlik bazlı renkler, native +/- satır grupları.

**Excel'den Yükle** — 5 format tanır:

| Format | Tespit | Davranış |
|---|---|---|
| Yeni (Seviye-Tip) | A sütunu integer | Seviye+girinti korunarak yüklenir |
| Eski 6-kolon | A sütunu tip metni | Girintili stok kodu ile hiyerarşi |
| Çok eski | Diğer durum | Flat yükleme |
| **ADLASMKE** | A1 = "Stok Kodu" | CEO ERP dışa aktarımı — özel işleme ↓ |
| **Başlıklı rapor** | `Kod` / `Stok Kodu` başlığı | Sütunlar başlık adına göre okunur; `Kod/Ad/Adet` yapılı proje fark Excel'i de desteklenir |

Başlıklı veya pozisyonel Excel yüklemesinden sonra kodlar toplu ve salt-okunur
olarak CEO ERP'de `StokKarti`, `StokMasrafKarti` ve aktif `UretimRecete`
başlıklarıyla eşleştirilir. ERP'deki `Adi`, `Adi2` ve birim bilgileri doluysa
Excel değerlerine önceliklidir; ERP'de kayıt veya ilgili alan yoksa Excel değeri
korunur. ERP'de doğrudan Mamül/Yarımamül/Hammadde alanı bulunmadığı için stok
tipi aktif reçete ve ağaç konumundan türetilir; masraf kartı `Masraf` olarak
işaretlenir. Aynı kod iki kart tablosunda bulunursa Excel tip ipucu kullanılır
ve belirsizlik loga yazılır. Bu tarama canlı aktarım yapmaz.

**ADLASMKE formatı** (`_excel_yukle_adlasmke`):
- Header: `Stok Kodu | Stok Adı | Stok Adı-2 | Gerçek Bakiye | Ölçü Birimi | Depo Raf Adedi`
- `:XX` sonek taşıyan her kod (ör. `GMP-200-240839:20`) → baz kodunun **çocuk düğümü** olarak eklenir
- Baz kodu listede varsa → `Reçete` tipine dönüştürülür + çocuk altına alınır
- Baz kodu listede **yoksa** → sanal `Reçete` ebeveyni oluşturulur (ad boş; kullanıcı doldurur)

### Kontrol Et / CANLI Aktar

**CANLI Aktar — 3 faz:**

| Faz | İşlem |
|-----|-------|
| 1 | Stok/masraf kartlarını aç |
| 2a | Miktar değişikliği → `UPDATE UretimReceteHatPlaniGirdi.Miktar` |
| 2b | Yeni bileşenler → `recete_bagla()` (Tipi=1) / `recete_masraf_bagla()` (Tipi=2) |
| 3 | Ağaçtan silinen yüklü bileşenler → `DELETE UretimReceteHatPlaniGirdi` |

### CEO ERP Tablo Yapısı

```
UretimRecete
  └─ UretimReceteHatPlani  (KartId → StokKarti)
       └─ UretimReceteHatPlaniGirdi
            ├─ Tipi=1  KartId → StokKarti       (hammadde / yarı mamül)
            └─ Tipi=2  KartId → StokMasrafKarti  (masraf / işlem)
```

**UretimRecete INSERT — zorunlu NOT NULL alanlar:**

| Alan | Değer | Açıklama |
|---|---|---|
| `UretimYontemi` | `1` | Montaj Üretim Metodu |
| `Acik` | `0` | **0 = kapalı/bağımsız**; 1 = "kullanıcı ekranında açık" kilidi (1 koyarsan CEO "Başkası tarafından kullanılıyor" der) |
| `KullanimDisi` | `0` | Aktif reçete |
| `CreatedBy` | `SAVAS_USER_GUID` | `uniqueidentifier NOT NULL` |
| `CreationTime` | `datetime.now()` | `datetime NOT NULL` |
| `ModifiedBy` | `SAVAS_USER_GUID` | `uniqueidentifier NOT NULL` |
| `ModificationTime` | `datetime.now()` | `datetime NOT NULL` |

**UretimReceteHatPlani.Tipi:**
- `Tipi=2` → CEO ERP üst kutucukta **Yarı Mamül** gösterir (GMP-200-24xxx gibi ara reçeteler)
- `Tipi=1` → CEO ERP üst kutucukta **Mamul** gösterir (GMP-101-xxx gibi nihai ürünler)

`recete_bagla()` ve `recete_masraf_bagla()` fonksiyonları `hat_tipi` parametresi alır (varsayılan `2`).  
`tab_stok_hazirla.py`'deki BOM döngüsü, parent node'un `tip`'i `"Mamül"` ise `hat_tipi=1`, aksi hâlde `hat_tipi=2` geçer.

**Kritik:** `UretimReceteHatPlaniGirdi.Tipi` NOT NULL — INSERT'te `Tipi=1/2` zorunlu; `SabitMiktar=0`, `GarantiKapsaminda=0` da gerekli.

**Kritik:** `UretimReceteHatPlaniGirdi.BirimId` ve `DepoId` NULL bırakılamaz — CEO ERP iş emri oluştururken bu alanları okur; NULL olursa `.NET NullReferenceException` fırlatır. Değerler: `BirimId` = **bileşen kartının kendi birimi** (`StokKarti.StokBirim` / `StokMasrafKarti.StokBirimId`; kart birimi boşsa `ADET_BIRIM_GUID`), `DepoId=2` (Merkez). Native CEO kayıtlarında Girdi birimi kart birimiyle aynıdır (KG→KG, METRE→METRE); 2026-10-07 öncesi `recete_bagla()` / `recete_masraf_bagla()` her satıra sabit ADET yazıyordu.

**Kritik:** `UretimReceteHatPlani.Miktar`, `BirimId`, `DepoId` de NULL bırakılamaz — CEO ERP `Nullable<T>.Value` ile okur; NULL olursa `InvalidOperationException` fırlatır. Değerler: `Miktar=1`, `BirimId=ADET_BIRIM_GUID`, `DepoId=2` (Merkez).

**Kritik — SeriNoTakibi:** Üretilen ürünün `StokKarti.SeriNoTakibi=True` ise CEO ERP maliyetlendirmede seri no bekler; `UretimEmriHatPlani.Seri=NULL` olursa `.NET NullReferenceException` fırlatır. Çözüm: stok kartında `SeriNoTakibi=False` yap ve CEO'yu yeniden başlat (değişiklik önbelleğe alınır, restart gerekir).

**Kritik — Çok katmanlı reçete maliyetlendirme:** CANLI Aktar, Yarımamül (Tipi=2) düğümler için `UretimRecete`+`UretimReceteHatPlani` kaydı oluşturur. CEO ERP maliyetlendirme bu yarımamüllerin kendi üretim maliyetlerini arar; daha önce maliyetlendirilmiş iş emri yoksa `NullReferenceException` verir. Üst ürünü maliyetlendirmeden önce tüm Yarımamül bileşenlerin (Tipi=2) kendi iş emirleri maliyetlendirilmiş olmalıdır.

**UI:** `ui/tab_stok_hazirla.py:StokHazirlaTab`

---

## İş Emri Formu Sekmesi

- Tüm durumlardaki üretim emirleri listelenir (aktif + tamamlanmış)
- Checkbox ile tekli/çoklu seçim → **Toplu PDF** çıktısı (A4, şirket logolu)
- **Boş Excel Formu** — doldurulabilir xlsx (PDF ile aynı stil, A4 baskıya hazır)

**Fonksiyonlar:** `db/sorgular.py:tum_is_emirleri_listesi()`, `is_emri_malzeme_listesi()`  
**UI:** `ui/tab_is_emri_formu.py`  
**PDF:** `logic/pdf_is_emri.py` · **Excel:** `logic/excel_is_emri.py`

---

## Kanban Stok Takip Kartları (`kanban/`, 2026-11-05)

`kanban/Siparis_Takip_Kartlari.pdf`: ANONS · VHF ALICI için 36 adet stok takip kartı (form UR-FR-11_R00, Excel 2010'dan üretilmiş PDF; repoda üreten kod yok). Her kartta stok kodu/adı, MİN (sipariş noktası), sipariş miktarı, ürün başı kullanım, firma, termin ve elle doldurulan stok geçmişi tablosu bulunur. Satınalmaya gönderilen güncel dosya budur.

**MİN formülü (kart altında yazılı):** `MİN = ürün başı kullanım × 200 ürün/ay × (termin + 2 hf emniyet)`, haftalık talep 200×12/52 ≈ 46,15; sonuç yukarı 10'a yuvarlanır. Termin sınıfları: KISA (STOK/OSTİM/1 hf → 1 hf, yeşil), ORTA (1–3 hf, turuncu), UZUN (3–8 hf, kırmızı). Sipariş miktarı kontrol kuralı: ≥ 1 aylık tüketim ve ≥ termin süresince tüketim (aksi halde mal kabulden hemen sonra kart yeniden tetiklenir).

**Referans mamuller (ERP reçetesi):** GMP-101-230063 IR-610 VHF ALICI, GMP-101-230086 IR-610 B VHF ALICI, GMP-101-230101 OPAK KUTULU, GMP-101-260002 OPAK KUTULU (TELSİZSİZ).

### 2026-11-05 güncellemeleri (yalnızca okuma ile ERP'den doğrulandı)

1. **KODSUZ 10 kart kodlandı** (kullanıcı onayıyla):

   | Kart | Stok adı | Kod |
   |---|---|---|
   | 27 | M4 SOMUN | HMSOMUN004 |
   | 28 | 4X10 YSB VİDA | HMVİDA0009 |
   | 29 | M2,5X20 YHB INOX | SARF0000026 |
   | 30 | M3X12 YSB VİDA | HMVİDA0069 |
   | 31 | M3X10 YSB VİDA | HMVİDA0067 |
   | 32 | M3X6 YSB VİDA | HMVİDA0053 |
   | 33 | M3 SOMUN | HMSOMUN003 |
   | 34 | M12 PUL TIRTILLI-RONDELA | HMPUL00016 |
   | 35 | M12 SOMUN | HMPUL00018 |
   | 36 | KABLO PAPUCU (ANTEN KABLOSU İÇİN) | HMGMDDRL002 |

   Kararlar: vidalarda reçetedeki grup kartları (SARF0000001 M3 VİDA GRUBU, SARF0000003 M4 VİDA GRUBU) yerine **tekil kodlar**; somunlarda inox tekil kodlar; M2,5X20 için reçetede kullanılan SARF0000026 (ERP adında "BEYAZ" yazıyor, kartta "INOX" — ad uyumsuzluğu açık).

2. **MİN düzeltmeleri** (200/ay varsayımı korunarak, formüle uymayan kartlar):

   | Kart | Malzeme | Eski → Yeni |
   |---|---|---|
   | 3 | 0,75 mm montaj kablo | 110 → 140 |
   | 19 | Alıcı kutusu (4–5 hf) | 150 → 330 |
   | 23 | Alıcı trafosu (4–5 hf) | 200 → 330 |
   | 24 | HYDX VHF telsiz (6–8 hf) | 300 → 470 |

3. **Termin belirsiz kartlar netleşti:**
   - Kart 21 ANTEN DİPLİĞİ (YMGMDPK0001): termin **3 HAFTA** → ORTA TERMİN (turuncu), MİN 240 (değişmedi). Firma boş.
   - Kart 36 KABLO PAPUCU (HMGMDDRL002): termin **STOK** → KISA TERMİN (yeşil), ürün başı kullanım "—" → **2**, MİN → **280**. Firma boş.

4. Sipariş miktarlarında değişiklik gerekmedi (kart kullanım değerleriyle hepsi kuralı sağlıyor).

**Yedekler (`kanban/yedek/`):** `_ORIJINAL_` (dokunulmamış) → `_KODLU_` (kodlar) → `_MINDUZELTME_` (MİN düzeltmeleri) → `_KART21_` (kart 21 sonrası); güncel dosya kart 36 dahil son haldir.

**Açık konular:**
- **Talep varsayımı:** Formül 200 ürün/ay; ERP üretimden giriş (IslemKodu=16) kayıtlarına göre VHF alıcı ailesi son 12 ayda ≈ 900 adet (≈ 75/ay; 2026'da ≈ 37/ay). Kararla 200/ay korundu; düşürülürse tüm MİN'ler yeniden hesaplanmalı.
- **Kart kullanımı ≠ ERP reçetesi** (kartlar değiştirilmedi): kart 3 (kart 1 / reçete 0,25 m), 4 (1/2), 6 (3/5), 7 (5/6), 8 (1/3), 29 (4/2), 34 (4/1), 35 (4/1). Üretim çıkışı reçeteden yapıldığından bu kalemlerde fiziksel stok ile ERP bakiyesi ayrışır; hangisi doğruysa diğeri düzeltilmeli.
- Kart 27–33 vida/somunları alıcı reçetelerinde tekil olarak yok (grup kartıyla geçiyor); kart 36 kablo papucu IR-610 VHF reçetelerinde hiç yok (yalnızca diğer alıcı modellerinde, 2 adet).
- Kart 21 ve 36'da firma boş — satınalma dolduracak.

**PDF düzenleme yöntemi (tekrar gerekirse):** PyMuPDF (`pymupdf`) ile; metin redaksiyonla (zemin rengiyle) silinip `C:\Windows\Fonts\arialbd.ttf` ile aynı punto/konuma yazıldı (base-14 Helvetica "İ" desteklemez). Kart renkleri içerik akışındaki dolgu operatörleri değiştirilerek çevrildi (gri `.459 g`/`.941 g` → yeşil `0.18 0.49 0.196 rg`/`0.91 0.961 0.914 rg` veya turuncu `0.949 0.663 0 rg`/`1 0.965 0.859 rg`). Dikkat: `clean_contents()` ve önceki redaksiyonlar akışı yeniden yazar (ör. `0.459` → `.459`), regex'ler buna göre yazılmalı; tüm `get_contents()` akışları taranmalı.

---

## Malzeme Talep Formu (CEO ERP — `MalzemeTalep`, 2026-11-06)

> ⚠ Uygulamada bu ekrana yazan bir özellik **yok**. 2026-11-06'da kullanıcının açık isteğiyle SIK bağlantı elemanları için tek seferlik SQL ile **A-29 (Id 1230)** yazıldı ("sadece okuma" kuralına onaylı istisna). Ayrıntı: `OTURUM_DEVIR_SIK_MALZEME_TALEP_20261106.md`.

### Tablolar

| Tablo | Açıklama |
|---|---|
| `MalzemeTalep` | Başlık (belge no, tarih, durum, talep eden, depo, proje, açıklama) |
| `MalzemeTalepDetay` | Satırlar (`MalzemeTalepId` → başlık) |
| `MalzemeTalepDurum` | 1 Yeni Talep · 2 İncelemede · 3 Onaylandı · 4 Tamamlandı · 5 Reddedildi |
| `MalzemeTalepDurum_Kullanici` | Durum bazında yetkili kullanıcılar |
| `MalzemeTalepSiparisBaglantisi` | Talep satırı → sipariş bağlantısı (`MalzemeTalepDetayId`) |
| `StokSiparis.MalzemeTalepId`, `StokTeklif.MalzemeTalepId` | Talepten oluşturulan sipariş/teklif |
| `MalzemeTalepView` | Liste ekranının okuduğu view (durum adı ve cari ünvanı ile join) |

Trigger yok. Ayrı bir belge numarası sayaç tablosu yok: `BelgeSiraNo`, seri içinde `MAX + 1` olarak veriliyor. Güncel seri `A` (A-1'den başlıyor); eski kayıtlarda seri NULL (son 191).

### Başlık alanları (ERP'nin kendi oluşturduğu kayıtlardaki değerler)

`BolgeId=2`, `DepoKartId=2` (Merkez), `YaziciSablonu='MalzemeTalep.repx'`, `BelgeSeriNo='A'`, `DurumId=1`, `PersonelId` → `StokPersonel` (18 = Savaş Adıgüzel, 28 = Tunahan Güler), `ProjeId` → `Proje` (80117 = "SABİT IŞIK 18 ADET"), `Aciklama = Dipnot = Not1` (aynı metin), tüm toplamlar 0, `Acik=0`, `CreatedBy` → `CeoCommon.dbo.Kullanici.UserId` (`BDE76801-…` = Savaş Adıgüzel, `CAFDFB52-…` = Nur Sema Sağlam; durum değişikliklerini genelde o yapıyor).

**⚠ `ModificationTime` ve `ModifiedBy` NULL bırakılmamalı.** Yeni kayıtta `ModificationTime = CreationTime`, `ModifiedBy = CreatedBy` yazılmalı. NULL kalırsa CEO formda kayıt güncellenirken iyimser eşzamanlılık kontrolü (`@Original_ModificationTime`) NULL'u `DateTime.MinValue`'ya çevirir ve **"SqlDateTime taşması. 1/1/1753 … ile 12/31/9999 … arasında olmalı"** hatası verir (`DAL.MalzemeTalepDb.Update`). 213 kaydın içinde bu alanları NULL olan tek kayıt, SQL ile yazılan 1230'du.

### Detay alanları

- **`Turu=1` (stok kartlı satır):** `KartId` → `StokKarti.Id`, `KdvYuzdesi` = kartın `KdvOrani`, `StokBirimId` = kartın `StokBirim`, `Miktar = BirimKatsayi = KalanMiktar`, `Tutar=0`, `SatirKdvMatrahi=0`, `Yazdirma=0`, `SiraNo` 1'den başlayarak artar. `BirimFiyat` boş bırakılır (fiyatı satınalma girer).
- **`Turu=5` (serbest satır):** `KartId` NULL; `Aciklama`'ya malzeme adı ya da ürün linki yazılır (kullanıcılar burada sıkça web linki kullanıyor). `Miktar` ve `KalanMiktar` dolu olur.
- **`Turu=3`:** Az kullanılıyor (6 kayıt), incelenmedi.
- `KalanMiktar`, talep siparişe dönüştükçe düşüyor; Tamamlandı durumundaki taleplerde 0.

### Ekran davranışı

- SQL ile eklenen kayıt, açık CEO oturumunda **görünmez**; CEO kapatılıp açılınca listede görünür (önbellek).
- "Bu talep zaten istendi mi?" kontrolü için kullanıcı **son 2 ayın** taleplerine bakılmasını istedi (durum fark etmeksizin). Kontrolde alternatif/mükerrer stok kodları da taranmalı; aynı vida farklı kartlarla istenmiş olabiliyor (örn. M2x5 için `HMVİDA0031` / `HMVİDA0004`).

---

## Sene Sonu — Eksi Bakiyeli Reçeteler ve Fatura Bazlı Üretim Emri (`tools/sene_sonu_uretim/`, 2026-11-11)

**Amaç:** Satılıp üretim girişi yapılmamış (bakiyesi eksi) reçeteli mamulleri, eksiye düşüren **satış faturasının içeriğiyle birebir** üretim emri açarak kapatmak; sonra alt malzemede eksiye düşenleri muhasebeye toplu bildirmek.

**Scriptler** (hepsi `C:\yeni-erp`'den çalıştırılır):
- `analiz.py <data.pkl>` — reçeteler, tüm kart bakiyeleri (Üretim Eksik Stok formülü), açık emirler → pickle.
- `rapor.py`, `satis.py`, `plan.py <data.pkl> <xlsx>` — analiz Excel'i (1–11. sayfalar): kademeli net ihtiyaç (low-level code), ürün bazında satış-stok, eksiye düşüren hareketler, fatura bazlı plan.
- `gen_plan.py <data.pkl> <plan.json>` — **fatura miktarıyla birebir** emir planı. Eksik miktar FIFO ile faturalara dağıtılır; eksiye düşüren her fatura = 1 emir, miktar = fatura miktarı. Yarı mamul satırı (HatTipi=2) kronolojik netlemeyle (eski fatura önce stoğu kullanır) eklenir. Emir tarihi = fatura tarihi − 1 gün (hafta sonu → Cuma). Çok hatlı reçete ve reçetesiz mamulde `uyari` dolar.
- `emir_yaz.py <plan.json> PLAN-xx [--commit]` — tek emri yazar; `--commit` yoksa transaction geri alınır. Uyarılı plan, SeriNoTakibi açık kart veya aynı fatura için önceden açılmış emir (SurecDipnot'ta fatura no) varsa yazmaz.

**CEO ERP üretim emri yapısı (yerel emirlerden çözüldü, salt okuma ile):**
- `UretimEmri`: `Kodu = 'ŞİRKET.' + gün + ay + yıl (sıfırsız, OLUŞTURMA tarihi) + '-' + günlük sıra` (ör. 10.9.2026 → `ŞİRKET.1092026-1`). `UretimYontemi=1`, `UretimTeknigi=1`, `DurumId=3` (Devam Ediyor; 5=Tamamlandı), `Acik=0`, `PlanlananBas/Bitis = emir günü 00:01 / 23:59`, `CreatedBy=ModifiedBy`, `CreationTime=ModificationTime` (NULL bırakılmaz). Proje/Sipariş/Müşteri alanları yerel emirlerde de boş.
- Açıklama düzeni: `"ÜRÜN ADI + CARİ"`. Biz `SurecDipnot`'a `Fatura: <no> (<tarih>) - <cari>` yazıyoruz (fatura izlenebilirliği + mükerrer koruması).
- `UretimEmriHatPlani`: HatTipi=1 ana ürün, HatTipi=2 aynı emirde üretilen yarı mamul. `Miktar=1`, `TalepMiktari=üretilecek adet`, `Birim=TalepBirim=kart birimi`, `StokDepoId=2`, `sira`.
- `UretimEmriHatPlaniGirdi`: aktif reçetenin `UretimReceteHatPlaniGirdi` satırlarının birebir kopyası — `Miktar` (birim başı), `TalepMiktar = Miktar × adet` (SabitMiktar ise Miktar), `StokBirim=BirimId`, `StokDepoId=DepoId`, `FireOrani`, `SabitMiktar`, `GarantiKapsami=GarantiKapsaminda`, `Yazilmasin=0`. 230063'te yerel emirle 27/27 satır aynı çıktı.
- `UretimEmriTarihce`: `'Üretim emri hareketi durumu değişti.Eski durum : BOŞ Yeni durum : Devam Ediyor'`, `YeniUretimDurumId=3`, `IsOnay=0`.
- **Stok hareketi yazılmaz.** 16 (Üretimden Giriş) / 17 (Üretime Çıkış) hareketleri CEO'da hat tamamlanınca oluşur ve `UretimEmriHatPlaniStokHareketleri` (UretimHatPlaniTuru 0=giriş, 1=çıkış) ile bağlanır. "Devam Ediyor" emirde bile tamamlanmış YM hatlarının hareketleri olabilir.
- Dört tabloda Id IDENTITY, trigger yok.

**Yazılan emirler (2026-11-11, hepsi Devam Ediyor, stok hareketi yok):**

| Kod | Id | Plan | Emir tarihi | Fatura | Ürün(ler) |
|---|---|---|---|---|---|
| ŞİRKET.11112026-1 | 210908 | PLAN-15 (deneme, kullanıcı CEO'da onayladı) | 02.11.2026 | GEA2026000000106 Oğuz Yılmaz | 230063 ×1 + YM 0004/ÇBK0001 ×1 |
| ŞİRKET.11112026-2 | 210916 | PLAN-04 | 01.07.2026 | GEF2026000000040 5. Ana Bakım | 230129 ×1 + 8 YM (GMP-200-2405xx/2406xx) |
| ŞİRKET.11112026-3 | 210917 | PLAN-06 | 31.07.2026 | GEA2026000000077 İznik Bld. | 230064 ×10 |
| ŞİRKET.11112026-4 | 210918 | PLAN-09 | 30.09.2026 | GEF2026000000057 MKE | 230136 ADLAS ×1 (506 girdi: 391 stok + 115 masraf) |
| ŞİRKET.11112026-5 | 210919 | PLAN-11 | 07.10.2026 | GEF2026000000062 Bilişim | 230063 ×5 |
| ŞİRKET.11112026-6 | 210920 | PLAN-14 | 02.11.2026 | GEA2026000000105 Nazar | 230063 ×1 + YM ×1 |
| ŞİRKET.11112026-7 | 210921 | PLAN-16 | 02.11.2026 | GEA2026000000107 Melekli Bld. | 230063 ×4 + YM ×4 |
| ŞİRKET.11112026-8 | 210922 | PLAN-17 | 04.11.2026 | GEF2026000000067 Genç Teknoloji | 230063 ×40 + 230064 ×10 + YM ×50 |

| ŞİRKET.11112026-9 | 210927 | PLAN-05 (çok hatlı deneme, onaylandı) | 02.07.2026 | GEF2026000000042 Otokar | 230022 ×37 + 14 YM |
| ŞİRKET.11112026-10 | 210933 | PLAN-02 | 07.04.2026 | GEA2026000000037 Caracal | 230032 ×1 |
| ŞİRKET.11112026-11 | 210934 | PLAN-07 | 01.09.2026 | GEF2026000000051 Otokar | 230022 ×32 + 17 YM |
| ŞİRKET.11112026-12 | 210935 | PLAN-08 | 15.09.2026 | GEF2026000000053 TEZ | 230010 Lüp ×45 + 6 YM |
| ŞİRKET.11112026-13 | 210936 | PLAN-12 (kısmi) | 15.10.2026 | GEF2026000000063 FAEM | 260002 ×40 + YM; **230093 ×20 reçete gelince bu emre eklenecek** |
| ŞİRKET.11112026-14 | 210937 | PLAN-13 | 30.10.2026 | GEF2026000000065 Otokar | 230022 ×42 + 17 YM (fatura 42; notta seri 0094–0136 = 43) |

**Düzeltilen yerel emir:** `ŞİRKET.1092026-3` (TUSAŞ, Devam Ediyor) sira 5 `KartId` 230013 (L v04) → 230027 (L v01) — fatura GEF2026000000032 ile birebir; satırda stok hareketi yoktu. Not: aynı emrin 230016 satırında girdiler iki kez yazılmış (96 satır, çoğu mükerrer) — dokunulmadı.

**Çok hatlı reçete kuralı:** CEO, reçeteden emir açınca her reçete hattının KARTINI üretir (230022 reçetesi → 230016 + 230033; 230027 reçetesi → 230013). Bu yüzden ana hat = satılan mamul (230022/230027), girdiler tüm hatlardan düzleştirilir; başka hatta girdi olarak tüketilen hat kartı (230027'de 240502) alt hat sayılır. Reçetesi olmayan ama `KOD:XX` operasyon kartı olan parça eksikse operasyon kartlarıyla HatTipi=2 satırı açılır (yerel Lüp emri ŞİRKET.2442025-14 düzeni). Tipi=0 girdisiz alt hat kayıtları (Lüp YM'leri) hat sayılmaz.

**Bilinçli dokunulmayan:** 230063 eski açık emirleri Bilişim `1092026-1` (×10) ve AES `962026-25` (×5) — muhasebe mailinde not edilecek.

| ŞİRKET.11112026-15 | 210940 | PLAN-01 | 24.12.2025 | GEA2025000000119 Van Bld. | 230111 ×1 + YM KRT0066/0078 |
| ŞİRKET.11112026-16 | 210941 | PLAN-10 | 01.10.2026 | GEF2026000000059 FAEM | 230094 ×1 + YM KRT0075/76/77 |

`ŞİRKET.11112026-13` (FAEM) sonradan `emir_esitle.py` ile 230093 ×20 eklendi, YM KRT0004 11→32, ÇBK0001 27→48.

**Yazılan reçeteler (2026-11-11, `recete_yaz.py`):** 230111 (Id 110346, kaynak emir ŞİRKET.912026-2), 230094 (110347, kaynak 25102021-10), 230093 (110348, kaynak 2172020-4). Hat = ürünün kendisi (Tipi=1), girdiler kaynak emrin birim başı miktarları. Pasif kartlar kullanıcı kararıyla değiştirildi: HMGMDDAL009→YMGMÇBK0001, HMGMDDAL086→YMGMDPK0001, HMGMDDAL002 (diplik takım)→YMGMÇBK0001+YMGMDPK0001. `UretimReceteHatPlaniGirdi.Yazdirma` NOT NULL — `sw/erp_handler.py` bu alanı yazmıyor (default'a güveniyor).

**TUSAŞ emri ŞİRKET.1092026-3 ek düzeltmeleri (`tusas_duzelt.py`):** 230016 satırındaki girdiler 230016 reçetesinden iki kat gelmişti (reçetenin kendisi 96 satır/47 tekil) → 48 mükerrer girdi silindi; 230027 için 8 YM (2405xx + 240677) ve 230016 için 5 YM (230605 ×2, 230610/612/613/614) hattı eklendi.

**Muhasebe listesi (`muhasebe_eksi_liste.py` → `muhasebe_eksi_malzeme_20261111.xlsx`):** emirler tamamlandığında bakiye = bugünkü bakiye + hat üretimleri − girdi tüketimleri (Tipi≠2). Sonuç: 91 satın alma kalemi (~509 bin ₺) + 46 operasyon kartı (~208 bin ₺) eksiye düşer; yarı mamul eksisi yok. Ek sayfalar: emirlerle ilgisiz 4 eksi kart, notlar.

**Muhasebe kontrolü (`muhasebe_kontrol.py "<gönderilen liste>.xlsx" <çıktı>.xlsx [gönderim tarihi]`, salt okuma):** gönderilen listedeki her kalem için gönderimden sonra kaydedilen hareketleri (`StokHareket.CreationTime >= gönderim`), bugünkü bakiyeyi ve emirler sonrası bakiyeyi karşılaştırır; durum Düzeldi / Kısmen / Giriş yok. Girişin `BelgeTarihi` kalemi tüketen en erken emir tarihinden sonraysa uyarı verir. 2026-11-20 sonucu: muhasebe 137 kalemin hepsini tek fişle girmiş: `SYM202600003` (IslemKodu=20, belge tarihi 19.01.2026, kayıt 19.11.2026, Depo 2, ≈1,18 M ₺). Miktarlar listeyle birebir. 15 kalem yalnız Van emrinde (24.12.2025) kullanılıyor, yani giriş emirden sonra tarihli.

**Mükerrer girdili aktif reçeteler (düzeltilmedi):** 230016, 230033, 230037, 230038, 230040, 230107, GMP-300-230001, MMPBIŞIK01, MMSBIŞIK002, YMPKIŞIK003, YMTKANCA01.

**Açık konular:** çok hatlı reçeteler (230022, 230027, Lüp yarı mamulleri) için hat eşlemesi henüz yapılmadı; reçetesiz mamuller 230093/094/111; TUSAŞ açık emrinde v04↔v01 farkı; Caracal 230032 kapalı emir girişsiz; Bilişim/AES açık 230063 emirleri.

---

## Bordro / Personel Maliyeti ve CEO Paylaşım Klasörü (2026-11-11, salt okuma)

**Bordro ticari firmada (504) değil, `[500]` GEMPA ELEKTRO firmasında hesaplanıyor.** 504'te personel kartları var ama ücret ve bordro boş. 504 muhasebesinde maaş yalnızca toplu ödeme olarak görünüyor (`335.01.116`).

| Tablo (`[500].dbo`) | Ne |
|---|---|
| `BordroDonem` | Yil, Ay (2026'da Ekim'e kadar her ay var) |
| `PersonelHesaplananBordro` | Kişi-ay: NetUcret, BrutKazanc, SgkIsverenPrimi, IssizlikIsverenPrimi, YararlanilanTesvikTutari1/2, SgkGun |
| `PersonelGirisCikis` | PersonelDepartmanId, GirisTarih, CikisTarih (`PersonelGirisCikisId` ile bordroya bağlı) |
| `PersonelDepartman` | 20 Direkt İşçilik · 30 Üretim · 40 Hizmet Üretim · 60 Pazarlama-Satış · 70 Genel Yönetim |
| `PersonelBordroBilgi` | Ucreti (net anlaşılan ücret), UcretSekli |

İşveren maliyeti = `BrutKazanc + SgkIsverenPrimi + IssizlikIsverenPrimi − teşvikler`. `[507]` GEMPA ÖZEL firmasında 35 kişilik kopya kart var, hesaplanmış bordro yok.

**`\\Win-3fatbi9rqaa\ceo` klasörü:** Ceo.exe v8.17.0.4 (DevExpress 20.2, EF6, CefSharp); `data\` altında SQL veri dosyaları (61 mdf; `CeoCommon_1.LDF` ≈ 33 GB); `Yedek\` (son `504.bak` 05.10.2026, dönem DB yedekleri 16.03.2026); `Scripts\` (CeoCommon/Firma/Donem/View/Menu şema scriptleri); `CustomScripts\MRP\`; `Log\` (günlük Ceo/Common/Datakontrol logları); `*Design\` (rapor tasarımları). ⚠ `Ceo.exe.config` içinde `sa` bağlantı dizesi şifresiyle düz metin olarak duruyor.

---

## Barkod / Stok Etiketi (`tools/etiket/`, 2026-11-23, salt okuma)

Alınan donanım Zebra ZD220t (ZPL, USB, 203 dpi) ve Zebra DS2278 2D okuyucudur (önceki hedef ZT231 idi). Etiketlerde yalnızca QR kod kullanılır (2026-11-24 kararıyla çizgili Code128 barkod kaldırıldı). Etiket ölçüsü henüz kesin değil, betik ölçüyü parametre olarak alır.

**Barkod içeriği = `S` + `StokKarti.Id` (6 hane)**, örneğin `S326552`. İçerik stok kodunun kendisi değil, çünkü:
- aktif kodların 915'inde Türkçe karakter, 162'sinde boşluk var; 2 kodda kontrol karakteri (`S<0x1F>_H66488S5`), 1 kodda uzun tire (`NR 6028 – 2R2`), 3 kodda `\` var;
- kod uzunluğu 2 ile 37 karakter arasında değişiyor; 37 karakterlik bir kod Code128'de 8–9 cm ediyor;
- okuyucu klavye taklidi yaptığı için Türkçe Q düzende `İŞÇ:-/_` karakterleri bozuk gelebiliyor;
- `CLF6045NIT-470M-D` kodu iki ayrı aktif kartta mükerrer.

Kullanıcı kararı (2026-11-23): stok kodlarına ve adlarına şimdilik dokunulmayacak. `Barkod1` ve `Barkod2` (StokKarti) ile `StokBarkod` tablosu boş, onlara da yazılmıyor. Kod, ad ve birim etikete okunur yazı olarak basılır. Önekler ileride başka etiket türlerine genişletilebilir: `R` raf/lokasyon, `E` iş emri.

**Kapsam:** 11.743 aktif kartın 9.397'si hareket görmüş, 2.970'inin bakiyesi sıfırdan büyük (`stok_guncel_bakiyeleri`). `RafNumarasi` alanı neredeyse boş, sadece 1 kartta dolu.

```
python tools/etiket/etiket.py --kod GMP-200-240431 --kod HMVİDA0015   # seçili kartlar
python tools/etiket/etiket.py --bakiyeli --olcu 50x25 --png 0           # bakiyeli tüm kartlar
python tools/etiket/etiket.py --id 326552 --olcu 30x15 --dpi 300
python tools/etiket/etiket.py --kod X --yazici <IP>                      # doğrudan yazıcıya (9100)
python tools/etiket/etiket.py --coz S326552                              # okutulan değer → kart
```

**Raf / konum etiketi (`tools/etiket/raf_etiket.py`, 2026-12-03):** ERP'ye bağlanmaz. `A1, A2 … B1 …` sırasıyla raf etiketi basar. Solda QR (içerik = etiket metni), sağda büyük kalın yazı. `barkod/etiket.py` içindeki ZPL kaçışı ve USB gönderimini kullanır. Parametreler: `--harf A-C|A,D`, `--sayi 1-10|1,3,5`, `--liste A1,A7,B12`, `--ayrac -` (A-1), `--hane 2` (A01), `--kopya`, `--olcu 70x30`, `--dpi 203|300`, `--qr-yok`, `--usb [yazıcı]`. `--usb` verilmezse yalnız ZPL üretir.

```
python tools/etiket/raf_etiket.py --harf A-C --sayi 1-10 --usb
```

**Yerleşim (Yalnız QR — 2026-11-24):** Solda QR kod (`S######`), sağ sütunda yalnızca üstte kalın/büyük stok kodu (sığması için otomatik küçültülür) ve altında stok adı (en fazla 5 satır) yer alır. Çizgili Code128 barkod ve alttaki `S###### BİRİM` yazısı kaldırıldığı için etiket üzerinde yalnızca QR kod, stok kodu ve stok adı görünür (`S######` değeri sadece QR kodun içinde arka planda taşınır). ZPL'de `^CI28` (UTF-8), `^FH` ile `\ ^ ~` kaçışı ve `^BQN,2,mag` kullanılır.

**Henüz doğrulanmadı (yazıcı gelince):** yerleşik font 0'ın Türkçe karakterleri (`ğ ş İ ı`) basıp basmadığı. Basmazsa `--font E:TT0003M_.TTF` ya da yazıcıya yüklenecek bir Unicode font kullanılacak. `^BQ` QR'ın üst boşluk kayması da kontrol edilecek. PNG önizleme Arial Narrow ile yapılan yaklaşık bir çizimdir.

**SİPARİŞ EDİLDİ (2026-11-23):** ZT231 yerine aşağıdaki set alındı:
- **Yazıcı:** Zebra ZD220t: termal transfer, 203 dpi, yerel ZPL, **yalnızca USB** (Ethernet yok).
- **Etiket:** Labelika 70×30 mm kuşe zarf etiketi (hepsiburada), ruloda 1.500 adet. Miktar aktif/bakiyeli stok sayısına göre belirlenecek.
- **Okuyucu:** Zebra DS2278 kablosuz (Bluetooth) kit, stand ve USB ile.

**Açık kalanlar:**
- **Ribon:** Dijital Barkod Wax Ribon 110 × 74 m, wax out, 1/2" kuka (hepsiburada) eklendi. Bir ribon yaklaşık 2.200 etiket basar, sayısı etiket rulosu sayısına göre belirlenir.
- **Etiket kukası:** ZD220t 12,7 ve 25,4 mm kuka alır. 38 mm ve üstü kukalar sorunlu olabilir; satıcıya sorulacak.
- **USB yazdırma:** EKLENDİ (2026-11-24): `etiket.py --usb [yazıcı adı]` ZPL'i Windows kuyruğuna RAW gönderir (`win32print`). Ad verilmezse adında Zebra/ZD/ZDesigner geçen yazıcı seçilir. Yazıcı gelince denenecek.
- **DS2278:** 123Scan ile Türkçe Q klavye ayarı yapılıp `S######` okuma testi yapılacak (iade süresi içinde).
- Varsayılan ölçü 70x30 / 203 dpi'dir (solda QR, sağda kod + ad).

**Aday sarf malzemesi:**
- **Etiket:** Labelika 70×30 kuşe (ribonsepeti.com), akrilik yapışkan, 40 mm kuka, ruloda 1.500 adet, en az 14 rulo, 138 ₺ + KDV. Fiyatın birimi (rulo mu) teyit edilecek. Termal transfer, ribon gerekiyor. ZT231'e uygun: kuka 25–76 mm, basılabilir en fazla genişlik 104 mm, rulo dış çapı en fazla 203 mm.
  - Satıcıya sorulacak: tek sıra mı, dışa sarım mı, etiketler arası boşluk var mı.
  - Yağlı, ıslak ortamda ya da doğrudan metal parçada kuşe yerine PP etiket kullanılmalı.
- **Ribon:** ZT231 için 1" (25,4 mm) kuka, **dışa sarım (ink-out)**, 300 veya 450 mt (en fazla 450 mt), 70 ya da 80 mm genişlik, tercihen wax-resin. 74 mt'lik kısa ribonlar masaüstü yazıcılar içindir, ZT231'e uymaz. 300 mt ribon yaklaşık 9.000 adet 70×30 etikete yeter.

**Alınacak kararlar:**
- **Donanım:** yazıcı 203 mi 300 dpi mı (30x15 gibi küçük etiket gerekiyorsa 300); 2D okuyucu kablolu mu kablosuz mu, Türkçe Q klavye ayarı var mı; tek etiket ölçüsü mü, küçük parçalar için ikinci bir ölçü de mi; kuşe mi PP mi; wax mı wax-resin mi.
- **Etiket içeriği:** şu an yalnızca QR, stok kodu ve stok adı var. Proje, depo veya tarih gibi alanlar eklenecek mi?
- **Süreç:** kapsam (bakiyeli 2.970 kart mı, hareket görmüş tüm kartlar mı); yeni stok girişinde etiketi kim ve ne zaman basacak; etiket nereye yapışacak (parça, kutu/poşet, raf); raf/lokasyon etiketi olacak mı.
- **Program:** okut-gör ve sayım modu ekranları; ayrı program mı, yeni sekme mi; ERP'ye yazma (Barkod1, depo hareketleri) ileride düşünülecek mi.

**Sonraki adımlar:** etiket ölçüsü ve içeriği kesinleşince sabitlenecek. Okut-gör ekranı (kart, depo bakiyeleri, reçete kullanımı) ve sayım modu (yerel kayıt, ERP bakiyesiyle fark raporu) yapılacak; ERP'ye yazma yok.

---

## CEO Barkod — Ayrı Program (`barkod_app.py`, `barkod/`, 2026-11-24)

**Kullanıcı kararı:** barkod işlemleri CEO ERP Araçları'na gömülmeyecek, **ayrı bir program** olacak (ileride ayrı exe). Ortak kullandığı tek şey DB katmanı (`config.py`, `db/`). Ekran **depo PC'sinde personel** tarafından kullanılacak.

**Çalıştırma:** `python barkod_app.py`. Okuyucu klavye kaması (HID) gibi çalışır: barkodu okutma kutusuna yazar ve Enter gönderir. Cihaz yokken `S468311` veya stok kodu yazıp Enter'a basmak aynı işi görür. Barkodda yalnız ASCII var (`S`+rakam), bu yüzden Türkçe Q düzeninden etkilenmez. `ş`/küçük harf de tolere edilir.

| Dosya | İçerik |
|---|---|
| `barkod/kod.py` | `barkod_degeri`, `barkod_coz`, `coz`, `coz_mesaj`, `okutma_coz`: barkod ya da birebir stok kodu → kart Id (`'ok'` / `'yok'` / `'mukerrer'`). |
| `barkod/etiket.py` | ZPL üretimi (`zpl_uret`, `toplu_zpl_uret`, `^PQ` çoklu kopya), yerleşim (`yerlesim_hesapla`), bellek/dosya PNG önizleme (`png_bytes_uret`, `png_uret`), Windows USB RAW yazdırma (`kurulu_yazicilar`, `usb_yaziciya_gonder`), depo bazlı bakiyeli kart sorgusu (`depo_bakiyeli_kartlar`). `tools/etiket/etiket.py` CLI de buradan import eder. |
| `barkod/sorgu.py` | `depo_bakiyeleri(conn, kart_idler=None, depo_id=None, tarih=None)` → `{(kart, depo): miktar}`; `kart_bilgi` (depo bakiyeleri, reçete kullanımı + adet + hat, dolaylı mamuller, son hareketler); `recete_kullanim`; `depolar`; `kart_ozetleri`; `ISLEM_ADI`. |
| `barkod/sayim.py` | `SayimOturumu`: her okutmada JSON'a atomik kayıt (`<config klasörü>/barkod_sayim/`), yarım kalanı açma, `excel_yaz` (Sayım: sayılan/sistem/fark + Sayılmayanlar: depoda bakiyesi olup okutulmayanlar). |
| `barkod/recete.py` | Faz 3: `aktif_mamuller`, `hat_planlari_getir`, `hat_girdileri_getir`, `recete_taslak_hazirla`, `recete_yaz(conn, tz, commit)`: seçili aktif reçetenin mevcut hat planına `Tipi=1` stok bileşeni ekler veya mevcut tekil girdinin miktarını artırır; `commit=False` deneme yazımı (ROLLBACK), `commit=True` işlem öncesi JSON yedeği (`recete_barkod_yedek_*.json`) + `UretimRecete.ModifiedBy/ModificationTime` güncellemesi. |
| `barkod/ui/etiket.py` | `EtiketSayfasi` (seçili depo veya tüm şirket kartlarını bakiye 0/eksi dahil getirme, reçeteden parça getirme, arama, çoklu seçim, kopya adedi, canlı PNG önizleme, tekli test baskısı, toplu USB yazdırma, ZPL kaydetme) + `ReceteEtiketDialog` + `EtiketTekliDialog` (Sorgula ve Sayım ekranlarından tek tıkla etiket basma). |
| `barkod/ui/recete.py` | `ReceteSayfasi`: mamül ve hat planı seçimi, sağda seçili grubun mevcut reçete girdileri, solda okutulan parçalar (mevcut miktar / eklenecek / yeni miktar), "Kontrol et" (ROLLBACK) ve onaylı "CEO'ya kaydet". |
| `barkod/ui/ana_pencere.py` | `BarkodPencere`: mod düğmeleri (Sorgula, Sayım, Giriş, Çıkış, Transfer, Etiket, Reçeteye ekle — tamamı açık), büyük okutma kutusu (yeşil/kırmızı yanıp söner, hatada bip). |

**Depo bazlı bakiye** (`depo_bakiyeleri`): satırdaki depo (`shd.DepoKartId`) başlıktan önceliklidir. 23'te `DepoKartId` çıkar, `KarsiDepoKartId` girer. Faturaya dönüşmüş irsaliye (`FaturaId` dolu) sayılmaz, kısmi fatura `FaturaDetayId` ile düşülür. Doğrulama (2026-11-24): 3.000 kartta depolar toplamı `stok_guncel_bakiyeleri` ile **birebir** (fark 0). Tüm depo×kart bakiyesi ~0,5 sn, tek kart sorgusu 0,3–1 sn.

**Depolar (`StokDepoKarti`: Id, DepoNo, Adi, BolgeId, YetkiliPersonelId, LotsuzCikisaIzinVer, RafsizCikilmaz):** 2 MERKEZ DEPO, 3 ANONS, 4 PORTATİF, 10004 OPTES, 10005 LRF, 10006 LABİT, 10007 CEPTE ANONS, 10008 SABİT IŞIK KAYNAĞI, 10009 LADİT, 10010 ADLAS, 10011/10015 TEZ-ASSAN BOMBA TAŞIMA, 10012 BORESIGHT SP/KAMERALI/BORESIGHT L, 10013 LRF 6002, 10014 LABİT V02, 10016 ADLAS-T, 10017 ADLAS-MKE, 10018 LABİT-BARUTÇU, 10019 TLSS, 10020 TOP DÜRBÜNÜ, 10021 VERİCİ (21 aktif depo).

### Barkod fiş kalıpları (Faz 0 keşfi, CEO'nun kendi yazdığı fişlerden)

İşlem adları DB'de yok (enum Ceo.exe içinde). Giriş/çıkış yönü `dbo.StokHareketIsGiris(@tur)` fonksiyonunda. Kullanılan kodlar ve çıkarım:

| Kod | Yön | Seri / örnek | Anlam (çıkarım) | Adet / son kullanım |
|---|---|---|---|---|
| 18 | çıkış | seri yok, Not "…FİRE OLDU", MusteriKartId + PersonelId dolu | Fire çıkışı | 11 / 2025-01 |
| 19 | çıkış | `İRS`/`IRS`, Not "GARANTİ KAPSAMINA…" | Sarf / garanti çıkışı | 198 / 2024-12 |
| 20 | giriş | `SYM`, Not "SAYIM FARKI GİRİŞLERİ" | Sayım fazlası girişi | 138 / 2026-06 |
| 21 | çıkış | `SYMCKS` | Sayım eksiği çıkışı | 23 / 2025-12 |
| 22 | giriş | seri yok, 2018 | Devir / sayım girişi (eski) | 11 / 2018 |
| 23 | transfer | seri yok, BelgeSiraNo artan sayaç (435565…) | Depolar arası transfer | 101 / 2026-09 |

**CEO'nun yazdığı alanlar** (sıfır/boş olmayanlar):
- **Başlık (`StokHareket`):** `Aktif=1, IslemKodu, BelgeTarihi, BelgeSiraNo, DepoKartId, [KarsiDepoKartId], ToplamTutar=NetTutar, CreatedBy/ModifiedBy, MusteriBolgeId=2, HareketBolgeId=2, [Notlar], [BelgeSeriNo]`.
- **Detay (`StokHareketDetay`):** `Aktif=1, Turu=1, HareketId, IslemKartId, StokBirimId, Miktar, BirimFiyat, Tutar, DepoKartId, [KarsiDepoKartId], BirimKatsayisi=Miktar, MaliyetTarihi=BelgeTarihi, MaliyetTutari=Tutar, IslemKodu (detayda da), KalanMiktar=Miktar, [KdvOrani], [DepoTransferTalepDetayId]`.
- **Transfer (23):** `BelgeTarihi` saatli (oluşturma anı), BirimFiyat = maliyet. Talepten çevrildiyse `DepoTransferTalepDetayId` dolu.

**CeoCommon.dbo.Kullanici:** `UserId` (GUID), `UserKod`, `Name`, `Surname`, `Active`; ayrıca `AndroidKey`, `CeoWebApkYetkilisi` alanları var. CEO'nun kendi mobil/web uygulaması olabilir (`StokHareket.IsMobil`, `StokKarti.MobildeGorunsun`); kullanımı 0 kayıt. **CEO firmasına soruldu (2026-11-24): mobil/barkod desteği YOK** → barkod işlemleri tamamen kendi programımızla yapılacak.

**Fazlar:**
- **Faz 1 BİTTİ (2026-11-24):** Sorgula + Sayım + etiket USB çıkışı. ERP'ye yazmaz.
- **Faz 2:** Giriş / Çıkış / Transfer doğrudan stok fişi (kullanıcı kararı). **Fiş türleri (kullanıcı, 2026-11-24): serbest giriş = 20 Sayım fazlası, serbest çıkış = 21 Sayım eksiği, transfer = 23.** Kalıp `tools/sene_sonu_uretim/hat_kapat.py`'den alınacak, önizleme + onay, eksiye düşürmez.
- **Faz 2 YAZILDI (2026-11-24), henüz gerçek fiş yazılmadı:**
  - `barkod/fis.py`:
    - `taslak_hazirla(conn, islem, depo, karsi_depo, tarih, [(kart_id, miktar, elle_fiyat|None)], notlar, kullanici_guid)` hesaplar ve kontrol eder, yazmaz.
    - `fis_yaz(conn, taslak, commit)`: tek transaction; `commit=False` deneme modudur (yazar, kontrol eder, ROLLBACK).
  - **Kalıp:**
    - Başlık: `BelgeSeriNo` (20 `SYM`, 21 `SYMCKS`, 23 boş). `BelgeSiraNo` = aynı tür+serinin en son (Id'ce) fişinin numarası + 1, `UPDLOCK`.
    - 20/21'de `BelgeTarihi` gece yarısıdır. 23'te bugünse oluşturma anı, geçmiş tarihse 12:00.
    - Başlıkta ve detayda `DepoKartId`/`KarsiDepoKartId` yazılır.
    - Detaylar tek tek eklenir. Her execute'tan sonra `_bosalt` ile bekleyen sonuçlar tüketilir: eski `{SQL Server}` sürücüsü MARS desteklemiyor, yoksa "Bağlantı diğer bir hstmt sonuçları ile meşgul" hatası verir.
  - **Maliyet:** 21/23'te kaynak depoda depo bazlı FIFO (`hat_kapat.py` ile aynı). 20'de fiyatı >0 olan son giriş/transfer birim fiyatı; elle düzeltilebilir.
  - **Engeller:**
    - Pasif kart, birimsiz kart, miktar ≤ 0.
    - Çıkış/transferde kaynak depo bakiyesi (belge tarihi ve bugünün küçüğü) yetersizse. Örnek: Merkez perçin −232 → engellendi.
    - Transferde aynı depo seçilmişse.
    - Kullanıcı yoksa ya da açıklama boşsa; açıklamada "Claude" geçemez.
  - **Yazım sonrası kontroller** (sorun varsa ROLLBACK):
    - Şirket bakiyesi beklenen kadar değişmeli (20 +, 21 −, 23 0).
    - `StokKumulatif` değişimi beklenene eşit olmalı (önceden farklı olan kartlar için önce/sonra farkı; ±0,011).
    - Kaynak depo eksiye düşmemeli.
  - **Ekran** (`barkod/ui/hareket.py`): Giriş / Çıkış / Transfer sayfaları; sağ üstte CEO kullanıcısı seçimi (`CeoCommon.dbo.Kullanici`, `barkod_ayar.json`'da hatırlanır).
    - "Kontrol et" deneme yazımı yapar. "CEO'ya kaydet" özet onayı alır, yeniden hesaplar, sonra COMMIT eder.
    - Liste, depo veya tarih değişince kontrol düşer.
    - Kaydedilen her fiş `barkod_fis_gunlugu.jsonl`'a da yazılır.
  - **Deneme testleri:** 23 ANONS→Merkez, 21 Merkez, 20 Merkez (elle fiyat dahil) temiz geçti. Kalıcı kayıt 0. Geri alınan denemeler Id boşluğu bırakır (zararsız).
- **Faz 1-2 düzeltmeleri (2026-11-24 inceleme):** (1) sayım Excel'i eksi bakiyeli sayılmayanları da gösterir (`abs`); (2) biten sayım "Sayım aç" ile yeniden açılıp Excel alınır (`oturumlar()`); (3) mükerrer kod → "barkodu okutun" mesajı (`kod.py` `coz`/`coz_mesaj`, "yok"/"mukerrer" ayrımı; `hareket.py` de hizalandı); (4) bağlantı öncesi "Yeni sayım" uyarısı; (5) elle yazılan kod da pasif kartı bulur (barkodla tutarlı); (6) sorgu iş parçacığı kendi kısa ömürlü bağlantısını açar (paylaşımlı bağlantı çakışması biter). `okutma_coz` geriye dönük korundu.
- **Program içinden etiket basımı (2026-11-24):** Etiket çekirdeği `barkod/etiket.py`'ye taşındı (`tools/etiket/etiket.py` CLI korundu). `CEO Barkod`'a **Etiket** modu (`barkod/ui/etiket.py`) eklendi: seçili depo (ör. Merkez, ANONS) veya tüm şirket için bakiyesi > 0 aktif kartları arka planda yükleme, kod/ad süzme, görünenleri seçme/kaldırma, kopya adedi (`^PQ`), canlı PNG önizleme, tekli test baskısı, USB RAW toplu yazdırma ve `.zpl` kaydetme. Ayrıca **Sorgula** (`Etiket Bas…`) ve **Sayım** (`Seçiliye etiket`) ekranlarına `EtiketTekliDialog` kısayolu eklendi. Yazıcı/ölçü/DPI/font tercihleri `barkod_ayar.json`'da saklanır; ERP'ye yazmaz.
- **Etiket kaynakları (2026-11-24):** "Bakiyeli Kartları Getir (> 0)" düğmesi **Kartları Getir** oldu ve artık bakiye 0 ve eksi kartları da getiriyor (`barkod/etiket.py::depo_kartlari`). Depo seçiliyse o depoda hareketi olmuş (transfer hedefi dahil) aktif kartlar gelir, bakiye o deponun bakiyesidir. TÜM DEPOLAR seçiliyse hareketi olmayanlar dahil tüm aktif stok kartları gelir. Eksi bakiye kırmızı, sıfır gri görünür. Canlı ölçüm: Merkez 9.273 kart (2.864 pozitif, 61 eksi), tüm şirket 11.751 kart; pozitif sayılar eski fonksiyonla birebir aynı. `depo_bakiyeli_kartlar` CLI (`--bakiyeli`) için korundu. Yeni **Reçeteden Getir…** düğmesi (`ReceteEtiketDialog`, `barkod/recete.py::recete_etiket_kalemleri`) aktif mamül reçetesini seçtirir. Masraf (Tipi=2) ve StokKarti'ye girilmiş `P:XX` operasyon kodları alınmaz. Çok hatlı reçetede hat grubu kartları da eklenir, ancak bileşenleri zaten aynı reçetede olduğu için tekrar açılmaz. "Alt reçeteleri de aç" seçiliyse kendi aktif reçetesi olan bileşenler en fazla 8 seviyeye kadar, döngü korumalı açılır. Mamülün kendisi isteğe bağlıdır. Etiket adedi iki şekilde belirlenir: her parçaya 1 etiket ya da `reçete miktarı × üretim adedi` (yukarı yuvarlanır, en fazla 500). İkinci seçenek yalnız ADET birimli parçalarda uygulanır; KG/METRE parçalarına 1 etiket basılır. Bakiye sütunu seçili depoya göre gösterilir. Canlı test: `GMP-101-230022` 59 parça, `GMP-101-230063` tek seviyede 28, tüm seviyelerde 86 parça; süre 0,2 sn. Salt okumadır.
- **Faz 3 — Reçeteye ekleme (`barkod/recete.py`, `barkod/ui/recete.py`, 2026-11-24):** Aktif mamül reçetesi (`aktif_mamuller`) ve mevcut hat planı/grubu (`hat_planlari_getir`) seçilir; tek gruplu reçetede grup otomatik seçilir, sağ tabloda grubun mevcut girdileri canlı listelenir. Barkod okuttukça parça sol listeye eklenir (aynı parça tekrar okutulursa eklenecek miktar artar). Parça seçili hatta zaten tek satır olarak varsa yeni satır açmak yerine mevcut satırın miktarını artırır (`Mevcut Reçetede` / `Eklenecek (+)` / `Yeni Miktar`); başka bir hatta da varsa uyarı gösterir; hatta mükerrer girdi satırı varsa (örn. `230033`), pasif kartsa, birimi yoksa veya mamül/grup kendi reçetesine eklenmeye çalışılırsa engeller. Zorunlu NOT NULL alanlar (`BirimId`=kart birimi, `DepoId`=hat deposu, `SabitMiktar=0`, `GarantiKapsaminda=0`, `Yazdirma=0`) ve `UretimRecete.ModifiedBy/ModificationTime` doldurulur. "Kontrol et" gerçek transaction içinde deneme yazımı yapıp ROLLBACK eder; "CEO'ya kaydet" onay sonrası işlem öncesi değerleri `recete_barkod_yedek_*.json` ve `barkod_fis_gunlugu.jsonl`'a kaydedip COMMIT eder. Deneme testleri (`GMP-101-230063` ve çok hatlı `GMP-101-230022` üzerinde yeni ekleme + mevcut miktar artırma + mükerrer reçete/döngü engelleri) `commit=False` ile doğrulandı, kalıcı kayıt 0.
- **Faz 4:** İrsaliye ile mal kabul kontrolü.
- Plan: `~/.claude/plans/barkod-projesinde-…md`.


## Sıradaki Geliştirmeler

1. **PDF gömme** — teknik resim PDF'lerini `StokKarti.DokumanPath`'e bağlama
2. **Canlı SW testi** — SW Kodlama sekmesini iş makinesinde SolidWorks 2019 ile doğrulama
3. ~~**Faturalaşan irsaliye mükerrer sayım riski (fiyat geçmişi genelinde)**~~ — **Düzeltildi (2026-09-14).** Proje Fark Raporu doğrulaması sırasında bulundu: `IslemKodu IN (1, 5)` / `IN (2, 6)` deseni, `FaturaId` dolu (faturaya dönüşmüş) irsaliye satırlarını faturasıyla birlikte iki kez sayıyordu. Düzeltme (`sh.IslemKodu = 1 OR (sh.IslemKodu = 5 AND sh.FaturaId IS NULL)` deseni, alış tarafı; satışta 2/6) artık şu 6 fonksiyonun hepsinde uygulanıyor: `proje_satinalma_hareketleri()`, `satis_faturalari()`, `stok_fiyat_gecmisi()`, `masraf_fiyat_gecmisi()`, `recetesiz_stok_hareketleri()`, `stok_fiyatlari_toplu()` (bu sonuncusu Maliyet sekmesinin asıl FIFO/LIFO/WA fiyat kaynağı). **Not:** Bu, Maliyet sekmesinin FIFO/LIFO/WA sonuçlarını değiştirebilir (artık daha az/doğru satır fiyat hesabına giriyor) — canlı kullanımda maliyet raporlarını gözle kontrol edin; `python tools\mutabakat.py` bu fonksiyonları kapsamıyor (yalnızca Üretim Eksik Stok bakiye/depo mutabakatını kontrol ediyor), o yüzden ayrı bir otomatik doğrulama aracı yok.

**Depo kontrolü (`depo_kontrol.py <çıktı>.xlsx`, salt okuma, 2026-11-20):** CEO emir kapanışında girdiyi `UretimEmriHatPlaniGirdi.StokDepoId` deposundan düşer; o depoda yoksa "eksik stok" der (toplam şirket bakiyesi yeterli olsa bile). Deneme emrinde SARF0000010 perçin bu yüzden çıkarıldı: 02.06.2026'da 3.000 adet Merkez → ANONS deposuna aktarılmış (k23). **k23 tek kayıttır:** `DepoKartId` kaynak, `KarsiDepoKartId` hedef depo. Toplam formülü k23'ü dışlar, depo bazında ise kaynaktan düşülüp hedefe eklenmelidir. Script emirleri tarih sırasıyla ATP mantığıyla işler, hem emir tarihindeki hem bugünkü depo bakiyesine bakar. Ayrıca HMGMDDAL001 230063 reçetesinde TAKIM, kartta ADET: CEO kapanışı reddediyor, girdi birimi ADET'e çevrilince kapanıyor.

**Birim düzeltme (`birim_duzelt.py [KART] [--commit]`, 2026-11-20, YAZMA):** HMGMDDAL001 girdi birimi TAKIM→ADET (kart birimi). 7 açık sene sonu emir girdisi (-3, -5, -6, -7, -8 ×2, -13) ve 11 aktif reçete girdisi (230063, 230064, 230085, 230086, 230093, MMGMIR61003/017/020/031/036/037) güncellendi; reçetelerde ModifiedBy/ModificationTime set edildi. Yedek: `birim_duzelt_yedek_20261120_105655.json`. Bilişim'in eski emri `ŞİRKET.1092026-1` karar gereği dokunulmadı, hâlâ TAKIM. Tüm aktif reçetelerde kalan tek birim uyumsuzluğu: HMPROJE0065 (reçetede KG, kartta METRE).

**Depo transfer talebi (`transfer_talep.py [--commit]`, 2026-11-20, YAZMA):** CEO süreci: `DepoTransferTalep` (+`DepoTransferTalepDetay`: `CikisDepoId`→`GirisDepoId`, `Miktar=KalanMiktar`, `StokBirimId`=kart birimi, `BirimKatsayi=1`, `Yazdirma=0`). Kullanıcı CEO'da talepten Depolar Arası Transfer (k23) oluşturur; oluşan `StokHareketDetay.DepoTransferTalepDetayId` talebe bağlanır. Talebin kendisinin tarih alanı yok, tarih transfer fişinin `BelgeTarihi`'dir. Durumlar: 1 Devam Ediyor, 2 Onay Bekliyor, 3 Onaylandı, 4 Kısmi, 5 Tamamlandı, 6 Red. **Talep Id 115** (Onay Bekliyor, 7 satır / 819 birim) Merkez'e: perçin 756 (ANONS), klemens 1 ve soket 1 (ANONS), gözlük mendili 50 (PORTATİF), BC300 çanta 3 (BORESIGHT), MW-LRS 7 (ADLAS-MKE), DS5160 1 (ADLAS). Önerilen transfer belge tarihi **30.07.2026**: kaynak depolarda stok 27.07'den beri var, ilk ihtiyaç 31.07 (-3).
**CEO emir kapanışında stok kontrolü belge tarihine göre yapılıyor** (kullanıcı beyanı). Emir tarihinden sonra gelen stok kapanışı engeller.

**Girdi deposu değiştirme (`girdi_depo_duzelt.py "<emir>" [--commit]`, 2026-11-20, YAZMA):** Transfer yerine alternatif yöntem. CEO emir ekranında girdinin "Depo No" alanı = `UretimEmriHatPlaniGirdi.StokDepoId`. Script, deposu yetmeyen girdiyi stoğun olduğu depoya çevirir (emir tarihinde ve bugün yeterli olmalı, önceki açık emirler ATP ile düşülür). Deneme: `ŞİRKET.11112026-5` girdi 247050 SARF0000010 Merkez → ANONS. Yedek: `girdi_depo_yedek_20261120_110904.json`. Kullanıcı CEO'da kapatıp sonucu bildirecek.

**Fatura ↔ emir uyumu (`fatura_emir_uyum.py <çıktı>.xlsx [YYYYMMDD]`, salt okuma, 2026-11-20):** 2026 satış faturalarındaki (IslemKodu 2 ve faturalaşmamış 6) reçeteli ürün satırları, DurumId 3/5 emirlerin ana hatlarıyla (HatTipi=1) eşleştirilir. Sıra: SurecDipnot'ta fatura no → cari adı + miktar (tek fatura ya da ardışık faturaların toplamı) → cari adı + farklı miktar → cari adı yok, ürün+miktar+tarih (fatura −90 / +15 gün). Sonuç (104 satır): 17 fatura no ile, 36 cari ile eşleşti, 3 miktar farklı, 48 emirsiz. Emirsiz satışların çoğu Kasım–Aralık 2025'teki toplu stok emirlerinden karşılanıyor (230063 ×375, 230022 ×355, 230082 ×125 …), bu yüzden asıl test ürün bakiyesi. AES `962026-25` (GEF…024 ×1 + GEF…034 ×4) ve Bilişim `1092026-1` (GEF…030 ×10) faturayla uyumlu. 11.11'den sonra yeni eksiler: GMP-101-230093 −70 (FAEM GEF…073, 13.11, ×50), HAV-HPB0001 −27 (Ford GEF…070, 10.11, ×43).

**Emir kapanış hazırlığı (`emir_hazirlik.py "<emir>" [GG.AA.YYYY]`, salt okuma):** Kapanış sırasını çıkarır: başka hattın girdisi olan YM'ler önce, ana hatlar en son. Verilen tarihte her hattın girdilerini kendi depolarında kontrol eder. Daha eski tarihli açık emirler ATP ile düşülür, emrin önceki hatlarının üretimi eklenir. Ayrıca tek tarihle en erken sorunsuz kapanış gününü arar. CEO her hat için ayrı fiş yazdığından hatlar farklı tarihlerle kapatılabilir.
TUSAŞ `1092026-3` planı (2026-11-20): 230016 hattındaki HMKAPAK0003/4/5 girdilerinin deposu BORESIGHT (10012) yapıldı (yedek `girdi_depo_yedek_20261120_115707.json`). 01.06.2026: YM'ler (240677 dahil) + 230016 + 230035. 25.06.2026: BRSLAKS001 (kılavuz 02.06'da geliyor) + 230027 (240502 25.06'da üretildi). 240001 baskı yayı yalnız 01.06'da var, 25.06–21.10 arası yok.

**Masraf tutarı doldurma (`masraf_doldur.py <xlsx> [--commit] [--emir X]`, 2026-11-20, YAZMA):** CEO, masraf (Tipi=2) girdisinin maliyetini `UretimEmriHatPlaniGirdi.Tutar` alanından alır; alan boşsa 0 yazar. Bu firmada operasyon alımlarının çoğu aynı kodlu StokKarti'ye işlendiği için masraf kartlarında fiyat yok. Kural: emir tarihine kadarki son masraf alışı, yoksa aynı kodlu StokKarti'nin son alışı; Tutar = TalepMiktar × fiyat. Şu satırlar **atlanır**: aynı kod hatta stok girdisi olarak da varsa; operasyonun parçası (P:XX'teki P) emirde başka bir hatta üretiliyorsa; P hatta stoktan tüketiliyor ve fiyatlı girişi varsa. Bu kurallar olmadan Otokar emirlerinde düzleştirilmiş ana hat yüzünden maliyet 2 katına çıkıyordu (3,56 M → 1,86 M ₺). 218 satır yazıldı (yedek `masraf_doldur_yedek_20261120_121126.json`). Fiyatı bulunamayanlar: `-10` 230032:65, `-2` 240698:10/20 ve 240699:10/20.

**Mükerrer masraf silme (`mukerrer_masraf_sil.py [--commit]`, 2026-11-20, YAZMA):** Açık sene sonu emirlerinin kapanmamış hatlarında, aynı kodu aynı hatta stok girdisi olarak da bulunan masraf (Tipi=2) satırları silindi: 110 satır (TUSAŞ 8, `-9` 32, `-11` 35, `-14` 35). Bunlardan yalnız 230035:110 Polisaj'ın tutarı doluydu (215 ₺, çift sayım). Maliyet stok satırlarından gelir. Silmeden önce bağlı kayıt kontrol edildi (depo çıkışı, girdi stok hareketi, transfer). Silinen satırların tüm kolonları `mukerrer_masraf_yedek_*.json` dosyasında.

**İki kat reçete düzeltmesi (`recete_ikikat_duzelt.py [--commit]`, 2026-11-20, YAZMA):** GMP-101-230016 reçetesinde her girdi iki kez yazılıydı (96 satır, 48 mantıksal satır; 230602:100 lazer kazıma gerçekten adet başı 2). 2026'da bu reçeteyle kapanmış iki emir bulundu: `962026-3` (×1) ve `962026-9` (×5). Bunlar birim maliyeti 33.433 ₺ çıkarıyor, stoktan da iki kat tüketim yapıyordu. Kural: her (Tipi, KartId, Miktar) grubunda n/2 satır silinir; grupta tek sayıda satır varsa işlem durur. Uygulanan: reçete 96 → 48; her emirde girdi 90 → 45 ve 17 fişi detayı 90 → 45. Detaylar tetikleyici yüzünden tek tek silindi, önce bağlı `UretimEmriGirdiStokHareketi` kayıtları kaldırıldı. Kalan girdilerin KullanilanMiktar'ı fişteki miktara eşitlendi. StokKumulatif ile bakiye formülü tutarlı. 16 fişlerinin maliyeti değişmedi, CEO Toplu Maliyetlendirme ile yeniden hesaplanmalı. Stoğa 44 kalem geri döndü (6–48 adet); 14'ü muhasebe girişi SYM202600003'te de var. Yedek: `recete_ikikat_yedek_20261120_125524.json`. Diğer 10 mükerrer reçetenin 2026'da kapanmış emri yok.

**Üretim maliyeti eşitleme (`uretim_maliyet_esitle.py "<emir>"... [--kart X] [--commit]`, 2026-11-20, YAZMA):** CEO kuralı doğrulandı: 16 fişinin maliyeti, 17 fişindeki satırların MaliyetTutari toplamına kuruşu kuruşuna eşit (masraf yoksa). Mükerrer satır silindikten sonra 16 fişi bu toplama eşitlenir. Güncellenen alanlar: 16 detayında BirimFiyat/Tutar/MaliyetTutari, 16 ve 17 başlığında ToplamTutar/NetTutar. Satırlar tek tek güncellenir. `AfterUpdateStokHareketDetay` tetikleyicisi inserted'ı ekleyip deleted'ı düşer; irsaliye/konsinye alanı boşsa NULL yazma riski olduğundan script StokKumulatif'i önce/sonra karşılaştırır. Satış faturası detayındaki MaliyetTutari satış tutarını tutar (satılan malın maliyeti değil), satışta güncellenecek bir şey yok. Uygulanan: 230016 `962026-3` 33.432,83 → 16.716,41 ₺/adet, `962026-9` 33.432,77 → 16.716,39 ₺/adet.

**Fiyatsız kalem tamamlama (`fiyatsiz_tamamla.py <muhasebe_eklenecek_kalemler.xlsx> <çıktı.xlsx>`, 2026-11-23, salt okuma):** Muhasebeye giden sayım fazlası listesindeki 29 fiyatsız kaleme önerilen fiyat yazar (orijinal dosya değişmez; I–O sütunları eklenir). Bulgular: sunucudaki `504_01.01.YYYY...` yıl arşivleri yalnız muhasebe fişi tutar (FisDetay vb.), stok hareketi yoktur; canlı 504 stok hareketleri 2018'den başlar, yani "eski yıllar" zaten canlı DB'dedir. 500/506 firmaları 504'ün aynası gibidir, ek bilgi vermedi. Bu 29 kalemin alışı hiç yok; bir kısmının yalnız 01–02.12.2025 tarihli 0,00001 ₺'lik sembolik girişleri var (IslemKodu 17/20). Kaynak sırası: kendi üretim girişi (IslemKodu 16) → kendi `:XX` operasyon alışları toplamı → ERP'de benzer kalem → internet/tahmin. ERP TL fiyatı kur farkıyla taşınır: TL ÷ alış günü USD × bugünkü USD. Tespit: 1862026-10 emri tek hatta YMB-V00-R00-23001/23002 lens gruplarını **ve** bunların parçalarını ayrı ayrı tüketiyor (mükerrer). SPORTAKS004 da öyle: SP aksesuar içeriğindeki çanta, flama, kılavuz ve mendil emirde ayrıca tüketiliyor. Kullanıcı kararı: mükerrer girdiler üretim emrinden çıkarılacak, bu yüzden muhasebe listesine girmez. Bu 3 kalem "Listeden Çıkarılanlar" sayfasına taşınır, ana liste 57 kalem kalır. YMB-V00-R00-23008 karar bekliyor.

**CEO maliyet yöntemi (2026-11-20 tespiti):** CEO, üretime çıkış satırlarını **depo bazlı FIFO** ile maliyetlendiriyor. Girdinin deposundaki girişler tarih/Id sırasıyla katman oluşturur; bu depoya gelen k23 transferleri de transfer fiyatıyla katman sayılır. Depodaki önceki çıkışlar ve bu depodan giden k23'ler katmanları tüketir. Giriş satırlarındaki `KalanMiktar` katman takibi için kullanılmıyor, hep Miktar'a eşit. Bugünkü CEO fişlerinde 134 satırın 130'u bu kuralla birebir tuttu (şirket geneli FIFO 49'da 43). Üretimden giriş = çıkış satırlarının MaliyetTutari toplamı; masraf satırı = girdi Tutar.
**SQL ile hat kapatma (`hat_kapat.py`), CEO kalıbı:** 16 ve 17 fişleri aynı BelgeSiraNo'yu taşır (yıl+ay+gün+saat, ay ve gün sıfırsız); `BirimKatsayisi = Miktar`, çünkü tetikleyici StokKumulatif'i bu alanla günceller (DECIMAL(18,2) yuvarlar); KalanMiktar = Miktar; MaliyetTarihi = belge tarihi. Masraf satırı Turu=3 ve masraf kart Id'si ile yazılır. Bağlantı tablosunda 16 → 0, 17 → 1. Hat.MaliyetlendirilenMiktar = TalepMiktari. Tüm hatlar kapanınca DurumId=5 ve UretimEmriTarihce satırı. Satırlar tek tek eklenir (`SET NOCOUNT ON` + SCOPE_IDENTITY). `--beklenen` ile satır maliyetleri kaydedilir; `kapanis_karsilastir.py` ile CEO kapanışı satır satır doğrulanır. TUSAŞ `1092026-3` (2026-11-20) CEO'da kapatıldı: tarihler, miktarlar, stok önbelleği tutarlı, eksi yok. 230016 16.731,41 / 230035 3.310,35 / BRSLAKS001 27.013,61 / 230027 6.403,43 ₺.

**Toplu kapanış (`toplu_kapat.py [--commit] [--sadece X]`, 2026-11-20, YAZMA):** Kalan 14 sene sonu emri kapanış tarihi sırasıyla SQL ile kapatıldı (CEO kalıbı + depo bazlı FIFO). Her emir kendi transaction'ında yazılır; kapanış tarihinde ya da bugün yeni eksi oluşursa veya StokKumulatif ile formül arasındaki fark değişirse emir geri alınır ve iş durur. Eksi kontrolü önce/sonra karşılaştırmasıyla yapılır. Depo bakiyesi ve FIFO için kapanış günü 23:59:59'a kadar sayılır. Bir girdinin deposu yetmezse girdi yeterli depoya çevrilir; tek depo yetmezse satır depolara bölünür. Emir tarihinde stok olmayan 4 emirde (`-2` 16.10, `-9` 21.10, `-11` 21.10, `-12` 06.10) emir tarihi kapanış tarihine taşındı (kullanıcı kararı). Sonuç: 16 sene sonu emrinin hepsi Tamamlandı. Sene sonu emirlerinin girdi kartlarında eksi kalmadı. Kalan reçeteli eksiler: GMP-101-230093 −50 (FAEM GEF…073, 13.11), HAV-HPB0001 −27 (Ford GEF…070, 10.11), GMP-101-230111 −1 (2025 Van satışı, kapsam dışı). StokKumulatif ile formül 4 kartta farklı (HMGMKRS0002, HMGMSWC0001, HMPUL00016, ERJ-3EKF4703V); bu farklar kapanıştan önce de vardı. Rapor: `toplu_kapat_commit_20261120_132355.json`. Transfer talebi 115'e gerek kalmadı.

**Sayım öncesi liste (`tools/sene_sonu_uretim/sayim_oncesi_liste.py <eksik_giris.xlsx> <recete_ikikat_yedek.json> <çıktı.xlsx>`, salt okuma):** Muhasebenin stoğa ekleyeceği kalemleri kod bazında toplar (tek fiş, tarih ≤ en erken emir tarihi − 1). 230016 iki kat düzeltmesiyle SYM202600003'ün çakıştığı kalemleri "ERP'de fazla" olarak listeler (düşülecek = min(iade, SYM); kullanıcı kararı: çıkış yapılmaz, sayımda düzelir). Açık satış siparişlerinden (`StokSiparis.Turu='1'`, durum `DEVAM EDİYOR`; `KalanMiktar` faturaya bağlı satışlarda düşer, bağlanmamışlarda aynı cari+ürün için sipariş tarihinden sonraki faturalar düşülür) üretim ihtiyacını çıkarır ve reçeteyi çok seviyeli patlatarak eksik malzemeyi sıralı düşümle hesaplar. Birim adı: `[CeoCommon].dbo.StokBirim.StokBirimAciklama` ↔ `StokKarti.StokBirim`.

**Fatura ↔ üretim farkı (`tools/sene_sonu_uretim/fatura_uretim_fark.py <fatura_emir_uyum.xlsx> <çıktı.xlsx>`, salt okuma):** 2026'da satılan reçeteli ürünler için Açılış (31.12.2025) + Üretim (IslemKodu 16) − Satış (2 + faturasız 6) + Diğer = Bugünkü bakiye; bekleyen fatura birebir emirler eklenerek "işler bitince bakiye" verilir. 2026-11-20: 31 ürün, bekleyen 5 iş kapanınca eksi kalan yok.

---

## Satış Siparişi → Üretim Emri (2026-12-02)

**Analiz (`tools/sene_sonu_uretim/siparis_emir_ihtiyac.py [YYYYMMDD]`, salt okuma):** `StokSiparis.Turu='1'`, durum `DEVAM EDİYOR`, tarih ≥ parametre olan sipariş satırlarının açık miktarını bulur (`KalanMiktar`; faturaya bağlanmamışsa aynı cari+ürün için sipariş sonrası satışlar düşülür). Ürün bazında net ihtiyaç = açık sipariş − max(bakiye,0) − açık emirlerin (DurumId≠5, hareketi oluşmamış ana hat) talebi. Net > 0 olanlar için reçete çok seviyeli patlatılır (açık emir girdileri önce stoktan rezerve edilir); `:XX` kartları "operasyon (fason/hizmet alımı)" olarak ayrı gösterilir. **Not:** YM reçetelerinin hattı `UretimReceteHatPlani.Tipi=2` olabilir (YMGMKRT0004, YMGMÇBK0001); patlatmada `Tipi=1` filtresi kullanılmamalı, ana hat `hk.Kodu=r.Kodu` ile seçilir.

**Emir yazma:** `plan_siparis_20261202.json` + `emir_yaz.py` (sipariş başına 1 emir; `fatura` alanı `Satış Siparişi #NNNN`, `SurecDipnot`'a yazılır ve mükerrer kontrolünde kullanılır; mevcut stok önce eski siparişe ayrılır). Yeni plan seçeneği `sadece_ana_hat: [kod]`: çok hatlı reçetede ana hattın tüketmediği paralel hatlar (ör. 230013'te BRSLAKS001) emre katılmaz; önceki 230013 emri `ŞİRKET.962026-2` ile aynı düzen. `UretimEmri.SiparisId` doldurulmadı (sistemde hiç kullanılmıyor).

**2026-12-02 açılan emirler (Kasım–Aralık siparişleri, DurumId=3):**

| Emir | Sipariş | Hatlar |
|---|---|---|
| ŞİRKET.2122026-1 | #2050 Gerede Bel. | YMGMKRT0004 ×1 |
| ŞİRKET.2122026-2 | #2054 MKE | 230036 ×7 (2 adet stoktan) |
| ŞİRKET.2122026-3 | #2060 Oğuz Yılmaz | 230063 ×4 + YM KRT0004 ×4, ÇBK0001 ×4 |
| ŞİRKET.2122026-4 | #2061 Unirobotics | 230036 ×2, 230035 ×1, 230032 ×2, 230040 ×2, 230013 ×1 |
| ŞİRKET.2122026-5 | #2062 Kemalpaşa Bel. | YMGMÇBK0001 ×10 |
| ŞİRKET.2122026-6 | #2066 Unirobotics | 230038 ×1 |
| ŞİRKET.2122026-7 | #2067 FAEM | 230093 ×50 + YM KRT0004 ×50, ÇBK0001 ×50 |

Açılmayanlar: 230107 (#2053 TEZ, mevcut `ŞİRKET.2082026-1` ×45 karşılıyor), 230034 ×2 (#2061, reçete yok — yalnız `:XX` operasyon kartları var), stoktan karşılananlar. 230035/230038/230040 reçetelerinde `:110` operasyonu iki kez yazılı (iki kat değil, tek satır tekrar). Eksik malzeme (22 kalem): `siparis_emir_eksik_malzeme_20261202.xlsx` (yerel).

---

## UR-FR-01 İş Emri / Üretim Takip Kartı (2026-12-02, salt okuma)

AS9100 tarzı "İş Emri / Üretim Takip Kartı (Router)" — numune: `Kopya UR-FR-01 IS EMRI URETIM TAKIP KARTI_R00 (2).xlsx`. Excel gerekmeden fpdf2 ile yatay A4 PDF çizilir; emir başına tek kart, uzun listelerde satır eklenir, sayfa no `x / N` otomatik, tablo başlıkları her sayfada tekrar eder.

- **Arayüz:** İş Emri Formu sekmesi → **🧾 Takip Kartı (UR-FR-01)** (işaretli emirler; işaret yoksa seçili emir). Pencere: Üretim Tipi (P/N/İ/T/S/R, varsayılan T), Gizlilik, isteğe bağlı planlanan bitiş, proje, Bölüm 9 özel gereksinim.
- **Kod:** `db/sorgular.py::takip_karti_verisi` (emir + `UretimEmriHatPlani` + `UretimEmriHatPlaniGirdi`; masraf girdileri `StokMasrafKarti`, birim `[CeoCommon].dbo.StokBirim`), `logic/takip_karti.py` (kart modeli), `logic/pdf_takip_karti.py` (çizim), `ui/dlg_takip_karti.py`.
- **Dolum:** Bölüm 1 sipariş no + müşteri `SurecDipnot`'tan ("Satış Siparişi #NNNN (tarih) - MÜŞTERİ"); Bölüm 2 = ana hatlar (HatTipi=1); Bölüm 5 = `:XX` olmayan stok girdileri (aynı kod toplanır, yarı mamul "YM" işaretli); Bölüm 7 seri no satırı = toplam adet (8–50).
- **Rota (Bölüm 4) varsayılanı:** Kit Çekme → her parçanın `KOD:NN` operasyonları "Dış Kaynaklı Proses – … (KOD:NN)", hepsi dış kaynak (fason) → montaj adımları → (üretim tipi İ/N ise FAI) → Son Kontrol → Etiketleme → Paketleme → Depoya Teslim → 3 boş satır. Operasyon sırası ada göre: Kesim → Torna → Freze/CNC → Tel Erozyon → Isıl İşlem → Taşlama → Polisaj → Kaplama/Eloksal/Boya → Lazer Kazıma → Perçin; tanınmayanlar sonda (kullanıcı kararı: Torna → Tel Erozyon → Isıl İşlem → Taşlama → Kaplama; Polisaj/Lazer yeri varsayım).
- **Ürün–doküman kataloğu:** `sablonlar/urun_dokuman_katalogu.xlsx` (exe'de `dist\sablonlar\`). `Dokumanlar` sayfası → Bölüm 3; `Rota` sayfası varsa montaj adımları buradan, yoksa emirdeki yarı mamul hatlarından ("Alt Montaj – …"). Rota adımında parantez içindeki kod emirde yoksa adım atlanır (ör. aküsüz modelde Batarya Grubu). İlk kayıt: GMP-101-230015 Sabit Işık Kaynağı (SRC.01.02.03 + mekanik montaj dokümanı; ikisi de kontrollü sürüm değil, rev boş).
- **Önizleme (emir açılmadan):** `python tools/takip_karti_onizleme.py GMP-101-230015 18 cikti.pdf --haric YMB-V00R01-220017` — reçeteden çok seviyeli kart; birden fazla aktif reçeteli YM'de en çok satırlı reçete alınır (220014 → 11 satır). Reçetesiz YM'ler listelenir.
