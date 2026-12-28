<h1 align="center">SSLift</h1>
<p align="center"><b>Yerdeki paletin altına girip kaldıran otonom taşıma robotu.</b><br>Saydam Robotics · <a href="README.en.md">English</a></p>

<p align="center"><img src="docs/kosu.webp" width="760" alt="SSLift paleti buluyor, altına giriyor, kaldırıyor, dönüşlü bir yoldan götürüp sarı çerçeveye bırakıyor"></p>
<p align="center">Simülasyondaki gerçek bir koşunun kaydı: 1.320 kg yük, 70 saniyelik iş, hızlandırılmış.</p>

> **Bu bir tasarım ve simülasyon çalışmasıdır. Fiziksel robot henüz yapılmadı.** Bütün değerler hesap, simülasyon ya da üretici veri sayfasıdır.

## Robot

| Ölçü | Taşıma hedefi | Çatal | Kaldırma | En yüksek hız | Batarya |
|---|---|---|---|---|---|
| 2050 × 800 × 322 mm, 364 kg | 1.500 kg, palet dahil | 160 mm geniş, inikken 85 mm | 115 mm, 4,4 saniye | 1,2 m/s | 51,2 V 105 Ah, yaklaşık 12 saat |

Robot tek alçak gövde ve iki yassı çataldan oluşur. Çatallar EPAL paletin 100 mm'lik boşluğuna girer. Yük tekerleri çatalın ucundadır, kaldırırken aynı anda aşağı iner.

| ![Önden](robot/SSLift-on.png) | ![Paletle](robot/SSLift-paletli.png) |
|---|---|
| ![Arkadan](robot/SSLift-arka.png) | ![İçi](robot/SSLift-ic.png) |

## Simülasyon sonuçları

Her işte paletin yeri, yük, ağırlık merkezi, zemin ve kamera hatası rastgele seçildi. Robot paleti kendi kamerasıyla buldu.

| Deneme | Sonuç |
|---|---|
| Paleti bul, al, götür, bırak | 100 / 100 başarılı |
| Aynı iş, kötü kamera, kaygan ve daha eğimli zemin | 40 / 40 başarılı |
| Girerken palete ya da komşu palete değme | hiç yok |
| Bırakma hatası | ortalama 11 mm, en çok 29 mm (zor işte 39 mm) |
| Yanlış sipariş (palet yok, dönük, koli var, yanlış yerde) | 24 / 24 işte dokunmadan vazgeçti |
| Yolda duran ya da yandan giren insan | 72 denemede hiç değmedi |
| Durmadan robota yürüyen insan | 36 denemenin 33'ünde değdi, robot en çok 0,18 m/s hızdaydı |

## Dayanım

![Gerilme dağılımı](robot/SSLift-dayanim.png)

Çatal, kızak, kaldırma kolu ve çekme çubuğu katı model olarak çözüldü. Çatal ve kızakta en yüksek gerilme 310 MPa, çeliğin sınırı 355 MPa. Bu analiz ilk tasarımdaki iki zayıf yeri buldu ve ikisi de düzeltildi. Ayrıntılar [sonuç raporunda](robot/faz5.md).

## Açık kalanlar

- Palet yüklüyken çatal tarafını güvenlik tarayıcısı görmez. Çatal ucundaki mesafe sensörü güvenlik sensörü değildir. O yöne en çok 0,3 m/s ile gider.
- ISO 3691-4 ve ISO 13849-1 metinleri henüz okunmadı. Güvenlik düzeyi hesaplanmadı, belgelendirme yok.
- Tahrik motorunun kısa süreli kuvveti üreticiyle doğrulanacak. Birkaç küçük parçanın ürünü seçilmedi.
- Uzun kenardan ve alt tahtası çatalın önünü kesen paletlere giremez.

Tam liste [sonuç raporunun](robot/faz5.md) sonunda.

## 3B modeli aç

Robotu döndürebilir, kapaklarını açabilir ve simülasyondaki koşuyu izleyebilirsin:

```bash
git clone https://github.com/salih12s/SSLift.git
cd SSLift/robot
python3 -m http.server 8000
```

Sonra tarayıcıda `http://localhost:8000` adresini aç. Sayfa three.js kütüphanesini internetten alır.

## Yeniden hesapla

Python 3.12 ile denendi.

```bash
pip install -r requirements.txt
python3 robot/model.py                  # parçalar, ağırlık, 3B model
python3 robot/model.py clash            # parça çakışması, dört kaldırma yüksekliğinde
python3 robot/hesap.py                  # denge, tahrik, kaldırma, dayanım, yağ, akü
python3 robot/elektrik.py               # ürünler, sigortalar, kablolar, şema
python3 robot/sim/gorev.py 1056 kayit   # tek iş, 3B sayfa için kaydeder
python3 robot/sim/toplu.py 1000 1100    # 100 iş
python3 robot/kati.py parca             # katı model: sonra ag, sonra coz (Gmsh ve pypardiso ister)
```

| Dosya | İçerik |
|---|---|
| `robot/spec.py` | bütün ölçüler, kaynaklı değerler ve varsayımlar ayrı işaretli |
| `robot/model.py` | robotun 148 parçası |
| `robot/hesap.py`, `robot/kati.py` | mühendislik hesabı ve katı model |
| `robot/data/elektrik.md` | ürün listesi, akımlar, duruş yolları |
| `robot/sim/` | fizik, kamera, tarayıcı, görev yazılımı ve testler |
| `robot/data/` | ham sonuçlar |

Ürün adları üreticilerine aittir. Yazı tipi Manrope, [SIL Open Font License](robot/font/OFL.txt) ile gelir.
