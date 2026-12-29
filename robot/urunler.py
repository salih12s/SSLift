"""Every bought product of the one-body SSLift: what it does, why it fits, price, open point. The page, the circuit and the cost list all read this table.
Prices in euro without tax. Mark of a price: S = seen for this product, B = seen for a similar product, T = our estimate.
urunler.py    writes data/urunler.json for the page"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SICK, MW, KINCO = "https://www.sick.com/media/pdf/", "https://www.meanwell.com/Upload/PDF/", "https://anaheimautomation.com/media/anaheim/files/manuals/servo/"
GROUPS = ("Hareket", "Kaldırma", "Güç", "Güvenlik", "Beyin ve ağ", "Algılama", "Küçük parçalar")


def P(uid, group, name, duty, facts, price, mark, url="", n=1, units=None, short="", view=None, open_="", names=()):
    return dict(id=uid, grup=group, ad=name, gorev=duty, ozellik=facts, fiyat=price, isaret=mark, url=url, adet=n, units=units or (uid,), kisa=short, bak=view, acik=open_, names=names)


ALL = [
    # ---- driving
    P("tahrik", "Hareket", "Tahrik ünitesi: Honest HW210-SM1000-48-B", "Robotu yürütür ve yön verir. Tek ünitede yürüme motoru, yön motoru, dişli kutusu ve fren var.",
      ["1 kW yürüme, 200 W yön motoru, 48 V", "700 kg taşır, robotta en çok 454 kg biniyor", "210 mm poliüretan teker, 6 Nm yaylı fren"], (1733, 2154), "B", "https://www.hagvwheel.com/products/hw210-horizontal-drive-wheel.html",
      short="Tahrik", view=[-60, 20], open_="Kodlayıcının türü, sinyal seviyesi, fişleri ve kısa süreli en yüksek kuvveti belgede yazmıyor. Sipariş öncesi üreticiye sorulacak."),
    P("fd144", "Hareket", "Yürüme sürücüsü: Kinco FD144S-CB-000", "Yürüme motorunun hızını ayarlar, freni açıp kapatır.", ["30 A sürekli, 120 A tepe", "24-70 V, akümüz en çok 58,4 V", "CANopen ile bilgisayara bağlı"], (358, 420), "S", KINCO + "L011797_-_FD144S_Series_Spec_Sheet.pdf",
      short="Yürüme sürücüsü", view=[-60, 50], open_="Belge 70 V, el kitabının bağlantı çizimi 60 V diyor. HW210 motoruyla uyumu ve ön şarj ihtiyacı Kinco'ya sorulacak. Güvenli durdurma girişi yok, bu işi K1 ve K2 yapıyor. Görülen fiyat LB türünün."),
    P("fd124", "Hareket", "Yön sürücüsü: Kinco FD124S-CB-000", "Tekerleğin yön motorunu sürer.", ["12 A sürekli, 36 A tepe", "24-70 V", "CANopen"], (161, 248), "S", KINCO + "L011795_-_FD124S_Series_Spec_Sheet.pdf", short="Yön sürücüsü", view=[-60, 50], open_="Görülen fiyat LA türünün."),
    P("fren direnci", "Hareket", "Fren direnci: Kinco T-10R-100", "Akü doluyken frenlemede geri gelen enerjiyi ısıya çevirir, voltaj yükselmesin diye.", ["10 ohm, 100 W"], (30, 60), "T", view=[60, 40], open_="Kinco bu direnci FD144S için listelemiyor. Sürücünün fren eşiği 73 V yerine 62 V dolayına ayarlanacak, onay istenecek."),
    P("ahm36", "Hareket", "Yön açısı kodlayıcısı: SICK AHM36I-BBCC014x12", "Tekerleğin baktığı yönü ölçer. Robot açılınca tekerin yönünü hemen bilir.", ["14 bit, CANopen, 10-30 V", "Küçük dişliyle sabit yön dişlisine basar"], (250, 400), "T", SICK + "5/45/745/dataSheet_AHM36I-BBCC014x12_1099316_en.pdf", view=[-100, 20]),
    P("dbv50", "Hareket", "Hız ölçüm tekeri: SICK DBV50E-22EKA0500", "Tekerin gerçek hızını ayrıca ölçer. Güvenlik kontrolcüsü iki ayrı hız bilgisi ister, ikincisi budur.", ["Yaylı kolda 200 mm çevreli küçük teker", "500 darbe/tur, 7-30 V"], (250, 400), "T", SICK + "8/08/008/dataSheet_DBV50E-22EKA0500_1099335_en.pdf", view=[-20, 15]),
    P("ebx3", "Hareket", "Kodlayıcı ayırıcı: SICK FX3-EBX3", "Motorun hız sinyalini ikiye ayırır: biri sürücüye, biri güvenlik kontrolcüsüne.", ["HTL, TTL, RS-422 geçirir", "Kuru yer ister, gövdenin içinde"], (150, 300), "T", "https://cdn.sick.com/media/docs/9/59/559/mounting_instructions_fx3_ebx3_und_fx3_ebx4_de_en_fr_im0067559.pdf", view=[-60, 50], open_="Ölçüsü belgede yazmıyor, 62 x 92 x 28 mm çizildi."),
    P("teker", "Hareket", "Yan teker: Blickle LK-ALTH 100K-1", "Gövdeyi dengede tutar, serbest döner.", ["100 mm, poliüretan kaplı", "Blickle hızı 4 km/h için veriyor"], (30, 40), "B", "https://www.blickle.com/product/LK-ALTH-100K-1-265769", 2, (), "Yan teker", [-60, 12], "Robot 1,2 m/s (4,3 km/h) gidiyor. Bu hızdaki taşıma Blickle'ye sorulacak.", ("yan teker",)),
    # ---- lifting
    P("pompa", "Kaldırma", "Hidrolik ünite: Bucher YBZ5-E1.0W9T2", "Çatalları kaldıran yağı basar. Pompa, motor, yağ deposu ve iniş vanası tek parça.", ["48 V, 0,8 kW, 160 bar", "1 litre yağ", "30 saniye çalışır, 270 saniye dinlenir"], (866, 1002), "B", "https://www.bucherhydraulics.com/datacat/files/Produkte/Hydroaggregate/KompaktaggregateWuxi/images/PalletTruck/PalletTruckUnit1-808-P-000105-en.pdf",
      short="Hidrolik ünite", view=[60, 40], open_="Rölesinin bobin voltajı ve akım eğrisi belgede yok, sorulacak. Yağ doldurmak için üstündeki kontaktör rafı sökülüyor."),
    P("silindir", "Kaldırma", "Kaldırma silindiri: 50 mm, 115 mm strok, özel yapım", "Çatalları kaldırır.", ["En çok 160 bar", "Kapalı boyu 190 mm"], (250, 700), "T", "", 1, (), "", [-160, 25], "Bu kısalıkta hazır ürün bulunamadı. Silindir ustasından ölçülü teklif alınacak.", ("kaldırma silindiri", "kaldırma mili")),
    P("kopma", "Kaldırma", "Hortum kopma vanası: Hydac RBE-R1/4-X-25", "Hortum koparsa yağı keser, yük düşmez.", ["G1/4, silindirin içinde"], (25, 70), "T", "https://www.hydac.com/shop/en/710025", view=[-160, 15], open_="Kapanma debisi ayarı Hydac'tan istenecek."),
    P("hortum", "Kaldırma", "Hidrolik hortum 2SN DN6 ve 10 mm çelik boru", "Yağı pompadan silindire taşır.", ["Hortum 315 bar"], (90, 130), "B", "https://landefeld.com/artikel/en/2-sn-6-dko-dko-8-l-m-14x15-1-m/2SN6-8L-1000", view=[60, 40]),
    P("basınç", "Kaldırma", "Basınç sensörü: WIKA A-10, 250 bar", "Yağ basıncından yükün ağırlığını anlar. Fazla yükü kaldırmaz.", ["4-20 mA, G1/4, M12 fiş"], (154, 282), "S", "https://docs.rs-online.com/bd2d/A700000009555390.pdf", view=[60, 40]),
    P("çizgi", "Kaldırma", "Kaldırma yüksekliği: Micro-Epsilon WPS-150-MK30-P25", "Çatalların kaç milimetre kalktığını telle ölçer.", ["150 mm tel boyu"], (150, 350), "T", "https://www.micro-epsilon.com/download/products/cat--wireSENSOR--en.pdf", view=[-160, 20]),
    P("yük tekeri", "Kaldırma", "Yük tekeri: Blickle HTH 80x70/20-70K", "Çatal uçlarında yükün çoğunu taşır.", ["630 kg/teker, 4 km/h", "80 x 70 mm"], (25.44, 25.44), "S", "https://www.blickle.com/product/HTH-80x70-20-70K-269670", 4, (), "Yük tekeri", [-150, 15], "", ("yük tekeri", "teker aksı", "teker ara halkası", "teker yan sacı")),
    P("makara", "Kaldırma", "Kızak makarası: INA NATR15-PP", "Kızak rayda bunlarla aşağı yukarı kayar.", ["35 mm"], (53, 60), "B", "https://acorn-ind.co.uk/p/kr35-pp-a-ina", 2, (), "", [-160, 25], "", ("kızak makarası",)),
    P("burç", "Kaldırma", "Burçlar: GGB DP4 ve SKF PCM", "Pimlerin döndüğü yağsız yataklar.", ["Çekme çubuğunda GGB DP4: dönerken 140 N/mm² taşır, bizde en çok 129", "Kollarda SKF PCM: dönerken 80 N/mm², bizde en çok 48"], (40, 55), "S", "https://acorn-ind.co.uk/p/pcm161825e-skf", 1, (), "", None, "Çekme çubuğundaki burç sınıra yakın. Ömrü GGB ile doğrulanacak.", ("çubuk burcu", "kol burcu", "makara burcu", "tahrik kolu burcu")),
    P("baskı", "Hareket", "Baskı silindiri: norelem 04624-70, yay ile", "Yük kalkınca tahrik tekerini yere bastırır, teker kaymaz.", ["Aynı hidrolik hattan beslenir"], (75, 110), "B", "https://www.norelem.de/", 2, (), "", [-60, 40], "Ölçü tablosu okunamadı. Yaylar özel sarılacak.", ("baskı silindiri", "baskı yayı", "yay göbeği", "yay üstü")),
    # ---- power
    P("akü", "Güç", "Akü: ROYPOW S51105L-B", "Robotun bütün enerjisi.", ["51,2 V, 105 Ah, 5,37 kWh LiFePO4", "50 kg, IP65", "Sürekli 100 A verir, biz en çok 49 A çekiyoruz"], (2034, 2810), "B", "https://www.supercharge.com.au/wp-content/uploads/2026/05/S51105L-B-Datasheet-2026.pdf", short="Akü", view=[-50, 50], open_="Voltaj aralığı, veri hattı ve kutup fişinin markası belgede yok. Kendi şarj cihazını istiyor, başka cihaz için yazılı onay gerekli."),
    P("ed125", "Güç", "Akü şalteri: Albright ED125, A ve B seçenekli", "Üst kapaktaki kırmızı düğme. Basınca akü tamamen ayrılır, şarj ucu da kapanır.", ["125 A, 96 V", "A: yardımcı kontak, B: mıknatıslı ark söndürme"], (70, 140), "T", "https://albright.nt-rt.ru/images/manuals/ED125.pdf", short="Akü şalteri", view=[-40, 50], open_="Günlük aç kapa için değil, acil ve bakım için."),
    P("f1", "Güç", "Ana sigorta: Eaton NH000 63 A", "Kabloda kısa devre olursa akım yolunu keser.", ["63 A gG, bıçaklı sigorta"], (30, 60), "T", view=[-70, 40], open_="DC gerilim değeri belgede yok, Eaton'a sorulacak."),
    P("f2", "Güç", "Yürüme sigortası: Eaton NH000 50 A", "Yürüme sürücüsünün hattını korur.", ["50 A gG"], (30, 60), "T", view=[-60, 50]),
    P("f3", "Güç", "48 V sigortaları: 10x38, 30 A ve 2 x 10 A", "Pompa, yön sürücüsü ve 24 V çeviricinin hatlarını korur.", ["1000 V DC"], (40, 80), "T", view=[-70, 40], open_="30 A sigorta 30 A yuvada sınırda. Isınma prototipte ölçülecek."),
    P("k1", "Güç", "K1 ve K2 kontaktörü: Schaltbau C310S/150 24I-V1", "Tehlikede yürümenin elektriğini keser. İki tane arka arkaya, biri yapışsa öbürü keser.", ["150 A, 60 V DC", "Yapışırsa bunu bildiren ayna kontağı var"], (120, 250), "T", "https://cdn.shopify.com/s/files/1/0062/6088/3544/files/C310_Brochure.pdf", 2, ("k1", "k2"), "K1, K2", [60, 45]),
    P("k3", "Güç", "K3 ve K4 kontaktörü: Altran ALEV100", "K3 pompayı, K4 şarj ucunu açar. K4 sayesinde dışarıdaki şarj uçları gerilimsiz durur.", ["100 A, 24 V bobin"], (44, 80), "B", "https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7158/ALEV100_DataSheet_05-Feb-2025.pdf", 2, ("k3", "k4"), "", [40, 50], "K4 çift yönlü (N) türü seçilecek."),
    P("ddr240", "Güç", "48/24 V çevirici: Mean Well DDR-240C-24", "Aküden 24 V üretir. Bilgisayar, sensörler ve güvenlik bununla çalışır.", ["240 W, 33,6-67,2 V giriş"], (88, 104), "S", MW + "DDR-240/DDR-240-SPEC.PDF", short="24 V", view=[-30, 40]),
    P("f24", "Güç", "24 V sigortalı klemensler, 8 yol", "Her 24 V hattını ayrı korur.", ["2 ve 4 A, gecikmeli (T) tip"], (60, 100), "T", view=[-30, 40]),
    P("ddr15", "Güç", "5 V çevirici: Mean Well DDR-15G-5", "Çatal ucu sensörleri ve dönüş ölçer için 5 V.", ["3 A"], (20, 35), "T", MW + "DDR-15/DDR-15-SPEC.PDF", view=[80, 50]),
    P("bara", "Güç", "Bakır baralar ve lama", "Artı ve eksi hatların toplandığı yer.", ["20 x 3 mm bakır"], (30, 60), "T", "", 1, ("bara+", "bara-"), "", [-80, 35]),
    P("robopad", "Güç", "Şarj kontakları: Roboteq RoboPads RPC90100", "Robot geri geri yanaşınca duvardaki uçlara değer ve kendi şarj olur.", ["75 A sürekli", "4,5 saatte dolar (hesap)"], (100, 200), "B", "https://www.bipom.com/documents/roboteq/robopads_datasheet.pdf", short="Şarj", view=[20, 20], open_="Belge 2020 yılından, hâlâ satıldığı doğrulanacak."),
    # ---- safety
    P("tarayıcı", "Güvenlik", "Güvenlik tarayıcısı: SICK nanoScan3 Pro I/O", "Çevredeki insanı görür. Biri yaklaşınca robot yavaşlar, çok yaklaşınca durur. Harita için de aynı veriyi kullanır.", ["275 derece, 3 m koruma alanı", "PL d güvenlik sensörü", "İkisi önde, biri arkada"], (3000, 3000), "S", SICK + "0/80/980/dataSheet_NANS3-CAAZ30AN1_1100334_en.pdf", 3, ("tarayıcı1", "tarayıcı2", "tarayıcı3"), "Tarayıcı", [-130, 20], "Fişi ayrı satılıyor: NANSX-AAACAEZZ1."),
    P("tarayıcı fişi", "Güvenlik", "Tarayıcı fişi: SICK NANSX-AAACAEZZ1", "Tarayıcının güç ve ağ kablolu fişi.", ["M12 17 uç ve M12 4 uç"], (100, 200), "T", "", 3, ()),
    P("flexi", "Güvenlik", "Güvenlik kontrolcüsü: SICK Flexi Soft, 5 modül", "Tarayıcıları, acil stopları ve hızı izler. Tehlikede yürümeyi keser. Bilgisayar çökse bile çalışır.", ["Ana modül CPU130012, hız modülü MOC100010", "3 giriş çıkış modülü XTIO84012", "8 ayrı koruma alanı seçer", "Sistem fişi FX3-MPL000001 dahil"], (2680, 3193), "S", SICK + "5/45/645/dataSheet_FX3-CPU130012_1050616_en.pdf", 1, ("cpu", "moc", "xtio1", "xtio2", "xtio3"), "Güvenlik", [-35, 35],
      "Üretici üstte 50 mm boşluk istiyor, bizde yaklaşık 30 mm var. Isınma prototipte ölçülecek ya da SICK'ten onay alınacak."),
    P("rly3", "Güvenlik", "Emniyet rölesi: SICK RLY3-OSSD400", "Güvenlik kontrolcüsünün komutuyla K1'i, K2'yi, freni ve iniş vanasını ayrı ayrı keser.", ["4 zorlamalı kontak ve geri bildirim", "28 mm geniş, 24 V"], (150, 280), "T", "https://cdn.sick.com/media/docs/0/20/020/operating_instructions_rely_ossd4_en_im0087020.pdf", view=[80, 50]),
    P("stop", "Güvenlik", "Acil stop: Schneider XB4BS8444", "Basınca robot durur, fren kapanır.", ["İki yanda birer tane", "2 kontak, IP66"], (31, 50), "B", "https://media.distrelec.com/Web/Downloads/_t/ds/XB4BS8444_eng_tds.pdf", 2, ("stop sol", "stop sağ"), "Acil stop", [-60, 25]),
    P("reset", "Güvenlik", "Yeniden başlatma düğmesi: Schneider XB4, mavi", "Acil stoptan sonra robotu elle yeniden başlatır.", ["22 mm"], (20, 35), "T", view=[20, 30], open_="Bu düğmenin belgesi okunmadı."),
    P("buzzer", "Güvenlik", "Sesli uyarı: WERMA 450.100.55", "Geri giderken ve durmadan önce ses ve ışık verir.", ["80 dB, IP65"], (50, 80), "B", "https://cdn.automationdirect.com/static/specs/cutsheet/45010055_cutsheet.pdf", view=[20, 30]),
    # ---- computer
    P("bilgisayar", "Beyin ve ağ", "Bilgisayar: Seeed reComputer Robotics J4012", "Yolu bulur, paleti kamerayla tanır, görevi yürütür.", ["NVIDIA Jetson Orin NX 16 GB", "İki ayrı CAN hattı", "19-54 V giriş, biz 24 V veriyoruz"], (1498, 1498), "S", "https://files.seeedstudio.com/Bazaar/product_pdf/114110310.pdf", short="Bilgisayar", view=[-100, 45]),
    P("tsw100", "Beyin ve ağ", "Ağ anahtarı: Teltonika TSW100", "Tarayıcıları ve modülleri ağa bağlar.", ["5 port, 7-57 V"], (70, 110), "T", "https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8870/tsw100.pdf", view=[60, 40]),
    P("rutx10", "Beyin ve ağ", "Kablosuz yönlendirici: Teltonika RUTX10", "Robotu fabrikanın kablosuz ağına bağlar.", ["Wi-Fi 5, 4 port, 9-50 V"], (217, 217), "S", "https://docs.rs-online.com/b380/A700000015751302.pdf", short="Wi-Fi", view=[60, 45], open_="Antenler sac gövdenin içinde, plastik kapağın altında. Çekim prototipte ölçülecek."),
    P("e1242", "Beyin ve ağ", "Giriş çıkış modülü: Moxa ioLogik E1242", "Basınç ve yükseklik sensörünü okur.", ["4 analog giriş, ağdan bağlı"], (402, 402), "S", "https://www.moxa.com/getmedia/7869edb4-38fb-4682-b809-909d1eb31e84/moxa-iologik-e1200-series-datasheet-v2.5.pdf", view=[80, 50]),
    P("e1214", "Beyin ve ağ", "Röle modülü: Moxa ioLogik E1214", "Işığı, sesi, pompayı ve iniş vanasını açıp kapatır.", ["6 giriş, 6 röle"], (330, 420), "T", "https://www.moxa.com/getmedia/7869edb4-38fb-4682-b809-909d1eb31e84/moxa-iologik-e1200-series-datasheet-v2.5.pdf", view=[80, 50]),
    P("dra1", "Beyin ve ağ", "Yarı iletken röle: Sensata DRA1-CMXE100D6", "Hidrolik ünitenin 48 V'luk iniş vanasını ve pompa rölesini sürer.", ["100 V DC, 6 A", "24 V ile açılır"], (25, 50), "T", "https://www.farnell.com/datasheets/2612574.pdf", 2, ("dra1a", "dra1b"), "", [80, 50]),
    # ---- sensing
    P("kamera", "Algılama", "Derinlik kamerası: Orbbec Gemini 335L", "Öndeki paletin yerini ve açısını ölçer. Arkadaki geri yanaşırken bakar.", ["0,17-20 m, IP65", "Biri çatalların arasında, biri arkada"], (336, 336), "S", "https://store.orbbec.com/products/gemini-335l", 2, ("palet kamerası", "arka kamera"), "Palet kamerası", [-165, 20], "Robot paletin altındayken ön kameranın görüşü kapalı."),
    P("uç", "Algılama", "Çatal ucu sensörü: Pololu 3417 ve Adafruit 5724", "Çatalların ucunda, paletin içindeki yolu görür.", ["ST VL53L5CX, 8 x 8 nokta, 4 m", "Uçta CAN'a çevrilir, 2 m kablo sorunsuz"], (42, 45), "S", "https://www.pololu.com/product/3417", 2, ("uç sol", "uç sağ"), "Uç sensörü", [-160, 25], "Elektronik kart, su geçirmez hazır ürün değil. Kutusu ve yazılımı bize ait. Güvenlik sensörü sayılmaz."),
    P("jiro", "Algılama", "Dönüş ölçer: LP-Research LPMS-CANAL3", "Robotun ne kadar döndüğünü hisseder. Tarayıcıyla birlikte konumu tutar.", ["CAN, 500 Hz, IP67"], (374, 374), "S", "https://lp-research.atlassian.net/wiki/download/attachments/1941635073/20220309LpmsCANAL3FlyerEn.pdf?api=v2", view=[-20, 40]),
    # ---- small parts
    P("x9", "Küçük parçalar", "X8 ve X9 klemensi: WAGO 2002-1401 (18) ve 2002-1407 (1)", "24 V, 5 V, eksi, CAN ve fren hattını dağıtır. Yeşil sarı olanı gövdeye bağlar. Her klemense dört tel girer.", ["0,25-4 mm², 5,2 mm geniş", "35 mm taşıma rayı"], (50, 90), "T", "https://wago.com/2002-1401", 1, ("x8", "x9", "ray35")),
    P("kapak fişi", "Küçük parçalar", "Üst kapak fişi: D-Sub 25, sıkma uçlu", "Üst kapak sökülürken bütün düğmeler tek fişle ayrılır.", ["Standart fiş, 14 ucu kullanılıyor, en çok 0,5 mm² tel", "Ortak teller üç WAGO 221 ek klemensle birleşir", "Dış kapağı bizim, basılacak"], (30, 70), "T", view=[-20, 40]),
    P("ışık", "Küçük parçalar", "LED şerit 24 V", "Çevredeki ışık çizgisi. Robotun ne yaptığını renkle gösterir.", ["IP65"], (42, 60), "B", "", 1, (), "", None, "Renkli türü seçilecek.", ("ışık çizgisi", "arka lamba", "kızak ışığı")),
    P("kablolar", "Küçük parçalar", "Kablolar, fişler, pabuçlar", "Bütün bağlantılar.", ["Her kablonun boyu listede"], (350, 700), "T"),
    P("cıvata", "Küçük parçalar", "Cıvata, somun, pul", "Parçaları birleştirir.", ["8.8, 10.9 ve paslanmaz"], (60, 120), "T", "", 1, (), "", None, "", ("cıvata",)),
]
STATION = [P("npb", "İstasyon", "Şarj cihazı: Mean Well NPB-1700-48", "Duvarda durur, robotu şarj eder.", ["25 A, 58,4 V"], (345, 345), "S", MW + "NPB-1700/NPB-1700-SPEC.PDF", open_="ROYPOW'un yazılı onayı gerekli."),
           P("rpb", "İstasyon", "Duvar kontağı: Roboteq RPB90100", "Robotun yanaştığı bakır uçlar.", ["100 A"], (104, 200), "S", "https://www.bipom.com/documents/roboteq/robopads_datasheet.pdf")]
PRODUCT_OF = {u: p["id"] for p in ALL for u in p["units"]}
TOUR = "tarayıcı kamera uç bilgisayar flexi stop akü ed125 k1 ddr240 tahrik fd144 fd124 teker pompa silindir yük tekeri basınç çizgi jiro rutx10 tsw100 e1242 e1214 robopad f1 f3 k3 ebx3 dbv50 ahm36 buzzer".split()
TOUR = [t for t in " ".join(TOUR).replace("yük tekeri", "yük_tekeri").split()]


def product(part):
    """Which bought product a drawn part belongs to, or None for our own parts."""
    u = part.get("u")
    if u:
        return PRODUCT_OF.get(u, u)
    for p in ALL:
        if any(part["n"].startswith(n) for n in p["names"]):
            return p["id"]
    return None


def write():
    order = {t.replace("_", " "): i for i, t in enumerate(TOUR)}
    out = []
    for p in sorted(ALL, key=lambda p: order.get(p["id"], 99)):
        q = {k: p[k] for k in ("id", "grup", "ad", "gorev", "ozellik", "adet", "url")}
        for k in ("kisa", "bak", "acik"):
            if p[k]:
                q[k] = p[k]
        q["sun"] = 1 if p["id"] in order else 0
        out.append(q)
    (HERE / "data/urunler.json").write_text("[\n" + ",\n".join(json.dumps(q, ensure_ascii=False) for q in out) + "\n]\n")
    return out


if __name__ == "__main__":
    print(len(write()), "ürün,", sum(p["adet"] for p in ALL), "adet")
