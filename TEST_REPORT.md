# AstraOS 0.4.1 doğrulama raporu

`AstraOS-0.4.1.iso` ([SHA-256 dosyası](build/AstraOS-0.4.1.iso.sha256)) 3.644.325.888 bayttır. SHA-256 değeri `c8f63289d322326c8be948f88a0d66fd0ffa05a0b1f402115b5afe49e10a5e58`. Girdi, doğrulanmış AstraOS 0.1 kalıbıdır. Testler izole bulutta yürütüldü.

- `tests/check-image.py` ile 194 dosya, bağlantılar, izinler, iki önyükleme kaydı ve iki dilde normal ve uyumlu grafik girdileri doğrulandı. Oracle VBoxManage 7.2.24 ile DVD olarak okunan tüm kalıp ve indirme sunucusunun yerel HTTP çıktısı aynı SHA-256 değerini verdi. Son 8 baytı isteyen HTTP isteği de 8 bayt döndürdü.
- 27 çevrimdışı sohbet testi, dört GRUB yapılandırma testi, dört VirtualBox ekran yardımcısı testi ve dört ağ tanılama testi geçti. `ASTRA_WORKSPACE_ROUNDS=3 bash tests/desktop-suite.sh` başarıyla tamamlandı. Xvfb ve Xfwm4 altında 800 × 600, 1024 × 768 ve 1366 × 768 boyutlarında çubuk ve sohbet paneli sınandı. Ek 1024 × 768 denemeleri dosya, grafik, VTE, bağlam menüleri, gönderim onayı ve örnek verilerle hesap değişimini kapsadı.
- QEMU TCG BIOS, iki sanal işlemci, 2 GiB RAM, SVGA II 16 MiB, AC97, e1000 ve boş 20 GiB SATA VDI ile [varsayılan uyumlu grafik](docs/screenshots/v041-menu.png) 800 × 600 masaüstünü açtı. [Terminalde](docs/screenshots/v041-qa.png) VBoxClient 7.2.24 çalıştı, PipeWire client.conf bulundu, dpkg --audit çıktı vermedi ve PulseAudio ses sunucusu olarak kaldı. Tek seferlik paket hazırlama servisi VTE ve PipeWire için tek dpkg işlemi kullanır.
- İlk denemede Calamares stil tablosu eksik olduğundan kapanıyordu. Tablo geri eklendi ve kalıp testine denetim kondu. Son ISO’da [Türkçe karşılama](docs/screenshots/v041-tr.png), konum, klavye ve [disk seçimi](docs/screenshots/v041-disk.png) sayfaları pencere taşımadan kullanılabildi. Kurulum hedefi seçilmedi.
- Bu BIOS denemesinde masaüstü yaklaşık 10 dakika içinde göründü. Emülasyonda açılışın hızlandığı gösterilemedi. Yaklaşık üç saat sonra kilit ekranı görüldü. Giriş denemesi sırasında bir kez parola hatası alındı. Tekrar denemede duvar kâğıdı geldi, görev çubuğuna dönüş teyit edilmedi. ACPI kapatma sinyalinin ardından Enter gönderilmeden makine kapandı. Bu denemede tepsi takibi kapanışın tamamını kapsamadı.
- QEMU TCG UEFI, dört sanal işlemci, 8 GiB RAM, standart VGA ve boş 24 GiB sanal disk ile 1280 × 800 masaüstü açıldı. [Terminal açıkken 10 saniyelik ölçümde](docs/screenshots/v041-metrics.png) ortanca RAM 734,8 MiB ve işlemci %0,375 çıktı. Bunlar yalnızca konuk ölçümleridir. Super + L ile kilitlenip Live parolası girildiğinde [açık terminal ve çubuk geri geldi](docs/screenshots/v041-unlock.png).
- UEFI oturumunda ACPI güç sinyali [kapatma menüsünü](docs/screenshots/v041-power.png) açtı. Shut Down düğmesinden sonra QEMU yaklaşık 23 saniyede, Enter gönderilmeden kapandı. Sinyalden önce başlatılan QMP izlemesinde 43 saniyede 138 kez sorgulanan sanal DVD takılı kaldı. Tepsinin açıldığı gözlenmedi. 0.4’teki 104 saniyelik gözlem başka profildeydi. Süreleri doğrudan karşılaştırmayın.
- Ağ tanılamasında DNS başarılıydı ancak deb.debian.org için doğrudan TCP bağlantısı “Network is unreachable” hatası verdi. TLS aşamasına ulaşılamadı. Gerçek OpenAI oturumu ve çevrimiçi sohbet sınanmadı.

