# SSLift kablo rehberi

114 kablo, 238 damar ve 23 kısa köprü teli. Her damarın iki ucu, rengi ve kalınlığı yazıyor.

Kağıt üstünde denetlendi, hiçbir şey bağlanıp denenmedi. Denetim şuna bakıyor: her uç istediği gerilimi alıyor mu, iki ayrı kaynak aynı hatta birleşiyor mu, tel klemense sığıyor mu, sigorta teli koruyor mu, bir uçta ikiden çok tel var mı.

Bir uca iki tel giren 30 yerde ikili yüksük kullanılır. Tabloda bu damarların yanında * var. Bu sayıya cıvataya basılan pabuçlar ve çevirici sigortasının iki telli çıkışı girmiyor, onlar tabloda "ikinci pabuç" ya da "ikinci tel" diye yazıyor.

## Üreticiye sorulacaklar

- CAN, bilgisayardan yön sürücüsüne: Yalnız H ve L gider. Sürücünün CAN eksisi bağlanmaz: 48 V eksisi gevşerse motor akımı bu ince telden bilgisayara geçerdi. Ortak eksi X8 ve X9'dan geliyor, Kinco bu ucu yalnız uzun hatlarda istiyor. Bilgisayarın CAN0 fişindeki uç sırası belgede okunamadı, Seeed'e sorulacak. İçindeki 120 ohm uç direnci anahtarla (SW1) açılır.
- Dönüş ölçer: Belge fişe 5 uçlu diyor ama 8 uç sayıyor. Üreticiye sorulacak.
- Pompa rölesi: Bobin voltajı belgede yok, Bucher'e sorulacak. Bobinin iki ucunda ters diyot var.
- Yürüme motoru: Motorun uç işaretleri belgede yok, Honest'a sorulacak.
- Yürüme kodlayıcısı: Kodlayıcının türü ve fişi belgede yok. 5 V, çift hatlı (RS-422) varsayıldı, Honest'a sorulacak.
- Yön motoru: Motorun uç işaretleri belgede yok, Honest'a sorulacak.
- Yön kodlayıcısı: Kodlayıcının türü ve fişi belgede yok, Honest'a sorulacak.

## 48 V güç

### Akü artı

Akü ile Ana sigorta 63 A arası. Dış çap 9 mm, boy 0,23 m.

| Damar | Akü | Ana sigorta 63 A | mm² |
|---|---|---|---|
| kırmızı | + kutbu | üst uç | 16 |

Denetlendi: hattın gerilimi iki cihaza uygun. Sigortasız tek parça bu, elden geldiğince kısa. Yalıtkan kılıfa girer, sivri kenardan uzak kelepçelenir.

### Şalter girişi

Ana sigorta 63 A ile Akü şalteri arası. Dış çap 9 mm, boy 0,27 m.

| Damar | Ana sigorta 63 A | Akü şalteri | mm² |
|---|---|---|---|
| kırmızı | alt uç | saplama 1 | 16 |

Denetlendi: hattın gerilimi iki cihaza uygun.

### Şalter çıkışı

Akü şalteri ile Artı bara arası. Dış çap 9 mm, boy 0,31 m.

| Damar | Akü şalteri | Artı bara | mm² |
|---|---|---|---|
| kırmızı | saplama 2 | 6 numaralı vida | 16 |

Denetlendi: hattın gerilimi iki cihaza uygun.

### Yürüme hattı K1'e

Artı bara ile K1 kontaktörü arası. Dış çap 9 mm, boy 1,12 m.

| Damar | Artı bara | K1 kontaktörü | mm² |
|---|---|---|---|
| kırmızı | 2 numaralı vida | ana uç 1, M8 | 16 |

Denetlendi: hattın gerilimi iki cihaza uygun.

### Yürüme hattı K2'den

K2 kontaktörü ile Yürüme sigortası 50 A arası. Dış çap 9 mm, boy 1,14 m.

| Damar | K2 kontaktörü | Yürüme sigortası 50 A | mm² |
|---|---|---|---|
| kırmızı | ana uç 2, M8 | alt uç | 16 |

Denetlendi: hattın gerilimi iki cihaza uygun.

### Çevirici sigortasına

Artı bara ile 48 V sigortaları arası. Dış çap 3,6 mm, boy 0,17 m.

| Damar | Artı bara | 48 V sigortaları | mm² |
|---|---|---|---|
| kırmızı | 3 numaralı vida | 3. yuva giriş | 2,5 |

Denetlendi: hattın gerilimi iki cihaza uygun. Klemensin tel aralığı belgede yok: 48 V sigortaları.

### Çevirici artı

48 V sigortaları ile 48/24 V çevirici arası. Dış çap 3,6 mm, boy 0,18 m.

| Damar | 48 V sigortaları | 48/24 V çevirici | mm² |
|---|---|---|---|
| kırmızı | 3. yuva çıkış | TB1-3 (+Vin) | 2,5 |

Denetlendi: hattın gerilimi iki cihaza uygun. Klemensin tel aralığı belgede yok: 48 V sigortaları, 48/24 V çevirici.

### Şarj artı

Şarj kontakları ile K4 kontaktörü arası. Dış çap 9 mm, boy 0,36 m.

| Damar | Şarj kontakları | K4 kontaktörü | mm² |
|---|---|---|---|
| kırmızı | + saplama | ana uç A1 (yönsüz tip) | 16 |

Denetlendi: hattın gerilimi iki cihaza uygun.

### Şarj, K4'ten şaltere

K4 kontaktörü ile Akü şalteri arası. Dış çap 9 mm, boy 0,68 m.

| Damar | K4 kontaktörü | Akü şalteri | mm² |
|---|---|---|---|
| kırmızı | ana uç A2 (yönsüz tip) | saplama 1, ikinci pabuç | 16 |

Denetlendi: hattın gerilimi iki cihaza uygun. Şalterin akü tarafına bağlanır. Şaltere basılınca K4 yapışmış olsa bile şarj cihazı robotu besleyemez. 16 mm² olduğu için ana sigorta bu hattı da korur.

### Yürüme sürücüsü artı

Yürüme sigortası 50 A ile Yürüme sürücüsü arası. Dış çap 6,5 mm, boy 0,33 m.

| Damar | Yürüme sigortası 50 A | Yürüme sürücüsü | mm² |
|---|---|---|---|
| kırmızı | üst uç | X5 DC+/RB+ | 8,37 |

Denetlendi: tel kalınlığı klemense uyuyor, hattın gerilimi iki cihaza uygun.

### Pompa artı

K3 kontaktörü ile Hidrolik ünite arası. Dış çap 5,5 mm, boy 0,32 m.

| Damar | K3 kontaktörü | Hidrolik ünite | mm² |
|---|---|---|---|
| kırmızı | ana uç -A2 | röle girişi | 6 |

Denetlendi: hattın gerilimi iki cihaza uygun.

### Pompa sigortasından K3'e

48 V sigortaları ile K3 kontaktörü arası. Dış çap 5,5 mm, boy 1,05 m.

| Damar | 48 V sigortaları | K3 kontaktörü | mm² |
|---|---|---|---|
| kırmızı | 1. yuva çıkış | ana uç +A1 | 6 |

Denetlendi: hattın gerilimi iki cihaza uygun. Klemensin tel aralığı belgede yok: 48 V sigortaları.

### Pompa sigortasına

Artı bara ile 48 V sigortaları arası. Dış çap 5,5 mm, boy 0,17 m.

| Damar | Artı bara | 48 V sigortaları | mm² |
|---|---|---|---|
| kırmızı | 1 numaralı vida | 1. yuva giriş | 6 |

Denetlendi: hattın gerilimi iki cihaza uygun. Klemensin tel aralığı belgede yok: 48 V sigortaları.

### Yön hattı sigortası

K2 kontaktörü ile 48 V sigortaları arası. Dış çap 3,6 mm, boy 0,96 m.

| Damar | K2 kontaktörü | 48 V sigortaları | mm² |
|---|---|---|---|
| kırmızı | ana uç 2, ikinci pabuç | 2. yuva giriş | 2,5 |

Denetlendi: hattın gerilimi iki cihaza uygun. Klemensin tel aralığı belgede yok: 48 V sigortaları.

### Yön sürücüsü artı

48 V sigortaları ile Yön sürücüsü arası. Dış çap 3,6 mm, boy 0,51 m.

| Damar | 48 V sigortaları | Yön sürücüsü | mm² |
|---|---|---|---|
| kırmızı | 2. yuva çıkış | X5 DC+/RB+ | 2,5 |

