<h1 align="center">SSLift</h1>
<p align="center"><b>Yerdeki paletin altına girip kaldıran otonom taşıma robotu.</b><br>Saydam Robotics · <a href="README.en.md">English</a></p>

<p align="center"><a href="docs/SSLift-film.mp4"><img src="docs/film.webp" width="860" alt="SSLift fabrikada paletle ilerliyor, bilgisayar çizimi"></a></p>
<p align="center"><b><a href="docs/SSLift-film.mp4">Fabrika filmini izle</a></b> (85 saniye). Robotun yolu simülasyon kaydıdır, fabrika bilgisayarda çizildi.</p>

<p align="center"><img src="docs/kosu.webp" width="760" alt="SSLift paleti buluyor, altına giriyor, kaldırıyor, dönüşlü bir yoldan götürüp sarı çerçeveye bırakıyor"></p>
<p align="center">Simülasyondaki bir koşunun kaydı: 1.320 kg yük, hızlandırılmış.</p>

> **Bu bir tasarım ve simülasyon çalışmasıdır. Fiziksel robot henüz yapılmadı.** Bütün değerler hesap, simülasyon ya da üretici veri sayfasıdır.

## Robot

| Ölçü | Taşıma hedefi | Çatal | Kaldırma | En yüksek hız | Batarya |
|---|---|---|---|---|---|
| 2050 × 800 × 322 mm (düğmelerle 2055 × 837 × 323), 368 kg | 1.500 kg, palet dahil | 160 mm geniş, inikken 85 mm | 115 mm, 4,4 saniye | 1,2 m/s | 51,2 V 105 Ah, yaklaşık 12 saat |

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
| Bırakma hatası | ortalama 11 mm, en çok 28 mm (zor işte 37 mm) |
| Yanlış sipariş (palet yok, dönük, koli var, yanlış yerde) | 24 / 24 işte dokunmadan vazgeçti |
| Yolda duran ya da yandan giren insan | 72 denemede hiç değmedi |
| Durmadan robota yürüyen insan | 36 denemenin hepsinde robota değdi, robot o anda en çok 0,5 m/s hızdaydı |

## İçindekiler gerçek ürünler

Robotun içinde 51 farklı ürün var. Ölçüleri ve soketleri üretici belgelerinden çizildi, birbirine uyumları kontrol edildi.

| İş | Sonuç |
|---|---|
| Kablo ve hortum | 114 kablo (238 tel) ve yağ hattı, toplam 68 m, hepsinin yolu modelde |
| Tellerin iki ucu | her telin girdiği uç, rengi ve kalınlığı belli; gerilim, tel kalınlığı ve sigorta kağıt üstünde denetlendi. 7 kabloda üreticiye sorulacak nokta var |
| Montaj | 26 adım, 190 cıvatanın hepsine anahtar yetişiyor |
| Yük taşıyan cıvatalı bağlantı | 9 bağlantı, hepsi istenen payı geçti |

| ![Her kablonun iki ucu](robot/SSLift-kablo.jpg) | ![Montaj adımları](robot/SSLift-montaj.jpg) |
|---|---|
| Her kablonun iki ucu | Montaj, gelen parçaların adıyla |

Listeler: [ürünler ve elektrik](robot/data/elektrik.md), [kablo rehberi](robot/data/kablo-rehberi.md), [montaj ve bulunan hatalar](robot/faz6.md).

## Dayanım

![Gerilme dağılımı](robot/SSLift-dayanim.png)

Çatal, kızak, kaldırma kolu ve çekme çubuğu katı model olarak çözüldü. Çatal ve kızakta en yüksek gerilme 282 MPa, çeliğin sınırı 355 MPa. Bu analiz ilk tasarımdaki iki zayıf yeri buldu ve ikisi de düzeltildi. Ayrıntılar [simülasyon raporunda](robot/faz5.md) ve [parça ve montaj raporunda](robot/faz6.md).

## Açık kalanlar

- Palet yüklüyken çatal tarafını güvenlik tarayıcısı görmez. Çatal ucundaki mesafe sensörü güvenlik sensörü değildir. O yöne en çok 0,3 m/s ile gider.
- ISO 3691-4 ve ISO 13849-1 metinleri henüz okunmadı. Güvenlik düzeyi hesaplanmadı, belgelendirme yok.
- Elektrik bağlantısı yalnız kağıt üstünde denetlendi. İncelemede bulunan noktalar çizimde çözüldü. 4 nokta üreticiye, masada denemeye ve güvenlik uzmanına kaldı. Liste [elektrik raporunda](robot/data/elektrik.md).
- Tahrik motorunun kısa süreli kuvveti ve sürücüyle uyumu üreticilerle doğrulanacak.
- Birkaç kablonun dönüşü hâlâ dar, güvenlik kontrolcüsünün üstünde 50 mm yerine yaklaşık 30 mm boşluk var.
- Uzun kenardan ve alt tahtası çatalın önünü kesen paletlere giremez.

Tam liste [son raporun](robot/faz6.md) sonunda.

## 3B modeli aç

Robotu döndürebilir, kapaklarını açabilir, ürünleri, her kablonun nereye takıldığını ve montajı adım adım gezebilir, simülasyondaki koşuyu izleyebilirsin:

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
python3 robot/cakisma.py                # parça ve kablo çakışması, kaldırma ve direksiyon boyunca
python3 robot/baglanti.py               # her telin iki ucu ve uyumluluğu
python3 robot/civata.py                 # cıvata hesabı
python3 robot/montaj.py                 # montaj sırası, parça yolu ve anahtar yeri
python3 robot/hesap.py                  # denge, tahrik, kaldırma, dayanım, yağ, akü
python3 robot/elektrik.py               # ürünler, sigortalar, kablolar, şema
python3 robot/sim/gorev.py 1056 kayit   # tek iş, 3B sayfa için kaydeder
python3 robot/sim/toplu.py 1000 1100    # 100 iş
python3 robot/kati.py parca             # katı model: sonra ag, sonra coz (Gmsh ve pypardiso ister)
```

| Dosya | İçerik |
|---|---|
| `robot/spec.py` | bütün ölçüler, kaynaklı değerler ve varsayımlar ayrı işaretli |
| `robot/model.py` | robotun çizimi |
| `robot/urunler.py`, `robot/cihaz.py` | ürünler ve çizimleri |
| `robot/kablo.py`, `robot/yol.py`, `robot/yumusat.py` | kabloların yolu ve bükülmesi |
| `robot/baglanti.py` | her telin iki ucu ve uyumluluk denetimi |
| `robot/hesap.py`, `robot/kati.py` | mühendislik hesabı ve katı model |
| `robot/data/elektrik.md` | ürün listesi, akımlar, duruş yolları |
| `robot/sim/` | fizik, kamera, tarayıcı, görev yazılımı ve testler |
| `robot/data/` | ham sonuçlar |

Ürün adları üreticilerine aittir. Yazı tipi Manrope, [SIL Open Font License](robot/font/OFL.txt) ile gelir.