**Sınırlar.** Buluttaki VirtualBox çekirdek sürücüsü eksik. Gerçek VirtualBox başlatması, otomatik pencere boyutlandırma, fiziksel cihaz, 0.4.1 ile tam disk kurulumu ve kurulum sonrası GRUB sınanmadı. GRUB testleri örnek donanım dizinlerini kullanır. [Kalıcı kurulum ve dosya koruma deneyi](docs/VIRTUALBOX.md) önceki 0.4 sürümüne aittir. Live oturum geçicidir.

---

# AstraOS 0.4 doğrulama raporu

## Sürüm ve kapsam

Kalıp 3.640.524.800 bayt. SHA-256 değeri `0fc881b673f81fd5993ac905b3fb33a6ce1a7c4ed34e41a1c13c6561a279f2ff`. İzole bulutta doğrulanmış 0.1 kalıbı girdi olarak kullanıldı. `tests/check-image.py` 176 dosyayı, izinleri, sembolik bağlantıları, Live katman özetlerini, BIOS ve UEFI kayıtlarını ve açılış menülerini doğruladı.

## Arayüz ve görev çubuğu

- Xfwm4 ve Xvfb ile 800×600, 1024×768 ve 1366×768 boyutlarında görev çubuğu, uygulama menüsü, pencereler, çalışma alanları, bildirimler, ayarlar ve Ask ChatGPT sınandı. İlk testte 1366 piksel genişlikte pencerenin 404 piksellik iç alanına 12 piksellik yeniden boyutlandırma alanı eklenince önceki 410 piksel sınırı aşıldı. Test artık iç ve dış boyutları ayrı denetliyor. Panel ekranın sağına hizalanıyor ve ekranın yarısından azını kaplıyor.
- Çalışma alanı değişimlerinde bazen görev çubuğunda önceki pencere listesi kalıyordu. İlk düzeltmenin ardından 20 turluk denemenin 9. dönüşünde sorun yeniden görüldü. Xlib kuyruğunda GLib'in kaçırdığı olayları kontrol eden ikinci düzeltmeden sonra 1366×768 üzerinde 20 gidiş ve 20 dönüş geçti. Üç ekran boyutunda üçer tur içeren tam test dizisi de geçti. Testlerin her adımında en fazla dört saniye beklendi. Bu bir kare hızı ölçümü değildir.
- [Koyu başlangıç ekranı](docs/screenshots/v04-dark.png) ve [örnek sohbet](docs/screenshots/v04-chat-test.png) Xvfb üzerinde yerel uygulamadan alındı. Giriş için geçici anahtarlar ve yanıtlar için örnek veriler kullanıldı. 27 sohbet testi geçti. Üç hızlı işlem taslak metnini korudu. Kullanıcı onayı olmadan ileti gönderilmedi. Dosya, CSV satırı, editör, notlar ve VTE seçimi tek panele ulaştı.

Tekrar çalıştırmak için izole test ortamında aşağıdaki komutlar kullanılabilir.

```sh
/usr/bin/python3 -B -m unittest discover -s tests -p 'chat_*.py'
ASTRA_WORKSPACE_ROUNDS=3 bash tests/desktop-suite.sh
python3 tests/check-image.py build/AstraOS-0.4.iso
```

## QEMU Live

İki profil de aynı ISO ve her biri için ayrı, boş birer sanal diskle sırayla çalıştırıldı.

