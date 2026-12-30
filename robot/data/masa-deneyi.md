# SSLift masa deneyi

Robot toplanmadan önce elektrik parçaları masada bağlanıp denenir. Bu liste kâğıt üstünde hazırlandı, hiçbir adım daha yapılmadı. Beklenen sonuç çıkmazsa sonraki adıma geçilmez. Deneme için takılan her köprü ve sökülen her tel, sonraki adımdan önce eski hâline getirilir ve yazılır.

**Dikkat.** Akü kısa devrede kaynak makinesi gibi akım verir. İlk denemeler akü yerine akımı 5 A'e sınırlanmış 48 V güç kaynağıyla yapılır. Yüzük ve saat çıkarılır, yalıtımlı alet kullanılır, tekerler ve pompa mili boşta döner. Yanında ikinci bir kişi durur.

Gerekenler: 0-65 V, 5 A ayarlı güç kaynağı, multimetre, akım pensi (doğru akım), iki kanallı osiloskop, doğru akım pensi probu, 24 V güç kaynağı, 10 ohm 100 W direnç.

## 1. Gerilim vermeden

| Adım | Ne yapılır | Beklenen |
|---|---|---|
| 1.1 | Her kablonun iki ucu [kablo rehberine](kablo-rehberi.md) göre tek tek ölçülür | Doğru uçta 1 ohm altı, komşu uçta açık devre |
| 1.2 | 48 V artı ile eksi arası, 24 V artı ile eksi arası ölçülür | Kısa devre yok |
| 1.3 | 48 V artı ile gövde, 24 V artı ile gövde arası ölçülür | Açık devre |
| 1.4 | 24 V eksisi ile gövde arası ölçülür | 1 ohm altı, tek bağlantı X8'deki toprak klemensi. O çıkarılınca açık devre |
| 1.5 | Yürüme ve yön motoru, jiroskop, CAN0 fişi ve pompa rölesi bobini üreticinin gönderdiği uç bilgisiyle karşılaştırılır | Kablo rehberiyle aynı. Değilse önce rehber düzeltilir |

## 2. Yalnız 24 V

| Adım | Ne yapılır | Beklenen |
|---|---|---|
| 2.1 | Sigortalar tek tek takılır, her hattın akımı ölçülür | Sürekli akım hiçbir hatta sigortanın %80'ini geçmez. K1 ve K2 çekerken 0,2 saniyelik 4,2 A normaldir |
| 2.2 | Güvenlik ağı kurulur, iki acil stop bırakılır, başlatmaya basılır | Emniyet rölesi çeker, K1 ve K2 çeker |
| 2.3 | Sol acil stop, sonra sağ acil stop | İkisinde de K1, K2 ve fren bırakır. Düğme geri çekilince kendiliğinden başlamaz |
| 2.4 | Her tarayıcının koruma alanına girilir | K1, K2 ve fren bırakır |
| 2.5 | K1'in, sonra K2'nin ayna kontak teli çıkarılır | Robot yeniden başlatılamaz |
| 2.6 | Frenin gerilimi kesilir, motor mili elle döndürülmeye çalışılırken milin durduğu an kodlayıcıdan okunur | Gerilimin kesilmesi ile milin tutulması arasındaki süre yazılır, durma mesafesi hesabı bununla yenilenir |
| 2.7 | K1 ve K2 birlikte çekerken 24 V hattına bakılır | Gerilim 21 V altına düşmez |

## 3. 48 V, akımı 5 A'e sınırlı kaynakla

| Adım | Ne yapılır | Beklenen |
|---|---|---|
| 3.1 | Akü şalteri basılı, bara gerilimi ölçülür | 0 V |
| 3.2 | Şalter çekilir, 10 ohm direnç üzerinden K1 ve K2 kapatılır, sürücü girişindeki gerilimin yükselişi osiloskopla kaydedilir | Yükselme süresinden sürücülerin giriş kondansatörü hesaplanır. Akünün iç direnciyle tepe akım 150 A'i geçecekse aküden önce ön şarj direnci eklenir |
| 3.3 | K1 elle basılı tutulur (yapışmış gibi), acil stop | Yürüme sürücüsünün beslemesi yine kesilir. Aynısı K2 ile tekrarlanır |
| 3.4 | Emniyet rölesi bırakılmışken vana ve pompa komutu verilir | Vana ve pompa rölesi çekmez |
| 3.5 | Yarı iletken vana rölesinin iki ucu köprülenir, komut verilmez, sonra acil stop | Acil stopta vana kapanır. Acil stoptan önce kapalı kalmaz, bu yüzden bu adımda çatal yüksüz ve destekli durur |
| 3.6 | K4 kapalıyken dıştaki şarj uçları ölçülür, sonra K4 çekili ve şalter basılı ölçülür | İlkinde şarj uçlarında gerilim yok. İkincisinde artı barada gerilim yok |
| 3.7 | K4 elle basılı tutulur (yapışmış gibi), şalter basılı | Artı bara 0 V. Şarj uçları bu arızada aküye bağlı kalır, bu yüzden uçlara dokunulmaz ve robot hizmete alınmaz |
| 3.8 | K1 ve K2 sökülü, kaynak doğrudan sürücüye bağlı. Fren direnci eşiği önce 54 V'a ayarlanıp denenir, sonra 60 V'a alınır, kaynak yavaşça yükseltilir | Direnç 58 V'ta girmez, 60 V'u geçmeden girer. Girmezse eşik düşürülür, çünkü K1 ve K2'nin sınırı 60 V |

## 4. Akü ve şarj cihazıyla

| Adım | Ne yapılır | Beklenen |
|---|---|---|
| 4.1 | Üreticinin yazılı onayı alınmadan şarj cihazı bağlanmaz | Onay dosyada |
| 4.2 | Ana sigorta takılır, yürüme motoru boşta döndürülür | Akım ve ısınma yazılır |
| 4.3 | Motor dönerken acil stop | Fren kapanır, motor durur, süre yazılır |
| 4.4 | Pompa 10 saniye çalıştırılır | Akım 30 A sigortanın altında, sigorta yuvası elle tutulacak sıcaklıkta |
| 4.5 | Şarj sırasında akü şalterine basılır | Şarj kesilir, bara 0 V olur |

Bu deney güvenlik belgesi yerine geçmez. Sonuçlarla birlikte güvenlik devresine makine güvenliği uzmanı bakar.
