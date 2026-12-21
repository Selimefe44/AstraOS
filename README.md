# AstraOS
An OS made by me and GPT 6.3 Astra

## AstraOS 0.4.1 • amd64

AstraOS, Debian 13 üzerinde çalışan hafif bir Linux masaüstüdür. Alt çubuktaki renkli simgelerle Dosyalar, Notlar, Düzenleyici, Terminal ve Veri uygulamalarını açabilirsiniz. Sol alttaki Astra simgesi arama ve uygulama menüsünü açar. Ask ChatGPT sağdaki panelde mesaj göndermenizi ve yanıtları okumanızı sağlar. İlk giriş tarayıcıda yapılır. Bu özellik deneysel. Gerçek hesapla sohbet henüz doğrulanmadı.

![AstraOS 0.4 • Ask ChatGPT paneli](docs/screenshots/v04-panel.png)

[Tasarım ve video karşılaştırması](docs/DESIGN.md) · [Testler](TEST_REPORT.md) · [ISO doğrulama değeri](build/AstraOS-0.4.1.iso.sha256)

### 0.4.1 ile sanal makinede açılış

BIOS’ta varsayılan seçenek uyumlu grafiktir. Türkçe için **AstraOS Live - Turkce (uyumlu grafik)** seçin. UEFI normal grafikle başlar. Siyah ekran olursa uyumlu grafik seçeneğini deneyin. Bu modda çözünürlük sınırlı olabilir.

Live kullanım için ISO’yu takılı bırakın. Kalıcı kurulum bittikten sonra sanal makineyi kapatın, yalnızca optik sürücüden ISO’yu çıkarın ve bağlı VDI’den başlatın. Kurulumun hedefi yeni ve boş bir sanal disk olmalı. [Ekran desteği](docs/VBOX-GUEST.md) · [VirtualBox ve kurulum](docs/VIRTUALBOX.md)

### 0.4 ile gelenler

- Ask ChatGPT’nin başlangıç ekranındaki **Açıkla**, **Özetle** ve **Çevir** işlemleri taslağı korur. Gönderim için onay gerekir.
- Pencereyi sol üstteki kırmızı düğmeyle kapatabilir, sarıyla küçültebilir ve desteklenen pencereleri yeşille büyütebilirsiniz. Sohbeti kaybetmeden kenara almak için sarı düğmeyi kullanın.
- Dosyalar’da sol kenar çubuğu etkin klasörü gösterir. Veri’de her satış sütununun üzerinde tam sayı görünür.

[Koyu tema](docs/screenshots/v04-dark.png) · [Örnek mesajlar](docs/screenshots/v04-chat-test.png) · [Uygulamalar](docs/screenshots/v04-launcher.png)

### İki dönemi karşılaştırın

1. **Dosyalar → Örnekler** içindeki `brief.txt` dosyasını açın. Örnekler salt okunur. Kaydet düğmesi yeni bir konum seçmenizi sağlar.
2. `sales-q2.csv` ve `sales-q3.csv` dosyalarına çift tıklayın. Her pencerede **Grafik** sekmesine geçin. City ve Sales seçiliyken İstanbul'daki değişimi karşılaştırın. Veriler kurgusaldır.
3. Dosyalarda bir öğeye sağ tıklayıp **Ask ChatGPT**'yi seçin. Sorunuzu yazıp Enter'a basın. Sağdaki taslakta yalnızca soru ve öğe bilgileri yer alır. Bir satırı paylaşmak için Veri'de o satırın bağlam menüsünü kullanın.

[Satış grafiği](docs/screenshots/v04-chart.png) · [Koyu temada grafik](docs/screenshots/v04-data-dark.png)

0.4.1 için QEMU’da 2 çekirdek / 2 GiB BIOS ve 4 çekirdek / 8 GiB UEFI açılışları doğrulandı. [Performans ölçümü](docs/PERFORMANCE.md)

**Live oturum geçicidir.** Oturum kapandığında kaydedilen değişiklikler kaybolur. 0.4’ün kalıcı BIOS kurulumu QEMU’da 20 GiB SATA VDI ile sınandı. Tam kapatma ve yeniden başlatma sonrası test dosyası korundu. VirtualBox konuk açılışı ve fiziksel cihaz uyumluluğu doğrulanmadı. [VirtualBox denemeleri ve öneriler](docs/VIRTUALBOX.md) Denemek için boş bir sanal makine kullanın. Depo ISO yerine kaynakları ve doğrulama değerlerini içerir.

## Bulutta deneme

Gereken dosyalar `build/AstraOS-0.4.1.iso` ve `build/AstraOS-0.4.1.iso.sha256`. Aynı dizinde doğrulamak için `sha256sum -c AstraOS-0.4.1.iso.sha256` çalıştırılır. Test betiği QEMU, qemu-img, SeaBIOS ve UEFI profili için OVMF kullanır. İlk çalıştırmada boş 24 GiB sanal disk oluşturur. Ek BIOS profili `--profile 2x2-svga` ise 2 GiB RAM, 16 MiB SVGA II ve boş 20 GiB SATA VDI kullanır. Kayıt dizininin başlangıçta bulunmaması gerekir.

```sh
python3 tests/vm.py start runs/bios --iso build/AstraOS-0.4.1.iso --profile 2x4 --firmware bios
python3 tests/vm.py capture runs/bios desktop.png
python3 tests/vm.py key runs/bios ctrl-meta_l-spc
python3 tests/vm.py powerdown runs/bios
python3 tests/vm.py start runs/uefi --iso build/AstraOS-0.4.1.iso --profile 4x8 --firmware uefi
```