- **BIOS, 2 vCPU ve 4 GiB, Türkçe.** Görev çubuğundan [Ask ChatGPT](docs/screenshots/v04-panel.png) açıldı. [Uygulama menüsü](docs/screenshots/v04-launcher.png) ve Dosyalar panelle birlikte kullanıldı. Dosyalar → Örnekler → `sales-q3.csv` yolu Astra Veri’yi açtı. [Grafik](docs/screenshots/v04-chart.png) sekmesinde beş şehir için sütunlar ve toplamlar göründü. Yalova 49.310 ve Bursa 23.500 olarak okundu.
- **UEFI, 4 vCPU ve 8 GiB, İngilizce.** Ctrl + Alt + T ile Astra Terminal, Ctrl + Super + Space ile Ask ChatGPT açıldı. Panel sağa yerleşti. Alt + Tab ile terminale dönüldü. [Performans raporu](docs/PERFORMANCE.md) iki durumun ölçümünü içerir.

## Sınırlar

- Yerel HTTP üzerinden tek dosyanın tamamı okundu ve özeti yukarıdaki değerle eşleşti. Kısmi indirme isteğine HTTP 206 yanıtı alındı. Bulut dışından 3,4 GiB aktarım sınanmadı.
- Sohbet testlerinin giriş adımı yerel geri dönüş adresinde geçici bir sunucu kullanır. Bu bağlantıyı engelleyen test ortamında giriş testleri çalışmadı. İzole bulutta yerel bağlantıya izin verildiğinde aynı 27 test geçti. Gerçek hesap açılmadı, gerçek kimlik doğrulaması, plan erişimi veya canlı yanıt sınanmadı.
- [VirtualBox araçları ve VDI testleri](docs/VIRTUALBOX.md) sonraki doğrulamada eklendi. 0.4, QEMU içinde 20 GiB sanal SATA diske kuruldu. Tam kapatma ve yeniden başlatma sonrasında dosya özeti aynı kaldı. Oracle VirtualBox konuk açılışı, kalıcı UEFI kurulumu, fiziksel donanım ve uzun süreli yük testi doğrulanmadı. Live oturum kapatıldığında değişiklikler kaybolur.

---

# AstraOS 0.3 doğrulama raporu

## ISO ve dağıtım

3.640.524.800 baytlık amd64 kalıbın SHA-256 değeri `bece984118169f01b94f15188b6f74c44361cec33a4064ada9ab823495300812`. Doğrulanmış 0.1 girdisiyle üretilen yeni katmanda 169 normal dosya, dosya içerikleri ve izinler, sembolik bağlantılar, açılış menüleri, BIOS ve UEFI kayıtları sınandı. OpenSSL, Firefox ESR ve CA sertifika deposu taban dosya sisteminde mevcut. Buluttaki HTTP sunucusundan yerel olarak baştan sona okunan kalıbın özeti aynı. Aralık isteği de doğru baytları döndürdü. Haricî ağ üzerinden 3,4 GiB aktarım sınanmadı.

## Ask ChatGPT

İzole bulut ortamında çalıştırılan komutlar

```sh
/usr/bin/python3 -B -m unittest discover -s tests -p 'chat_*.py'
bash tests/desktop-suite.sh
```