Denetlendi: hattın gerilimi iki cihaza uygun. Klemensin tel aralığı belgede yok: 48 V sigortaları, Yön sürücüsü.

### Fren direnci artı

Yürüme sigortası 50 A ile Fren direnci arası. Dış çap 3,6 mm, boy 1,21 m.

| Damar | Yürüme sigortası 50 A | Fren direnci | mm² |
|---|---|---|---|
| kırmızı | üst uç, ikinci pabuç | 2. tel | 2,5 |

Denetlendi: tel kalınlığı klemense uyuyor, hattın gerilimi iki cihaza uygun. Sürücünün DC+ ucuna ikinci tel sığmıyor. Aynı hattaki sigorta çıkışına bağlandı.

### Vana ve pompa rölesi 48 V

48 V sigortaları ile Emniyet rölesi arası. Dış çap 2,8 mm, boy 1,06 m.

| Damar | 48 V sigortaları | Emniyet rölesi | mm² |
|---|---|---|---|
| kırmızı | 3. yuva çıkış, ikinci tel | 43 | 1,5 |

Denetlendi: tel kalınlığı klemense uyuyor, hattın gerilimi iki cihaza uygun. Klemensin tel aralığı belgede yok: 48 V sigortaları. Emniyet rölesinin dördüncü kontağından geçer. Röle bırakınca iniş vanası kapanır, pompanın rölesi de açılır.

### 48 V, vana ve pompa rölesine

Emniyet rölesi ile Hidrolik ünite arası. Dış çap 2,4 mm, boy 0,56 m.

| Damar | Emniyet rölesi | Hidrolik ünite | mm² |
|---|---|---|---|
| kırmızı | 44 | ek klemens D, 1. delik | 1 |

Denetlendi: tel kalınlığı klemense uyuyor, hattın gerilimi iki cihaza uygun. Hidrolik ünitenin bloğuna yapışan üç delikli WAGO 221-413 ek klemenste ikiye ayrılır. Vananın artısı emniyet rölesinden, eksisi yarı iletken röleden geçer. Tek bir kısa devre çatalı indiremez.

## Eksi hatlar

### Akü eksi

Akü ile Eksi bara arası. Dış çap 9 mm, boy 0,59 m.

| Damar | Akü | Eksi bara | mm² |
|---|---|---|---|
| siyah | - kutbu | 1 numaralı vida | 16 |

Denetlendi: doğru eksiye gidiyor.

### Çevirici eksi

Eksi bara ile 48/24 V çevirici arası. Dış çap 3,6 mm, boy 0,23 m.

| Damar | Eksi bara | 48/24 V çevirici | mm² |
|---|---|---|---|
| siyah | 3 numaralı vida | TB1-2 (-Vin) | 2,5 |

Denetlendi: doğru eksiye gidiyor. Klemensin tel aralığı belgede yok: 48/24 V çevirici.

### Şarj eksi

Şarj kontakları ile Eksi bara arası. Dış çap 9 mm, boy 1,14 m.

| Damar | Şarj kontakları | Eksi bara | mm² |
|---|---|---|---|
| siyah | - saplama | 6 numaralı vida | 16 |

Denetlendi: doğru eksiye gidiyor.

### Yürüme sürücüsü eksi

Eksi bara ile Yürüme sürücüsü arası. Dış çap 6,5 mm, boy 0,58 m.

| Damar | Eksi bara | Yürüme sürücüsü | mm² |
|---|---|---|---|
| siyah | 2 numaralı vida | X5 DC- | 8,37 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor.

### Pompa eksi

Eksi bara ile Hidrolik ünite arası. Dış çap 5,5 mm, boy 1,25 m.

| Damar | Eksi bara | Hidrolik ünite | mm² |
|---|---|---|---|
| siyah | 4 numaralı vida | motor - | 6 |

Denetlendi: doğru eksiye gidiyor.

### Yön sürücüsü eksi

Eksi bara ile Yön sürücüsü arası. Dış çap 3,6 mm, boy 0,64 m.

| Damar | Eksi bara | Yön sürücüsü | mm² |
|---|---|---|---|
| siyah | 5 numaralı vida | X5 DC- | 2,5 |

Denetlendi: doğru eksiye gidiyor. Klemensin tel aralığı belgede yok: Yön sürücüsü.

### 24 V eksi

48/24 V çevirici ile 24 V sigortaları arası. Dış çap 3,6 mm, boy 0,12 m.

| Damar | 48/24 V çevirici | 24 V sigortaları | mm² |
|---|---|---|---|
| siyah | TB2-3 (-Vo) | 8 alt | 2,5 |

Denetlendi: doğru eksiye gidiyor. Klemensin tel aralığı belgede yok: 24 V sigortaları, 48/24 V çevirici.

### Güvenlik 0 V

24 V sigortaları ile X8 klemensi arası. Dış çap 2,8 mm, boy 0,11 m.

| Damar | 24 V sigortaları | X8 klemensi | mm² |
|---|---|---|---|
| siyah | 7 alt | 3A (0 V) | 1,5 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor. Klemensin tel aralığı belgede yok: 24 V sigortaları.

### 5 V eksisi

5 V çevirici ile X9 klemensi arası. Dış çap 2,4 mm, boy 0,09 m.

| Damar | 5 V çevirici | X9 klemensi | mm² |
|---|---|---|---|
| siyah | 2 (-Vo) | 6C (0 V) | 0,75 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor. Klemensin tel aralığı belgede yok: 5 V çevirici.

### Analog eksi

X9 klemensi ile Giriş çıkış modülü arası. Dış çap 2,4 mm, boy 0,18 m.

| Damar | X9 klemensi | Giriş çıkış modülü | mm² |
|---|---|---|---|
| siyah * | 6A (0 V) | 2 (AI0-) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor.

### Emniyet rölesi 0 V

X9 klemensi ile Emniyet rölesi arası. Dış çap 2,4 mm, boy 0,16 m.

