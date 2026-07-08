# Geliştirme Günlüğü

Bu dosya, projenin geliştirme süreci boyunca yapılan tur tur düzeltmeleri ve
alınan tasarım kararlarını kronolojik olarak belgeler. Güncel/nihai davranış
için ana [README.md](README.md)'ye bakın.

## Kendi Kararım Aldığım Noktalar

Orijinal talimatta bazı noktalar "geliştirme sırasında netleştirilecek" olarak bırakılmıştı. Aşağıdaki kararlar geliştirme sırasında verildi:

1. **Yumruk çakışması**: Talimatta hem "Yumruk -> Klavye Moduna geçiş" hem de Fare Modu içinde "Yumruk + hareket -> Sürükleme" var, bu ikisi çelişiyordu. Çözüm: yumruk yapıp **hareket ettirirsen** sürükleme olur; mod geçişleri artık ayrıca iki el ile yapılıyor (bkz. Beşinci Tur).
2. **Ses kontrolü gesture'ı**: Talimatta "karar verilecek" denmişti. Sonunda pinch+döndürme (potansiyometre/rotary encoder tarzı) seçildi.
3. **Medya Moduna giriş/çıkış pozu**: Talimatta belirtilmemişti, birkaç iterasyon sonunda "iki el birden yumruk" (mod seçimi) olarak netleşti.
4. **Reels kaydırma jesti**: Talimatta "aşağı/yukarı hızlı hareket" öneriliyordu; güvenilirlik sorunları nedeniyle sonunda "sağ el yumruk = sonraki, sol el yumruk = önceki" tasarımına geçildi (bkz. On Birinci Tur).

## Ayarlanabilir Parametreler

- `mouse_mode.py`: `STATIONARY_HOLD_SECONDS`, `STILL_WINDOW_SIZE`, `STILL_EXTENT_THRESHOLD` (yumruk sürükleme ayrımı)
- `mode_manager.py`: `TWO_HAND_HOLD_SECONDS`, `TWO_HAND_GRACE_FRAMES`
- `gestures.py`: `finger_states` içindeki `1.1` çarpanı (parmak açık/kapalı hassasiyeti), `PinchClickDetector` eşikleri
- `motion.py`: `SwipeDetector` içindeki `distance_threshold`, `cooldown`, `settle_extent`
- `mapping.py`: `ACTIVE_MARGIN`
- `smoothing.py`: `min_cutoff`, `beta` (One Euro Filter)
- `media_mode.py`: `VOLUME_ENGAGE_THRESHOLD`, `VOLUME_RELEASE_THRESHOLD`, `REELS_COOLDOWN_SECONDS`
- `rotation.py`: `PinchRotationEncoder.step_degrees`

## Henüz Yapılmayanlar / Notlar

- **Kalibrasyon adımı** (ilk çalıştırmada el boyutu/kamera mesafesi ölçümü) uygulanmadı — `hand_scale()` normalizasyonu (bilek-işaret parmağı kökü mesafesi) bu ihtiyacın büyük kısmını zaten karşılıyor, ama kişiye özel kalibrasyon eklenmedi.
- **Kısayol Modu** (iki el ile Enter/Backspace/ok tuşu) şimdilik devre dışı — iki el artık sadece mod seçimi için kullanılıyor. `shortcut_mode.py` dosyası duruyor, ileride farklı bir tetikleyiciyle geri eklenebilir.

---

## İkinci Tur Düzeltmeler (canlı test geri bildirimi sonrası)

