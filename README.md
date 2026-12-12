# AstraOS
An OS made by me and GPT 6.3 Astra

## AstraOS 0.1 • amd64

AstraOS, eski dizüstü bilgisayarlar için Debian 13 tabanlı bir Linux dağıtımıdır. Xfwm4 pencereleri yönetir. AstraOS görev çubuğu, bildirim merkezi, notlar, editör, terminal ve Ask ChatGPT paneli yerel GTK uygulamalarıdır.

[Masaüstü ve Ask ChatGPT](docs/screenshots/final-bios-turkish.png) · [Ölçümler](docs/PERFORMANCE.md) · [Test raporu](TEST_REPORT.md)

Bu sürümün Live oturumu BIOS ve UEFI sanal makinelerinde doğrulandı. Kurulum deneyi bir önceki kalıpta BIOS ile yapıldı. Son kalıpta yalnızca AstraOS görev çubuğu uygulaması değişti. Firefox resmî giriş adresine yönlendi ancak test ağında sunucuya bağlanamadı. Fiziksel laptop uyumluluğu henüz doğrulanmadı.

## Bulutta deneme

Gereken dosyalar build/AstraOS.iso ve build/AstraOS.iso.sha256. Aynı dizinde doğrulamak için `sha256sum -c AstraOS.iso.sha256` çalıştırılır. Test betiği QEMU, qemu-img, SeaBIOS ve UEFI profili için OVMF kullanır. İlk çalıştırmada boş 24 GiB sanal disk oluşturur. Kayıt dizininin başlangıçta bulunmaması gerekir.

```sh
python3 tests/vm.py start runs/bios --iso build/AstraOS.iso --profile 2x4 --firmware bios
python3 tests/vm.py capture runs/bios desktop.png
python3 tests/vm.py key runs/bios ctrl-meta_l-spc
python3 tests/vm.py powerdown runs/bios
python3 tests/vm.py start runs/uefi --iso build/AstraOS.iso --profile 4x8 --firmware uefi
```

Grafik ekranı olan izole bir sanal makine ortamında, disk eklemeden Live oturum açmak için aşağıdaki komut da kullanılabilir.

```sh
qemu-system-x86_64 -machine q35,accel=tcg -cpu max -m 4096 -smp 2 -vga std -nic user -cdrom build/AstraOS.iso -boot d
```

Açılışta İngilizce, Türkçe veya yazılımsal çizim seçilir. Live oturum geçicidir. Debian Live varsayılan kullanıcısı user, kilit ekranı için varsayılan parola live. Uygulama başlatıcısında **Install AstraOS (offline)** veya **AstraOS’u Kur (çevrimdışı)** Calamares’i açar. Sihirbaz en az 15 GiB ister. Test hedefi yalnızca bu amaçla oluşturulan boş sanal disktir. Kurulumdan sonra aynı sanal makineyi `python3 tests/vm.py start runs/bios --installed` ile ISO olmadan çalıştırabilirsiniz.

## Kısayollar ve paylaşım

| İşlem | Kullanım |
| --- | --- |
| Ask ChatGPT | Ctrl + Super + Boşluk, görev çubuğu veya sağ tık |
| Terminal | Ctrl + Alt + T |
| Kilit ekranı | Super + L |
| Tema, dil, performans | Görev çubuğundaki araçlar simgesi → Masaüstü ayarları |

Ask ChatGPT panelinde önizlemeyi düzenleyin. Onayla ve kopyala, metni yerel panoya koyar. Resmî giriş sayfasını açıp OpenAI hesabınızla oturum açın. Paylaşmak istediğiniz metni sohbet alanına yapıştırın ve gönderin. Görsel veya dosya analizi için dosyayı tarayıcıda kendiniz ekleyin. API anahtarı gerekmez. Oturum doğrulaması ve yanıtlar OpenAI sitesindedir. [Güvenlik ve sınırlar](docs/SECURITY.md)

## Kaynaktan derleme

İzole Debian 13 amd64 derleme alanında Python 3.11+, xorriso 1.5.6 ve squashfs-tools 4.6.1 kullanıldı. Kalıp ve geçici çıktılar için toplam 9 GiB boş alan önerilir. Python betiği normal kullanıcı olarak çalışır. Linux aygıtlarını bağlamaz. Girdi olarak tam sürümü ve SHA-256 özeti sabitlenmiş Debian Live XFCE gerekir. Aynı sürüm arşivde yer değiştirirse betiğe doğrulanmış yerel kopya verilebilir.

```sh
mkdir -p build
curl --fail --location --output build/debian-live.iso https://cdimage.debian.org/debian-cd/13.8.0-live/amd64/iso-hybrid/debian-live-13.8.0-amd64-xfce.iso
python3 scripts/build.py build/debian-live.iso build/AstraOS.iso
```

Kaynak kalıbın SHA-256 değeri `99e40aa5a1602454f28042a1199852e90c283182f29ba3736cb4f3f0fe174dae`. Çıktı dosyası önceden var olmamalıdır. Derleme ayrıca doğrulanmış b70b54d8 önsürümünü girdi kabul eder. Teslim kalıbı bu önsürümün Debian katmanı korunarak üretildi. Önceki sürüm elde yoksa yukarıdaki tam Debian kalıbı yeterlidir. `python3 tests/check-image.py build/AstraOS.iso` kaynakları ISO içeriğiyle karşılaştırır. Betik aynı sürümleri ve katman düzenini yeniden üretir. Bayt düzeyinde aynı ISO üretimi doğrulanmadı. Görsel varlıklar hazır gelir. Yeniden çizim için scripts/render-art.py ile Pillow ve NumPy kullanılabilir.

[Kaynak kalıp dizini](https://cdimage.debian.org/debian-cd/current-live/amd64/iso-hybrid/) · [Debian arşivi](https://cdimage.debian.org/mirror/cdimage/archive/) · [Mimari](ARCHITECTURE.md) · [Testler](TEST_REPORT.md) · [Donanım](docs/HARDWARE.md) · [Performans](docs/PERFORMANCE.md) · [Lisanslar](licenses/README.md)
