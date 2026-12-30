# SSLift: simülasyon ve katı model sonuçları

28.12.2026. Buradaki her şey hesap ya da simülasyondur. Robot üretilmedi, hiçbir parça denenmedi.

## Simülasyon ne yapıyor?

Fizik motoru MuJoCo. Robot, sipariş edilen yere yakın bir noktadan başlar. Paletin tam yeri ona verilmez: ±15 cm ve ±5° şaşık durur. Robot paleti derinlik kamerasıyla bulur, önüne gelir, altına girer, kaldırır, 3 m düz, 90° dönüş ve 2,7 m düz gider, geri geri yanaşıp paleti bırakır ve altından çıkar.

Her işte rastgele seçilenler: paletin yeri ve ölçü sapması, yük (100 ile 1.450 kg arası), ağırlık merkezi, yük boyu, zemin sürtünmesi ve eğimi, komşu paletler, kamera hatası, teker aşınması, direksiyon sıfırı, jiroskop kayması.

## Sonuçlar

| Deneme | Sonuç |
|---|---|
| Rastgele iş | 100 / 100 başarılı |
| Zor iş: hatası iki kat kamera, 2,5 kat gürültü, sürtünme 0,35 ile 0,5, iki kat eğim | 40 / 40 başarılı |
| Paletin altına girerken palete ya da komşuya değme | 140 işte hiç yok |
| Çatalla palet arasında kalan en az yan boşluk | 20,8 mm, zor işte 13,7 mm |
| Bırakma yerinin hatası | ortalama 11 mm, en çok 29 mm; zor işte en çok 39 mm |
| Bir işin süresi | ortalama 67 s |
| Yanlış sipariş: palet yok, palet 90° dönük, yerinde koli var, palet 0,9 m yanda | 24 / 24 işte hiçbir şeye değmeden vazgeçti |
| İnsan yolda duruyor ya da yandan giriyor | 72 denemede hiç değmedi, en az boşluk 354 mm |
| İnsan 1,6 m/s ile durmadan robota yürüyor | 36 denemenin 33'ünde değme oldu, robotun hızı en çok 0,18 m/s (30.12.2026'da düzeltildi: 36'nın hepsi, en çok 0,5 m/s, bkz. faz6.md) |

Başarılı sayılması için: palet hedefe her yönde 50 mm'den yakın, çatalda 20 mm'den az kaymış, komşuya değmemiş olmalı.

Robot işlerin üçte ikisinde bir kez geri çıkıp yeniden hizalandı. Bu normal davranış, süreye dahil.

## Yolda bulunan ve düzeltilen hatalar

- **Ağır palet eğri bırakılıyordu** (ilk sürümde 100 işin 1'i, zor 40 işin 6'sı). Tekerler dar dönüşte sürtündüğü için robot açısını 2,5°'ye kadar yanlış sanıyordu. Jiroskop ve indirmeden önce yer kontrolü eklendi.
- **Yüklüyken çatal tarafındaki insan görülmüyordu.** Çatal uçlarına mesafe sensörü kondu ve o yönde hız 0,3 m/s ile sınırlandı.
- **Çekme çubuğunun pimi zayıftı.** Elle hesap yalnız kesmeye bakmıştı. Katı model pim kökünde 1.298 MPa gösterdi, çelik 700 MPa dayanır. Kol 23 mm'den 30 mm'ye uzadı, pim artık iki yandan tutuluyor.
- **Çatalın kızağa bağlandığı yer zayıftı** (691 MPa, sınır 355). İç kaburgalar ve kalın bir kök kirişi eklendi, şimdi 310 MPa.
- **Yük yana kaçınca kızağı yana tutan parça yoktu.** Makaraların ucuna kayma pabucu kondu (her biri 8,4 kN'a kadar).

## Dayanım

Çatal, kızak, kaldırma kolu ve çekme çubuğu katı model olarak çözüldü (`kati.py`, on düğümlü dört yüzlüler, 465 bin düğüme kadar). Yük 1.500 kg, 50 mm yanda, darbe payı 1,25, üç ayrı yük dağılımı ve iki kaldırma yüksekliği.

| Parça | En yüksek gerilme | Çeliğin sınırı | Yorulma payı |
|---|---|---|---|
| Çatal ve kızak | 310 MPa | 355 MPa | 1,13 (dikiş), 1,49 (kesim kenarı) |
| Kaldırma kolu | 509 MPa | 700 MPa | 1,29 |
| Çekme çubuğu | 488 MPa | 700 MPa | 1,34 |

- Yüksek değerler yalnız deliklerin ve köşelerin kenarında, birkaç milimetrelik yerde.
- Yorulma için 5 yıl, 400.000 kaldırma ve karışık palet ağırlığı varsayıldı. İstenen pay 1,1.
- Ağ inceltilince kol 445'ten 509'a, çubuk 478'den 488'e, çatal deliği 299'dan 310'a çıktı. Tabloda ince ağın değerleri var. Kol değeri daha ince ağda biraz daha artabilir.
- Çatalın ucu tam yükte kızağa göre yaklaşık 8 mm esner.

![Gerilme](SSLift-dayanim.png)

## Sadeleştirilenler

- Simülasyonda çatal düz kutudur, esnemez. Kaldırma kolu yüksekliğe bağlı bir açıyla hareket eder.
- Yük palete sabittir, koliler ayrı ayrı kaymaz.
- Robotun haritadaki yeri 10 mm gürültülü kabul edildi. Gerçek konum bulma yazılımı (SLAM) yok.
- Kaynaklar katı modelde kaynamış tek parça gibidir. Dikişin kendisi çizilmedi.
- İnsan, düz yürüyen bir silindir gibi denendi.

## Açık kalanlar

1. Palet yüklüyken çatal tarafını güvenlik tarayıcısı görmez. Uçtaki mesafe sensörü güvenlik sensörü değildir ve ürünü seçilmedi.
2. Durmadan robota yürüyen insana robot yavaşlamış da olsa değiyor.
3. Boşken çatalların arasında, gövdenin dibinde 21 cm'lik kör yer var.
4. ISO 3691-4 ve ISO 13849-1 metinleri okunmadı. Güvenlik düzeyi hesaplanmadı, belgelendirme yok.
5. Tahrik motorunun kısa süreli en yüksek kuvveti ve sürücüyle uyumu üreticiye sorulacak.
6. Yan teker (en az 320 kg), mesafe sensörü, jiroskop, basınç ve yükseklik sensörü ürünleri seçilmedi.
7. Pompa gücünün payı dar: ortada 1,12, palet 50 mm yandayken 1,03.
8. Uzun kenardan ve alt tahtası çatalın önünü kesen paletlere giremez.
9. Cıvata bağlantıları, montaj sırası çalışılmadı.
