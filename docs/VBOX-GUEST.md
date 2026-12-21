# VirtualBox’ta ekran boyutu

AstraOS’un X11 oturumu başladığında `guest-display` konuk ortamını denetler. Yalnızca VirtualBox olarak tanınan yerel oturumlarda çalışır. Ana bilgisayara paket kurmaz. Pano, sürükle bırak veya paylaşılan klasörleri etkinleştirmez.

- **Live oturumu.** Kayıtlı bir Xfce ekran profili bulunmuyorsa, tek ekran 1024 × 600 veya daha küçük olduğunda XRandR listesindeki 1280 × 800, o yoksa 1024 × 768 denenir. İki mod da yoksa mevcut çözünürlük korunur. Bu seçim oturum açılışında bir kez yapılır.
- **Kurulu sistem.** Yardımcı program XRandR ile kayıtlı ayarları değiştirmez. Manuel seçim için ekran ayarları kullanılabilir.
- **Guest Additions mevcutsa.** Bilinen paket başlangıç dosyaları varsa bunlara öncelik verilir. Yoksa mevcut VBoxClient’ın yardım çıktısında duyurduğu VMSVGA ekran işlevi başlatılmaya çalışılır. Yardımcı program diğer konuk hizmetlerini başlatmaz.

0.4.1 ISO’su Debian Fast Track’ten VBoxClient 7.2.24 içerir. Yalnızca ekran işlevi çağrılır. 0.4’te bu bileşen yoktu. Otomatik pencere boyutu takibi doğrulanmadı. `python3 -B tests/guest-display.py` seçim ve atlama kurallarını örnek verilerle denetler. Gerçek VirtualBox görüntü aygıtında sınama gereklidir.