1. **Klavye moduna geçilememesi**: Başparmak-yukarı (medya modu geçişi) artık sadece FARE ve MEDYA modlarındayken kontrol ediliyor (`mode_manager.py`) — klavye modunda yazarken oluşan geçici pozlar artık medyaya sıçratmıyor. Ayrıca yumruk-sabitlik tespiti tek bir başlangıç noktasına göre değil, kayan bir pencere (son 8 kare) üzerinden ölçülüyor (`mouse_mode.py`), böylece ufak titreşim artık sürüklemeyi yanlışlıkla tetiklemiyor.
2. **Aynı yere ikinci tık atılamaması**: `PinchClickDetector`'da tıklamanın tekrar tetiklenebilmesi artık tam ayrılmayı değil, sadece `click_threshold`'un üstüne çıkmayı bekliyor (`gestures.py`). Bu hem art arda tıklamayı hem de çift tıklamayı (iki hızlı tık = Windows'un doğal çift tık algısı) mümkün kılıyor.
3. **Medya modu algılama sorunu**: Artık swipe algılama sadece "işaret parmağı açık" şartıyla sürekli besleniyor; "reels mi ses mi" ayrımı yalnızca tetiklenme anında bakılıyor (`media_mode.py`). Önceden hızlı hareket sırasında parmak durumu kararsızlaşınca geçmiş sürekli sıfırlanıyordu.
4. **Kısayol modunda ok tuşlarının çalışmaması**: Aynı sebep/çözüm — yatay kaydırma artık "açık avuç" yerine daha gevşek "yumruk değil" şartına bağlı (`shortcut_mode.py`).

## Üçüncü Tur Düzeltmeler (canlı test geri bildirimi sonrası)

1. **Klavye hiç görünmüyordu (asıl kök neden)**: Muhtemel sebep, `%125/%150` gibi ölçekli Windows ekranlarında Qt'nin kendi yüksek-DPI ölçeklendirmesi ile `mouse_controller.py`'nin kullandığı FİZİKSEL piksel koordinatları (GetSystemMetrics) arasındaki uyumsuzluk — bu durumda overlay/klavye ekranın görünür alanının dışına çiziliyordu. `main.py`'de `QApplication` oluşturulmadan önce Qt'nin DPI ölçeklendirmesi tamamen kapatıldı, böylece her şey tutarlı şekilde fiziksel piksel kullanıyor. Ayrıca `overlay.py`'ye `WA_NoSystemBackground`, şeffaf stylesheet ve her güncellemede `raise_()` eklendi (bazı Windows kurulumlarında overlay'in arka planda kalmasını önlemek için).
2. **Reels'te sonraki/önceki karışması**: `motion.py`'deki `SwipeDetector` tamamen yeniden yazıldı. Eski tasarım sabit bir pencerenin ilk/son örneğine bakıyordu; gerçek bir "fiske" hareketinin hemen ardından elin doğal geri sekmesi pencerenin son örneğine denk gelirse yön ters hesaplanabiliyordu. Yeni tasarım, sabit bir "çapa" noktasından itibaren kısa sürede (`max_window`) yeterli mesafe (`distance_threshold`) katedilir katedilmez, **o anki yönle anında tetiklenir** — kuyruktaki geri sekme artık yönü bozamıyor.
3. **Ses açma/kapama artık pinch + el döndürme (potansiyometre tarzı)**: `rotation.py` (yeni dosya) — başparmak+işaret pinch tutulduğu sürece elin döndürülme açısı izleniyor, her `step_degrees` (12°) dönüşte bir ses tiği (`volume_up`/`volume_down`) üretiliyor. Bu, mutlak açı eşlemesi yapan gerçek bir potansiyometreden farklı olarak **göreceli/artımlı** çalışıyor (bir fare tekerleği gibi) — kalibrasyon veya sabit bir "0 derece" referansı gerektirmiyor, elin başlangıç yönelimi önemli değil.
4. **Mod geçişleri artık daha net ve toleranslı**: Yeni `HoldTrigger` sınıfı (`gestures.py`) ile tüm geçişler 1.0sn'den **1.5sn**'ye çıkarıldı, ayrıca üst üste birkaç karelik (varsayılan 3) yanlış algılamayı tolere ediyor — yani elini tutarken oluşan tek karelik bir titreme artık bekleme sayacını sıfırdan başlatmıyor. Ekranda geri sayım da gösteriliyor ("BAŞPARMAK YUKARI (0.8s)" gibi) böylece geçişin ne zaman tetikleneceğini görebiliyorsun.

