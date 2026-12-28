# SSLift tek gövde: elektrik (kağıt tasarım)

| Görev | Ürün | Adet | Ölçü mm | Açık nokta |
|---|---|---|---|---|
| Tahrik ve yön | [Honest HW210-SM1000-48-B: 1 kW, 210 mm teker, 700 kg, 6 Nm yaylı fren](https://www.hagvwheel.com/products/hw210-horizontal-drive-wheel.html) | 1 | 277 yüksek, dönme yarıçapı 175 | kısa süreli en yüksek kuvvet yazmıyor, 2,5 kat varsayıldı |
| Hidrolik ünite | [Bucher YBZ5-E1.0W9T2: 48 V, 0,8 kW, 160 bar, 1 l depo, kendi rölesi ve iniş vanası](https://www.bucherhydraulics.com/datacat/files/Produkte/Hydroaggregate/KompaktaggregateWuxi/images/PalletTruck/PalletTruckUnit1-808-P-000105-en.pdf) | 1 | 312 x 86 x 173 | akım eğrisi yok, verim %60 varsayıldı |
| Akü | [ROYPOW S51105L-B: 51,2 V 105 Ah LiFePO4](https://www.supercharge.com.au/wp-content/uploads/2026/05/S51105L-B-Datasheet-2026.pdf) | 1 | 490 x 334 x 235, 50 kg | CAN hattı belgede yazmıyor |
| Yürüme sürücüsü | [Kinco FD144S, CANopen: 30 A, tepe 120 A](https://anaheimautomation.com/media/anaheim/files/manuals/servo/L011797_-_FD144S_Series_Spec_Sheet.pdf) | 1 | 200 x 106 x 37 | HW210 motoruyla uyumu üreticiye sorulacak |
| Yön sürücüsü | [Kinco FD124S, CANopen: 12 A](https://anaheimautomation.com/media/anaheim/files/manuals/servo/L011795_-_FD124S_Series_Spec_Sheet.pdf) | 1 | 141 x 89 x 26 | aynı soru |
| Güvenlik tarayıcısı | [SICK nanoScan3 Pro I/O, 2 ön köşe ve 1 arka köşe](https://www.sick.com/media/pdf/0/80/980/dataSheet_NANS3-CAAZ30AN1_1100334_en.pdf) | 3 | 107 x 118 x 80 | navigasyon için ölçüm verisi vermesi doğrulanacak |
| Güvenlik kontrolcüsü | [SICK Flexi Soft: CPU, hız modülü, 2 giriş çıkış modülü](https://www.sick.com/media/pdf/5/45/645/dataSheet_FX3-CPU130012_1050616_en.pdf) | 1 | 92 x 121 x 97 | - |
| Bilgisayar | [Seeed reComputer Robotics J4012](https://files.seeedstudio.com/Bazaar/product_pdf/114110310.pdf) | 1 | 130 x 120 x 66 | - |
| Palet kamerası | [Orbbec Gemini 335L, kaldırma kızağının önünde](https://store.orbbec.com/products/gemini-335l) | 1 | 124 x 29 x 27 | palet yüklüyken görüşü kapalı |
| 48/24 V çevirici | [Mean Well DDR-240C-24](https://www.meanwell.com/Upload/PDF/DDR-240/DDR-240-SPEC.PDF) | 1 | 40 x 125 x 114 | - |
| Kontaktör K1, K2, K3 | [Altran ALEV100](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7158/ALEV100_DataSheet_05-Feb-2025.pdf) | 3 | 54 x 40 x 53 | yardımcı kontağın türü yazmıyor |
| Acil stop | [Schneider XB4BS8444, iki yanda](https://media.distrelec.com/Web/Downloads/_t/ds/XB4BS8444_eng_tds.pdf) | 2 | 40 x 47 x 82 | - |
| Hortum kopma vanası | [Hydac RBE, silindirin girişinde](https://www.hydac.com/shop/en/710097) | 1 | küçük | ayar değeri istenecek |
| Çatal ucu sensörü | mesafe sensörü, her uçta bir tane, 45° ve 0,55 m görüş | 2 | 88 x 17 x 5 yer | ürün seçilmedi, güvenlik sensörü değil |
| Dönüş ölçer | jiroskop, gövdenin içinde | 1 | küçük | ürün seçilmedi, simülasyonda 0,05 °/s kayma varsayıldı |
| Yük ölçümü ve kaldırma yüksekliği | basınç sensörü ve kızakta mesafe sensörü | 1 | küçük | ürün seçilmedi |

| Hat | En yüksek akım A | Sigorta A | Kablo mm² |
|---|---|---|---|
| ana | 49 | 63 | 16 |
| yürüme | 40 | 50 | 10 |
| pompa | 15 | 30 | 6 |
| yön | 6 | 10 | 2.5 |
| 24 V çevirici | 3 | 10 | 2.5 |

Yürürken kaldırma yapılmaz, bu yüzden ana hatta ikisi toplanmaz.

| Olay | Gören | Sonuç |
|---|---|---|
| Gövde önde giderken önde ya da yanda insan | arka ve ön köşe tarayıcıları | K1 ve K2 bırakır, yaylı fren durdurur |
| Boş giderken çatal tarafında insan | 2 ön köşe tarayıcısı çatalın üstünden bakar | K1 ve K2, hız en çok 1,0 m/s |
| Yüklüyken çatal tarafına gitme | palet görüşü kapatır, yalnız çatal ucundaki mesafe sensörleri var, bunlar güvenlik sensörü değil | hız modülü 0,3 m/s üstüne izin vermez, yalnız palet bırakırken |
| Acil stop | iki yanda birer düğme | K1 ve K2, elle yeniden başlatma |
| Elektrik kesilmesi | - | fren kendiliğinden kapanır, valf yükü tutar |
| Hortum kopması | silindirin içindeki kopma vanası | yük olduğu yerde kalır |
| Fazla yük | basınç sensörü ve emniyet valfi | kaldırmaz, uyarır |

Standart metinleri (ISO 3691-4, ISO 13849-1) okunmadı. Güvenlik düzeyi hesaplanmadı.
