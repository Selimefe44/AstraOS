# AstraOS 0.1 bileşen lisansları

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