## Dördüncü Tur Düzeltmeler (canlı test geri bildirimi sonrası)

1. **Medya modunda yön hâlâ "bir ileri bir geri" yapıyordu**: Kök neden, `SwipeDetector`'ın cooldown süresince çapa noktasını sürekli güncel konuma kaydırmasıydı — bu, gerçek fiskeden hemen sonraki doğal geri sekmeyi (recoil) yeni bir jest sanıp TERS yönde tetikliyordu. Çözüm: yeni bir çapa artık sadece el gerçekten **durgunlaştığında** kuruluyor (`motion.py`, `_is_settled()`).
2. **Açık avuç fare moduna dönüş jesti çok kolay tetikleniyordu**: Açık avuç, klavye/medya modundaki normal el hareketleriyle (parmakları uzatıp tuşlara uzanmak, vb.) çok sık örtüşüyordu. Bunun yerine **sadece serçe parmağı açık, diğerleri kapalı** gibi günlük kullanımda neredeyse hiç kendiliğinden oluşmayan bir poz kullanıldı (sonraki turlarda bu mekanizma iki-el temelli mod seçimiyle değiştirildi).
3. **Klavye modu sürekli kapanıyordu**: Kök neden — çıkış jesti için bekleme sayacı sayarken (henüz tetiklenmeden) `mode_manager.py` erken dönüp klavye düzenini `None` olarak bildiriyordu, bu da overlay'in klavyeyi her seferinde gizlemesine yol açıyordu.
4. **Kısayol Modu artık "duraklatma" gibi davranıyor**: Klavye modundayken ikinci eli kaldırıp bir kısayol yaptığında, eli indirince Klavye Moduna geri dönülüyor (klavye hiç kapanmamış gibi).

## Beşinci Tur — Mod Geçişleri Yeniden Tasarlandı

1. **Mod geçişleri artık iki el gerektiriyor**: Tek elle çalışırken (Fare/Klavye/Medya) artık HİÇBİR mod-geçiş kontrolü yapılmıyor — sadece iki el birden görününce (`mode_manager.py`) hangi moda geçileceği belirleniyor, ~1.2sn tutulunca geçiliyor. Bu, "sürekli mod değişimi" sorununu kökten çözdü çünkü artık tek elin normal kullanımı sırasında yanlışlıkla mod değiştirme İMKANSIZ (iki el şart).
2. **Kısayol Modu şimdilik devre dışı**: İki el artık sadece mod seçimi için kullanıldığından, Enter/Backspace/ok tuşu kısayolları geçici olarak kaldırıldı.
3. **Reels'te yön hâlâ karışıyordu**: Kök neden daha derindi — `SwipeDetector` cooldown süresince "durgunluk" ölçümünü SABİT KARE SAYISINA göre yapıyordu, bu da kamera kare hızına bağlı olarak yetersiz kalabiliyordu. `motion.py` artık gerçek zamana dayalı bir pencere (`settle_window`, son 150ms) kullanıyor — kare hızından bağımsız, daha tutarlı.
4. **Fare bazen yanlışlıkla çift tıklıyordu**: Kök neden, pinch mesafesinin `click_threshold` sınırı civarında "sekmesi" (titreme) idi. Çözüm: `PinchClickDetector`'a `retrigger_threshold` eklendi (`gestures.py`). Ayrıca **gerçek çift tık için ayrı bir gesture** eklendi: başparmak + yüzük parmağı pinch.
5. **Fare Modu hariç eşikler gevşetildi**: Fare Modu'nun pinch/sürükleme eşiklerine dokunulmadı. Klavye Modu'nun tuşa-basma pinch'i ve Medya Modu'nun ses-devreye-alma pinch'i daha gevşek eşiklerle daha kolay tetiklenecek şekilde ayarlandı.

## Altıncı Tur — Medya/Klavye Karışması Kök Neden Düzeltmesi