| Damar | X9 klemensi | Emniyet rölesi | mm² |
|---|---|---|---|
| siyah | 8B (0 V) | A2 (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor.

### Yarı iletken röle 0 V

X9 klemensi ile Pompa rölesi arası. Dış çap 2,4 mm, boy 0,10 m.

| Damar | X9 klemensi | Pompa rölesi | mm² |
|---|---|---|---|
| siyah * | 7C (0 V) | 4 (kontrol -) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor. Klemensin tel aralığı belgede yok: Pompa rölesi.

### Uyarı ve ışık eksisi

Üst kapak fişi ile X9 klemensi arası. Dış çap 2,4 mm, boy 0,58 m.

| Damar | Üst kapak fişi | X9 klemensi | mm² |
|---|---|---|---|
| siyah | uç 11 | 7D (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor.

### K1 bobini eksisi

X9 klemensi ile K1 kontaktörü arası. Dış çap 2,4 mm, boy 0,21 m.

| Damar | X9 klemensi | K1 kontaktörü | mm² |
|---|---|---|---|
| mavi | 8C (0 V) | bobin - | 1 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor.

### K2 bobini eksisi

K1 kontaktörü ile K2 kontaktörü arası. Dış çap 2,4 mm, boy 0,18 m.

| Damar | K1 kontaktörü | K2 kontaktörü | mm² |
|---|---|---|---|
| mavi | bobin -, ikinci fiş | bobin - | 1 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor.

### K4 bobini eksisi

K4 kontaktörü ile X9 klemensi arası. Dış çap 2,4 mm, boy 0,52 m.

| Damar | K4 kontaktörü | X9 klemensi | mm² |
|---|---|---|---|
| mavi | öbür beyaz bobin teli (yönsüz) | 8A (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor.

### İniş vanası

Hidrolik ünite ile Vana rölesi arası. Dış çap 2,4 mm, boy 0,56 m.

| Damar | Hidrolik ünite | Vana rölesi | mm² |
|---|---|---|---|
| siyah | iniş vanası 2 | 1 (yük +) | 1 |

Denetlendi: doğru eksiye gidiyor. Klemensin tel aralığı belgede yok: Vana rölesi. Vana iki ucundaki ters diyotla korunur.

### Pompa rölesi

Hidrolik ünite ile Pompa rölesi arası. Dış çap 2,4 mm, boy 0,45 m.

| Damar | Hidrolik ünite | Pompa rölesi | mm² |
|---|---|---|---|
| siyah | motor rölesi bobini 2 | 1 (yük +) | 1 |

Üretici onayı bekliyor. Bilinen kadarıyla: doğru eksiye gidiyor. Klemensin tel aralığı belgede yok: Pompa rölesi. Bobin voltajı belgede yok, Bucher'e sorulacak. Bobinin iki ucunda ters diyot var.

### Vana ve pompa rölesi eksisi

Vana rölesi ile Hidrolik ünite arası. Dış çap 2,4 mm, boy 0,58 m.

| Damar | Vana rölesi | Hidrolik ünite | mm² |
|---|---|---|---|
| siyah * | 2 (yük -) | motor -, ikinci pabuç | 1 |

Denetlendi: doğru eksiye gidiyor. Klemensin tel aralığı belgede yok: Vana rölesi.

### Ağ anahtarı beslemesi, siyah damar

Ağ anahtarı ile X8 klemensi arası. Dış çap 1,7 mm, boy 0,10 m.

| Damar | Ağ anahtarı | X8 klemensi | mm² |
|---|---|---|---|
| siyah | - (siyah) | 5A (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor. "Ağ anahtarı beslemesi" kablosunun damarı, kılıfın ucunda ayrılır.

### Yönlendirici beslemesi, siyah damar

Kablosuz yönlendirici ile X8 klemensi arası. Dış çap 1,7 mm, boy 0,10 m.

| Damar | Kablosuz yönlendirici | X8 klemensi | mm² |
|---|---|---|---|
| siyah | - (siyah) | 5B (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor. "Yönlendirici beslemesi" kablosunun damarı, kılıfın ucunda ayrılır.

### K3 bobini, beyaz damar

K3 kontaktörü ile X8 klemensi arası. Dış çap 1,7 mm, boy 0,18 m.

| Damar | K3 kontaktörü | X8 klemensi | mm² |
|---|---|---|---|
| beyaz | öbür beyaz bobin teli (yönsüz) | 4D (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor. "K3 bobini" kablosunun damarı, kılıfın ucunda ayrılır.

### Kızak ışığı, mavi damar

Kızak ışığı ile X9 klemensi arası. Dış çap 1,7 mm, boy 0,15 m.

| Damar | Kızak ışığı | X9 klemensi | mm² |
|---|---|---|---|
| mavi | şerit - | 8D (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, doğru eksiye gidiyor. "Kızak ışığı" kablosunun damarı, kılıfın ucunda ayrılır.

## Motorlar

### Fren direnci

Fren direnci ile Yürüme sürücüsü arası. Dış çap 3,2 mm, boy 1,21 m.

| Damar | Fren direnci | Yürüme sürücüsü | mm² |
|---|---|---|---|
| turuncu | 1. tel | X5 RB- | 1,5 |

Denetlendi: tel kalınlığı klemense uyuyor, hattın gerilimi iki cihaza uygun.

### Yürüme motoru

Tahrik ünitesi ile Yürüme sürücüsü arası. Dış çap 10 mm, boy 0,59 m.

| Damar | Tahrik ünitesi | Yürüme sürücüsü | mm² |
|---|---|---|---|
| 1 | yürüme motoru U | X5 U | 6 |
| 2 | yürüme motoru V | X5 V | 6 |
| 3 | yürüme motoru W | X5 W | 6 |
| sarı/yeşil | yürüme motoru gövde | X5 PE | 6 |

Üretici onayı bekliyor. Bilinen kadarıyla: tel kalınlığı klemense uyuyor, faz sırası aynı. Motorun uç işaretleri belgede yok, Honest'a sorulacak.

### Yön motoru

Tahrik ünitesi ile Yön sürücüsü arası. Dış çap 7 mm, boy 0,47 m.

| Damar | Tahrik ünitesi | Yön sürücüsü | mm² |
|---|---|---|---|
| 1 | yön motoru U | X5 U | 1,5 |
| 2 | yön motoru V | X5 V | 1,5 |
| 3 | yön motoru W | X5 W | 1,5 |
| sarı/yeşil | yön motoru gövde | X5 PE | 1,5 |

Üretici onayı bekliyor. Bilinen kadarıyla: faz sırası aynı. Klemensin tel aralığı belgede yok: Yön sürücüsü. Motorun uç işaretleri belgede yok, Honest'a sorulacak.

## Güvenlik

### Ön sol tarayıcı

Ön sol tarayıcı ile Güvenlik modülü 1 arası. Dış çap 7,5 mm, boy 1,31 m.

| Damar | Ön sol tarayıcı | Güvenlik modülü 1 | mm² |
|---|---|---|---|
| beyaz | OSSD 1.A | Güvenlik modülü 1, I1 (giriş) | 0,25 |
| yeşil | OSSD 1.B | Güvenlik modülü 1, I2 (giriş) | 0,25 |
| kırmızı * | giriş C1 (alan seçimi) | Güvenlik modülü 2, Q1 (çıkış) | 0,25 |
| mor * | giriş C2 (alan seçimi) | Güvenlik modülü 2, Q2 (çıkış) | 0,25 |
| gri/pembe * | giriş D1 (alan seçimi) | Güvenlik modülü 2, Q3 (çıkış) | 0,25 |
| kırmızı/mavi * | giriş D2 (alan seçimi) | Güvenlik modülü 2, Q4 (çıkış) | 0,25 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. 17 damarlı hazır SICK kablosu. Kalan 9 damar boşta, uçları yalıtılır. Alan seçimi telleri öbür ön tarayıcıyla aynı uca, ikili yüksükle girer.

### Ön sağ tarayıcı

Ön sağ tarayıcı ile Güvenlik modülü 2 arası. Dış çap 7,5 mm, boy 0,76 m.

| Damar | Ön sağ tarayıcı | Güvenlik modülü 2 | mm² |
|---|---|---|---|
| beyaz | OSSD 1.A | I1 (giriş) | 0,25 |
| yeşil | OSSD 1.B | I2 (giriş) | 0,25 |
| kırmızı * | giriş C1 (alan seçimi) | Q1 (çıkış) | 0,25 |
| mor * | giriş C2 (alan seçimi) | Q2 (çıkış) | 0,25 |
| gri/pembe * | giriş D1 (alan seçimi) | Q3 (çıkış) | 0,25 |
| kırmızı/mavi * | giriş D2 (alan seçimi) | Q4 (çıkış) | 0,25 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. 17 damarlı hazır SICK kablosu. Kalan 9 damar boşta, uçları yalıtılır. Alan seçimi telleri öbür ön tarayıcıyla aynı uca, ikili yüksükle girer.

### Arka tarayıcı

Arka tarayıcı ile Güvenlik modülü 3 arası. Dış çap 7,5 mm, boy 0,20 m.

| Damar | Arka tarayıcı | Güvenlik modülü 3 | mm² |
|---|---|---|---|
| beyaz | OSSD 1.A | I1 (giriş) | 0,25 |
| yeşil | OSSD 1.B | I2 (giriş) | 0,25 |
| kırmızı | giriş C1 (alan seçimi) | Q1 (çıkış) | 0,25 |
| mor | giriş C2 (alan seçimi) | Q2 (çıkış) | 0,25 |
| gri/pembe | giriş D1 (alan seçimi) | Q3 (çıkış) | 0,25 |
| kırmızı/mavi | giriş D2 (alan seçimi) | Q4 (çıkış) | 0,25 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. 17 damarlı hazır SICK kablosu. Kalan 9 damar boşta, uçları yalıtılır.

### Acil stop ve başlatma

Üst kapak fişi ile Güvenlik modülü 2 arası. Dış çap 7 mm, boy 0,54 m.

| Damar | Üst kapak fişi | Güvenlik modülü 2 | mm² |
|---|---|---|---|
| kahverengi | uç 1 | X1 (test çıkışı) | 0,5 |
| beyaz | uç 2 | X2 (test çıkışı) | 0,5 |
| mavi | uç 3 | I3 (giriş) | 0,5 |
| siyah | uç 4 | I4 (giriş) | 0,5 |
| gri | uç 5 | I5 (giriş) | 0,5 |
| pembe | uç 6 | I6 (giriş) | 0,5 |
| mor | uç 7 | I7 (giriş) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Emniyet rölesine

Güvenlik modülü 1 ile Emniyet rölesi arası. Dış çap 5 mm, boy 0,96 m.

| Damar | Güvenlik modülü 1 | Emniyet rölesi | mm² |
|---|---|---|---|
| kahverengi | Q1 (çıkış) | I1 (giriş) | 0,5 |
| beyaz | Q2 (çıkış) | I2 (giriş) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### K1 bobini

Emniyet rölesi ile K1 kontaktörü arası. Dış çap 2,4 mm, boy 0,31 m.

| Damar | Emniyet rölesi | K1 kontaktörü | mm² |
|---|---|---|---|
| kahverengi | 14 | bobin + | 1 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### K2 bobini

Emniyet rölesi ile K2 kontaktörü arası. Dış çap 2,4 mm, boy 0,40 m.

| Damar | Emniyet rölesi | K2 kontaktörü | mm² |
|---|---|---|---|
| kahverengi | 24 | bobin + | 1 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. K1'den ayrı bir röle kontağından gelir. Tellerden biri 24 V'a değse bile öbür kontaktör açılır.

### K1 geri bildirimi

K1 kontaktörü ile Güvenlik modülü 3 arası. Dış çap 4 mm, boy 0,78 m.

| Damar | K1 kontaktörü | Güvenlik modülü 3 | mm² |
|---|---|---|---|
| kahverengi | ayna kontağı ortak | X1 (test çıkışı) | 0,5 |
| beyaz | ayna kontağı NC | I3 (giriş) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### K2 geri bildirimi

K2 kontaktörü ile Güvenlik modülü 3 arası. Dış çap 4 mm, boy 0,71 m.

| Damar | K2 kontaktörü | Güvenlik modülü 3 | mm² |
|---|---|---|---|
| kahverengi | ayna kontağı ortak | X2 (test çıkışı) | 0,5 |
| beyaz | ayna kontağı NC | I4 (giriş) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Röle geri bildirimi

Emniyet rölesi ile Güvenlik modülü 3 arası. Dış çap 2,4 mm, boy 0,86 m.

| Damar | Emniyet rölesi | Güvenlik modülü 3 | mm² |
|---|---|---|---|
| gri | 62 | I5 (giriş) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### K3 bobini

K3 kontaktörü ile Güvenlik modülü 1 arası. Dış çap 4 mm, boy 0,87 m.

| Damar | K3 kontaktörü | Güvenlik modülü 1 | mm² |
|---|---|---|---|
| beyaz | beyaz bobin teli (yönsüz) | Q3 (çıkış) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Yürüme sürücüsü kumandası

X8 klemensi ile Yürüme sürücüsü arası. Dış çap 5 mm, boy 0,93 m.

| Damar | X8 klemensi | Yürüme sürücüsü | mm² |
|---|---|---|---|
| beyaz | 6A (fren BR+) | X3-6 (BR+) | 0,75 |
| siyah | 7A (fren BR-) | X3-11 (BR-) | 0,75 |
| kahverengi | 2B (24 V) | X3-1 (24 V) | 0,75 |
| mavi * | 4B (0 V) | X3-2 (0 V) | 0,75 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. Mavi damarın X8 ucuna 4 A hat sigortası girer.

### Fren, emniyet rölesinden

X8 klemensi ile Emniyet rölesi arası. Dış çap 4,5 mm, boy 1,41 m.

| Damar | X8 klemensi | Emniyet rölesi | mm² |
|---|---|---|---|
| kahverengi | 6B (fren BR+) | 33 | 0,75 |
| beyaz | 8B (fren +) | 34 | 0,75 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. Röle bırakınca fren akımı kesilir, yay freni kapatır. Sürücü bozulsa da çalışır.

### Sürücü izni

Güvenlik modülü 1 ile Yürüme sürücüsü arası. Dış çap 2,4 mm, boy 0,51 m.

| Damar | Güvenlik modülü 1 | Yürüme sürücüsü | mm² |
|---|---|---|---|
| gri | Q4 (çıkış) | X3-8 (IN1) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Tahrik freni

Tahrik ünitesi ile X8 klemensi arası. Dış çap 5 mm, boy 0,97 m.

| Damar | Tahrik ünitesi | X8 klemensi | mm² |
|---|---|---|---|
| kahverengi | fren bobini + | 8D (fren +) | 0,75 |
| mavi | fren bobini - | 7D (fren BR-) | 0,75 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Sağ acil stop

Sağ acil stop ile Üst kapak fişi arası. Dış çap 5 mm, boy 0,58 m.

| Damar | Sağ acil stop | Üst kapak fişi | mm² |
|---|---|---|---|
| kahverengi | kontak 21 | uç 1 (ek klemens A) | 0,5 |
| beyaz | kontak 11 | uç 2 (ek klemens B) | 0,5 |
| mavi | kontak 22 | uç 3 | 0,5 |
| siyah | kontak 12 | uç 4 | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Sol acil stop

Sol acil stop ile Üst kapak fişi arası. Dış çap 5 mm, boy 0,25 m.

| Damar | Sol acil stop | Üst kapak fişi | mm² |
|---|---|---|---|
| kahverengi | kontak 21 | uç 1 (ek klemens A) | 0,5 |
| beyaz | kontak 11 | uç 2 (ek klemens B) | 0,5 |
| mavi | kontak 22 | uç 5 | 0,5 |
| siyah | kontak 12 | uç 6 | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Başlatma düğmesi

Başlatma düğmesi ile Üst kapak fişi arası. Dış çap 4 mm, boy 0,20 m.

| Damar | Başlatma düğmesi | Üst kapak fişi | mm² |
|---|---|---|---|
| kahverengi | kontak 13 | uç 1 (ek klemens A) | 0,5 |
| beyaz | kontak 14 | uç 7 | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

## Ağ

### Ön sol tarayıcı ağı

Ön sol tarayıcı ile Ağ anahtarı arası. Dış çap 6 mm, boy 0,29 m.

| Damar | Ön sol tarayıcı | Ağ anahtarı | mm² |
|---|---|---|---|
| 8 damar, düz | M12 ağ fişi, 4 uçlu D | LAN1, RJ45 | 0,14 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden. Hazır kablo: bir ucu M12-D, bir ucu RJ45.

### Ön sağ tarayıcı ağı

Ön sağ tarayıcı ile Ağ anahtarı arası. Dış çap 6 mm, boy 0,95 m.

| Damar | Ön sağ tarayıcı | Ağ anahtarı | mm² |
|---|---|---|---|
| 8 damar, düz | M12 ağ fişi, 4 uçlu D | LAN2, RJ45 | 0,14 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden. Hazır kablo: bir ucu M12-D, bir ucu RJ45.

### Arka tarayıcı ağı

Arka tarayıcı ile Ağ anahtarı arası. Dış çap 6 mm, boy 1,31 m.

| Damar | Arka tarayıcı | Ağ anahtarı | mm² |
|---|---|---|---|
| 8 damar, düz | M12 ağ fişi, 4 uçlu D | LAN3, RJ45 | 0,14 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden. Hazır kablo: bir ucu M12-D, bir ucu RJ45.

### Giriş çıkış modülü ağı

Giriş çıkış modülü ile Ağ anahtarı arası. Dış çap 5,5 mm, boy 0,19 m.

| Damar | Giriş çıkış modülü | Ağ anahtarı | mm² |
|---|---|---|---|
| 8 damar, düz | LAN1, RJ45 | LAN4, RJ45 | 0,14 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden.

### Modüller arası ağ

Röle modülü ile Giriş çıkış modülü arası. Dış çap 5,5 mm, boy 0,06 m.

| Damar | Röle modülü | Giriş çıkış modülü | mm² |
|---|---|---|---|
| 8 damar, düz | LAN1, RJ45 | LAN2, RJ45 | 0,14 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden.

### Anahtar ile yönlendirici

Ağ anahtarı ile Kablosuz yönlendirici arası. Dış çap 5,5 mm, boy 0,13 m.

| Damar | Ağ anahtarı | Kablosuz yönlendirici | mm² |
|---|---|---|---|
| 8 damar, düz | LAN5, RJ45 | LAN1, RJ45 | 0,14 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden.

### Bilgisayar ağı

Bilgisayar ile Kablosuz yönlendirici arası. Dış çap 6 mm, boy 1,28 m.

| Damar | Bilgisayar | Kablosuz yönlendirici | mm² |
|---|---|---|---|
| 8 damar, düz | LAN1, RJ45 | LAN2, RJ45 | 0,14 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden.

## Kodlayıcı ve kamera

### Kodlayıcı, sürücüye

Kodlayıcı ayırıcı ile Yürüme sürücüsü arası. Dış çap 6,5 mm, boy 0,20 m.

| Damar | Kodlayıcı ayırıcı | Yürüme sürücüsü | mm² |
|---|---|---|---|
| çift 1a | C1-10, ikinci delik (A+) | X4-8 (A) | 0,22 |
| çift 1b | C1-9, ikinci delik (A-) | X4-13 (A ters) | 0,22 |
| çift 2a | C1-6, ikinci delik (C+) | X4-7 (B) | 0,22 |
| çift 2b | C1-5, ikinci delik (C-) | X4-12 (B ters) | 0,22 |
| çift 3a | C1-8, ikinci delik (B+) | X4-6 (Z) | 0,22 |
| çift 3b | C1-7, ikinci delik (B-) | X4-11 (Z ters) | 0,22 |
| çift 4a | C2-1, ikinci delik | X4-4 (U) | 0,22 |
| çift 4b | C2-2, ikinci delik | X4-5 (U ters) | 0,22 |
| çift 5a | C2-3, ikinci delik | X4-10 (V) | 0,22 |
| çift 5b | C2-4, ikinci delik | X4-15 (V ters) | 0,22 |
| çift 6a | C2-5, ikinci delik | X4-9 (W) | 0,22 |
| çift 6b | C2-6, ikinci delik | X4-14 (W ters) | 0,22 |

Denetlendi: fiş ve uç sırası tutuyor, tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. Sürücünün 5 V ucu boş bırakılır, kodlayıcı 5 V'u ayırıcıdan alır. Sürücünün 0 V ucu da bağlanmaz: sinyal çift hatlı, ortak eksi X8'den geliyor. Böylece motorun dönüş akımı bu ince telden geçemez. X4 uçları Kinco'nun FD1X4S el kitabı, bölüm 3.6.2'ye göredir.

### Kodlayıcı, hız modülüne

Kodlayıcı ayırıcı ile Güvenlik hız modülü arası. Dış çap 6,5 mm, boy 0,43 m.

| Damar | Kodlayıcı ayırıcı | Güvenlik hız modülü | mm² |
|---|---|---|---|
| beyaz | C3-1 (ENC1 A+) | uç 1 (ENC1 A+) | 0,22 |
| kahverengi | C3-2 (ENC1 A-) | uç 9 (ENC1 A-) | 0,22 |
| gri | C3-11 (ENC1 C+) | uç 3 (ENC1 C+) | 0,22 |
| pembe | C3-12 (ENC1 C-) | uç 11 (ENC1 C-) | 0,22 |
| kırmızı | C3-3 (24 V) | uç 4 (ENC1 24 V) | 0,22 |
| yeşil * | C3-13 (kimlik, 24 V) | uç 5 (ENC2 24 V) | 0,22 |
| mavi * | C3-8 (0 V) | uç 12 (0 V) | 0,22 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden. Hız modülünün fişine iki kablo girer: bu ve hız ölçüm tekerininki. RS-422 kodlayıcının B hattı modülün C uçlarına girer. Yeşil damar ayırıcının kimliğini taşır.

### Arka kamera

Arka kamera ile Bilgisayar arası. Dış çap 5,5 mm, boy 1,12 m.

| Damar | Arka kamera | Bilgisayar | mm² |
|---|---|---|---|
| USB 3.0 | USB-C, dirsekli fiş | USB 1, tip A 3.0 | 0,1 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden.

### Palet kamerası

Palet kamerası ile Bilgisayar arası. Dış çap 5 mm, boy 0,85 m.

| Damar | Palet kamerası | Bilgisayar | mm² |
|---|---|---|---|
| USB 3.0 | USB-C | USB 2, tip A 3.0 | 0,1 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden.

### Yürüme kodlayıcısı

Tahrik ünitesi ile Kodlayıcı ayırıcı arası. Dış çap 7 mm, boy 0,59 m.

| Damar | Tahrik ünitesi | Kodlayıcı ayırıcı | mm² |
|---|---|---|---|
| çift 1a | yürüme kodlayıcısı A | C1-10 (A+) | 0,22 |
| çift 1b | yürüme kodlayıcısı A ters | C1-9 (A-) | 0,22 |
| çift 2a | yürüme kodlayıcısı B | C1-6 (C+) | 0,22 |
| çift 2b | yürüme kodlayıcısı B ters | C1-5 (C-) | 0,22 |
| çift 3a | yürüme kodlayıcısı Z | C1-8 (B+) | 0,22 |
| çift 3b | yürüme kodlayıcısı Z ters | C1-7 (B-) | 0,22 |
| çift 4a | yürüme kodlayıcısı U | C2-1 (geçiş) | 0,22 |
| çift 4b | yürüme kodlayıcısı U ters | C2-2 (geçiş) | 0,22 |
| çift 5a | yürüme kodlayıcısı V | C2-3 (geçiş) | 0,22 |
| çift 5b | yürüme kodlayıcısı V ters | C2-4 (geçiş) | 0,22 |
| çift 6a | yürüme kodlayıcısı W | C2-5 (geçiş) | 0,22 |
| çift 6b | yürüme kodlayıcısı W ters | C2-6 (geçiş) | 0,22 |
| 5 V | yürüme kodlayıcısı 5 V | C1-3 (Uout, 5 V'a ayarlı) | 0,22 |
| 0 V | yürüme kodlayıcısı 0 V | C1-4 (0 V) | 0,22 |

Üretici onayı bekliyor. Bilinen kadarıyla: fiş ve uç sırası tutuyor, tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. Kodlayıcının türü ve fişi belgede yok. 5 V, çift hatlı (RS-422) varsayıldı, Honest'a sorulacak.

### Yön kodlayıcısı

Tahrik ünitesi ile Yön sürücüsü arası. Dış çap 6 mm, boy 0,32 m.

| Damar | Tahrik ünitesi | Yön sürücüsü | mm² |
|---|---|---|---|
| çift 1a | yön kodlayıcısı A | X4-8 (A) | 0,22 |
| çift 1b | yön kodlayıcısı A ters | X4-13 (A ters) | 0,22 |
| çift 2a | yön kodlayıcısı B | X4-7 (B) | 0,22 |
| çift 2b | yön kodlayıcısı B ters | X4-12 (B ters) | 0,22 |
| çift 3a | yön kodlayıcısı Z | X4-6 (Z) | 0,22 |
| çift 3b | yön kodlayıcısı Z ters | X4-11 (Z ters) | 0,22 |
| çift 4a | yön kodlayıcısı U | X4-4 (U) | 0,22 |
| çift 4b | yön kodlayıcısı U ters | X4-5 (U ters) | 0,22 |
| çift 5a | yön kodlayıcısı V | X4-10 (V) | 0,22 |
| çift 5b | yön kodlayıcısı V ters | X4-15 (V ters) | 0,22 |
| çift 6a | yön kodlayıcısı W | X4-9 (W) | 0,22 |
| çift 6b | yön kodlayıcısı W ters | X4-14 (W ters) | 0,22 |
| 5 V | yön kodlayıcısı 5 V | X4-1 (5 V) | 0,22 |
| 0 V | yön kodlayıcısı 0 V | X4-2 (GND) | 0,22 |

Üretici onayı bekliyor. Bilinen kadarıyla: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden. Kodlayıcının türü ve fişi belgede yok, Honest'a sorulacak.

### Hız ölçüm tekeri

Hız ölçüm tekeri ile Güvenlik hız modülü arası. Dış çap 5 mm, boy 0,76 m.

| Damar | Hız ölçüm tekeri | Güvenlik hız modülü | mm² |
|---|---|---|---|
| beyaz | A çıkışı | uç 8 (ENC2 A+) | 0,14 |
| kahverengi | A ters çıkışı | uç 15 (ENC2 A-) | 0,14 |
| pembe | B çıkışı | uç 7 (ENC2 B+) | 0,14 |
| siyah | B ters çıkışı | uç 14 (ENC2 B-) | 0,14 |
| mor | Z çıkışı | uç 6 (ENC2 C+) | 0,14 |
| sarı | Z ters çıkışı | uç 13 (ENC2 C-) | 0,14 |
| kırmızı * | +Us, 7-30 V | uç 5 (ENC2 24 V) | 0,14 |
| mavi * | GND | uç 12 (0 V) | 0,14 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden. Hız modülünün fişine kodlayıcı kablosuyla birlikte girer.

## CAN veri hattı

### CAN, bilgisayardan yön sürücüsüne

Bilgisayar ile Yön sürücüsü arası. Dış çap 5,5 mm, boy 0,16 m.

| Damar | Bilgisayar | Yön sürücüsü | mm² |
|---|---|---|---|
| sarı | CAN0 yuvası, H | X1A, uç 1 (CAN H) | 0,25 |
| yeşil | CAN0 yuvası, L | X1A, uç 2 (CAN L) | 0,25 |

Üretici onayı bekliyor. Bilinen kadarıyla: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden. Yalnız H ve L gider. Sürücünün CAN eksisi bağlanmaz: 48 V eksisi gevşerse motor akımı bu ince telden bilgisayara geçerdi. Ortak eksi X8 ve X9'dan geliyor, Kinco bu ucu yalnız uzun hatlarda istiyor. Bilgisayarın CAN0 fişindeki uç sırası belgede okunamadı, Seeed'e sorulacak. İçindeki 120 ohm uç direnci anahtarla (SW1) açılır.

### CAN, sürücüler arası

Yön sürücüsü ile Yürüme sürücüsü arası. Dış çap 5,5 mm, boy 0,11 m.

| Damar | Yön sürücüsü | Yürüme sürücüsü | mm² |
|---|---|---|---|
| sarı | X1B, uç 1 (CAN H) | X1A, uç 1 (CAN H) | 0,25 |
| yeşil | X1B, uç 2 (CAN L) | X1A, uç 2 (CAN L) | 0,25 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden. Yalnız H ve L gider, nedeni öbür CAN kablosunda yazıyor.

### CAN, bilgisayardan X9'a

Bilgisayar ile X9 klemensi arası. Dış çap 5 mm, boy 1,21 m.

| Damar | Bilgisayar | X9 klemensi | mm² |
|---|---|---|---|
| sarı | CAN1 yuvası, H | 1A (CAN1 H) | 0,25 |
| yeşil | CAN1 yuvası, L | 2A (CAN1 L) | 0,25 |
| mavi * | CAN1 yuvası, GND | 5A (0 V) | 0,25 |

Denetlendi: fiş ve uç sırası tutuyor, tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. Bilgisayarın içindeki 120 ohm uç direnci anahtarla (SW1) açılır. Hat X9'da dallanıyor, bu yüzden düşük hızda (125 kbit/s) denenecek.

### Dönüş ölçer

Dönüş ölçer ile X9 klemensi arası. Dış çap 5,5 mm, boy 0,97 m.

| Damar | Dönüş ölçer | X9 klemensi | mm² |
|---|---|---|---|
| kırmızı | uç 8 (CAN H) | 1B (CAN1 H) | 0,25 |
| gri | uç 5 (CAN L) | 2B (CAN1 L) | 0,25 |
| beyaz | uç 1 (5-18 V) | 3B (5 V) | 0,25 |
| kahverengi | uç 2 (GND) | 5B (0 V) | 0,25 |

Üretici onayı bekliyor. Bilinen kadarıyla: fiş ve uç sırası tutuyor, tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. Belge fişe 5 uçlu diyor ama 8 uç sayıyor. Üreticiye sorulacak.

### Sol çatal ucu sensörü

Sol çatal ucu ile X9 klemensi arası. Dış çap 4,8 mm, boy 2,20 m.

| Damar | Sol çatal ucu | X9 klemensi | mm² |
|---|---|---|---|
| sarı | klemens CAN H | 1C (CAN1 H) | 0,25 |
| yeşil | klemens CAN L | 2C (CAN1 L) | 0,25 |
| kahverengi | 5 V girişi | 3C (5 V) | 0,25 |
| mavi | GND | 5C (0 V) | 0,25 |

Denetlendi: fiş ve uç sırası tutuyor, tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Sağ çatal ucu sensörü

Sağ çatal ucu ile X9 klemensi arası. Dış çap 4,8 mm, boy 2,66 m.

| Damar | Sağ çatal ucu | X9 klemensi | mm² |
|---|---|---|---|
| sarı | klemens CAN H | 1D (CAN1 H) | 0,25 |
| yeşil | klemens CAN L | 2D (CAN1 L) | 0,25 |
| kahverengi | 5 V girişi | 3D (5 V) | 0,25 |
| mavi | GND | 5D (0 V) | 0,25 |

Denetlendi: fiş ve uç sırası tutuyor, tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Yön açısı

Yön açısı kodlayıcısı ile Yürüme sürücüsü arası. Dış çap 6 mm, boy 0,58 m.

| Damar | Yön açısı kodlayıcısı | Yürüme sürücüsü | mm² |
|---|---|---|---|
| siyah | uç 4 (CAN H) | X1B, uç 1 (CAN H) | 0,25 |
| pembe | uç 5 (CAN L) | X1B, uç 2 (CAN L) | 0,25 |

Denetlendi: fiş ve uç sırası tutuyor, çıkış ile giriş aynı türden. CAN0 hattının sonu, 120 ohm uç direnci bu fişe takılır.

## 24 V ve 5 V

### 24 V giriş

48/24 V çevirici ile 24 V sigortaları arası. Dış çap 3,6 mm, boy 0,13 m.

| Damar | 48/24 V çevirici | 24 V sigortaları | mm² |
|---|---|---|---|
| kahverengi | TB2-1 (+Vo) | 1 alt | 2,5 |

Denetlendi: gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: 24 V sigortaları, 48/24 V çevirici.

### Güvenlik 24 V

24 V sigortaları ile X8 klemensi arası. Dış çap 2,8 mm, boy 0,13 m.

| Damar | 24 V sigortaları | X8 klemensi | mm² |
|---|---|---|---|
| kahverengi | 1 üst | 1A (24 V) | 1,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: 24 V sigortaları.

### Güvenlik ana modülü beslemesi

X8 klemensi ile Güvenlik ana modülü arası. Dış çap 3,6 mm, boy 0,29 m.

| Damar | X8 klemensi | Güvenlik ana modülü | mm² |
|---|---|---|---|
| kahverengi * | 1B (24 V) | A1 (24 V) | 0,5 |
| mavi * | 3B (0 V) | A2 (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun.

### Emniyet rölesi 24 V

24 V sigortaları ile Emniyet rölesi arası. Dış çap 2,4 mm, boy 1,16 m.

| Damar | 24 V sigortaları | Emniyet rölesi | mm² |
|---|---|---|---|
| kahverengi * | 2 üst | 13 | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: 24 V sigortaları.

### Bilgisayar beslemesi

24 V sigortaları ile Bilgisayar arası. Dış çap 5 mm, boy 0,81 m.

| Damar | 24 V sigortaları | Bilgisayar | mm² |
|---|---|---|---|
| kahverengi | 6 üst | XT30(2+2), + ucu | 1,5 |
| mavi | 7 üst | XT30(2+2), - ucu | 1,5 |

Denetlendi: gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: 24 V sigortaları.

### Ağ anahtarı beslemesi

24 V sigortaları ile Ağ anahtarı arası. Dış çap 4,5 mm, boy 1,17 m.

| Damar | 24 V sigortaları | Ağ anahtarı | mm² |
|---|---|---|---|
| kırmızı | 3 üst | + (kırmızı) | 0,5 |

Denetlendi: gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: 24 V sigortaları.

### Yönlendirici beslemesi

24 V sigortaları ile Kablosuz yönlendirici arası. Dış çap 4,5 mm, boy 1,20 m.

| Damar | 24 V sigortaları | Kablosuz yönlendirici | mm² |
|---|---|---|---|
| kırmızı | 4 üst | + (kırmızı) | 0,5 |

Denetlendi: gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: 24 V sigortaları.

### X9 beslemesi

24 V sigortaları ile X9 klemensi arası. Dış çap 4,5 mm, boy 0,95 m.

| Damar | 24 V sigortaları | X9 klemensi | mm² |
|---|---|---|---|
| kahverengi | 5 üst | 9A (24 V) | 1,5 |
| mavi | 8 üst | 7A (0 V) | 1,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: 24 V sigortaları.

### 5 V çevirici girişi

X9 klemensi ile 5 V çevirici arası. Dış çap 3,6 mm, boy 0,13 m.

| Damar | X9 klemensi | 5 V çevirici | mm² |
|---|---|---|---|
| kahverengi | 9D (24 V) | 4 (+Vin) | 0,75 |
| mavi | 6D (0 V) | 3 (-Vin) | 0,75 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: 5 V çevirici.

### 5 V, X9'a

5 V çevirici ile X9 klemensi arası. Dış çap 2,4 mm, boy 0,14 m.

| Damar | 5 V çevirici | X9 klemensi | mm² |
|---|---|---|---|
| turuncu | 1 (+Vo) | 3A (5 V) | 0,75 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: 5 V çevirici.

### Giriş çıkış modülü beslemesi

X9 klemensi ile Giriş çıkış modülü arası. Dış çap 3,6 mm, boy 0,26 m.

| Damar | X9 klemensi | Giriş çıkış modülü | mm² |
|---|---|---|---|
| kahverengi * | 9B (24 V) | güç fişi V+ | 0,5 |
| mavi | 6B (0 V) | güç fişi V- | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun.

### Röle modülü beslemesi

X9 klemensi ile Röle modülü arası. Dış çap 3,6 mm, boy 0,19 m.

| Damar | X9 klemensi | Röle modülü | mm² |
|---|---|---|---|
| kahverengi | 9C (24 V) | güç fişi V+ | 0,5 |
| mavi * | 7B (0 V) | güç fişi V- | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun.

### Röle ortak ucu 24 V

X9 klemensi ile Röle modülü arası. Dış çap 2,4 mm, boy 0,23 m.

| Damar | X9 klemensi | Röle modülü | mm² |
|---|---|---|---|
| kahverengi * | 10A (24 V) | 20 (R5_C) | 0,75 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun.

### Yön sürücüsü kumandası

X8 klemensi ile Yön sürücüsü arası. Dış çap 3,6 mm, boy 0,61 m.

| Damar | X8 klemensi | Yön sürücüsü | mm² |
|---|---|---|---|
| kahverengi | 2C (24 V) | X3-1 (24 V) | 0,5 |
| mavi | 4C (0 V) | X3-2 (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. Mavi damarın X8 ucuna 4 A hat sigortası girer.

### Vana rölesi komutu

Röle modülü ile Vana rölesi arası. Dış çap 2,4 mm, boy 0,11 m.

| Damar | Röle modülü | Vana rölesi | mm² |
|---|---|---|---|
| kahverengi | 15 (R3_NO) | 3 (kontrol +) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: Vana rölesi.

### Pompa rölesi komutu

Röle modülü ile Pompa rölesi arası. Dış çap 2,4 mm, boy 0,13 m.

| Damar | Röle modülü | Pompa rölesi | mm² |
|---|---|---|---|
| kahverengi | 17 (R4_NO) | 3 (kontrol +) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. Klemensin tel aralığı belgede yok: Pompa rölesi.

### Ön sol tarayıcı, besleme damarı

Ön sol tarayıcı ile X8 klemensi arası. Dış çap 2,8 mm, boy 0,21 m.

| Damar | Ön sol tarayıcı | X8 klemensi | mm² |
|---|---|---|---|
| kahverengi | 24 V | 1C (24 V) | 0,5 |
| mavi | 0 V | 3C (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. "Ön sol tarayıcı" kablosunun damarı, kılıfın ucunda ayrılır.

### Ön sağ tarayıcı, besleme damarı

Ön sağ tarayıcı ile X8 klemensi arası. Dış çap 2,8 mm, boy 0,21 m.

| Damar | Ön sağ tarayıcı | X8 klemensi | mm² |
|---|---|---|---|
| kahverengi | 24 V | 1D (24 V) | 0,5 |
| mavi | 0 V | 3D (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. "Ön sağ tarayıcı" kablosunun damarı, kılıfın ucunda ayrılır.

### Arka tarayıcı, besleme damarı

Arka tarayıcı ile X8 klemensi arası. Dış çap 2,8 mm, boy 0,29 m.

| Damar | Arka tarayıcı | X8 klemensi | mm² |
|---|---|---|---|
| kahverengi | 24 V | 2A (24 V) | 0,5 |
| mavi | 0 V | 4A (0 V) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. "Arka tarayıcı" kablosunun damarı, kılıfın ucunda ayrılır.

### Yön açısı, besleme damarı

Yön açısı kodlayıcısı ile X8 klemensi arası. Dış çap 2,4 mm, boy 0,71 m.

| Damar | Yön açısı kodlayıcısı | X8 klemensi | mm² |
|---|---|---|---|
| kırmızı | uç 2 (besleme 10-30 V) | 2D (24 V) | 0,25 |
| mavi | uç 3 (GND) | 5C (0 V) | 0,25 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. "Yön açısı" kablosunun damarı, kılıfın ucunda ayrılır. Kırmızı damarın X8 ucuna 1 A hat sigortası girer.

### Kaldırma yüksekliği, beyaz damar

Yükseklik sensörü ile X9 klemensi arası. Dış çap 1,7 mm, boy 0,15 m.

| Damar | Yükseklik sensörü | X9 klemensi | mm² |
|---|---|---|---|
| beyaz | besleme + | 4A (5 V) | 0,25 |

Denetlendi: tel kalınlığı klemense uyuyor, gerilim iki uçta uygun. "Kaldırma yüksekliği" kablosunun damarı, kılıfın ucunda ayrılır.

## Topraklama

### Çevirici gövde hattı

48/24 V çevirici ile X8 klemensi arası. Dış çap 2,8 mm, boy 0,24 m.

| Damar | 48/24 V çevirici | X8 klemensi | mm² |
|---|---|---|---|
| sarı/yeşil | TB1-1 (FG, gövde) | PE A (toprak, raya basar) | 1,5 |

Denetlendi: tel kalınlığı klemense uyuyor, gövdeye gidiyor. Klemensin tel aralığı belgede yok: 48/24 V çevirici. Toprak klemensi taşıma rayına, ray da şasiye basar.

## Sensör, ışık ve vana

### Uyarı ve ışık

Üst kapak fişi ile Röle modülü arası. Dış çap 5,5 mm, boy 0,70 m.

| Damar | Üst kapak fişi | Röle modülü | mm² |
|---|---|---|---|
| kahverengi | uç 9 | 9 (R0_NO) | 0,5 |
| beyaz | uç 10 | 11 (R1_NO) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### K4 izni, akü şalterine

Röle modülü ile Akü şalteri arası. Dış çap 2,4 mm, boy 1,30 m.

| Damar | Röle modülü | Akü şalteri | mm² |
|---|---|---|---|
| beyaz | 13 (R2_NO) | yardımcı kontak NO, 1. uç | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. Akü şalterine basılınca K4 de bırakır, şarj cihazı robotu beslemeye devam edemez.

### K4 bobini

Akü şalteri ile K4 kontaktörü arası. Dış çap 2,4 mm, boy 0,53 m.

| Damar | Akü şalteri | K4 kontaktörü | mm² |
|---|---|---|---|
| beyaz | yardımcı kontak NO, 2. uç | beyaz bobin teli (yönsüz) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Şarj algılama

Şarj kontakları ile Röle modülü arası. Dış çap 3,6 mm, boy 0,69 m.

| Damar | Şarj kontakları | Röle modülü | mm² |
|---|---|---|---|
| siyah * | hall eksi | 8 (GND) | 0,25 |
| beyaz | hall çıkışı (açık kolektör) | 2 (DI0) | 0,25 |
| kırmızı * | hall beslemesi | 1 (COM0) | 0,25 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Basınç sensörü

Basınç sensörü ile Giriş çıkış modülü arası. Dış çap 5 mm, boy 0,70 m.

| Damar | Basınç sensörü | Giriş çıkış modülü | mm² |
|---|---|---|---|
| mavi | uç 3 (U-) | 1 (AI0+) | 0,34 |
| kahverengi * | uç 1 (U+) | güç fişi V+ | 0,34 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. Modülün içindeki köprü 1. kanalda akım (4-20 mA) konumuna alınır.

### Kızak ışığı

Kızak ışığı ile Röle modülü arası. Dış çap 3,4 mm, boy 1,25 m.

| Damar | Kızak ışığı | Röle modülü | mm² |
|---|---|---|---|
| kahverengi | şerit + | 19 (R5_NO) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Kaldırma yüksekliği

Yükseklik sensörü ile Giriş çıkış modülü arası. Dış çap 4 mm, boy 0,67 m.

| Damar | Yükseklik sensörü | Giriş çıkış modülü | mm² |
|---|---|---|---|
| yeşil | sinyal | 3 (AI1+) | 0,25 |
| kahverengi * | GND | 4 (AI1-) | 0,25 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden. Sensör bir potansiyometre, 5 V ile 0-5 V sinyal verir.

### Işık çizgisi

Işık çizgisi ile Üst kapak fişi arası. Dış çap 4 mm, boy 0,10 m.

| Damar | Işık çizgisi | Üst kapak fişi | mm² |
|---|---|---|---|
| kırmızı | şerit + | uç 9 | 0,5 |
| siyah | şerit - | uç 11 (ek klemens C) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

### Sesli uyarı

Sesli uyarı ile Üst kapak fişi arası. Dış çap 4 mm, boy 0,16 m.

| Damar | Sesli uyarı | Üst kapak fişi | mm² |
|---|---|---|---|
| kahverengi | + | uç 10 | 0,5 |
| mavi | - | uç 11 (ek klemens C) | 0,5 |

Denetlendi: tel kalınlığı klemense uyuyor, çıkış ile giriş aynı türden.

## Köprü telleri

| Nereden | Nereye | mm² |
|---|---|---|
| Bilgisayar, CAN0 yuvası, GND | Bilgisayar, CAN1 yuvası, GND | 0,25 |
| Güvenlik ana modülü, A1 (24 V) | Güvenlik modülü 1, A1 (24 V) | 0,5 |
| Güvenlik modülü 1, A1 (24 V) | Güvenlik modülü 2, A1 (24 V) | 0,5 |
| Güvenlik modülü 2, A1 (24 V) | Güvenlik modülü 3, A1 (24 V) | 0,5 |
| Güvenlik ana modülü, A2 (0 V) | Güvenlik modülü 1, A2 (0 V) | 0,5 |
| Güvenlik modülü 1, A2 (0 V) | Güvenlik modülü 2, A2 (0 V) | 0,5 |
| Güvenlik modülü 2, A2 (0 V) | Güvenlik modülü 3, A2 (0 V) | 0,5 |
| Röle modülü, 10 (R0_C) | Röle modülü, 12 (R1_C) | 0,5 |
| Röle modülü, 12 (R1_C) | Röle modülü, 14 (R2_C) | 0,5 |
| Röle modülü, 14 (R2_C) | Röle modülü, 16 (R3_C) | 0,5 |
| Röle modülü, 16 (R3_C) | Röle modülü, 18 (R4_C) | 0,5 |
| Röle modülü, 18 (R4_C) | Röle modülü, 20 (R5_C) | 0,5 |
| Röle modülü, güç fişi V- | Röle modülü, 8 (GND) | 0,5 |
| Giriş çıkış modülü, 2 (AI0-) | Giriş çıkış modülü, 4 (AI1-) | 0,5 |
| Emniyet rölesi, 13 | Emniyet rölesi, 23 | 0,5 |
| Emniyet rölesi, 23 | Emniyet rölesi, 61 | 0,5 |
| Röle modülü, 1 (COM0) | Röle modülü, 10 (R0_C) | 0,5 |
| X8 klemensi, 5D (0 V) | X8 klemensi, PE B (toprak, raya basar) | 1,5 |
| Yürüme sürücüsü, X3-2 (0 V) | Yürüme sürücüsü, X3-7 (COMI) | 0,5 |
| Vana rölesi, 2 (yük -) | Pompa rölesi, 2 (yük -) | 1 |
| Hidrolik ünite, ek klemens D, 2. delik | Hidrolik ünite, iniş vanası 1 | 1 |
| Hidrolik ünite, ek klemens D, 3. delik | Hidrolik ünite, motor rölesi bobini 1 | 1 |
| Vana rölesi, 4 (kontrol -) | Pompa rölesi, 4 (kontrol -) | 0,5 |

## Uçlara takılan küçük parçalar

| Parça | Bir ucu | Öbür ucu | Neden |
|---|---|---|---|
| ek klemens A, WAGO 221-415 | Üst kapak fişi, uç 1 (ek klemens A) | Üst kapak fişi, uç 1 (ek klemens A) | Üç telin birleştiği yer, kapağın içinde. Fişe tek tel girer. |
| ek klemens B, WAGO 221-413 | Üst kapak fişi, uç 2 (ek klemens B) | Üst kapak fişi, uç 2 (ek klemens B) | İki acil stopun ortak teli. |
| ek klemens C, WAGO 221-413 | Üst kapak fişi, uç 11 (ek klemens C) | Üst kapak fişi, uç 11 (ek klemens C) | Işık ve sesin ortak eksisi. |
| direnç 10 kΩ, 0,25 W | X9 klemensi, 10B (24 V) | Röle modülü, 2 (DI0) | Şarj algılayıcının belgesi istiyor. Moxa girişi NPN bağlantıda, ortak ucu 24 V. Direncin 24 V bacağı yandaki X9'a girer, çünkü modülün ortak ucunda zaten iki tel var. |
| direnç 6,8 kΩ, 0,5 W | K1 kontaktörü, ayna kontağı NC | K1 kontaktörü, bobin - | Ayna kontağı en az 5 mA ister, güvenlik girişi yaklaşık 3 mA çeker. Dirençle birlikte yaklaşık 6,5 mA geçer. |
| direnç 6,8 kΩ, 0,5 W | K2 kontaktörü, ayna kontağı NC | K2 kontaktörü, bobin - | K1'deki ile aynı. |
| varistör, 24 V | X8 klemensi, 8C (fren +) | X8 klemensi, 7C (fren BR-) | Röle frenin akımını kesince çıkan gerilimi yutar. Frenin kapanma süresi ölçülecek. |
| varistör, 24 V | K3 kontaktörü, beyaz bobin teli (yönsüz) | K3 kontaktörü, öbür beyaz bobin teli (yönsüz) | Kontaktörün belgesi diyot yerine varistör öneriyor. |
| varistör, 24 V | K4 kontaktörü, beyaz bobin teli (yönsüz) | K4 kontaktörü, öbür beyaz bobin teli (yönsüz) | K3'teki ile aynı. |
| diyot, 100 V | Hidrolik ünite, iniş vanası 2 | Hidrolik ünite, iniş vanası 1 | Vana kapanırken çıkan gerilimi yutar. Çizgili ucu artıya gelir. |
| diyot, 100 V | Hidrolik ünite, motor rölesi bobini 2 | Hidrolik ünite, motor rölesi bobini 1 | Vanadaki ile aynı. |
| direnç 120 Ω | Yön açısı kodlayıcısı, uç 4 (CAN H) | Yön açısı kodlayıcısı, uç 5 (CAN L) | CAN0 hattının sonu. |
| direnç 120 Ω | Sağ çatal ucu, klemens CAN H | Sağ çatal ucu, klemens CAN L | CAN1 hattının sonu, sağ çatal ucundaki kartın üstünde. |

## Prototipten önce kalanlar

- Yürüme ve yön motorunun, jiroskopun, bilgisayarın CAN0 fişinin ve pompa rölesi bobininin uç bilgisi belgelerde yok ya da çelişkili. Sipariş öncesi üreticilere sorulacak.
- Sürücülerin giriş kondansatörü belgede yok. K1 ve K2 kapanırken çekilen anlık akım masada ölçülecek, gerekirse ön şarj direnci eklenecek.
- Kontaktörlerin, frenin, vananın ve acil stopların gerçekten kestiği masada denenecek. Sırası ve beklenen sonuçlar `data/masa-deneyi.md` içinde.
- Güvenlik devresine makine güvenliği uzmanı bakmadı, güvenlik düzeyi hesaplanmadı. İki hız bilgisi de aynı tekerden geliyor: teker kayarsa ikisi birlikte yanılır. Robot çalışırken yapışan vana rölesi de çatalı indirir. Uzman bu ikisine ayrıca bakacak.

## Kaynak belgeler

- [Ana sigorta (Siemens 3NA3822)](https://www.elemon.com.ar/images/productos/hojas-de-datos/siemens/3na3822.pdf)
- [Kinco FD1X4S el kitabı](https://anaheimautomation.com/media/anaheim/files/manuals/servo/L011807_-_FD4S_User_Manual.pdf)
- [Emniyet rölesi uçları](https://cdn.sick.com/media/docs/0/20/020/operating_instructions_rely_ossd4_en_im0087020.pdf)
- [Kodlayıcı ayırıcı uçları](https://cdn.sick.com/media/docs/9/59/559/mounting_instructions_fx3_ebx3_und_fx3_ebx4_de_en_fr_im0067559.pdf)
- [Moxa klemens sırası](https://pct.wiki.uib.no/images/2/29/Moxa-iologik-e1200-series-manual-v15.10.pdf)
- [Yükseklik sensörü uçları](https://www.micro-epsilon.com/download/manuals/man--wireSENSOR-WPS--en.pdf)
- [Dönüş ölçer uçları](https://lp-research.atlassian.net/wiki/spaces/LKB/pages/1952546817)