- 27 birim testi geçti. [Giriş](tests/chat_login.py) için dönüş adresi, yanlış state, imza, yayıncı, nonce, kapsam, hesap uyuşmazlığı ve iptal sınandı. [Hesap testleri](tests/chat_accounts.py) izinler, yenileme ve çıkışı kapsar. [Akış testleri](tests/chat_inference.py) model seçimi, eksik yanıt, durdurma, kota hatası ve boyut sınırlarını kapsar.
- [Tümleşik GTK testi](tests/ask-session.py) geçici imzalama anahtarı, 127.0.0.1 üzerindeki gerçek dönüş dinleyicisi ve örnek HTTP yanıtları kullandı. İlk izin, oturum dosyasını yeniden okuma, iki mesajlık SSE akışı ve başka bir süreç hesabı değiştirince eski konuşmayı temizleme geçti. [Örnek yanıtların ekran görüntüsü](docs/screenshots/v03-offline-test.png) gerçek bir ChatGPT sohbeti değildir.
- [Masaüstü testinde](tests/test-ask.py) Dosyalar, seçili CSV satırı, editör, not ve terminal aynı panele ulaştı. Onay öncesinde mesaj gitmedi. Pano korunurken onaydan sonra istek oluştu. Kesilen yanıt bağlam dışında kaldı. On soruluk testte en fazla sekiz çift aktarıldı. Yeni sohbet, hesap değiştirme ve çıkış sınandı.
- Xvfb ve Xfwm4 ile 800×600, 1024×768 ve 1366×768 ekranlarda panel sınırları ve görev çubuğu denetlendi. Dosyalar ve Veri uygulaması testleri de geçti.
- OpenAI'nin herkese açık [OIDC yapılandırmasındaki](https://auth.openai.com/.well-known/openid-configuration) yetkilendirme, anahtar, belirteç ve iptal adresleri doğrulandı. Gerçek hesap, erişim yetkisi, kota tüketimi, canlı yanıt ve uzak iptal denenmedi.

## QEMU Live

**BIOS, 2 sanal işlemci, 4 GiB RAM, Türkçe.** 1280×800 masaüstünde görev çubuğu Ask ChatGPT panelini açtı. Dosyalar → Örnekler → sales-q3.csv sağ tık menüsünde sorulan soru, dosya adı ve boyutu [aynı panele](docs/screenshots/v03-panel.png) geldi. Gönderme, oturum açılana kadar devre dışı kaldı.

**UEFI, 4 sanal işlemci, 8 GiB RAM, İngilizce.** 1280×800 masaüstünde Ctrl + Alt + T terminali açtı. Ctrl + Super + Boşluk ile [İngilizce panel](docs/screenshots/v03-english.png) açıldı. Terminalde görünen ilk ölçüm panel açılmadan önce alındı. [Performans](docs/PERFORMANCE.md)

**Canlı bağlantı sınırı.** Panelin giriş düğmesi Firefox ESR’yi `https://auth.openai.com/api/accounts/authorize` adresine yönlendirdi. Konuk tarayıcı sunucuya bağlanamadı. Firefox’un kendi sayfası da açılmadı. Yönlendirme doğrulandı, OpenAI giriş formu yüklenmedi. Kullanıcı bilgisi girilmedi. Tarayıcı kapatıldı ve [Durdur](docs/screenshots/v03-metrics.png) ile bekleyen giriş iptal edildi.

İki QEMU makinesi aynı anda çalıştırılmadı. İkisi de ayrı boş sanal disklerle Live modda açıldı ve QEMU üzerinden sonlandırıldı. Bu sürümde kalıcı kurulum, gerçek hesapla yeniden açılış, VirtualBox, fiziksel donanım ve uzun süreli kararlılık sınanmadı. Önceki sürümlerin aşağıdaki sonuçları yalnızca belirtilen kalıplara aittir.

# AstraOS 0.2 doğrulama raporu

Kalıp 3.640.524.800 bayt. SHA-256 değeri `a7b93667bfcdee9f2b0a02ba1ac4c18efca9030c9edb05cd1ebfdaca39d4bd51`.

## Derleme ve arayüz