Grafik ekranı olan izole bir sanal makine ortamında, disk eklemeden Live oturum açmak için aşağıdaki komut da kullanılabilir.

```sh
qemu-system-x86_64 -machine q35,accel=tcg -cpu max -m 4096 -smp 2 -vga std -nic user -cdrom build/AstraOS-0.4.1.iso -boot d
```

Açılışta İngilizce, Türkçe veya yazılımsal çizim seçilir. Live oturum geçicidir. Debian Live varsayılan kullanıcısı user, kilit ekranı için varsayılan parola live. Uygulama başlatıcısında **Install AstraOS (offline)** veya **AstraOS’u Kur (çevrimdışı)** Calamares’i açar. Sihirbaz en az 15 GiB ister. Test hedefi yalnızca bu amaçla oluşturulan boş sanal disktir. Kurulumdan sonra aynı sanal makineyi `python3 tests/vm.py start runs/bios --installed` ile ISO olmadan çalıştırabilirsiniz.

## Kısayollar ve paylaşım

| İşlem | Kullanım |
| --- | --- |
| Ask ChatGPT | Ctrl + Super + Boşluk, görev çubuğu veya sağ tık |
| Terminal | Ctrl + Alt + T |
| Kilit ekranı | Super + L |
| Tema, dil, performans | Görev çubuğundaki araçlar simgesi → Masaüstü ayarları |

### Panelde sohbet

1. **ChatGPT ile devam et** düğmesini seçin. Varsayılan tarayıcıda OpenAI hesabınızla giriş yapın ve AstraOS için plan kullanımı iznini inceleyin. Parolanızı yalnızca OpenAI sayfasına girin.
2. Panele dönün. Mesajınızı yazın veya bir uygulamadan sağ tıkla seçim getirin. İçeriği ve seçili işlemi inceleyip **Onayla ve gönder** düğmesine basın. Klavye kısayolu **Ctrl + Enter**. Enter tek başına yeni satır ekler.
3. Yanıt aynı panelde görünür. **Durdur** yanıt akışını keser. **Yeni sohbet** panelin konuşma bağlamını temizler. Hesap menüsünden çıkış yapabilir veya başka bir hesap ekleyebilirsiniz.

[OpenAI’nin açık kaynak uygulamalar için sunduğu yöntem](https://developers.openai.com/siwc/token-sharing-open-source) API anahtarı istemez. Erişim hesabınıza, çalışma alanınıza ve verilen izne bağlıdır. Kullanım ChatGPT planınızdan veya kredilerinizden düşebilir. [Kullanımı yönet](https://chatgpt.com/settings/usage)

Panelin geçmişi ChatGPT web geçmişinden ayrıdır. Panel kapandığında konuşma temizlenir. Kalıcı kurulumda geçerli oturum yeniden kullanılabilir. Live oturum kapanışta tüm değişiklikleri kaybeder. Dosyaların içeriği ve görsel verileri yüklenmez. [Güvenlik ve sınırlar](docs/SECURITY.md) · [Test verileriyle örnek sohbet](docs/screenshots/v04-chat-test.png)

## Sanal makinede önceki sürümden geçiş

Sanal makine kapalıyken optik sürücüdeki eski ISO'yu yenisiyle değiştirin. Sanal sabit diski olduğu gibi bırakın. Geçici deneme için sanal makineyi optik sürücüden başlatın. 0.4.1 ISO'su daha önce kurulmuş bir sistemi kendiliğinden güncellemez.

## Kaynaktan derleme

İzole Debian 13 amd64 derleme alanında Python 3.11+, xorriso 1.5.6 ve squashfs-tools 4.6.1 kullanıldı. Kalıp ve geçici çıktılar için toplam 9 GiB boş alan önerilir. Python betiği normal kullanıcı olarak çalışır. Linux aygıtlarını bağlamaz. Girdi olarak tam sürümü ve SHA-256 özeti sabitlenmiş Debian Live XFCE gerekir. Aynı sürüm arşivde yer değiştirirse betiğe doğrulanmış yerel kopya verilebilir.

```sh
mkdir -p build
curl --fail --location --output build/debian-live.iso https://cdimage.debian.org/debian-cd/13.8.0-live/amd64/iso-hybrid/debian-live-13.8.0-amd64-xfce.iso
python3 scripts/build.py build/debian-live.iso build/AstraOS-0.4.1.iso
```

Kaynak kalıbın SHA-256 değeri `99e40aa5a1602454f28042a1199852e90c283182f29ba3736cb4f3f0fe174dae`. Çıktı dosyası önceden var olmamalıdır. 0.4.1 için alternatif girdi, [0.1 sağlama değeriyle](build/AstraOS.iso.sha256) doğrulanmış AstraOS.iso dosyasıdır. Bu sürümde denenen derleme komutları aşağıdadır.

```sh
python3 scripts/build.py build/AstraOS.iso build/AstraOS-0.4.1.iso
python3 tests/check-image.py build/AstraOS-0.4.1.iso
```

Her derleme kendi sağlama dosyasını üretir. Farklı ortamlarda birebir aynı bayt dizisi doğrulanmadı. Görsel varlıklar hazır gelir. Yeniden çizim için scripts/render-art.py, scripts/render-ui.py, Pillow, NumPy ve DejaVu Serif gerekir.

[Kaynak kalıp dizini](https://cdimage.debian.org/debian-cd/current-live/amd64/iso-hybrid/) · [Debian arşivi](https://cdimage.debian.org/mirror/cdimage/archive/) · [Mimari](ARCHITECTURE.md) · [Testler](TEST_REPORT.md) · [Donanım](docs/HARDWARE.md) · [Performans](docs/PERFORMANCE.md) · [Lisanslar](licenses/README.md)
