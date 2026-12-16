# AstraOS · Ask ChatGPT güvenlik incelemesi

Görev çubuğu ve bağlam menüleri aynı yerel GTK penceresini açar. Metin düzenleyici ve terminal seçimi UTF-8 olarak standart girdiden geçer. Kaynak kodunda kabuk üzerinden komut oluşturma yoktur. En fazla 65.536 baytlık seçim kabul edilir. Dosya veya görsel seçimi yalnızca adı ve boyutu, klasör seçimi en fazla 60 doğrudan alt öğenin adını gösterir. Klasör taraması özyinelemeli değildir. Dosyanın içeriği veya ekran görüntüsü alınmaz.

Önizlemede metni ve seçilen işlemi düzenleyebilirsin. **Onayla ve istemi kopyala** düğmesi bu içeriği sistem panosuna koyar. Masaüstündeki panoya erişebilen uygulamalar kopyalanan metni okuyabilir. **ChatGPT girişini aç** düğmesi her zaman aynı HTTPS adresini varsayılan tarayıcıya iletir. Seçim, sistem bilgileri ve dosya yolu URL’ye eklenmez. İstemi yapıştırma, dosya ekleme ve gönderme tarayıcıda ayrı kullanıcı eylemleridir. [Resmî giriş sayfası](https://chatgpt.com/auth/login)

Parola ve oturum bilgileri resmî sitede kalır. Panel tarayıcı profiline, depolanan kimlik bilgilerine, API anahtarına veya hesabın abonelik durumuna erişmez. Hesap doğrulaması ve site tarafından sunulan misafir erişimi OpenAI’nin kontrolündedir. Panel oturum açıldığını bağımsız olarak doğrulayamaz. Sohbet yanıtları tarayıcıda görüntülenir.

## 0.2 sürümünde dosya ve tablo seçimi

Dosyalar içinde açılan küçük soru kutusu, yazılan soruyu ve öğenin adını standart girdiden geçirir. Normal dosyanın boyutu da eklenir. Soru boş bırakılırsa dosya ya da klasör önizlemesi açılır. Veri uygulaması CSV satırını yalnızca o satırın bağlam menüsünden seçilen işlemle panele aktarır. Önizlemedeki kişisel bilgileri kopyalamadan önce denetleyin.

## Doğrulama

- İzole bir X11 görüntüsü ve yeni oturum D-Bus’ında gerçek ikinci süreçler var olan paneli açtı. Aynı pencere, seçilen işlem ve düzenlenebilir metin test edildi. Salt açma komutu mevcut taslağı korudu.
- Onay öncesi panodaki önceki değer korundu. Onay düğmesine basılınca seçilen işlem ve metin panoya yazıldı. Dosya içeriği ve üst klasör yolu önizlemeye girmedi.
- GTK’nin tarayıcı açma çağrısı birim testinde yakalanarak hedef URL doğrulandı. Giriş adresine ayrıca yapılan anonim HTTPS isteği HTTP 200 döndürdü. Gerçek kullanıcı oturumuyla uçtan uca giriş yapılmadı.
- 65.536 bayttan büyük seçim, UTF-8 hatası ve NUL baytı ayrı komut satırı testlerinde reddedildi.
- Bu testler geliştirme ortamındaki Xvfb üzerinde çalıştı. ISO’nun sanal makine testleri için dağıtımın genel test raporuna bak.

[Test kodu](../tests/test-ask.py) · [Gerçek panel görüntüsü](screenshots/ask-panel-xvfb.png)

## Kaynak ve marka

Düğme ve pencere OpenAI’nin ChatGPT giriş sayfasında yayımlanan 48×48 site simgesini kullanır. Bu simge AstraOS kaynak kodunun MIT lisansı dışında kalır. SHA-256 `b113a53f2188572f0b56eb6a923198426864d816c7deab16d1dcb3dc96da1771`. [Özgün simge](https://chatgpt.com/cdn/assets/startup-v2/optimized/assets/favicon-48x48.7d42b2e65f.png)
