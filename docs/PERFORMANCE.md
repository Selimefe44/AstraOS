# AstraOS 0.4 performans ölçümü

QEMU TCG ile 4 sanal çekirdek ve 8 GiB RAM ayrılan makinede İngilizce UEFI Live oturumu açıldı. Çözünürlük 1280 × 800 idi. Astra Terminal’de her durum için `astra-qa --seconds 10` bir kez çalıştırıldı.

| Durum | RAM ortancası | CPU ortancası |
| --- | --- | --- |
| Terminal açık | 703,1 MiB | %0,5 |
| Terminal ve Ask ChatGPT giriş ekranı açık | 745,5 MiB | %0,5 |

[Ölçüm ekranı](screenshots/v04-metrics.png) iki komutun çıktısını gösteriyor. Konuk sistemin tamamında saniyede bir örnek alındı. RAM değeri toplam bellekten kullanılabilir bellek çıkarılarak, CPU değeri ise çekirdeklerin toplam işlemci sürelerinden hesaplandı. İki durumda da RAM kullanımı 1 GiB hedefinin altında kaldı. 42,4 MiB farkın tamamı panele atfedilemez. Bu kısa deneme sırasında tarayıcı açılmadı ve canlı mesaj gönderilmedi. Fiziksel donanım, pil tüketimi veya uzun süreli performans için ölçüm yapılmadı.

---

# AstraOS 0.3 performans ölçümü

4 vCPU ve 8 GiB RAM tanımlı QEMU TCG makinesinde UEFI ile İngilizce Live oturumu açıldı. 1280 × 800 çözünürlükte `astra-qa --seconds 10` iki kez çalıştırıldı. Değerler tüm konuk sistemin ortancalarıdır.

| Durum | RAM | CPU |
| --- | --- | --- |
| Terminal açık | 700,0 MiB | %0,375 |
| Terminal ve Ask ChatGPT açık, tarayıcı kapatılıp giriş durdurulduktan sonra | 767,5 MiB | %0,5 |

[İki ölçüm](screenshots/v03-metrics.png) sırasında 1 GiB hedefinin altında kalındı. Örnekler arasında Firefox da başlatılıp kapatıldığı için fark tek başına panelin bellek maliyeti olarak yorumlanamaz. Canlı mesajlaşma sırasında ölçüm yapılmadı.

# AstraOS 0.2 performans ölçümü

4 vCPU, 8 GiB, UEFI, QEMU TCG ve 1280 × 800 çözünürlükteki İngilizce Live masaüstünde yalnızca terminal açıkken `astra-qa --seconds 10` çalıştırıldı. Ortanca RAM kullanımı **694,7 MiB**, konuk içindeki ortanca CPU kullanımı **%0,375** idi. [Ekran görüntüsü](screenshots/v02-metrics.png)

Bu kısa örnekte 1 GiB hedefi sağlandı. Tarayıcı, grafik uygulaması, fiziksel donanım ve uzun süreli kullanım için ölçüm yapılmadı.

# AstraOS 0.1 performans ölçümleri

QEMU 10, TCG yazılım öykünmesi ve standart VGA kullanıldı. Bulut ortamının toplam işlemci kotası 2 çekirdek, bellek sınırı 8 GiB. Konukta yapılandırılan işlemci ve bellek değerleri donanım hızını temsil etmiyor. İki makinenin eşzamanlı ilk açılış süreleri karşılaştırma için kullanılmadı.

`astra-qa` her saniye /proc/meminfo ve /proc/stat dosyalarını okur. Kullanılan RAM, MemTotal−MemAvailable olarak hesaplanır. İşlemci yüzdesi iki örnek arasındaki tüm çekirdeklerin toplam zamanından boşta ve G/Ç bekleme sürelerinin çıkarılmasıyla hesaplanır. Bellek ölçümü çekirdek, Live katman, terminal, grafik oturumu ve ölçüm sürecini de içerir.

| Kalıp | Profil | Örnek | Ortanca RAM | Ortanca CPU |
| --- | --- | --- | --- | --- |
| İlk derleme | 2 vCPU, 4 GiB BIOS | 5 sn | 688,9 MiB | %0,5 |
| Kurulum deneyi, Live | [2 vCPU, 4 GiB BIOS](screenshots/bios-metrics2.png) | 15 sn | 671,0 MiB | %0,5 |
| Kurulum deneyi, Live | [4 vCPU, 8 GiB UEFI](screenshots/uefi-metrics2.png) | 15 sn | 695,0 MiB | %0,5 |
| Kurulu sistem | [2 vCPU, 4 GiB BIOS](screenshots/reboot.png) | 10 sn | 633,7 MiB | %0,75 |

İlk ölçüm masaüstü açıldıktan sonra terminal açıkken alındı. Tarayıcı ve kurucu çalışmıyordu. Bu kısa ölçümde 1 GB hedefi sağlandı. [Ölçüm ekranı](screenshots/bios-qa2.png)

Kare süresi ve giriş gecikmesi için fiziksel ölçüm alınmadı. TCG altında uygulamaların ilk açılışı saniyeler sürebiliyor. X11 bileşiminin varsayılan olarak kapalı olması ve performans modunun GTK animasyonlarını azaltması eski donanım için seçilen önlemler.

## Teslim edilen ISO

| Konuk | İlk RAM | İlk CPU | 4 sa 3 dk sonra RAM | 4 sa 3 dk sonra CPU |
| --- | --- | --- | --- | --- |
| [BIOS, 2 çekirdek, 4 GiB](screenshots/final-bios-after4h.png) | 673,5 MiB | %0,51 | 695,0 MiB | %0,5 |
| [UEFI, 4 çekirdek, 8 GiB](screenshots/final-uefi-after4h.png) | 706,0 MiB | %0,375 | 734,8 MiB | %0,5 |

Her hücre 10 saniyelik ölçümün ortancasıdır. İki makine aynı ISO ile aynı anda açık kaldı. İkinci ölçüm ekran kilidi açıldıktan sonra yapıldı. İlk ve son örneklerin tamamı 1 GB hedefinin altında kaldı. Bu iki örnek aradaki en yüksek kullanım için bir sınır vermez. Gerçek bilgisayar performansı, kullanılan ekran kartına ve sürücülere göre değişebilir.

## 0.4.1

QEMU TCG, 4 vCPU, 8 GiB RAM ve UEFI ile Live masaüstünde terminal açıkken 10 saniyelik örneklerin ortancası 734,8 MiB RAM ve %0,375 CPU idi. [Ölçüm](screenshots/v041-metrics.png) konuk sistemin içindendir. 2 GiB BIOS profilinde masaüstü yaklaşık 10 dakika, 8 GiB UEFI’de yaklaşık 11,5 dakika sonra görüldü. Yazılımsal emülasyon, paylaşılmış bulut kaynakları ve ilk oturumun paket hazırlığı bu süreleri etkiler. Gerçek laptop veya VirtualBox için süre tahmini yapılamaz.