- 0.1 kalıbından yeni bir SquashFS katmanı üretildi. `tests/check-image.py` 166 normal dosya, izinler, sembolik bağlantılar, BIOS ve EFI katalogları, açılış menüleri ve katman özetlerini doğruladı. Bulutta HTTP üzerinden baştan sona okunan dosyanın özeti de aynı çıktı.
- `bash tests/desktop-suite.sh` yalıtılmış Xvfb ekranlarında ve ayrı oturum veri yollarında çalışır. Bağımlılıklar betiğin başında. 800×600, 1024×768 ve 1366×768 boyutlarında görev çubuğu, pencere listesi, çalışma alanları, ayarlar, bildirim merkezi ve asistan pencere sınırları sınandı.
- İlk testlerde hızlı ardışık çalışma alanı değişikliklerinde 800×600 denetimi zaman zaman başarısız oldu. Test artık pencere boyutunun uygulanmasını ve ilk odağı bekliyor. Çalışma alanı geçişleri 250 ms arayla sınandı. Son tam test dizisi geçti. Daha hızlı geçişlerin her zaman güvenilir olduğu doğrulanmadı.
- `tests/data-smoke.py` sütun gruplama, sayısal dönüşüm, boş ve bozuk CSV girdileri, tablo ve grafik seçimini denetler. `tests/files-smoke.py` arama, gezinme, açılacak uygulama ve yerel soru kutusunu sınar.
- `tests/test-ask.py` Dosyalar, seçili CSV satırı, editör, notlar ve VTE terminalinden tek bir panele aktarımı, paylaşım öncesinde panonun korunmasını ve onayla kopyalamayı sınadı. Tarayıcı açma çağrısı testte taklit edilerek URL denetlendi. Gerçek hesapla oturum açılmadı.

## QEMU • Live oturum

**BIOS, 2 sanal işlemci, 4 GiB, 1280 × 800, Türkçe.** ISO üzerinde [açılış](docs/screenshots/v02-splash.png) ve [masaüstü](docs/screenshots/v02-desktop.png) görüntülendi. Alt çubuktan Dosyalar ve Ask ChatGPT açıldı. Örnekler klasöründe sales-q3.csv için [sağ tık](docs/screenshots/v02-menu.png) ve [yerel soru kutusu](docs/screenshots/v02-question.png) çalıştı. Enter ile dosya adı, boyut ve soru sağdaki taslağa geçti. Herhangi bir veri gönderilmedi.

[Tablo](docs/screenshots/v02-table.png) beş şehir ve üç sütun gösterdi. [Sütun](docs/screenshots/v02-chart.png) ve [çizgi](docs/screenshots/v02-line.png) aynı dosyadan oluşturuldu. brief.txt açıldığında [satır numaralı editör](docs/screenshots/v02-editor.png) görüntülendi. İlk denemelerde görülen çift panel başlığı ve grafik ile panelin çakışması düzeltildi. Son görüntüler güncel kalıptan alındı.

**UEFI, 4 sanal işlemci, 8 GiB, 1280 × 800, İngilizce.** Aynı kalıp ikinci bir QEMU makinesinde açıldı. Ctrl + Alt + T ile terminal açıldı. [Kaynak ölçümü](docs/screenshots/v02-metrics.png) ve [Live oturum uyarısı](docs/screenshots/v02-live.png) doğrulandı. Makineler sırayla çalıştırıldı ve test sonunda QEMU üzerinden sonlandırıldı. Konuk içinden kapatma bu denemede ölçülmedi.

## Kapsam

Bu sürüm için fiziksel donanım, VirtualBox, kurulum, yeniden başlatma sonrası kalıcılık ve uzun süreli kararlılık doğrulanmadı. Alt bölümdeki kurulum ve performans sonuçları önceki kalıplara aittir.

---

# AstraOS 0.1 doğrulama raporu

Testler izole bulutta yapıldı. KVM erişimi yoktu. Sistem testleri QEMU 10 TCG altında, bileşen testleri ise ayrı Xvfb ve D-Bus oturumlarında yapıldı. Fiziksel disk veya USB aygıtı konuklara bağlanmadı.

## Derleme doğrulaması

| Sürüm | SHA-256 |
| --- | --- |
| İlk deney | 6ffcecbd52c97203ec48ddab1146d605b01bcd7e4c186e4dac25e25c739f0f55 |
| Kurulum deneyi | b70b54d88c8435aaa798093f5ffe1cf0190644bed40d75ce950f097c7373305e |
| Teslim kalıbı | a80a198ef7fbd4e3cbe55276b9c2b239cc0c8abe21760fc3f1a1a1e8937f321e |

