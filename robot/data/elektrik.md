# SSLift tek gövde: elektrik

Kağıt tasarım. Ürünler gerçek, robot yapılmadı, hiçbir şey bağlanıp denenmedi.

## Hareket

| Ürün | Görevi | Adet | Açık nokta |
|---|---|---|---|
| [Tahrik ünitesi: Honest HW210-SM1000-48-B](https://www.hagvwheel.com/products/hw210-horizontal-drive-wheel.html) | Robotu yürütür ve yön verir. Tek ünitede yürüme motoru, yön motoru, dişli kutusu ve fren var. | 1 | Kodlayıcının türü, sinyal seviyesi, fişleri ve kısa süreli en yüksek kuvveti belgede yazmıyor. Sipariş öncesi üreticiye sorulacak. |
| [Yürüme sürücüsü: Kinco FD144S-CB-000](https://anaheimautomation.com/media/anaheim/files/manuals/servo/L011797_-_FD144S_Series_Spec_Sheet.pdf) | Yürüme motorunun hızını ayarlar, freni açıp kapatır. | 1 | Belge 70 V, el kitabının bağlantı çizimi 60 V diyor. HW210 motoruyla uyumu ve ön şarj ihtiyacı Kinco'ya sorulacak. Güvenli durdurma girişi yok, bu işi K1 ve K2 yapıyor. Görülen fiyat LB türünün. |
| [Yön sürücüsü: Kinco FD124S-CB-000](https://anaheimautomation.com/media/anaheim/files/manuals/servo/L011795_-_FD124S_Series_Spec_Sheet.pdf) | Tekerleğin yön motorunu sürer. | 1 | Görülen fiyat LA türünün. |
| Fren direnci: Kinco T-10R-100 | Akü doluyken frenlemede geri gelen enerjiyi ısıya çevirir, voltaj yükselmesin diye. | 1 | Kinco bu direnci FD144S için listelemiyor. Sürücünün fren eşiği 73 V yerine 60 V dolayına ayarlanacak, onay istenecek. |
| [Yön açısı kodlayıcısı: SICK AHM36I-BBCC014x12](https://www.sick.com/media/pdf/5/45/745/dataSheet_AHM36I-BBCC014x12_1099316_en.pdf) | Tekerleğin baktığı yönü ölçer. Robot açılınca tekerin yönünü hemen bilir. | 1 | - |
| [Hız ölçüm tekeri: SICK DBV50E-22EKA0500](https://www.sick.com/media/pdf/8/08/008/dataSheet_DBV50E-22EKA0500_1099335_en.pdf) | Tekerin gerçek hızını ayrıca ölçer. Güvenlik kontrolcüsü iki ayrı hız bilgisi ister, ikincisi budur. | 1 | - |
| [Kodlayıcı ayırıcı: SICK FX3-EBX3](https://cdn.sick.com/media/docs/9/59/559/mounting_instructions_fx3_ebx3_und_fx3_ebx4_de_en_fr_im0067559.pdf) | Motorun hız sinyalini ikiye ayırır: biri sürücüye, biri güvenlik kontrolcüsüne. | 1 | Ölçüsü belgede yazmıyor, 62 x 92 x 28 mm çizildi. |
| [Yan teker: Blickle LK-ALTH 100K-1](https://www.blickle.com/product/LK-ALTH-100K-1-265769) | Gövdeyi dengede tutar, serbest döner. | 2 | Robot 1,2 m/s (4,3 km/h) gidiyor. Bu hızdaki taşıma Blickle'ye sorulacak. |
| [Baskı silindiri: norelem 04624-70, yay ile](https://www.norelem.de/) | Yük kalkınca tahrik tekerini yere bastırır, teker kaymaz. | 2 | Ölçü tablosu okunamadı. Yaylar özel sarılacak. |

## Kaldırma

| Ürün | Görevi | Adet | Açık nokta |
|---|---|---|---|
| [Hidrolik ünite: Bucher YBZ5-E1.0W9T2](https://www.bucherhydraulics.com/datacat/files/Produkte/Hydroaggregate/KompaktaggregateWuxi/images/PalletTruck/PalletTruckUnit1-808-P-000105-en.pdf) | Çatalları kaldıran yağı basar. Pompa, motor, yağ deposu ve iniş vanası tek parça. | 1 | Rölesinin bobin voltajı ve akım eğrisi belgede yok, sorulacak. Yağ doldurmak için üstündeki kontaktör rafı sökülüyor. |
| Kaldırma silindiri: 50 mm, 115 mm strok, özel yapım | Çatalları kaldırır. | 1 | Bu kısalıkta hazır ürün bulunamadı. Silindir ustasından ölçülü teklif alınacak. |
| [Hortum kopma vanası: Hydac RBE-R1/4-X-25](https://www.hydac.com/shop/en/710025) | Hortum koparsa yağı keser, yük düşmez. | 1 | Kapanma debisi ayarı Hydac'tan istenecek. |
| [Hidrolik hortum 2SN DN6 ve 10 mm çelik boru](https://landefeld.com/artikel/en/2-sn-6-dko-dko-8-l-m-14x15-1-m/2SN6-8L-1000) | Yağı pompadan silindire taşır. | 1 | - |
| [Basınç sensörü: WIKA A-10, 250 bar](https://docs.rs-online.com/bd2d/A700000009555390.pdf) | Yağ basıncından yükün ağırlığını anlar. Fazla yükü kaldırmaz. | 1 | - |
| [Kaldırma yüksekliği: Micro-Epsilon WPS-150-MK30-P25](https://www.micro-epsilon.com/download/products/cat--wireSENSOR--en.pdf) | Çatalların kaç milimetre kalktığını telle ölçer. | 1 | - |
| [Yük tekeri: Blickle HTH 80x70/20-70K](https://www.blickle.com/product/HTH-80x70-20-70K-269670) | Çatal uçlarında yükün çoğunu taşır. | 4 | - |
| [Kızak makarası: INA NATR15-PP](https://acorn-ind.co.uk/p/kr35-pp-a-ina) | Kızak rayda bunlarla aşağı yukarı kayar. | 4 | - |
| [Burçlar: GGB DP4 ve SKF PCM](https://acorn-ind.co.uk/p/pcm161825e-skf) | Pimlerin döndüğü yağsız yataklar. | 1 | Çekme çubuğundaki burç sınıra yakın. Ömrü GGB ile doğrulanacak. |

## Güç

| Ürün | Görevi | Adet | Açık nokta |
|---|---|---|---|
| [Akü: ROYPOW S51105L-B](https://www.supercharge.com.au/wp-content/uploads/2026/05/S51105L-B-Datasheet-2026.pdf) | Robotun bütün enerjisi. | 1 | Voltaj aralığı, veri hattı ve kutup fişinin markası belgede yok. Kendi şarj cihazını istiyor, başka cihaz için yazılı onay gerekli. |
| [Akü şalteri: Albright ED125, A ve B seçenekli](https://albright.nt-rt.ru/images/manuals/ED125.pdf) | Üst kapaktaki kırmızı düğme. Basınca akü ve şarj ucu robottan tamamen ayrılır. | 1 | Günlük aç kapa için değil, acil ve bakım için. |
| [Ana sigorta: Siemens 3NA3822, NH000 63 A](https://www.elemon.com.ar/images/productos/hojas-de-datos/siemens/3na3822.pdf) | Akü kutbunun hemen yanında. Kabloda kısa devre olursa akım yolunu keser. | 1 | - |
| Yürüme sigortası: Siemens 3NA3820, NH000 50 A | Yürüme sürücüsünün hattını korur. | 1 | Doğru akım değeri (250 V, 25 kA) satıcı sayfasından, üretici belgesi açılamadı. |
| 48 V sigortaları: 10x38, 30 A ve 2 x 10 A | Pompa, yön sürücüsü ve 24 V çeviricinin hatlarını korur. | 1 | 30 A sigorta 30 A yuvada sınırda. Isınma prototipte ölçülecek. |
| [K1 ve K2 kontaktörü: Schaltbau C310S/150 24I-V1](https://cdn.shopify.com/s/files/1/0062/6088/3544/files/C310_Brochure.pdf) | Tehlikede yürümenin elektriğini keser. İki tane arka arkaya, biri yapışsa öbürü keser. | 2 | - |
| [K3 ve K4 kontaktörü: Altran ALEV100](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7158/ALEV100_DataSheet_05-Feb-2025.pdf) | K3 pompayı, K4 şarj ucunu açar. K4 sayesinde dışarıdaki şarj uçları gerilimsiz durur. | 2 | K4 çift yönlü (N) türü seçilecek. |
| [48/24 V çevirici: Mean Well DDR-240C-24](https://www.meanwell.com/Upload/PDF/DDR-240/DDR-240-SPEC.PDF) | Aküden 24 V üretir. Bilgisayar, sensörler ve güvenlik bununla çalışır. | 1 | - |
| 24 V sigortalı klemensler, 8 yol | Her 24 V hattını ayrı korur. | 1 | - |
| [5 V çevirici: Mean Well DDR-15G-5](https://www.meanwell.com/Upload/PDF/DDR-15/DDR-15-SPEC.PDF) | Çatal ucu sensörleri ve dönüş ölçer için 5 V. | 1 | - |
| Bakır baralar ve lama | Artı ve eksi hatların toplandığı yer. | 1 | - |
| [Şarj kontakları: Roboteq RoboPads RPC90100](https://www.bipom.com/documents/roboteq/robopads_datasheet.pdf) | Robot geri geri yanaşınca duvardaki uçlara değer ve kendi şarj olur. | 1 | Belge 2020 yılından, hâlâ satıldığı doğrulanacak. |

## Güvenlik

| Ürün | Görevi | Adet | Açık nokta |
|---|---|---|---|
| [Güvenlik tarayıcısı: SICK nanoScan3 Pro I/O](https://www.sick.com/media/pdf/0/80/980/dataSheet_NANS3-CAAZ30AN1_1100334_en.pdf) | Çevredeki insanı görür. Biri yaklaşınca robot yavaşlar, çok yaklaşınca durur. Harita için de aynı veriyi kullanır. | 3 | Fişi ayrı satılıyor: NANSX-AAACAEZZ1. |
| Tarayıcı fişi: SICK NANSX-AAACAEZZ1 | Tarayıcının güç ve ağ kablolu fişi. | 3 | - |
| [Güvenlik kontrolcüsü: SICK Flexi Soft, 5 modül](https://www.sick.com/media/pdf/5/45/645/dataSheet_FX3-CPU130012_1050616_en.pdf) | Tarayıcıları, acil stopları ve hızı izler. Tehlikede yürümeyi keser. Bilgisayar çökse bile çalışır. | 1 | Üretici üstte 50 mm boşluk istiyor, bizde yaklaşık 30 mm var. Isınma prototipte ölçülecek ya da SICK'ten onay alınacak. |
| [Emniyet rölesi: SICK RLY3-OSSD400](https://cdn.sick.com/media/docs/0/20/020/operating_instructions_rely_ossd4_en_im0087020.pdf) | Güvenlik kontrolcüsünün komutuyla K1'i, K2'yi, freni ve iniş vanasını ayrı ayrı keser. | 1 | - |
| [Acil stop: Schneider XB4BS8444](https://media.distrelec.com/Web/Downloads/_t/ds/XB4BS8444_eng_tds.pdf) | Basınca robot durur, fren kapanır. | 2 | - |
| Yeniden başlatma düğmesi: Schneider XB4, mavi | Acil stoptan sonra robotu elle yeniden başlatır. | 1 | Bu düğmenin belgesi okunmadı. |
| [Sesli uyarı: WERMA 450.100.55](https://cdn.automationdirect.com/static/specs/cutsheet/45010055_cutsheet.pdf) | Geri giderken ve durmadan önce ses ve ışık verir. | 1 | - |

## Beyin ve ağ

| Ürün | Görevi | Adet | Açık nokta |
|---|---|---|---|
| [Bilgisayar: Seeed reComputer Robotics J4012](https://files.seeedstudio.com/Bazaar/product_pdf/114110310.pdf) | Yolu bulur, paleti kamerayla tanır, görevi yürütür. | 1 | - |
| [Ağ anahtarı: Teltonika TSW100](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8870/tsw100.pdf) | Tarayıcıları ve modülleri ağa bağlar. | 1 | - |
| [Kablosuz yönlendirici: Teltonika RUTX10](https://docs.rs-online.com/b380/A700000015751302.pdf) | Robotu fabrikanın kablosuz ağına bağlar. | 1 | Antenler sac gövdenin içinde, plastik kapağın altında. Çekim prototipte ölçülecek. |
| [Giriş çıkış modülü: Moxa ioLogik E1242](https://www.moxa.com/getmedia/7869edb4-38fb-4682-b809-909d1eb31e84/moxa-iologik-e1200-series-datasheet-v2.5.pdf) | Basınç ve yükseklik sensörünü okur. | 1 | - |
| [Röle modülü: Moxa ioLogik E1214](https://www.moxa.com/getmedia/7869edb4-38fb-4682-b809-909d1eb31e84/moxa-iologik-e1200-series-datasheet-v2.5.pdf) | Işığı, sesi, pompayı ve iniş vanasını açıp kapatır. | 1 | - |
| [Yarı iletken röle: Sensata DRA1-CMXE100D6](https://www.farnell.com/datasheets/2612574.pdf) | Hidrolik ünitenin 48 V'luk iniş vanasını ve pompa rölesini sürer. | 2 | - |

## Algılama

| Ürün | Görevi | Adet | Açık nokta |
|---|---|---|---|
| [Derinlik kamerası: Orbbec Gemini 335L](https://store.orbbec.com/products/gemini-335l) | Öndeki paletin yerini ve açısını ölçer. Arkadaki geri yanaşırken bakar. | 2 | Robot paletin altındayken ön kameranın görüşü kapalı. |
| [Çatal ucu sensörü: Pololu 3417 ve Adafruit 5724](https://www.pololu.com/product/3417) | Çatalların ucunda, paletin içindeki yolu görür. | 2 | Elektronik kart, su geçirmez hazır ürün değil. Kutusu ve yazılımı bize ait. Güvenlik sensörü sayılmaz. |
| [Dönüş ölçer: LP-Research LPMS-CANAL3](https://lp-research.atlassian.net/wiki/download/attachments/1941635073/20220309LpmsCANAL3FlyerEn.pdf?api=v2) | Robotun ne kadar döndüğünü hisseder. Tarayıcıyla birlikte konumu tutar. | 1 | - |

## Küçük parçalar

| Ürün | Görevi | Adet | Açık nokta |
|---|---|---|---|
| [X8 ve X9 klemensi: WAGO 2002-1401 (18) ve 2002-1407 (1)](https://wago.com/2002-1401) | 24 V, 5 V, eksi, CAN ve fren hattını dağıtır. Yeşil sarı olanı gövdeye bağlar. Her klemense dört tel girer. | 1 | - |
| Üst kapak fişi: D-Sub 25, sıkma uçlu | Üst kapak sökülürken bütün düğmeler tek fişle ayrılır. | 1 | - |
| LED şerit 24 V | Çevredeki ışık çizgisi. Robotun ne yaptığını renkle gösterir. | 1 | Renkli türü seçilecek. |
| Kablolar, fişler, pabuçlar | Bütün bağlantılar. | 1 | - |
| Cıvata, somun, pul | Parçaları birleştirir. | 1 | - |

## Hatlar

| Hat | En yüksek akım A | Sigorta A | Kablo mm² |
|---|---|---|---|
| ana hat | 51 | 63 | 16 |
| yürüme | 40 | 50 | 8,4 |
| pompa | 15 | 30 | 6 |
| yön | 6 | 10 | 2,5 |
| 24 V çevirici | 5 | 10 | 2,5 |
| şarj | 25 | 63 | 16 |

Akımlar 48 V içindir. Akü en boş hâline, 40 V'a inerse yürüme 48 A, ana hat 61 A olur, yine sigortanın altında ama pay azdır. Robot o noktaya gelmeden şarja gider.

Yürürken kaldırma yapılmaz, bu yüzden ana hatta ikisi toplanmaz. Şarj hattında akımı şarj cihazı sınırlar (25 A), kısa devrede ana sigorta keser. Kablosu bu yüzden 16 mm².

## 24 V bütçesi

| Tüketen | W |
|---|---|
| bilgisayar | 40 |
| yönlendirici ve ağ anahtarı | 18 |
| üç tarayıcı | 12 |
| Flexi Soft | 12 |
| K1 ve K2 tutma | 5,2 |
| K3 ya da K4 | 6 |
| röleler ve modüller | 14 |
| tahrik freni | 25 |
| iki sürücünün kumandası, en çok | 48 |
| ışık ve ses | 20 |
| 5 V sensörler | 10 |
| Toplam | 210, çevirici 240 veriyor |

Değerlerin çoğu tahmin, prototipte ölçülecek.

## Gerilim uyumu

Akü boşken 40 V, doluyken 58,4 V alındı (16 hücreden hesap, belgede yazmıyor).

| Cihaz | Dayandığı V | Bağlandığı hat |
|---|---|---|
| Yürüme sürücüsü FD144S | 24-70 | akü |
| Yön sürücüsü FD124S | 24-70 | akü |
| 24 V çevirici DDR-240C-24 | 33,6-67,2 | akü |
| Akü şalteri ED125, B seçenekli | 0-96 | akü |
| K1, K2: C310S | 0-60 | akü |
| K3, K4: ALEV100 | 12-900 | akü |
| Yarı iletken röle DRA1 | 1-100 | akü |
| Bilgisayar J4012 | 19-54 | 24 V, aküye bağlansa yanardı |
| Yönlendirici RUTX10 | 9-50 | 24 V, aküye bağlansa yanardı |
| Ağ anahtarı TSW100 | 7-57 | 24 V, aküye bağlansa yanardı |
| Tarayıcı nanoScan3 | 16,8-30 | 24 V |
| Güvenlik Flexi Soft | 16,8-30 | 24 V |
| Modüller ioLogik | 12-36 | 24 V |
| 5 V çevirici DDR-15G-5 | 9-36 | 24 V |
| Yön açısı AHM36 | 10-30 | 24 V |
| Hız tekeri DBV50 | 7-30 | 24 V |
| Basınç A-10 | 8-30 | 24 V |

## Çizerken bulunan uyumsuzluklar ve çözümü

- Bilgisayar 54 V'a, yönlendirici 50 V'a, ağ anahtarı 57 V'a kadar dayanıyor. Dolu akü 58,4 V. Üçü de aküye değil 24 V hattına bağlandı.
- Hidrolik ünitenin iniş vanası 48 V. 24 V veren modül onu süremez, araya yarı iletken röle kondu.
- Kontaktörün yardımcı kontağı en az 100 mA istiyordu, güvenlik girişi ise 3 mA. K1 ve K2 için ayna kontaklı Schaltbau C310S seçildi. Onun kontağı da 5 mA istediği için girişe paralel birer direnç eklendi.
- K1 ve K2'nin bobinleri çekerken 50'şer watt istiyor, ikisi birlikte çekiyor. O anda 24 V hattından yaklaşık 285 W geçiyor. Çevirici sürekli 240 W, 3 saniye boyunca 360 W veriyor.
- Tek motor kodlayıcısı güvenlik için yetmiyor. İkinci ve ayrı bir hız ölçüm tekeri eklendi.
- İki güvenlik giriş çıkış modülünün çıkışı yetmedi (10 gerekli, 8 var), üçüncü modül eklendi.
- Yürüme sürücüsünün klemensine en çok 8,4 mm² kablo giriyor. 10 mm² yerine 8 AWG kablo seçildi.
- Ağ anahtarının fişleri önündeki modüllere dayanıyordu, modül sırası 28 mm geriye alındı.
- Arka kameranın fişi sesli uyarıya bakıyordu, dirsekli USB-C fiş seçildi.
- Hız modülünün kodlayıcı fişi motor kablolarının önünü kapatıyordu, yandan çıkışlı fiş seçildi.
- Tel tel bakınca güvenlik röle devresinde artı ile eksinin birleştiği görüldü. Devre yeniden kuruldu.
- Tahrik frenini yalnız yürüme sürücüsü açıp kapatıyordu. Fren akımı artık emniyet rölesinden de geçiyor, sürücü bozulsa da fren kapanıyor.
- Tahrik kodlayıcısının B hattı hız modülünde yanlış uçlara gidiyordu, ayırıcının kimlik teli de eksikti. İkisi düzeltildi.
- Hız ölçüm tekerinin bir girişi yoktu, hız modülünün boş yarısına bağlandı.
- Fren direncinin ikinci teli unutulmuştu, yürüme sigortasının çıkışına bağlandı.
- Moxa modüllerinin uç numaraları el kitabına göre düzeltildi.
- Bir uca ikiden çok tel düşen yerler vardı. X8 ve X9 dağıtım klemensleri eklendi, artık klemenslerde bir uçta en çok iki tel var.
- Ana sigorta şalterden sonraydı, akü ile şalter arasındaki kablo korumasız kalıyordu. Sigorta akü kutbunun yanına alındı.
- Şarj hattı artı baraya bağlıydı, K4 yapışırsa şarj cihazı robotu beslemeye devam ederdi. Hat şalterin akü tarafına alındı.
- İniş vanasının artısını da eksisini de tek yarı iletken röle taşıyordu. Artık artısını emniyet rölesi, eksisini yarı iletken röle kesiyor.
- Tarayıcının ışık düzleminde hiçbir kablo geçmiyor, kablo yolları buna göre arandı.

## İncelemede bulunan noktalar ve çözümü

Bağlantı listesi ikinci bir gözle, belgelerle karşılaştırılarak incelendi. Bulunan noktalar tasarımda böyle çözüldü. Hiçbiri daha gerçek parçayla denenmedi.

| Nokta | Çözüm |
|---|---|
| İki kontaktörün artı kabloları birbirine değerse | K2'nin çıkış kablosu yalıtkan örgü kılıfa girer. Çizimde K1'in kablosuna en çok 6 mm yaklaşıyor, iki kablo ayrı kelepçelerle tutulacak. Ayrıca bilgisayar her açılışta K1 ve K2 açıkken yürüme sürücüsünün okuduğu gerilimin düştüğüne bakar, düşmüyorsa robotu yürütmez. Fren ve sürücü izni de ayrıca kesiliyor. |
| İki bobin aynı telden besleniyordu | 4 kontaklı emniyet rölesine geçildi (SICK RLY3-OSSD400). K1 ve K2'nin her biri kendi kontağından besleniyor. Bir tel 24 V'a değse bile öbür kontaktör açılır. |
| Pompa kontaktörü ve iniş vanası | Vananın ve pompa rölesinin 48 V'u emniyet rölesinin dördüncü kontağından geçiyor. K3 yapışsa bile pompa durur, vana rölesi yapışsa bile çatal inmez. K3'ün yapışıp yapışmadığına her açılışta basınç sensörüyle bakılır. |
| Sigortasına göre ince kısa kablolar | Hesaplandı. Eaton'un aynı boydaki 63 A sigortasının tablosuna göre ana sigorta kısa devrede en çok 24.900 A²s geçiriyor (Siemens'in kendi değeri siparişten önce istenecek), 2,5 mm² tel 82.000 A²s taşıyor. Aşırı akımı her hattın kendi sigortası keser. Yalnız fren direncinin artı teli sınırdaydı, 1,5 yerine 2,5 mm² oldu. Öbür telinde akımı direncin kendisi sınırlar. Bu kısa teller yalıtkan kılıfa girer. Sigorta değerleri üreticinin alternatif akım tablosundan. |
| Akü şalteri basılıyken şarj cihazı beslemeye devam ediyordu | Şalterin yardımcı kontaklı türü seçildi, K4'ün bobin hattı o kontaktan geçiyor. Şaltere basınca şarj ucu da açılır. |
| Tarayıcıların 20 ms elektrik kesintisi şartı | Bu şart şebekeden beslenen makineler için yazılmış. Robot aküden besleniyor, kesinti beklenmiyor. SICK'e yine de sorulacak. Açılış akımı için 24 V sigortaları gecikmeli tip seçildi. |
| Şarj algılamanın direnci | Moxa'nın el kitabındaki NPN bağlantısı kullanıldı: ortak uca 24 V, sinyal ile 24 V arasına 10 kΩ direnç. |
| Topraklama | X8'e raya basan bir toprak klemensi eklendi. 24 V eksisi gövdeye yalnız burada bağlanır. Raylar, tarayıcı braketleri ve sürücüler birer cıvatasında dişli pulla, boyası kazınmış yerden gövdeye basar. Kablo ekranları raydaki ekran kelepçesine bağlanır. 48 V eksisi ayrıca gövdeye bağlanmaz. |
| Akü ile sigorta arasındaki korumasız kablo | Ana sigorta akü kutbunun hemen yanına, şalterden önceye alındı. Korumasız kablo yaklaşık 45 cm'den 25 cm'ye indi, yalıtkan kılıfta gidiyor. |
| Şarj hattının sigortası | Kablo 10 yerine 16 mm² oldu, artık 63 A ana sigorta bu hattı da koruyor. Ayrı sigortaya gerek kalmadı. |
| K4 yapışırsa şarj cihazı robotu beslemeye devam ederdi | Şarj hattı artı bara yerine şalterin akü tarafına bağlandı. Şaltere basınca hem akü hem şarj cihazı robottan ayrılır. |
| Ana sigortanın doğru akımdaki değeri | Eaton'un belgesinde yoktu. Aynı boydaki Siemens 3NA3822 (63 A) ve 3NA3820 (50 A) seçildi. 3NA3822'nin belgesinde doğru akım için 250 V ve 25 kA yazıyor. |
| Sürücünün 24 V eksisi ile 48 V eksisi içeride birleşiyor mu | Kinco'nun el kitabı sürücünün içinde güç yalıtımı olmadığını yazıyor. İki eksi birleşik kabul edildi: gövdeye bağlantı tek noktada kaldı, sürücünün kodlayıcı ve CAN eksisi ayrıldı, her sürücünün 24 V eksisine 4 A sigorta kondu. 48 V eksisi gevşerse motor akımının bu sigortayı attırması, sürücünün kumandasız kalması ve frenin kapanması beklenir. Bu, üreticiden şema gelince doğrulanacak. |
| Güvenlik durduğunda tek kısa devre çatalı indirebilirdi | Vananın ve pompa rölesinin artısını emniyet rölesi, eksisini yarı iletken röle kesiyor. Robot güvenlikle durmuşken tek hata çatalı indiremez. Robot çalışırken vana rölesi yapışırsa çatal kendiliğinden iner: yükseklik sensörü bunu görür, bilgisayar robotu durdurur ve hata verir. |
| Güvenlik 24 V hattının sigortası | Tarayıcılar, güvenlik modülleri, sürücü kumandaları ve fren birlikte en çok 4,04 A çekiyor. 4 A sigorta 6 A oldu, telleri buna yetiyor. |
| Üst kapak fişi | D-Sub 25 seçildi. Her uca tek tel girer, ortak teller kapağın içinde üç küçük ek klemensle birleşir. |

## Prototipten önce kalanlar

- Yürüme ve yön motorunun, jiroskopun, bilgisayarın CAN0 fişinin ve pompa rölesi bobininin uç bilgisi belgelerde yok ya da çelişkili. Sipariş öncesi üreticilere sorulacak.
- Sürücülerin giriş kondansatörü belgede yok. K1 ve K2 kapanırken çekilen anlık akım masada ölçülecek, gerekirse ön şarj direnci eklenecek.
- Kontaktörlerin, frenin, vananın ve acil stopların gerçekten kestiği masada denenecek. Sırası ve beklenen sonuçlar `data/masa-deneyi.md` içinde.
- Güvenlik devresine makine güvenliği uzmanı bakmadı, güvenlik düzeyi hesaplanmadı. İki hız bilgisi de aynı tekerden geliyor: teker kayarsa ikisi birlikte yanılır. Robot çalışırken yapışan vana rölesi de çatalı indirir. Uzman bu ikisine ayrıca bakacak.

## Durma yolları

| Olay | Gören | Sonuç |
|---|---|---|
| Gövde önde giderken önde ya da yanda insan | arka ve ön köşe tarayıcıları | K1 ve K2 bırakır, yaylı fren durdurur |
| Boş giderken çatal tarafında insan | 2 ön köşe tarayıcısı çatalın üstünden bakar | K1 ve K2, hız en çok 1,0 m/s |
| Yüklüyken çatal tarafına gitme | palet görüşü kapatır, yalnız çatal ucundaki mesafe sensörleri var, bunlar güvenlik sensörü değil | hız modülü 0,3 m/s üstüne izin vermez, yalnız palet bırakırken |
| Acil stop | iki yanda birer düğme | K1 ve K2, elle yeniden başlatma |
| K1 ya da K2 yapışırsa | ayna kontağı | öbürü keser, robot yeniden başlamaz |
| Elektrik kesilmesi | - | fren kendiliğinden kapanır, valf yükü tutar |
| Güvenlik durması sırasında çatal | emniyet rölesinin dördüncü kontağı | vananın ve pompa rölesinin elektriği kesilir, çatal olduğu yerde kalır |
| Hortum kopması | silindirin içindeki kopma vanası | yük olduğu yerde kalır |
| Fazla yük | basınç sensörü ve emniyet valfi | kaldırmaz, uyarır |

Standart metinleri (ISO 3691-4, ISO 13849-1) okunmadı. Güvenlik düzeyi hesaplanmadı.

## Kablolar

123 kablo ve boru, toplam 68 m. Boylar çizimden, sipariş verirken %10 pay eklenmeli.

Dönüşü dar kalanlar (yarıçap, çapın 2 katından az). Prototipte yumuşak silikon kabloyla denenecek ya da yeri açılacak: Yürüme motoru (1,3 kat), Yürüme motoru, dönen uç (1,5 kat), Palet kamerası (1,5 kat), Yağ borusu (1,6 kat), Şarj eksi (1,7 kat), Kaldırma yüksekliği (1,9 kat), Yürüme hattı K2'den (1,9 kat), Akü eksi (1,9 kat).

Hangi telin hangi uca girdiği [kablo rehberinde](kablo-rehberi.md) yazıyor.

| Kablo | Nereden | Nereye | Kalınlık mm | Boy m |
|---|---|---|---|---|
| Yağ borusu | - | - | 10,0 | 0,40 |
| Yağ hortumu | - | - | 14,0 | 0,37 |
| Akü artı | Akü, + kutbu | Ana sigorta 63 A, üst uç | 9,0 | 0,23 |
| Şalter girişi | Ana sigorta 63 A, alt uç | Akü şalteri, saplama 1 | 9,0 | 0,27 |
| Şalter çıkışı | Akü şalteri, saplama 2 | Artı bara, 6 numaralı vida | 9,0 | 0,31 |
| Akü eksi | Akü, - kutbu | Eksi bara, 1 numaralı vida | 9,0 | 0,59 |
| Yürüme hattı K1'e | Artı bara, 2 numaralı vida | K1 kontaktörü, ana uç 1, M8 | 9,0 | 1,12 |
| Yürüme hattı K2'den | K2 kontaktörü, ana uç 2, M8 | Yürüme sigortası 50 A, alt uç | 9,0 | 1,14 |
| Sol çatal ucu sensörü | Sol çatal ucu, 4 damar | X9 klemensi, 4 damar | 4,8 | 2,20 |
| Sağ çatal ucu sensörü | Sağ çatal ucu, 4 damar | X9 klemensi, 4 damar | 4,8 | 2,66 |
| Palet kamerası | Palet kamerası, USB-C | Bilgisayar, USB 2, tip A 3.0 | 5,0 | 0,85 |
| Kızak ışığı | Kızak ışığı, şerit + | Röle modülü, 19 (R5_NO) | 3,4 | 1,25 |
| Kaldırma yüksekliği | Yükseklik sensörü, 2 damar | Giriş çıkış modülü, 2 damar | 4,0 | 0,67 |
| Yürüme motoru | Tahrik ünitesi, 4 damar | Yürüme sürücüsü, 4 damar | 10,0 | 0,59 |
| Yürüme kodlayıcısı | Tahrik ünitesi, 14 damar | Kodlayıcı ayırıcı, 14 damar | 7,0 | 0,59 |
| Yön açısı | Yön açısı kodlayıcısı, 2 damar | Yürüme sürücüsü, 2 damar | 6,0 | 0,58 |
| Yön motoru | Tahrik ünitesi, 4 damar | Yön sürücüsü, 4 damar | 7,0 | 0,47 |
| Yön kodlayıcısı | Tahrik ünitesi, 14 damar | Yön sürücüsü, 14 damar | 6,0 | 0,32 |
| Tahrik freni | Tahrik ünitesi, 2 damar | X8 klemensi, 2 damar | 5,0 | 0,97 |
| Hız ölçüm tekeri | Hız ölçüm tekeri, 8 damar | Güvenlik hız modülü, 8 damar | 5,0 | 0,76 |
| Çevirici sigortasına | Artı bara, 3 numaralı vida | 48 V sigortaları, 3. yuva giriş | 3,6 | 0,17 |
| Çevirici artı | 48 V sigortaları, 3. yuva çıkış | 48/24 V çevirici, TB1-3 (+Vin) | 3,6 | 0,18 |
| Çevirici eksi | Eksi bara, 3 numaralı vida | 48/24 V çevirici, TB1-2 (-Vin) | 3,6 | 0,23 |
| Şarj eksi | Şarj kontakları, - saplama | Eksi bara, 6 numaralı vida | 9,0 | 1,14 |
| Şarj artı | Şarj kontakları, + saplama | K4 kontaktörü, ana uç A1 (yönsüz tip) | 9,0 | 0,36 |
| Şarj, K4'ten şaltere | K4 kontaktörü, ana uç A2 (yönsüz tip) | Akü şalteri, saplama 1, ikinci pabuç | 9,0 | 0,68 |
| Yürüme sürücüsü artı | Yürüme sigortası 50 A, üst uç | Yürüme sürücüsü, X5 DC+/RB+ | 6,5 | 0,33 |
| Yürüme sürücüsü eksi | Eksi bara, 2 numaralı vida | Yürüme sürücüsü, X5 DC- | 6,5 | 0,58 |
| Pompa eksi | Eksi bara, 4 numaralı vida | Hidrolik ünite, motor - | 5,5 | 1,25 |
| Pompa artı | K3 kontaktörü, ana uç -A2 | Hidrolik ünite, röle girişi | 5,5 | 0,32 |
| Pompa sigortasından K3'e | 48 V sigortaları, 1. yuva çıkış | K3 kontaktörü, ana uç +A1 | 5,5 | 1,05 |
| Pompa sigortasına | Artı bara, 1 numaralı vida | 48 V sigortaları, 1. yuva giriş | 5,5 | 0,17 |
| Yön hattı sigortası | K2 kontaktörü, ana uç 2, ikinci pabuç | 48 V sigortaları, 2. yuva giriş | 3,6 | 0,96 |
| Yön sürücüsü artı | 48 V sigortaları, 2. yuva çıkış | Yön sürücüsü, X5 DC+/RB+ | 3,6 | 0,51 |
| Yön sürücüsü eksi | Eksi bara, 5 numaralı vida | Yön sürücüsü, X5 DC- | 3,6 | 0,64 |
| Fren direnci | Fren direnci, 1. tel | Yürüme sürücüsü, X5 RB- | 3,2 | 1,21 |
| Fren direnci artı | Yürüme sigortası 50 A, üst uç, ikinci pabuç | Fren direnci, 2. tel | 3,6 | 1,21 |
| Ön sol tarayıcı | Ön sol tarayıcı, 6 damar | Güvenlik modülü 1, 6 damar | 7,5 | 1,31 |
| Ön sağ tarayıcı | Ön sağ tarayıcı, 6 damar | Güvenlik modülü 2, 6 damar | 7,5 | 0,76 |
| Arka tarayıcı | Arka tarayıcı, 6 damar | Güvenlik modülü 3, 6 damar | 7,5 | 0,20 |
| Ön sol tarayıcı ağı | Ön sol tarayıcı, M12 ağ fişi, 4 uçlu D | Ağ anahtarı, LAN1, RJ45 | 6,0 | 0,29 |
| Ön sağ tarayıcı ağı | Ön sağ tarayıcı, M12 ağ fişi, 4 uçlu D | Ağ anahtarı, LAN2, RJ45 | 6,0 | 0,95 |
| Arka tarayıcı ağı | Arka tarayıcı, M12 ağ fişi, 4 uçlu D | Ağ anahtarı, LAN3, RJ45 | 6,0 | 1,31 |
| Giriş çıkış modülü ağı | Giriş çıkış modülü, LAN1, RJ45 | Ağ anahtarı, LAN4, RJ45 | 5,5 | 0,19 |
| Modüller arası ağ | Röle modülü, LAN1, RJ45 | Giriş çıkış modülü, LAN2, RJ45 | 5,5 | 0,06 |
| Anahtar ile yönlendirici | Ağ anahtarı, LAN5, RJ45 | Kablosuz yönlendirici, LAN1, RJ45 | 5,5 | 0,13 |
| Bilgisayar ağı | Bilgisayar, LAN1, RJ45 | Kablosuz yönlendirici, LAN2, RJ45 | 6,0 | 1,28 |
| Kodlayıcı, sürücüye | Kodlayıcı ayırıcı, 12 damar | Yürüme sürücüsü, 12 damar | 6,5 | 0,20 |
| Kodlayıcı, hız modülüne | Kodlayıcı ayırıcı, 7 damar | Güvenlik hız modülü, 7 damar | 6,5 | 0,43 |
| CAN, bilgisayardan yön sürücüsüne | Bilgisayar, 2 damar | Yön sürücüsü, 2 damar | 5,5 | 0,16 |
| CAN, sürücüler arası | Yön sürücüsü, 2 damar | Yürüme sürücüsü, 2 damar | 5,5 | 0,11 |
| CAN, bilgisayardan X9'a | Bilgisayar, 3 damar | X9 klemensi, 3 damar | 5,0 | 1,21 |
| Dönüş ölçer | Dönüş ölçer, 4 damar | X9 klemensi, 4 damar | 5,5 | 0,97 |
| Arka kamera | Arka kamera, USB-C, dirsekli fiş | Bilgisayar, USB 1, tip A 3.0 | 5,5 | 1,12 |
| 24 V giriş | 48/24 V çevirici, TB2-1 (+Vo) | 24 V sigortaları, 1 alt | 3,6 | 0,13 |
| 24 V eksi | 48/24 V çevirici, TB2-3 (-Vo) | 24 V sigortaları, 8 alt | 3,6 | 0,12 |
| Çevirici gövde hattı | 48/24 V çevirici, TB1-1 (FG, gövde) | X8 klemensi, PE A (toprak, raya basar) | 2,8 | 0,24 |
| Güvenlik 24 V | 24 V sigortaları, 1 üst | X8 klemensi, 1A (24 V) | 2,8 | 0,13 |
| Güvenlik 0 V | 24 V sigortaları, 7 alt | X8 klemensi, 3A (0 V) | 2,8 | 0,11 |
| Güvenlik ana modülü beslemesi | X8 klemensi, 2 damar | Güvenlik ana modülü, 2 damar | 3,6 | 0,29 |
| Emniyet rölesi 24 V | 24 V sigortaları, 2 üst | Emniyet rölesi, 13 | 2,4 | 1,16 |
| Bilgisayar beslemesi | 24 V sigortaları, 2 damar | Bilgisayar, 2 damar | 5,0 | 0,81 |
| Ağ anahtarı beslemesi | 24 V sigortaları, 3 üst | Ağ anahtarı, + (kırmızı) | 4,5 | 1,17 |
| Yönlendirici beslemesi | 24 V sigortaları, 4 üst | Kablosuz yönlendirici, + (kırmızı) | 4,5 | 1,20 |
| X9 beslemesi | 24 V sigortaları, 2 damar | X9 klemensi, 2 damar | 4,5 | 0,95 |
| 5 V çevirici girişi | X9 klemensi, 2 damar | 5 V çevirici, 2 damar | 3,6 | 0,13 |
| 5 V, X9'a | 5 V çevirici, 1 (+Vo) | X9 klemensi, 3A (5 V) | 2,4 | 0,14 |
| 5 V eksisi | 5 V çevirici, 2 (-Vo) | X9 klemensi, 6C (0 V) | 2,4 | 0,09 |
| Giriş çıkış modülü beslemesi | X9 klemensi, 2 damar | Giriş çıkış modülü, 2 damar | 3,6 | 0,26 |
| Röle modülü beslemesi | X9 klemensi, 2 damar | Röle modülü, 2 damar | 3,6 | 0,19 |
| Röle ortak ucu 24 V | X9 klemensi, 10A (24 V) | Röle modülü, 20 (R5_C) | 2,4 | 0,23 |
| Analog eksi | X9 klemensi, 6A (0 V) | Giriş çıkış modülü, 2 (AI0-) | 2,4 | 0,18 |
| Emniyet rölesi 0 V | X9 klemensi, 8B (0 V) | Emniyet rölesi, A2 (0 V) | 2,4 | 0,16 |
| Yarı iletken röle 0 V | X9 klemensi, 7C (0 V) | Pompa rölesi, 4 (kontrol -) | 2,4 | 0,10 |
| Acil stop ve başlatma | Üst kapak fişi, 7 damar | Güvenlik modülü 2, 7 damar | 7,0 | 0,54 |
| Uyarı ve ışık | Üst kapak fişi, 2 damar | Röle modülü, 2 damar | 5,5 | 0,70 |
| Uyarı ve ışık eksisi | Üst kapak fişi, uç 11 | X9 klemensi, 7D (0 V) | 2,4 | 0,58 |
| Emniyet rölesine | Güvenlik modülü 1, 2 damar | Emniyet rölesi, 2 damar | 5,0 | 0,96 |
| K1 bobini | Emniyet rölesi, 14 | K1 kontaktörü, bobin + | 2,4 | 0,31 |
| K1 bobini eksisi | X9 klemensi, 8C (0 V) | K1 kontaktörü, bobin - | 2,4 | 0,21 |
| K2 bobini | Emniyet rölesi, 24 | K2 kontaktörü, bobin + | 2,4 | 0,40 |
| K2 bobini eksisi | K1 kontaktörü, bobin -, ikinci fiş | K2 kontaktörü, bobin - | 2,4 | 0,18 |
| K1 geri bildirimi | K1 kontaktörü, 2 damar | Güvenlik modülü 3, 2 damar | 4,0 | 0,78 |
| K2 geri bildirimi | K2 kontaktörü, 2 damar | Güvenlik modülü 3, 2 damar | 4,0 | 0,71 |
| Röle geri bildirimi | Emniyet rölesi, 62 | Güvenlik modülü 3, I5 (giriş) | 2,4 | 0,86 |
| K3 bobini | K3 kontaktörü, beyaz bobin teli (yönsüz) | Güvenlik modülü 1, Q3 (çıkış) | 4,0 | 0,87 |
| K4 izni, akü şalterine | Röle modülü, 13 (R2_NO) | Akü şalteri, yardımcı kontak NO, 1. uç | 2,4 | 1,30 |
| K4 bobini | Akü şalteri, yardımcı kontak NO, 2. uç | K4 kontaktörü, beyaz bobin teli (yönsüz) | 2,4 | 0,53 |
| K4 bobini eksisi | K4 kontaktörü, öbür beyaz bobin teli (yönsüz) | X9 klemensi, 8A (0 V) | 2,4 | 0,52 |
| Yürüme sürücüsü kumandası | X8 klemensi, 4 damar | Yürüme sürücüsü, 4 damar | 5,0 | 0,93 |
| Fren, emniyet rölesinden | X8 klemensi, 2 damar | Emniyet rölesi, 2 damar | 4,5 | 1,41 |
| Sürücü izni | Güvenlik modülü 1, Q4 (çıkış) | Yürüme sürücüsü, X3-8 (IN1) | 2,4 | 0,51 |
| Yön sürücüsü kumandası | X8 klemensi, 2 damar | Yön sürücüsü, 2 damar | 3,6 | 0,61 |
| Şarj algılama | Şarj kontakları, 3 damar | Röle modülü, 3 damar | 3,6 | 0,69 |
| Basınç sensörü | Basınç sensörü, 2 damar | Giriş çıkış modülü, 2 damar | 5,0 | 0,70 |
| Vana ve pompa rölesi 48 V | 48 V sigortaları, 3. yuva çıkış, ikinci tel | Emniyet rölesi, 43 | 2,8 | 1,06 |
| 48 V, vana ve pompa rölesine | Emniyet rölesi, 44 | Hidrolik ünite, ek klemens D, 1. delik | 2,4 | 0,56 |
| Vana rölesi komutu | Röle modülü, 15 (R3_NO) | Vana rölesi, 3 (kontrol +) | 2,4 | 0,11 |
| Pompa rölesi komutu | Röle modülü, 17 (R4_NO) | Pompa rölesi, 3 (kontrol +) | 2,4 | 0,13 |
| İniş vanası | Hidrolik ünite, iniş vanası 2 | Vana rölesi, 1 (yük +) | 2,4 | 0,56 |
| Pompa rölesi | Hidrolik ünite, motor rölesi bobini 2 | Pompa rölesi, 1 (yük +) | 2,4 | 0,45 |
| Vana ve pompa rölesi eksisi | Vana rölesi, 2 (yük -) | Hidrolik ünite, motor -, ikinci pabuç | 2,4 | 0,58 |
| Ön sol tarayıcı, besleme damarı | Ön sol tarayıcı, 2 damar | X8 klemensi, 2 damar | 2,8 | 0,21 |
| Ön sağ tarayıcı, besleme damarı | Ön sağ tarayıcı, 2 damar | X8 klemensi, 2 damar | 2,8 | 0,21 |
| Arka tarayıcı, besleme damarı | Arka tarayıcı, 2 damar | X8 klemensi, 2 damar | 2,8 | 0,29 |
| Yön açısı, besleme damarı | Yön açısı kodlayıcısı, 2 damar | X8 klemensi, 2 damar | 2,4 | 0,71 |
| Ağ anahtarı beslemesi, siyah damar | Ağ anahtarı, - (siyah) | X8 klemensi, 5A (0 V) | 1,7 | 0,10 |
| Yönlendirici beslemesi, siyah damar | Kablosuz yönlendirici, - (siyah) | X8 klemensi, 5B (0 V) | 1,7 | 0,10 |
| K3 bobini, beyaz damar | K3 kontaktörü, öbür beyaz bobin teli (yönsüz) | X8 klemensi, 4D (0 V) | 1,7 | 0,18 |
| Kızak ışığı, mavi damar | Kızak ışığı, şerit - | X9 klemensi, 8D (0 V) | 1,7 | 0,15 |
| Kaldırma yüksekliği, beyaz damar | Yükseklik sensörü, besleme + | X9 klemensi, 4A (5 V) | 1,7 | 0,15 |
| Yürüme motoru, dönen uç | Tahrik ünitesi, 4 damar | Yürüme sürücüsü, 4 damar | 10,0 | 0,16 |
| Yürüme kodlayıcısı, dönen uç | Tahrik ünitesi, 14 damar | Kodlayıcı ayırıcı, 14 damar | 7,0 | 0,13 |
| Yön açısı, dönen uç | Yön açısı kodlayıcısı, 2 damar | Yürüme sürücüsü, 2 damar | 6,0 | 0,11 |
| Yön motoru, dönen uç | Tahrik ünitesi, 4 damar | Yön sürücüsü, 4 damar | 7,0 | 0,22 |
| Yön kodlayıcısı, dönen uç | Tahrik ünitesi, 14 damar | Yön sürücüsü, 14 damar | 6,0 | 0,21 |
| Tahrik freni, dönen uç | Tahrik ünitesi, 2 damar | X8 klemensi, 2 damar | 5,0 | 0,16 |
| Hız ölçüm tekeri, dönen uç | Hız ölçüm tekeri, 8 damar | Güvenlik hız modülü, 8 damar | 5,0 | 0,23 |
| Sağ acil stop | Sağ acil stop, 4 damar | Üst kapak fişi, 4 damar | 5,0 | 0,58 |
| Başlatma düğmesi | Başlatma düğmesi, 2 damar | Üst kapak fişi, 2 damar | 4,0 | 0,20 |
| Işık çizgisi | Işık çizgisi, 2 damar | Üst kapak fişi, 2 damar | 4,0 | 0,10 |
| Sesli uyarı | Sesli uyarı, 2 damar | Üst kapak fişi, 2 damar | 4,0 | 0,16 |
| Sol acil stop | Sol acil stop, 4 damar | Üst kapak fişi, 4 damar | 5,0 | 0,25 |