1. **Medya modu hiç tetiklenmiyordu**: Kök neden — "başparmak yukarı" pozunun şartı (`diğer 4 parmağın kapalı olması`) ile "yumruk" pozunun şartı BİREBİR AYNIYDI (`gestures.py`). Kod, iki el kontrolünde önce yumruğu kontrol ettiğinden, başparmak-yukarı yapan bir el her zaman önce "yumruk/KLAVYE" olarak algılanıyor, MEDYA'ya hiçbir zaman geçilemiyordu. Çözüm: `is_thumbs_up` tamamen kaldırıldı, yerine **iki el birden yumruk = MEDYA, sadece bir el yumruk = KLAVYE** ayrımı kullanıldı — geometrik olarak net, belirsizlik yok.

## Yedinci Tur (canlı test geri bildirimi sonrası)

1. **Ses ayarı artık diğer 3 parmağın açık olmasını da gerektiriyor**: Önceden sadece başparmak+işaret pinch yeterliydi, bu da Reels kaydırma sırasındaki rastgele el duruşlarıyla karışabiliyordu. Artık ses moduna girmek için pinch TUTARKEN orta/yüzük/serçe parmaklarının da açık olması gerekiyor (`three_fingers_open`).
2. **Reels kaydırma artık işaret parmağı değil, bileğin/elin genel konumu izleniyordu (geçici çözüm)**: Sonraki turlarda tamamen farklı bir yaklaşıma (el yönü + yumruk) geçildi.
3. **Her Reels kaydırmadan sonra belirgin bir bekleme süresi eklendi**: `REELS_COOLDOWN_SECONDS = 0.9`.

## Sekizinci Tur — Reels Denemesi: El Döndürme (Rotasyon)

Konum tabanlı (bilek hareketi) Reels tespiti güvenilir çalışmadığından, **el döndürme açısı** (ses kontrolünde kullanılanla aynı ölçüm yöntemi) denendi: `RotationSwipeDetector` (`motion.py`), saat yönü = sonraki, saat yönü tersi = önceki. (Bu yaklaşım sonraki turlarda terk edildi, bkz. Onuncu/On Birinci Tur.)

## Dokuzuncu Tur — Reels Hâlâ Çalışmıyordu: Teşhis Modu + İki Sinyal Birden

Art arda dört farklı algoritma denemesine rağmen sorun sürdüğünden, ekranda canlı teşhis bilgisi eklendi ve hem konum hem açı tabanlı tespit aynı anda aktif edildi (hangisi önce tetiklenirse). Ayrıca önemli bir açık soru gündeme geldi: hedef uygulama (örn. Instagram web) gerçekten ok tuşlarıyla mı gezmiyor, yoksa jest mi algılanmıyor?

## Onuncu Tur — Reels: El Yönü (Sağ/Sol) + Basit Yukarı Hareket

Rotasyon/açı yaklaşımı hem kararsız hem de doğal olmayan bir hareket gerektirdiğinden, MediaPipe'ın el yönü (handedness) bilgisi kullanılmaya başlandı (`hand_tracker.py: get_handedness_labels()` — kamera aynalandığı için ham etiket ters çevriliyor). Reels, SAĞ EL yukarı hareket = sonraki, SOL EL yukarı hareket = önceki şeklinde tasarlandı.

## On Birinci Tur — Reels: Performans/Doğruluk için Yumruğa Geri Dönüş (NİHAİ)

Basit yukarı hareket yerine, daha güvenilir/kararlı olan **yumruk pozuna** geri dönüldü:

1. **SAĞ EL yumruk = sonraki reel, SOL EL yumruk = önceki reel** (`media_mode.py`). El yönü tespiti (Onuncu Tur'da eklenen `get_handedness_labels()`) aynen kullanılıyor.
2. Yumruk, `EdgeTrigger` ile tek seferlik algılanıyor (basılı tutma değil) ve `REELS_COOLDOWN_SECONDS=0.9` ile tetiklemeler arası soğuma süresi korunuyor.
3. Artık kullanılmayan `SwipeDetector`/konum tabanlı reels kodu `media_mode.py`'den kaldırıldı.

Bu, projenin şu anki (nihai) Reels mekanizmasıdır.