İlk deneyden sonra dil tercihinin sonraki oturuma aktarılması, menü simgesi, Firefox başlatma komutu, asistan renkleri ve kapanışta medya istemi düzenlendi. Son kalıp üzerinde `python3 tests/check-image.py build/AstraOS.iso` geçti. 154 normal dosya, dizin izinleri, simgesel bağlantılar, iki El Torito girdisi, açılış seçenekleri ve güncellenen dosyaların özetleri kontrol edildi.

## İlk deney • 2 çekirdek, 4 GiB, SeaBIOS

- Live Mode, açılış animasyonu, LightDM otomatik oturumu, Astra görev çubuğu ve Ctrl + Alt + T ile terminal çalıştı. [Açılış](docs/screenshots/bios-splash.png) · [Masaüstü](docs/screenshots/bios-screen3.png)
- Görev çubuğu ve masaüstü sağ tık menüsünün ilk satırı Ask ChatGPT panelini açtı. [Düğme](docs/screenshots/bios-ask1.png) · [Menü](docs/screenshots/bios-ctx2.png) · [Sonuç](docs/screenshots/bios-ask2.png)
- Terminalde astra.txt oluşturuldu. Thunar sağ tık eylemi aynı pencerede önizlemeyi dosya adı ve 8 baytlık boyutla güncelledi. [Dosya menüsü](docs/screenshots/bios-file-ctx.png) · [Önizleme](docs/screenshots/bios-file-done.png)
- Ethernet DHCP, varsayılan ağ geçidine ping ve deb.debian.org için DNS çözümlemesi başarılıydı. Konukta dış HTTPS isteği ağ erişim hatası verdi. [Ağ ve hizmetler](docs/screenshots/bios-qa3.png) · [Ping ve DNS](docs/screenshots/bios-ctx2.png)
- systemctl poweroff ile kapanış başladı. Medya istemi aşamasında Enter gönderildikten sonra QEMU işlemi sonlandı.

## Bileşen testleri

- Xvfb, Xfwm4 ve D-Bus ile başlatıcı, ayarlar, görev listesinde değişiklikler, çalışma alanı değiştirme, bildirim gönderme ve silme, Türkçe etiketler, koyu tema ve azaltılmış hareket denendi. [Test betiği](tests/shelf-smoke.py)
- Son kaynaklarda ASTRA_TEST_VTE=1 ile tests/test-ask.py tekrar geçti. Editör, not ve terminal seçimleri tek bir panelde gösterildi. Onay öncesi pano aynı kaldı. Onaydan sonra metin kopyalandı. Dosya içeriği isteme eklenmedi. Tarayıcı çağrısının sabit adresi yakalanarak denetlendi. Yapay menü tetikleyicisinde GTK olay uyarısı verdi. [Panel](docs/screenshots/ask-panel-xvfb.png)
- Resmî giriş URL’si bulut istemcisinden HTTP 200 verdi. Gerçek bir hesapla giriş ve mesaj gönderimi denenmedi. [Güvenlik](docs/SECURITY.md)

## Görsel karşılaştırma

İncelenen resmî klipteki açık zemin, alttaki ince görev çubuğu ve sağdaki asistan düzeni AstraOS ekranlarında da görülebiliyor. İlk deneyde mor olan asistan vurgusu, görev çubuğuyla uyumlu yeşile çevrildi ve başlık tırnaklı yazı tipine alındı. Pencere düğmeleri, kontur çizgileri, ufuk ve pusula biçimli simge AstraOS’a özgü çizimlerdir. Panel sağda açılan normal bir penceredir. Başka pencereler panelin önüne geçebilir. [Kaynaklar ve inceleme](docs/DESIGN.md)

## Kurulum deneyi • iki Live oturumu

