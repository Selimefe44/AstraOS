# AstraOS 0.4.1 · VirtualBox

**Live kullanacaksanız ISO’yu takılı bırakın.** Kurulu sistemi kullanacaksanız kurulumun başarıyla bittiğini doğrulayıp sanal makineyi kapatın. Yalnızca optik sürücüden ISO’yu çıkarın ve SATA’daki VDI’yi bağlı bırakın. Live oturum geçicidir. Yeni ISO, eski kurulumları kendiliğinden güncellemez ve geçmiş Live dosyalarını geri getirmez.

- BIOS’ta uyumlu grafik varsayılan. Türkçe için açılıştaki dördüncü seçeneği kullanın. UEFI’de normal grafik varsayılan. Uyumlu grafik çözünürlüğü kısıtlayabilir.
- [Türkçe kurucu](screenshots/v041-tr.png) ve [disk seçimi](screenshots/v041-disk.png) 800 × 600 ekrana sığdı. Beklediğiniz boş sanal diski görmüyorsanız kurulumu iptal edin.
- [VBoxClient](VBOX-GUEST.md) ekran ayarlaması için eklendi. Konukta otomatik yeniden boyutlandırma, ortak pano ve dosya paylaşımı sınanmadı.
- `python3 tests/vm.py start runs/svga --iso build/AstraOS-0.4.1.iso --profile 2x2-svga --firmware bios` komutu boş 20 GiB VDI ile QEMU SVGA II deneyi başlatır. Oracle VMSVGA ayrı bir uygulamadır.
- [0.4.1 test sonuçları](../TEST_REPORT.md) ile aşağıdaki 0.4 sonuçlarını ayrı değerlendirin. 0.4.1’in ISO okuması Oracle aracıyla, işletim sistemi açılışı QEMU ile sınandı. Tam kurulum ve dosya kalıcılığı deneyi 0.4’e aittir.

---

# AstraOS 0.4 · VirtualBox uyumluluk testleri

**Kurulu sistemde Test.txt tam kapatma ve yeniden başlatmadan sonra korundu.** Bu sonuç QEMU’da 20 GiB SATA VDI ile alındı. Oracle VirtualBox’ın kendi araçları ISO’yu eksiksiz okudu. Buluttaki sürücü ve çalıştırma kısıtları yüzünden VirtualBox içinde açılış doğrulanamadı. Tüm işlemler izole bulutta ve boş deneme diskleriyle yapıldı. Fiziksel sürücü bağlanmadı.

