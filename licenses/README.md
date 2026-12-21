# AstraOS bileşen lisansları

AstraOS’un kendi programları, simgesi, çizimleri ve belgeleri proje kökündeki MIT lisansını kullanır. Debian’dan alınan kaynaklar, paketler, ikili dosyalar ve uyarlanan yapılandırmalar kendi lisanslarına tabidir. Kaynak çalışmasını gösteren Fable görsellerinin bağlantıları tasarım belgesinde bulunur.

## Debian

Taban, Debian 13.8.0 Live Xfce amd64 kalıbıdır. Her paketin telif sahipleri, yeniden dağıtım koşulları ve kaynak bilgileri kendi copyright dosyasında bulunur. Firmware ve işlemci mikrokodu için ilgili üreticilerin koşulları geçerli olabilir. Masaüstünde bu dosyalara /usr/share/doc/PAKET/copyright ve /usr/share/common-licenses/ yollarından da erişilebilir. [Debian telif biçimi](https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/)

* [debian-notices.tar.gz](debian-notices.tar.gz) hem paket belgelerini hem başvurdukları ortak lisans metinlerini içerir. Dizinler arasındaki Debian bağlantıları korunur. Arşivin SHA-256 özeti a2e472965dfc4a7bcc29f782eee1245ba6db778ad5930fed577aef679e54de74.
* [debian-packages.tsv](debian-packages.tsv) sabitlenen Live imajının 2.409 paket ve sürümünü içerir.
* [debian-sources.tsv](debian-sources.tsv) aynı 2.409 paketi, yalnızca çevrimdışı kurulum havuzunda bulunan 23 ek paket/sürümü ve AstraOS katmanındaki VTE GObject Introspection paketini kapsar. İkili paket sürümüne ek olarak kaynak paket adını, tam kaynak sürümünü ve o sürümün Debian Snapshot bağlantısını verir. Built-Using ve Static-Built-Using alanları Debian’ın ek kaynak bağımlılıklarını bildirdiği kayıtlar için korunur.

2.433 paket/sürüm kaydının her biri için ilgili telif belgesi bulundu. Ortak belge kullanan paketlerin yolları çözümlendi ve arşivdeki 2.233 ayrı belgenin baytları özgün paketlerden çıkarılan dosyalarla karşılaştırıldı. Bu sayı hukuki lisans türlerinin sayısını göstermez.

Karşılık gelen Debian kaynaklarını indirmek için tablodaki kaynak sürümü sayfasında .dsc ve ona eşlik eden orig ve debian arşivlerini seçin. Güncel kaynaklar Debian havuzlarında, kaldırılmış eski sürümler Snapshot arşivinde bulunur. Kaynak paketleri türe göre açmak için dpkg-source -x kullanılabilir. Sürüm tablosu kaynak arşivlerinin kendisini içermez. [Debian paket havuzu](https://deb.debian.org/debian/pool/) · [Güvenlik deposu](https://security.debian.org/debian-security/pool/) · [Debian Snapshot](https://snapshot.debian.org/)

## OpenAI ve ChatGPT

Ask ChatGPT düğmesinde kullanılan 48 × 48 PNG dosyası ChatGPT sitesinin simgesidir. OpenAI ve ChatGPT adları ile ilgili işaretler OpenAI’ye aittir. Simge MIT lisansı kapsamı dışındadır. Kullanım ve yeniden yayımlama OpenAI’nin marka kurallarına tabidir. AstraOS bağımsız bir projedir. Dosyanın SHA-256 özeti b113a53f2188572f0b56eb6a923198426864d816c7deab16d1dcb3dc96da1771. [OpenAI marka kuralları](https://openai.com/brand/) · [Özgün simge](https://chatgpt.com/cdn/assets/startup-v2/optimized/assets/favicon-48x48.7d42b2e65f.png)

## 0.4.1 ek paketleri

[Debian Fast Track](https://fasttrack.debian.net/debian-fasttrack/pool/contrib/v/virtualbox/) paketinden yalnızca VBoxClient ve [telif belgesi](../overlay/usr/local/share/doc/astra-vboxclient/copyright) alındı. Kaynak paket virtualbox 7.2.24-dfsg-1~fto13+1 aynı dizindedir. İmzalı InRelease için kullanılan arşiv anahtarı `6387B08A37B33C80BA4837B742C1F1CB97D3A73C`. [İkili paket](https://fasttrack.debian.net/debian-fasttrack/pool/contrib/v/virtualbox/virtualbox-guest-x11_7.2.24-dfsg-1~fto13+1_amd64.deb) SHA-256 değeri `da96593c8343c175daddfc17097794cbd25ba46669406a1a350a9fa43092bb0b`.

Aşağıdaki Debian paketlerinin telif belgeleri paketlerde ve kurulum sonrasında /usr/share/doc altında bulunur. [SHA-256 listesi](../overlay/usr/local/share/astra/pipewire/SHA256SUMS)

| Paket | Sürüm | Kaynak |
| --- | --- | --- |
| [pipewire](https://deb.debian.org/debian/pool/main/p/pipewire/pipewire_1.4.2-1_amd64.deb) | 1.4.2-1 | [pipewire](https://snapshot.debian.org/package/pipewire/1.4.2-1/) |
| [pipewire-bin](https://deb.debian.org/debian/pool/main/p/pipewire/pipewire-bin_1.4.2-1_amd64.deb) | 1.4.2-1 | [pipewire](https://snapshot.debian.org/package/pipewire/1.4.2-1/) |
| [libpipewire-0.3-modules](https://deb.debian.org/debian/pool/main/p/pipewire/libpipewire-0.3-modules_1.4.2-1_amd64.deb) | 1.4.2-1 | [pipewire](https://snapshot.debian.org/package/pipewire/1.4.2-1/) |
| [libffado2](https://deb.debian.org/debian/pool/main/libf/libffado/libffado2_2.4.9-2_amd64.deb) | 2.4.9-2 | [libffado](https://snapshot.debian.org/package/libffado/2.4.9-2/) |
| [libroc0.4](https://deb.debian.org/debian/pool/main/r/roc-toolkit/libroc0.4_0.4.0+dfsg-5_amd64.deb) | 0.4.0+dfsg-5 | [roc-toolkit](https://snapshot.debian.org/package/roc-toolkit/0.4.0+dfsg-5/) |
| [libuv1t64](https://deb.debian.org/debian/pool/main/libu/libuv1/libuv1t64_1.50.0-2_amd64.deb) | 1.50.0-2 | [libuv1](https://snapshot.debian.org/package/libuv1/1.50.0-2/) |
| [libopenfec1](https://deb.debian.org/debian/pool/main/o/openfec/libopenfec1_1.4.2.11+dfsg-1_amd64.deb) | 1.4.2.11+dfsg-1 | [openfec](https://snapshot.debian.org/package/openfec/1.4.2.11+dfsg-1/) |
| [libconfig++11](https://deb.debian.org/debian/pool/main/libc/libconfig/libconfig++11_1.7.3-2_amd64.deb) | 1.7.3-2 | [libconfig](https://snapshot.debian.org/package/libconfig/1.7.3-2/) |
| [libxml++2.6-2v5](https://deb.debian.org/debian/pool/main/libx/libxml++2.6/libxml++2.6-2v5_2.42.3-2_amd64.deb) | 2.42.3-2 | [libxml++2.6](https://snapshot.debian.org/package/libxml++2.6/2.42.3-2/) |
