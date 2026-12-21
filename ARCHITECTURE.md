# AstraOS 0.4.1 mimarisi

## Taban ve donanım

Debian 13.8 amd64 Live XFCE, 6.12.117 çekirdeğiyle birlikte GRUB EFI, ISOLINUX, Calamares, ağ araçları ve geniş bir aygıt yazılımı koleksiyonu sağlıyor. X11 ve Xfwm4, eski Intel ve AMD grafiklerinde masaüstünü GPU bileşimine mecbur bırakmıyor. Ayrı bir tarayıcı motoru çalıştırmayan GTK 3 arayüzleri, bellek hedefi açısından avantajlı. Taban ayrıca ofis ve dil paketleri içeriyor. Bunlar ISO boyutuna ve kurulum alanına yansıyor.

[Debian Live](https://www.debian.org/CD/live/) · [Debian Live Manual](https://live-team.pages.debian.net/live-manual/html/live-manual/index.en.html) · [Xfwm4](https://docs.xfce.org/xfce/xfwm4/start) · [Mesa yazılımsal çizim](https://docs.mesa3d.org/drivers/llvmpipe.html)

## Önyükleme ve kurulum

scripts/build.py, taban SHA-256 değerini denetler ve ikinci bir SquashFS katmanı üretir. live-boot, filesystem.squashfs ve zz-astra.squashfs katmanlarını salt okunur bağlar. Değişiklikler geçici üst katmana gider. ISOLINUX ve GRUB, çekirdeğe ilk initramfs ile birlikte AstraOS Plymouth temasını taşıyan ek bir cpio arşivi verir. Yazılım çizimi seçeneği nomodeset, LIBGL_ALWAYS_SOFTWARE ve GTK 4 için Cairo kullanır. Her sürücüde aynı çözünürlük sağlanamayabilir.

Calamares, unpackfs ile iki katmanı sırasıyla kurar. Hedef yapılandırma LightDM için astra oturumunu seçer. Çevrimdışı paket havuzu korunur. Ayrı Debian metin kurucusu ve pool-udeb kalıba alınmaz. VTE için sürümü sabitlenmiş yerel Debian bağlayıcısını astra-local-packages.service ilk uygun açılışta dpkg ile kaydeder. Bu işlem yalnızca konuk sistemde gerçekleşir.

## Yerel masaüstü

LightDM → astra-session → xfce4-session zinciri Xfwm4, xfsettingsd, xfdesktop ve astra-desktop bileşenlerini çalıştırır. Astra paneli X11 EWMH üzerinden görevleri ve çalışma alanlarını yönetir. Bildirimleri oturum D-Bus hattından alır. Kullanıcı tercihleri ~/.config/astra/desktop.json içinde saklanır. Performans modu GTK animasyonlarını azaltır ve masaüstü bileşimini kapatır. NetworkManager, BlueZ, pavucontrol ve Xfce güç yöneticisi aygıt kontrollerini sağlar.

Thunar tek öğe seçimini dosya yolu olarak, Astra editörü, notlar ve VTE terminali seçili metni standart girdi üzerinden panele iletir. Önizleme tek bir Gtk.Application örneğinde çalışır. Firefox ESR yalnızca OAuth yetkilendirmesi ve kullanıcının açtığı hesap ayarları için kullanılır. Ayrıntılar için [güvenlik incelemesi](docs/SECURITY.md) ve [görsel kaynak incelemesi](docs/DESIGN.md) dosyalarına bakın.

### Dosya ve veri akışı

Astra Dosyalar (`astra-files`) yerel dizini GIO ile izler. Hızlı arama, klasördeki ilk 2.000 görünür öğe üzerinde çalışır. Büyük klasörler ve gelişmiş işlemler için kenar çubuğundan Thunar'a geçilebilir. Metin belgeleri Astra Editör'e, CSV dosyaları Astra Veri'ye açılır. Uygulamalar dosya yolunu kabukta komuta dönüştürmeden bağımsız parametre olarak alır.

`astra-data` UTF-8 CSV dosyalarını Python csv modülüyle okur. Grafikler GTK DrawingArea ve Cairo ile yerel olarak çizilir. Sayısal sütunlar seçilen kategoriye göre toplanır. Üst sınırlar 2 MiB, 5.000 satır, 40 sütun, 100.000 hücre ve grafikte 60 gruptur. Hesap tablosu formülleri çalıştırılmaz.

Üç farklı ekran oranı için statik birer JPEG bulunur. Oturum başında xrandr çıktısı uygun resmi seçer. Var olan kullanıcı duvar kâğıdı tercihi korunur. Xfwm4 bileşim gerektirmez. Açık pencereleri gösteren alan sabit düğmelerin ölçüsüne göre daralır.


### Ask ChatGPT

`astra-ask` tek örnekli GTK 3 uygulamasıdır. D-Bus ile gelen seçimler düzenlenebilir önizlemeye girer. GTK ana iş parçacığı yalnızca arayüzü yönetir. Giriş, çıkış ve gönderim sırayla bir arka plan iş parçacığında yürür. Yanıt parçaları GLib olay döngüsüne aktarılır ve salt metin olarak gösterilir.

`usr/local/share/astra/chat` altındaki üç modül iş bölümünü sağlar.

- `login.py` varsayılan tarayıcıda OpenAI yetkilendirmesi başlatır. 127.0.0.1 üzerindeki geçici dinleyici dönüşü alır. PKCE S256, state, nonce, yayıncı, hedef, hesap ve OpenSSL ile RS256 imza doğrulaması kullanılır.
- `accounts.py` her kayıt için verilen istemci kimliğini ve yerel oturumu saklar. Yenilemeleri dizin kilidiyle sıraya alır. Hesap değiştirme ve çıkış konuşmayı temizler.
- `inference.py` her gönderimde seçili hesaba uygun model listesini sorgular. Görünür ilk modeli seçer. OpenAI Responses API üzerinden `stream=true`, `store=false` ile gelen SSE akışını işler. Başarısız gönderimleri otomatik tekrarlamaz. Modelin metni çalıştırılmaz.

Uygulama bağlamı bellekte en fazla sekiz soru ve yanıttan oluşur. Tek taslak 64 KiB, gönderilen metin toplamı 512 KiB ile sınırlıdır. Gerekirse en eski soru ve yanıtlar birlikte atılır. Konuşma dosyası, arka planda görev yürüten ajan veya ekran erişimi yoktur.


### 0.4 arayüzü

Görev çubuğunda simge boyutları sabittir. Kullanılabilir yatay alan azaldığında önce klavye ipucu gizlenir ve sığmayan görevler bir menüde toplanır. Xlib, pencere özellikleri okunurken bekleyen olayları kendi kuyruğuna alabilir. Bu durumda dosya tanımlayıcısı yeniden okunabilir olmayabilir. `DesktopWindows.pending()` kuyrukta olay bulursa çubuk GLib ana döngüsünde tek bir ek güncelleme planlar. Kaçırılan bildirimler için 400 ms aralıklarla yalnızca olay kuyruğu kontrol edilir. Değişiklik yokken pencere listesi yeniden okunmaz.

Ask ChatGPT, `Gtk.Stack` içinde karşılama ile yazışma görünümü arasında geçer. `Conversation` metin katmanının altına kullanıcının mesaj balonlarını çizer. Böylece yerel metin seçimi ve satır kaydırma çalışmaya devam eder. Giriş ve gönderme işlemleri sırasında ilerleme göstergesi, küçük ekranlarda sıkıştırılmış karşılama ve performans modunda geçişsiz görünüm kullanılır. Açık ve koyu renk seçimleri panel başlatılırken okunur.

`scripts/render-ui.py` uygulama simgelerini ve karşılama görselini, `scripts/render-art.py` duvar kâğıdı ve Xfwm4 çerçevelerini üretir. PNG ve JPEG dosyaları kalıba hazır konur. Görüntü üretimi kullanıcı oturumunda çalışmaz.

### 0.4.1 ile gelen sanal makine ayarları

BIOS için ISOLINUX varsayılanı `live2` (nomodeset), UEFI için GRUB varsayılanı ilk normal girdidir. Her ikisinde de İngilizce ve Türkçe için ayrı uyumlu grafik seçenekleri vardır. Live girdilerindeki `noprompt noeject` kapanışta sanal CD’nin kendiliğinden ayrılmasını önlemeyi amaçlar. Kurulumdan sonra sanal CD elle çıkarılır. Calamares tam ekran açılır ve yan sütunu gizler. Kurulu sistemde GRUB menü adı yalnızca grub-mkconfig içinde değişir. Debian’ın EFI dizini korunur. Kurulu sistem için yazılımsal görüntüleme yalnızca QEMU ve 15ad:0405 birlikte saptandığında eklenir.

[VirtualBox ekran yardımcısı](docs/VBOX-GUEST.md) yerel X11 oturumuna özeldir. PipeWire’ın portal için gereken istemci ayarı, kullanıcı oturumundan önce konuk içindeki astra-local-packages.service tarafından dokuz yerel paketten sağlanır. Kurulum eksik paketlerle sınırlıdır. Başarılı kurulum işareti `/var/lib/astra/local-packages-ready`. Ses sunucusu PulseAudio olarak kalır. Paket listesi ve sağlama değerleri derlemede denetlenir.

`astra-qa --network` seçilirse deb.debian.org için bir HTTPS HEAD isteği başlatılır. Vekil sunucu ayarları korunur. Çıktıda DNS, TCP ve TLS durumları ile biliniyorsa hata aşaması yer alır. Saptanamayan aşamalar boş kalır. Test bir ChatGPT oturumu açmaz.