| Senaryo | Sonuç |
| --- | --- |
| SeaBIOS 2 çekirdek, 4 GiB | Otomatik Live giriş, [masaüstü](docs/screenshots/bios-live-desktop.png), terminal ve [ölçüm](docs/screenshots/bios-metrics2.png) geçti. |
| OVMF 4 çekirdek, 8 GiB | [GRUB](docs/screenshots/uefi-grub.png), otomatik Live giriş, [masaüstü](docs/screenshots/uefi-live-desktop.png), terminal ve [ölçüm](docs/screenshots/uefi-metrics2.png) geçti. |
| Seçili kod, UEFI 8 GiB | [Sağ tık seçenekleri](docs/screenshots/uefi-code-actions.png), [inceleme önizlemesi](docs/screenshots/uefi-verified.png) ve [açık kopyalama onayı](docs/screenshots/uefi-approved.png) geçti. |
| Küresel kısayol | Alt + F4 ile kapatılan panel Ctrl + Super + Boşluk ile [tekrar açıldı](docs/screenshots/uefi-mid.png). |
| Kurucu, 2 çekirdek | [AstraOS karşılama sayfası](docs/screenshots/inst-install1.png), [boş sanal disk özeti](docs/screenshots/inst-ready-install.png) ve [dosya kopyalama](docs/screenshots/inst-verified.png) gözlendi. |

İki sanal makinenin ortak bulut kotası 2 işlemci ve 8 GiB. Konuklar belleği ihtiyaç oldukça ayırdı. Test diskini buluta sığdırmak için kurulum testinde geçici yerel NBD sunucusu ve zstd blok sıkıştırması kullanıldı. tests/vm.py varsayılan olarak aynı mantıksal boyutta QCOW2 disk üretir. [Performans](docs/PERFORMANCE.md) · [Donanım](docs/HARDWARE.md)

## Kurulum ve açılış

- Kurulum 24 GiB sanal VirtIO disk, MBR, ext4 ve SeaBIOS ile tamamlandı. [Calamares bitiş ekranı](docs/screenshots/installer-finished.png)
- Live oturum kurulum esnasında otomatik kilitlendi. LightDM üzerinden giriş yaptıktan sonra işlem sürdü. [Kilit ekranı](docs/screenshots/lock-screen.png)
- ISO bağlantısı olmadan sanal diskten başlatıldı. GRUB listesinde Debian GNU/Linux adı göründü. AstraOS logosu ve kurulu sisteme ait [LightDM giriş ekranı](docs/screenshots/installed-login.png) yüklendi.
- UEFI Live konuk systemctl poweroff komutundan sonra kapandı. Ayrı UEFI disk kurulumu sınanmadı.
- İç SHA-256 listesindeki 633 dosyanın her birinin El Torito kalıbındaki veri blokları okundu ve özetler doğrulandı.

Kurulumun ardından QEMU sadece sanal diskle başlatıldı. [GRUB yüklemesi](docs/screenshots/disk-boot.png) sonrası kurulum sihirbazında oluşturulan test hesabıyla [AstraOS masaüstüne](docs/screenshots/installed-desktop2.png) giriş yapıldı. Terminalde /etc/os-release, AstraOS 0.1 olarak okundu. Kök dosya sistemi /dev/vda1 üzerinde yazılabilir ext4 idi. `astra-qa --marker create` benzersiz bir dosya yazdı. [İlk açılış işareti ve yeniden başlatma](docs/screenshots/reboot.png)

## Yeniden başlatma ve kalıcılık

Kurulu sistem systemctl reboot ile yeniden başlatıldı. Aynı geçici test hesabı tekrar açıldı. Kullanıcının ~/.local/state/astra-qa/persistence.json dosyası aynı 32 karakterlik işareti içeriyordu. Çekirdek açılış kimliği değişmişti ve doğrulayıcı changed_boot değerini true olarak bildirdi. [Yeniden açılış kanıtı](docs/screenshots/persistence.png)

Görev çubuğu [Ask ChatGPT panelini](docs/screenshots/installed-ask.png) açtı. Kullanıcı giriş düğmesine basınca [tarayıcıya geçiş durumu](docs/screenshots/open-login.png) gösterildi.