[Kurulum özeti](screenshots/v04-vdi-summary2.png) · [Kapatmadan önce](screenshots/v04-vdi-marker1.png) · [Tekrar açıldığında](screenshots/v04-vdi-marker2.png) · [Yeniden başlatıldığında](screenshots/v04-vdi-marker3.png) · [VirtualBox ayar önerileri](#virtualbox-kullanırken)

Kaynak sürümü `7ac63e1`, kalıp `AstraOS-0.4.iso`, uzunluk 3.640.524.800 bayt. [SHA-256](../build/AstraOS-0.4.iso.sha256) değeri `0fc881b673f81fd5993ac905b3fb33a6ce1a7c4ed34e41a1c13c6561a279f2ff`.

## Oracle VirtualBox 7.2.24 r175303

Oracle’ın [Debian 13 amd64 paketini](https://download.virtualbox.org/virtualbox/7.2.24/) üreticinin SHA-256 listesiyle doğruladık. Paketi ayrı bir alana açıp VBoxManage ve VBoxSVC’yi geçici kullanıcı yapılandırmasıyla çalıştırdık. Ana sistemde paket veya çekirdek sürücüsü kurulmadı.

| Deney | Sonuç |
| --- | --- |
| Yeni makine oluşturma | Oracle Linux 64-bit, 2 vCPU, 2048 MiB, BIOS, VMSVGA 16 MiB, 3B kapalı, NAT 82540EM, AC97, OHCI/EHCI. İşlemci sayısı test için seçildi. |
| Ortam takma | PIIX4 IDE üzerinde salt okunur ISO ve Intel AHCI SATA port 0 üzerinde normal, dinamik 20.480 MiB VDI doğru algılandı. |
| ISO’nun tamamını okuma | `VBoxManage mediumio --dvd=… cat --output=-` çıktısı SHA-256 ile birebir eşleşti. |
| Katılımsız kurulum | `unattended detect` dağıtımı tanıyamadı. `NS_ERROR_FAILURE` ve `Unattended installation supported = no` döndü. Elle kurulum için bu algılama gerekmez. |
| ISO çıkarma ve takma | IDE emptydrive durumuna geçti. SATA disk bağlantısı değişmedi. ISO tekrar bağlanabildi. |
| Alternatif profil | Debian 64-bit, 4096 MiB, 128 MiB VMSVGA, 3B kapalı, BIOS ve EFI64 ayarları ayrı ayrı kaydedilip okundu. Bu bir ayar testi. |
| Anlık görüntü | Kapalı ve boş makinede görüntü alındı. ISO çıkarılıp anlık görüntüye dönüldüğünde ISO tekrar bağlıydı. |
| Gerçek konuk başlatma | `startvm --type headless` için `VERR_FILE_NOT_FOUND` alındı. VBoxHeadless doğrudan çalışırken kurulum yolu denetiminde durdu. Bulutta /dev/vboxdrv, /dev/kvm ve işlemci sanallaştırma bayrakları da yok. Konuk başlamadı. |

## QEMU TCG ile donanım denemeleri

BIOS, iki sanal çekirdek, 2048 MiB RAM, IDE optik sürücü, 20 GiB SATA AHCI VDI, 82540EM NAT, AC97, OHCI/EHCI ve USB tablet kullandık. QEMU'nun VMware SVGA aygıtı ile VirtualBox VMSVGA farklı uygulamalardır. Bu testler VirtualBox Guest Additions, paylaşılan klasör veya gerçek ses çıkışını doğrulamaz.

- Oracle aracıyla oluşturulan boş dinamik VDI tek başına [No bootable device](screenshots/v04-empty-disk.png) verdi. [ISO takıldığında](screenshots/v04-ide-boot.png) aynı diskle Live menüsü açıldı.
- VMware SVGA ve 16 MiB görüntü belleğinde Live menüsünden sonra ekran siyah kaldı. Altı dakika içinde masaüstü doğrulanamadı. QEMU sanal ağda konuk trafiği bildirdi. VDI yazma sayacı sıfırda kaldı. ACPI kapatma isteğinin ardından optik sürücünün açık olduğu QMP ile doğrulandı. Enter gönderildikten sonra süreç sonlandı.
- Aynı QEMU VMware SVGA ve 16 MiB görüntü belleğiyle [AstraOS - software graphics](screenshots/v04-vdi-software.png) seçildi. [800 × 600 masaüstü](screenshots/v04-vdi-software-desktop.png) açıldı. Çekirdek satırında `nomodeset astra.software=1` görüldü. Önceki Live oturumunda oluşturulan LiveTest.txt ve işaret dosyası bu yeni Live oturumunda yoktu. [Ask ChatGPT](screenshots/v04-vdi-software-ask.png) görev çubuğundan açıldı.
- Standart VGA, 16 MiB görüntü belleği ve ayrı boş sabit boyutlu 20 GiB VDI ile Live oturumu 1280 × 800 açıldı. Konukta tek sabit disk `/dev/sda`, DVD `/dev/sr0` olarak göründü. Intel AC97 algılandı. [Terminal açıkken 10 saniyelik ortancalar](screenshots/v04-vdi-test.png) 576,8 MiB RAM ve %1 CPU idi. Bu değerler QEMU konağının kaynak tüketimini içermez.
- [Ağ testi](screenshots/v04-vdi-netok.png) sırasında DHCP adresi ve varsayılan ağ geçidi alındı, iki ping yanıtlandı. Konuk Python ile buluttaki yerel indirme sunucusuna ulaştı ve HTTP 200 aldı. deb.debian.org için IPv4 adresi çözüldü. Dış HTTPS isteği `Network is unreachable` ile başarısız oldu. Live oturumda wget bulunmadığından yerel HTTP sınaması Python ile tekrarlandı. Bu sonuç dış internet erişimini veya fiziksel Wi-Fi desteğini doğrulamaz.
- Bulut disk kotası nedeniyle sabit VDI, QEMU'ya özel Unix soketi üzerinden geçici ve bellekte sıkıştırılmış bir NBD arka ucuyla sağlandı. Kalıbın tamamı salt okunur sunuldu. Özet tekrar doğrulandı. Kurulumdan önce tek yazılabilir diskin bu VDI olduğu, 21.474.836.480 bayt kapasitesi ve sıfır yazma sayacı QMP ile doğrulandı. [Calamares özeti](screenshots/v04-vdi-summary2.png) BIOS, MBR, 15,76 GiB ext4 ve 4,24 GiB takas alanı gösterdi. Bu testin sanal diski yalnızca test oturumu boyunca saklanır.

## 800 × 600 ekran ve Türkçe ayarlar

İlk yazılımsal grafik oturumunun ardından buluttaki geçici sanal DVD hizmeti durdu. Bu oturumda optik aygıtta 16 başarısız okuma kaydedildi. Aynı SHA-256 değerine sahip ISO’yu tekrar oluşturarak sanal DVD’ye doğrudan bağladık. İkinci temiz açılışta masaüstü yine 800 × 600 geldi.

- [Karşılama ekranında](screenshots/v04-vdi-safe2Installer.png) alt düğmeler görünmüyordu. Alt + F7, sekiz kez yukarı ok ve Enter ile pencereyi taşıdık. [Geri ve Sonraki](screenshots/v04-vdi-safeBack.png) düğmeleri görünür oldu ve çalıştı. Bu geçici yöntemde pencerenin üstü kırpılıyor. Bazı Türkçe kenar çubuğu başlıkları da sığmıyor. Sorun sürümde devam ediyor.
- Yalnızca Europe ve Istanbul seçildiğinde tarihler ve sayılar Türkçe oldu, arayüz İngilizce kaldı. Karşılama ekranında Türkçe (Türkiye) seçip ileri gidince [dil ve yerel ayarlar](screenshots/v04-vdi-turkish2.png) birlikte Türkçe oldu.
- Klavyede Turkish → Default seçiliydi. Sınama alanına Türkçe karakterler girildi. [Klavye adımında iptal](screenshots/v04-vdi-trCancel.png) onaylandı. QMP’ye göre bu oturumda VDI’ye yazılan bayt sayısı sıfırdı ve optik sürücüde okuma hatası yoktu. Kurulum başladıktan sonra iptal edilmesi ayrı bir durumdur.

**Enter göndermeden kapatma.** İkinci 800 × 600 Live oturumunda ACPI sinyalinin açtığı menüden Shut Down seçtik. Tıklamadan yaklaşık 14 saniye sonra QMP optik sürücünün açıldığını bildirdi. Makine 104. saniyede başka giriş olmadan kapandı. Bu gecikme QEMU TCG'de gözlendi. VirtualBox için bekleme süresi ölçülmedi.

## Kurulum ve diskten başlatma

- Calamares, [kurulumun bittiğini](screenshots/v04-vdi-alldone.png) bildirdi. Kurulum sonundaki QMP sayaçlarında 50.478 okuma, 60.499 yazma, sıfır başarısız okuma ve sıfır başarısız yazma vardı. Bunlar dosya sayısı değildir. Deney yazılımsal emülasyonda yaklaşık 67 dakika sürdü.
- Otomatik yeniden başlatmayı seçmedik. ACPI sinyalinin ardından [oturum menüsü](screenshots/v04-vdi-acpiConfirm.png) geldi. Shut Down seçildi. Sanal optik sürücünün açıldığı QMP ile görüldü. Ekranda yalnızca AstraOS logosu varken Enter gönderildikten sonra makine kapandı. Yazılımsal grafik denemesinde yukarıda açıklandığı gibi Enter olmadan da kapanış gerçekleşti.
- İlk kapanıştan sonra `qemu-img check -f vdi` hata bildirmedi. Optik sürücü bağlamadan aynı VDI ile [GRUB](screenshots/v04-vdi-grub1.png) ve [AstraOS giriş ekranı](screenshots/v04-vdi-loginA.png) açıldı. Önyükleyicide kalan Debian GNU/Linux etiketi kullanıcıyı yanıltabilir.

## Kalıcılık ve kapatma

1. Live oturumdaki `astra-qa` işaret dosyası kurulan yeni kullanıcının ev dizinine taşınmadı. İlk disk açılışında sistem kimliği AstraOS 0.4 (Debian 13), kök bölüm `/dev/sda1` ext4 idi. `df -h` 8,9 GiB kullanılmış ve 5,9 GiB kullanılabilir alan gösterdi.
2. [İlk açılışta](screenshots/v04-vdi-marker1.png) `Test.txt` yazıldı. `sync` ile bekleyen yazmalar tamamlandı. Ayrıca `astra-qa --marker create` ile benzersiz bir işaret oluşturuldu.
3. [ACPI sinyali](screenshots/v04-vdi-power1.png) sonrasında Shut Down seçildi. Sanal makine süreci sonlandı. VDI tekrar denetlendi ve hata bulunmadı. Aynı disk ISO takılmadan yeniden açıldı.
4. [İkinci açılışta](screenshots/v04-vdi-marker2.png) `changed_boot=true` görüldü. İşaret aynı kaldı. İki açılışta da Test.txt özetinin değeri `bbace1c4a0437e213c09a7f3abd843406581d2e278f252657bb486b63236f741` idi. Terminal açıkken 10 saniyelik RAM ortancaları sırasıyla 548,0 ve 518,6 MiB, işlemci ortancaları %1,49 ve %1 idi. Dış HTTPS testi iki oturumda da başarısız oldu.
5. Oturum menüsünden Restart seçildi. GRUB, giriş ve masaüstü yeniden açıldı. [Üçüncü açılışta](screenshots/v04-vdi-marker3.png) hem aynı dosya özeti hem aynı işaret doğrulandı. RAM ve CPU ortancaları 517,7 MiB ve %1,25 idi. Son olarak `systemctl poweroff` ile kapanış ve VDI tutarlılık testi geçti. Bu sonuçlar normal kapatma içindir. Güç kesme veya yazma sırasında anlık görüntüye dönme sınanmadı.

## Kurulu masaüstü

Masaüstüne sağ tıklayıp Ask ChatGPT seçildi. [Dosyalar menüsü](screenshots/v04-vdi-filemenu.png) ile gelen [taslak](screenshots/v04-vdi-draft.png) dosya adı, boyutu ve yazılan soruyu gösterdi. Test.txt açıldı. [Editör menüsünde](screenshots/v04-vdi-submenu.png) Explain seçildi ve [aynı panelde](screenshots/v04-vdi-explain.png) seçilen metin ve Explain işlemi görüldü. Oturum açılmadan gönderme düğmesi etkinleşmedi.

[Continue with ChatGPT](screenshots/v04-vdi-redirect.png) Firefox ESR’yi OpenAI’nin yetkilendirme adresine götürdü. `auth.openai.com` bağlantısı kurulamadı. [Durdur](screenshots/v04-vdi-restartmenu.png) ile bekleme sonlandırıldı. Gerçek hesap kullanılmadı. Bu test oturum ve sohbet başarısını doğrulamaz.

### Servisler, ses ve VirtualBox bileşenleri

- [Modül denetiminde](screenshots/v04-vdi-drivers.png) 6.12.117 çekirdeğinde `vboxguest`, `vboxsf` ve `vmwgfx` bulundu. Modüllerin varlığı gerçek VirtualBox konuk entegrasyonu için yeterli kanıt değildir. `VBoxClient` bulunamadı. Ortak pano, sürükle bırak, paylaşılan klasör ve pencereye göre otomatik boyutlandırma doğrulanmadı.
- `systemctl is-system-running` sonucu running. Sistem ve kullanıcı oturumu için `--failed` sıfır birim döndürdü. `dpkg --audit` çıktı vermedi. Kullanıcının görebildiği günlükte xdg-desktop-portal için PipeWire client.conf yükleme hatası vardı. Ekran paylaşımı sınanmadı.
- [Ses deneyi](screenshots/v04-vdi-audio.png) sırasında PulseAudio, boşta SUSPENDED olan analog stereo çıkışı 8 saniyelik sessiz PCM akışında RUNNING olarak gösterdi. Akış planlanan süre sonunda timeout ile sonlandırıldı. QEMU fiziksel hoparlöre bağlı değildi.

### Tekrar çalıştırılan testler

`tests/check-image.py` ile 176 dosya, izinler, bağlantılar ve BIOS/UEFI önyükleme kayıtları doğrulandı. 27 çevrimdışı sohbet testi geçti. İlk masaüstü koşusunda test ortamı VTE tanımını bulamadı. Test sürecine doğru GI_TYPELIB_PATH verildi ve `ASTRA_WORKSPACE_ROUNDS=5 bash tests/desktop-suite.sh` baştan sona geçti. 800 × 600, 1024 × 768 ve 1366 × 768 boyutlarında görev çubuğu ve sohbet yerleşimi denetlendi. Dosyalar, grafik, düzenleyici, notlar, VTE seçimi, bildirimler ve örnek yanıtlarla hesap değişimi de sınandı.

## VirtualBox kullanırken

- **Disk bulunamadı.** Live kullanıyorsanız optik sürücüde ISO olmalı. Hiç kurulum yapılmadıysa boş VDI tek başına açılmaz. Kurulu bir sistemi açmaya çalışıyorsanız önce SATA portundaki VDI’yi ve önyükleme sırasını kontrol edin.
- **Siyah ekran.** ISO menüsü görünüyorsa üçüncü seçenek olan AstraOS - software graphics denenebilir. Bu öneri QEMU sonucuna dayanıyor. VirtualBox VMSVGA üzerinde aynı sonuç garanti edilemez.
- **Alt düğmeler görünmüyor.** Sanal makinedeki kurucuya odaklanın. Alt + F7, yukarı ok ve Enter ile pencereyi taşıyın. Mümkünse 1280 × 800 çözünürlük kullanın.
- **Yeni deneme.** Katılımsız kurulumu atlayın. Debian 64-bit, iki işlemci, ana bilgisayarda yeterli kaynak varsa 4 GiB RAM ve dosyalara daha fazla alan ayırmak için 32 GiB dinamik VDI önerilir. Buradaki kurulum deneyi 20 GiB ile yapıldı. 32 GiB zorunluluk değildir.
- **Dosya kaybı.** Canlı oturumdaki dosyalar normal kapanıştan sonra korunmaz. Kalıcı kurulum için yalnızca boş deneme VDI’si seçilmeli. Değerli bir disk veya fiziksel aygıt bağlıysa silme seçeneği kullanılmamalı.
- Kurulum tamamlandıktan ve makine kapandıktan sonra sanal optik sürücüden ISO’yu çıkarın. SATA’da kurulum yaptığınız VDI bağlı kalsın. Sabit diski önyükleme sırasının başına alın. Kurulum BIOS ile yapıldıysa BIOS’ta, EFI ile yapıldıysa EFI’de kalın.
- Açılış diski hatasında yeniden biçimlendirmeden önce makinenin kurulu mu Live mı olduğunu, SATA disk yolunu, ortam bağlantısını ve önyükleme sırasını kontrol edin. Çalışma sırasında ani güç kesme yerine işletim sisteminden kapatın. Anlık görüntüye dönmek daha yeni değişiklikleri kaybettirebilir.
