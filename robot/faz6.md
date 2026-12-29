# SSLift: gerçek parçalar, kablo, cıvata, montaj ve maliyet

29.12.2026. Buradaki her şey çizim, hesap ya da simülasyondur. Robot üretilmedi, hiçbir parça denenmedi.

## Ne yapıldı?

| İş | Sonuç | Dosya |
|---|---|---|
| Elektronik ve hidrolik | 51 ürün, 67 adet. Ölçü ve soketleri belgelerinden çizildi | `urunler.py`, `cihaz.py`, `data/elektrik.md` |
| Kablolar | 119 kablo parçası ve boru, toplam 66 m. Yolları bilgisayar buldu, kalınlık ve bükülme hesaba katıldı | `kablo.py`, `yol.py`, `yumusat.py` |
| Bağlantılar | 110 kablo, 238 damar, 17 köprü teli. Her telin iki ucu, rengi ve kalınlığı yazılı, uyumluluğu denetleniyor | `baglanti.py`, `data/kablo-rehberi.md` |
| Çakışma | Dört kaldırma yüksekliği, sekiz direksiyon açısı ve tahrik tekerinin ±5 mm hareketinde yok | `cakisma.py` |
| Cıvata | Yük taşıyan 9 bağlantının hepsi istenen payı geçti | `civata.py`, `data/civata.json` |
| Montaj | 26 adım. Her parça yerine düz bir yoldan giriyor, 190 cıvatanın hepsine anahtar yetişiyor | `montaj.py`, `data/montaj.json` |
| Maliyet | Bir prototipin parçaları yaklaşık 31.000 ile 44.000 € arası, KDV ve işçilik hariç | `maliyet.py`, `data/maliyet.md` |

Kablolar esnek olduğu için birbirine 2 mm'ye, bir parçaya 1,5 mm'ye kadar yaslanmaları çakışma sayılmadı. Elle tutulan hafif parçalarda (1,5 kg'dan az) yolun son 40 mm'sine bakıldı.

## Yolda bulunan ve düzeltilen hatalar

- **Akü yerine inmiyordu.** Sağdaki iki tutucu, akünün ön kutusunun yolundaydı. Tutucular artık sağda duvardaki yuvaya geçiyor, solda cıvatayla sıkılıyor.
- **Çekme çubukları ve arka pimler çatala giremiyordu.** Kaburga inceltildi, pimler için iki delik açıldı.
- **Kızak rayı yan yükte kayardı.** Yalnız cıvatalar yetmiyordu (pay 0,54). Ray başına üç geçme pim eklendi.
- **Çekme çubuğunun burcu sınırı aşıyordu.** SKF PCM dönerken 80 N/mm² taşır, bizde 129 gerekiyor. 140 N/mm² taşıyan [GGB DP4](https://ggbearings.com/) seçildi, pay 1,08.
- **Arka tarayıcının önünü bir sac köşesi kapatıyordu.** Arkada 618 cm² kör yer kalıyordu. Sac kesildi, şimdi sıfır.
- **Bazı cıvatalara anahtar girmiyordu.** Montaj sırası değişti: raflar cihazlardan önce, pimler çatal yukarıdayken takılıyor.
- **Güvenlik rölesinin devresinde artı ile eksi birleşiyordu.** Her tel tek tek yazılınca ortaya çıktı, devre yeniden kuruldu.
- **Freni yalnız yürüme sürücüsü yönetiyordu.** Fren akımı artık emniyet rölesinden de geçiyor.
- **Fren direncinin ve hız ölçüm tekerinin bağlantısı eksikti.** Tamamlandı, X8 ve X9 dağıtım klemensleri eklendi.
- **Tahrik kodlayıcısının bir hattı hız modülünde yanlış uçlara gidiyordu.** Bağlantı listesi ikinci bir gözle belgelere bakılarak incelenince bulundu, düzeltildi.
- Elektrikteki uyumsuzluklar `data/elektrik.md` içinde ayrıca yazıyor.

## Dayanım, yeni parçalarla

| Parça | En yüksek gerilme | Çeliğin sınırı | Yorulma payı (istenen 1,1) |
|---|---|---|---|
| Çatal ve kızak | 277 MPa | 355 MPa | 1,11 (dikiş), 1,50 (kesim kenarı) |
| Kaldırma kolu | 470 MPa | 700 MPa | 1,40 |
| Çekme çubuğu | 475 MPa | 700 MPa | 1,38 |

Bu değerler orta incelikteki ağdan. Faz 5'te ağ inceltilince değerler %2 ile %14 arasında artmıştı.

## Simülasyon, yeni ağırlıklarla

| Deneme | Sonuç |
|---|---|
| Rastgele iş | 100 / 100 başarılı |
| Zor iş: kötü kamera, kaygan zemin, iki kat eğim | 40 / 40 başarılı |
| Girerken palete ya da komşuya değme | 140 işte hiç yok |
| Bırakma hatası | ortalama 11 mm, en çok 29 mm; zor işte en çok 38 mm |
| Yanlış sipariş | 24 / 24 işte dokunmadan vazgeçti |
| İnsan yolda duruyor ya da yandan giriyor | 72 denemede hiç değmedi, en az boşluk 354 mm |
| İnsan 1,6 m/s ile durmadan robota yürüyor | 36 denemenin 33'ünde değdi, robotun hızı en çok 0,17 m/s |

Simülasyon robotun ağırlığını, tekerlerini ve kaldırma düzenini yeni çizimden alır. Kablo ve cıvata gibi ayrıntılar fizikte ayrı ayrı yoktur.

## Açık kalanlar

1. Palet yüklüyken çatal tarafını güvenlik tarayıcısı görmez. Çatal ucundaki sensör güvenlik sensörü değildir.
2. Durmadan robota yürüyen insana robot yavaşlamış da olsa değiyor.
3. Boşken çatalların arasında, gövdenin dibinde 21 cm'lik kör yer var.
4. Güvenlik kontrolcüsünün üstünde yaklaşık 30 mm boşluk var, üretici 50 mm istiyor.
5. Bazı kabloların dönüşü dar. Listesi `data/elektrik.md` içinde. Prototipte yumuşak kabloyla denenecek ya da yeri açılacak.
6. Şarj hattına ayrı 32 A sigorta konacak.
7. Üst kapak kaldırılırken kabloların 15 cm kadar boşluğu olmalı, çizimde bu pay yok.
8. Yan tekerin 4,3 km/h'deki taşıması üreticiye sorulacak, belgesi 4 km/h için.
9. Tahrik motorunun kodlayıcısı ve kısa süreli kuvveti, sürücüyle uyumu, akünün voltaj aralığı ve şarj cihazı onayı üreticilere sorulacak.
10. Motorun ve pompa rölesinin uç bilgileri, bilgisayarın CAN fişinin uç sırası ve bazı klemenslerin tel aralığı belgelerde yok. Listesi kablo rehberinin başında. Topraklama ve kablo ekranları çizilmedi.
11. Maliyetin yarısı benzer ürün fiyatına ya da tahmine dayanıyor. Teklif alınmadı.
12. Elektrikte kağıt üstünde çözülemeyen noktalar var: K1 ve K2'yi atlatan bir kablo değmesi, iniş vanasının ayrı kesilmemesi, bazı kısa kabloların sigortaya göre inceliği. Tam liste `data/elektrik.md` içinde.
13. ISO 3691-4 ve ISO 13849-1 metinleri okunmadı. Güvenlik düzeyi hesaplanmadı, belgelendirme yok.