[Firefox ESR](docs/screenshots/chatgpt-url.png) resmî chatgpt.com/auth/login adresini açtı. Konuk tarayıcı bağlantı kuramadı. Giriş yönlendirmesi doğrulandı. Gerçek oturum açma ve akışın sunucu tarafı doğrulanamadı.

## Görev çubuğu düzeltmesi

Kurulum deneyi sırasında bir WM uyumsuzluğu görüldü. X11 üzerinde başlatıcı ile denetim menüsü görev çubuğunun sınırlarında kırpılıyordu. GTK açılır menüsü yerine görev çubuğunun üzerinde konumlanan bağımsız pencere kullanıldı. tests/shelf-smoke.py artık iki pencerenin gerçek yüksekliğini ve alt kenarını da denetliyor. 1024 × 768 sanal X11 ekranındaki kontrol geçti.

Teslim kalıbında iç SHA-256 listesindeki 633 dosyanın tamamı yeniden doğrulandı. Önceki kalıpla karşılaştırmada yalnızca live/zz-astra.squashfs özeti değişti. Bu katmanın açılmış dosyaları arasında tek fark usr/local/bin/astra-desktop idi. Calamares, çekirdek, disk yapılandırması ve giriş bileşenleri aynıydı. Disk kurulumu ve kalıcılık bulguları b70b54d8 ile başlayan sürüme aittir.

## Son kalıp • a80a198e

Son sürümde aynı ISO iki farklı sanal makinede başlatıldı. Her ikisinde de oturum açıldı, terminal çalıştı ve 4 saat 3 dakika sonra kullanıcı oturumu kilitten başarıyla döndü. Bu süre bekleme kararlılığını kapsıyor. Sürekli yük, çok günlük çalışma ve fiziksel aygıt testleri yapılmadı.

| Senaryo | Kanıt |
| --- | --- |
| UEFI, 4 çekirdek ve 8 GiB | [Masaüstü](docs/screenshots/final-uefi-desktop.png) · [Çalışma süresi ve bellek](docs/screenshots/final-uefi-after4h.png) |
| BIOS, 2 çekirdek ve 4 GiB | [Masaüstü](docs/screenshots/final-bios-desktop.png) · [Çalışma süresi ve bellek](docs/screenshots/final-bios-after4h.png) |
| Başlatıcı ve ayarlar | [Uygulamalar](docs/screenshots/final-uefi-menus.png) ve [sistem denetimleri](docs/screenshots/final-bios-menus.png) 1280 × 800 ekranda tamamen görünür ve tıklanabilirdi. |
| Türkçe ve karanlık görünüm | [Performans modu açık](docs/screenshots/final-bios-perf-on.png) · [Türkçe başlatıcı ve panel](docs/screenshots/final-bios-turkish.png) |
| Notlar ve Ask ChatGPT | Başlatıcıdan Notlar açıldı. [Sağ tık ile çeviri](docs/screenshots/final-uefi-prefs2.png), [yerel önizleme](docs/screenshots/final-uefi-themes.png) ve [onay sonrası kopyalama](docs/screenshots/final-uefi-confirmfinal.png) çalıştı. |

Sanal makinelerde işlevsel geçişler denendi. Kare hızı, pil tüketimi ve gerçek kablosuz bağlantı ölçülmedi. Türkçe seçildiğinde AstraOS’un kendi denetimleri çevrildi. Üçüncü taraf uygulamaların kimi başlıkları mevcut İngilizce oturumda İngilizce kaldı. Bluetooth donanımı olmadığı için eşleştirme yapılamadı. Wi-Fi ve Bluetooth menüleri sırasıyla nmtui-connect ve bluetoothctl araçlarını açacak şekilde yapılandırıldı.

İki son Live konuk da systemctl poweroff ile kapatıldı. UEFI işlemi kendiliğinden sonlandı. BIOS profilinde kapanış logosu ekrandayken Enter ile devam etmek gerekti. Kapanışta görünür medya istemi her zaman çıkmadı. Son ISO'nun adı AstraOS.iso olarak ayarlandıktan sonra sha256sum -c AstraOS.iso.sha256 kontrolü geçti.
