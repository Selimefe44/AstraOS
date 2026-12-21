# AstraOS görsel referans incelemesi

## 0.4 · Masaüstü ve sohbet

Bu sürümde Apple’ın herkese açık Human Interface Guidelines belgelerini, GTK 3 ve Xfwm4 masaüstünde aşağıdaki kararlar için kullandık.

| Kaynak | AstraOS’ta uygulama |
| --- | --- |
| [macOS için tasarım](https://developer.apple.com/design/human-interface-guidelines/designing-for-macos/) | Pencerelerin başlığı ortada, kapatma ve küçültme solda. Dar ekranlarda kısayol yazısı gizlenir. |
| [Araç çubukları](https://developer.apple.com/design/human-interface-guidelines/toolbars/) | Başlatma, açık pencereler ve sistem denetimleri ayrı gruplardır. Dosya yolu ile arama aynı araç çubuğunda yer alır. |
| [Kenar çubukları](https://developer.apple.com/design/human-interface-guidelines/sidebars/) | Dosyalar’da etkin konum, simge, kalın yazı ve renkli seçimle ayırt edilir. Ask ChatGPT sağda bağımsız, boyutlandırılabilir bir penceredir. |
| [Malzemeler](https://developer.apple.com/design/human-interface-guidelines/materials) | Renk geçişleri ve belirgin ön planlar, açık ve koyu temada okunabilirlik için kullanılır. Hareketli arka plan bulanıklığı gerekmez. |

Sistem yazı tipi kullanılır. AstraOS’un güneş motifi üç ekran oranı için çizilmiş yeni manzarada devam eder. Uygulama simgeleri ve karşılama küresi bu proje için üretildi. Apple yazı tipleri, SF Symbols veya macOS varlıkları dağıtıma dahil edilmedi.

[Ask ChatGPT](screenshots/v04-panel.png) · [Koyu görünüm](screenshots/v04-dark.png) · [Çevrimdışı test mesajları](screenshots/v04-chat-test.png) · [Satış grafiği](screenshots/v04-chart.png)

## 0.3 · Sağ panelde sohbet

Videonun 25–29. saniyelerinde sağ sütun, açık belgenin yanında kalıyor. AstraOS 0.3 aynı alana hesap menüsü, kaydırılabilir mesaj geçmişi, düzenlenebilir seçim ve gönderme düğmesini yerleştirir. Sohbet doğrudan panelde ilerler. Kullanıcı onayı olmadan görev başlatan bir ajan bulunmaz. [Live görüntüsü](screenshots/v03-panel.png) · [Çevrimdışı test yanıtları](screenshots/v03-offline-test.png)

## 0.2 · Tam klipten uygulamaya

[Claude Fable 5.2 builds an operating system from scratch](https://youtu.be/vVy0BRouX6E) videosunun kullanıcı tarafından sağlanan 1920 × 1080, 25 fps, yaklaşık 38 saniyelik kopyası incelendi. Yönetmen bazı bölümleri hızlandırmış. Geçiş süresi ve uygulama hızı bu görüntülerden ölçülmedi. Videodan piksel, logo veya medya dosyası dağıtıma eklenmedi.

| Zaman | Gözlem | AstraOS 0.2 karşılığı |
|---|---|---|
| 6–7 sn | Koyu açılış, tırnaklı başlık ve ince turuncu çizgi | [Plymouth](screenshots/v02-splash.png) içinde Astra simgesi ve hareketli bekleme çizgisi |
| 7–9 sn | Sol alttaki yarım güneş, eş merkezli yaylar, ince alt çubuk | [Masaüstü](screenshots/v02-desktop.png) ve dar ekranda kısayol etiketlerini gizleyen görev çubuğu |
| 9–14 sn | Sol üstte dosya listesi, önde satır numaralı metin | Arama alanı, yer imleri, ayrıntılı liste ve durum satırlı editör |
| 16–23 sn | Sağ tık menüsü ve imlecin yanında soruya dönüşen küçük pencere | [Bağlam sorusu](screenshots/v02-question.png) ve Enter ile yerel önizleme |
| 25–29 sn | Sağ sütunda yardımcıların ilerleyişi | Gerçek taslak, karakter sayısı ve kopyalama durumu. Sohbet tarayıcıda yürür. Yerel ajanlar çalışmaz. |
| 32–38 sn | Tablo, sütun ve çizgi grafikleri | [Astra Veri](screenshots/v02-chart.png) örneklerle veya kullanıcının seçtiği CSV dosyasıyla çalışır. Uygulama dağıtımla gelir. |

## İlk sürümde kaynakların doğrulanması

11 Aralık 2026 tarihinde iki kaynak da HTTPS üzerinden HTTP 200 verdi. Anthropic duyurusunda bir dizüstünde açılan deneysel sistem, pencereler, giriş ekranı, kurulum aracı ve yerleşik Claude açıkça anlatılıyor. İlgili paragrafın hemen ardındaki medya kaydında tam video kimliği vVy0BRouX6E. Nativefirst, John Tan imzalı ve 9 Kasım 2026 tarihli ikincil bir kaynak. Üç ekran karesi ilk elden yayımlanan klipteki görünümlerle eşleşiyor. [Anthropic](https://www.anthropic.com/claude-fable-and-mythos-5-2) · [Nativefirst](https://nativefirst.ai/blog/fable-52-operating-system-empty-folder/)

Anthropic’in 1440 × 810 boyutlu ve 25 fps hızındaki 7,84 saniyelik hareketli önizlemesini çözümleyip saniyede bir kare örnekledik. Ayrıca resmî kapak karesini ve Nativefirst’te yayımlanan üç büyütülmüş kareyi inceledik. Tam YouTube videosuna erişmek için yapılan iki deneme de bulut ağ geçidinde HTTP 403 verdi. Klipteki kamera hareketleri, kurgu kesmeleri ve pencere geçişlerinin süreleri birbirinden güvenilir biçimde ayrılamıyor. [Resmî klip](https://assets.claude.com/36cbf7ed8431034d95a61bc6757fa975b26f0daf.webm) · [Resmî kapak](https://assets.claude.com/4ebdefdcc0b9be552f65cd329eccebf277ddab74.jpg) · [Tam video](https://www.youtube.com/watch?v=vVy0BRouX6E)

## Ekranda gözlenen düzen

| Öğe | Gözlem |
| --- | --- |
| Pencereler | Dosyalar sol üstte. Grafiği gösteren ikinci pencere onun önüne geliyor. Dar başlık çubukları, sağ üstte üç pencere denetimi, ince çerçeveler ve ölçülü bir gölge var. |
| Dosyalar ve grafik | Dosya yöneticisinde dar bir gezinme sütunu ve aynı satırda ad, boyut, tarih alanları var. Grafik uygulaması üstte dosya ve görünüm denetimlerine, altta geniş bir grafik alanına yer ayırıyor. |
| Görev çubuğu | Alt kenara oturmuş ince bir raf ekran genişliğini kaplıyor. Sistem menüsü ve asistan solda. Uygulama kısayolları bunları izliyor. Sistem durumu ve zaman sağda. |
| Asistan | Sağ kenardaki açık renkli dikey panelin kendi başlığı, mesaj alanı, durum göstergeleri ve kontrolleri var. Dosya penceresindeki bağlam menüsünün ilk belirgin eylemi asistanla ilgili. |
| Tipografi | Asistan başlığı kalın ve tırnaklı görünüyor. Dosya listesindeki küçük metin, başlıklar ve ikincil etiketler arasında belirgin ağırlık ve ton farkı var. Bazı asistan eylemlerinin altı çizili. Yazı ailesini karelerden saptamak mümkün değil. |
| Renk ve doku | Açık zemin, koyu yazı ve grafik çubukları, çok ince çizgiler ve alt kenarda turuncu bir daire parçası görünüyor. Kamera beyaz dengesi tüm karelere mavi-yeşil ton katıyor. Kaynak tasarımın kesin renk kodları çıkarılamıyor. |
| Hareket | Örneklenen karelerde masaüstü ve sağ panel, açılmış dosya listesi, bağlam menüsü, kısa bir metin giriş alanı, asistan yardımcısı durumları ve değişen grafik sırasıyla görülüyor. |

[Bağlam menüsü](https://nativefirst.ai/images/blog/fable52/os-window-commands.jpg) · [Asistan paneli](https://nativefirst.ai/images/blog/fable52/os-helpers-pause.jpg) · [Masaüstü ve grafik](https://nativefirst.ai/images/blog/fable52/os-csvview.jpg)

## AstraOS için uygulama ölçütleri

Alt rafta başlatıcı ve Ask ChatGPT yan yana bulunmalı. Açık pencereler ve sistem durumu aynı raftan izlenebilmeli. Sağ panel dosya yöneticisiyle yan yana çalışmaya izin vermeli. Küçük ekranlarda paneli kapatma veya daraltma denetimleri erişilebilir kalmalı.

AstraOS kendi simgesini, masaüstü çizimini ve renklerini kullanmalı. İnce kenarlar, okunur metin ve tutarlı boşluklar derinlik hissi için yeterli. Pahalı bulanıklık, sürekli çalışan duvar kâğıdı efektleri ve hareketle iletilen zorunlu durum bilgisi eski ekran kartlarına gereksiz yük getirir. Performans modunda geçişler kapatılabilmeli.

Asistan menüsünün ilk eylemi o anda seçili öğeyi anlatmalı. Sağ panel önerilen paylaşımı okuyup iptal edebilmeyi ve resmî ChatGPT oturumuna geçmeyi sağlamalı. Referanstaki yardımcı ajan sayısı, duraklatma ve geri alma denetimleri gerçek bir arka uç bu işlemleri sunmadığı sürece gösterilmemeli.

## Görsel doğrulama

AstraOS görüntüsü alınırken ekran çözünürlüğü, tema ve sanal makine profili kaydedilmeli. Karşılaştırma için üç düzen kullanılabilir: dosya penceresinin açık olduğu masaüstü, bağlam menüsü, dosya yöneticisinin yanındaki asistan paneli. Bu inceleme referans tarafını belgeler. Çalışan AstraOS görüntüleri ve ölçümleri test raporunda ayrıca doğrulanmalıdır.
