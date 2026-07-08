# El Hareketleriyle Fare/Klavye Kontrolü

Webcam üzerinden el hareketlerini algılayarak Windows'ta **fareyi ve klavyeyi
tamamen elinizle kontrol etmenizi** sağlayan bir masaüstü uygulaması.
[MediaPipe Hand Landmarker](https://developers.google.com/mediapipe) ile el
takibi yapar, [pynput](https://pynput.readthedocs.io/) ile gerçek fare/klavye
olayları üretir ve [PyQt6](https://pypi.org/project/PyQt6/) ile ekranda aktif
modu gösteren şeffaf bir overlay çizer.

> **Platform**: Yalnızca Windows için tasarlanmıştır (ekran boyutu ve fare/klavye
> kontrolü Windows API'lerine dayanır).

## Özellikler

- **Fare Modu** — işaret parmağınızla imleci hareket ettirin; pinch (parmak
  birleştirme) ile sol/sağ/çift tık, yumruk yapıp hareket ettirerek sürükleme.
- **Klavye Modu** — ekranda beliren sanal QWERTY klavyede parmağınızla gezinip
  pinch ile tuşlara basın.
- **Medya Modu** — pinch tutup elinizi döndürerek ses seviyesini ayarlayın
  (potansiyometre/tekerlek mantığı); sağ/sol el yumruğuyla Reels tarzı
  içerikte ileri/geri gidin.
- El hareketlerindeki doğal titremeyi azaltmak için [One Euro Filter](https://cristal.univ-lille.fr/~casiez/1euro/)
  kullanılır.
- Aktif modu ve geri bildirimi gösteren şeffaf, tıklamalara kapalı (click-through)
  bir ekran katmanı (overlay).

## Hızlı Başlangıç

1. Bu depoyu indirin/klonlayın.
2. **`setup.bat`** dosyasına çift tıklayın. Bu betik:
   - Bilgisayarınızda Python 3.10'u bulur (yoksa nereden indireceğinizi söyler),
   - Bir sanal ortam (`venv`) oluşturur,
   - Gerekli tüm paketleri (`requirements.txt`) otomatik kurar.
3. Kurulum bitince **`run.bat`** dosyasına çift tıklayarak uygulamayı başlatın.

Elle kurmak isterseniz veya Windows dışı bir yardımcı araçla (PowerShell/terminal)
çalışıyorsanız, aşağıdaki [Elle Kurulum](#elle-kurulum) bölümüne bakın.

### Gereksinimler

- Windows 10/11
- **Python 3.10** (mediapipe, bu yazı itibarıyla daha yeni Python sürümleriyle
  uyumlu olmayabiliyor — `setup.bat` bunu sizin için kontrol eder)
- Bir webcam

## Elle Kurulum

```powershell
py -3.10 -m venv venv
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\python.exe -m pip install -r requirements.txt
```

Çalıştırmak için:

```powershell
cd src
..\venv\Scripts\python.exe main.py
```

**VS Code kullanıyorsanız**: interpreter olarak `venv\Scripts\python.exe`'yi
seçin (proje `.vscode/settings.json` içinde bunu zaten varsayılan olarak
ayarlar).

**Çıkış**: küçük "Hand Tracking - Debug" penceresi odaktayken `q` tuşuna basın.

## Mod Geçişleri

Uygulama **Fare Modu**yla başlar. Mod değiştirmek için **iki elinizi birden**
kameraya gösterin — tek elle çalışırken hiçbir mod geçiş kontrolü yapılmaz,
bu yüzden normal kullanım sırasında yanlışlıkla mod değiştirmeniz mümkün
değildir.

İki el görününce, ellerinizden birinin pozuna göre ~1.2 saniye içinde hedef
mod belirlenir (ekranda geri sayım gösterilir):

| Poz (iki elden biri/ikisi) | Hedef Mod |
|---|---|
| **İki el birden yumruk** | Medya Modu |
| **Sadece bir el yumruk** | Klavye Modu |
| **Açık avuç** | Fare Modu |

## Gesture Haritası

### 🖱️ Fare Modu
| Hareket | Aksiyon |
|---|---|
| İşaret parmağı ucu | İmleç konumu |
| Başparmak + işaret parmağı pinch | Sol tık |
| Başparmak + orta parmak pinch | Sağ tık |
| Başparmak + yüzük parmağı pinch | Çift tık |
| Yumruk + hareket ettirme | Sürükleme (yumruk açılınca bırakılır) |

### ⌨️ Klavye Modu
| Hareket | Aksiyon |
|---|---|
| İşaret parmağı | Sanal klavye üzerinde gezinme |
| Başparmak + işaret parmağı pinch | Üzerindeki tuşa basma |

### 🎬 Medya Modu
| Hareket | Aksiyon |
|---|---|
| Sağ el yumruk | Sonraki (Reels tarzı ileri) |
| Sol el yumruk | Önceki (Reels tarzı geri) |
| Pinch (başparmak+işaret) TUTARKEN orta/yüzük/serçe parmak açık + eli döndürme | Ses seviyesi artır/azalt |

## Proje Yapısı

```
HandGestureControl/
├── setup.bat              # Otomatik kurulum (venv + paketler)
├── run.bat                # Uygulamayı başlatır
├── requirements.txt        # Python bağımlılıkları
├── models/
│   └── hand_landmarker.task  # MediaPipe'ın resmi el modeli
└── src/
    ├── main.py              # Kamera döngüsü + PyQt6 entegrasyonu, debug penceresi
    ├── hand_tracker.py       # MediaPipe Hand Landmarker sarmalayıcı + el yönü (sağ/sol)
    ├── gestures.py           # Parmak durumu, poz sınıflandırma, pinch/hold algılayıcıları
    ├── motion.py             # SwipeDetector — mesafe/zaman pencereli kaydırma algılama
    ├── rotation.py           # Pinch + el döndürme (rotary encoder) - ses kontrolü
    ├── smoothing.py          # One Euro Filter — titreme azaltma
    ├── mapping.py            # Kamera karesi <-> ekran koordinat eşleme
    ├── mouse_controller.py   # pynput fare kontrolü
    ├── keyboard_controller.py# pynput klavye kontrolü
    ├── keyboard_layout.py    # Sanal QWERTY klavye düzeni
    ├── mouse_mode.py         # Fare Modu mantığı
    ├── keyboard_mode.py      # Klavye Modu mantığı
    ├── media_mode.py         # Medya Modu mantığı
    ├── shortcut_mode.py      # (şu an devre dışı, bkz. CHANGELOG.md)
    ├── mode_manager.py       # Modlar arası geçiş state machine'i
    └── overlay.py            # PyQt6 şeffaf, tıklamaya kapalı overlay
```

## Sorun Giderme

**"ModuleNotFoundError" alıyorum** — Uygulamayı sistem Python'ıyla değil,
projenin kendi `venv`'iyle çalıştırdığınızdan emin olun (`run.bat` bunu
otomatik yapar).

**Klavye ekranda görünmüyor** — Ekran ölçeklendirmeniz (%125/%150 gibi) bazı
kurulumlarda soruna yol açabilir; bu proje Qt'nin yüksek-DPI ölçeklendirmesini
zaten devre dışı bırakıyor, ama yine de sorun yaşarsanız Windows ekran
ölçeğinizi %100'e çekip tekrar deneyin.

**Sağ/sol el karışıyor** — Kamera görüntüsü ayna gibi çevrildiği için el yönü
tespiti bir düzeltme içeriyor (`hand_tracker.py: get_handedness_labels()`).
Ters geldiğini fark ederseniz o fonksiyondaki tek satırlık düzeltmeyi
kaldırmanız yeterli.

Daha fazla teknik detay ve geliştirme sürecindeki tasarım kararları için
[CHANGELOG.md](CHANGELOG.md) dosyasına bakın.

## Lisans

[MIT](LICENSE)
