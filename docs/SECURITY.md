# AstraOS · Ask ChatGPT güvenlik incelemesi

Görev çubuğu ve bağlam menüleri aynı yerel GTK penceresini açar. Metin düzenleyici ve terminal seçimi UTF-8 olarak standart girdiden geçer. Kaynak kodunda kabuk üzerinden komut oluşturma yoktur. En fazla 65.536 baytlık seçim kabul edilir. Dosya veya görsel seçimi yalnızca adı ve boyutu, klasör seçimi en fazla 60 doğrudan alt öğenin adını gösterir. Klasör taraması özyinelemeli değildir. Dosyanın içeriği veya ekran görüntüsü alınmaz.

## Gönderim ve bağlam

Dosyalar soru kutusuna yazılan metni ve seçilen öğe bilgilerini aktarır. Veri yalnızca kullanıcının seçtiği CSV satırını iletir. Sağ tıklama, giriş veya paneli açma mesaj göndermez. **Onayla ve gönder** ya da **Ctrl + Enter** ile işlem adı, taslak ve aynı hesapta bu konuşmanın son sekiz soru-cevap çifti içinden boyut sınırına sığan kısım OpenAI’ye gönderilir. Yeni bir konuya geçerken bağlamı sıfırlamak için **Yeni sohbet** seçin. Eski yanıtlar paylaşılmadan önce buna dikkat edin. Panel panoya yazmaz. Aynı kullanıcı oturumundaki başka uygulamalar yerel seçimleri görebilir.

**Durdur** yerel bağlantıyı keser. Gönderilmiş bir isteği geri almaz veya harcanan kullanımın iadesini garanti etmez. Başarısız ve yarım yanıtlar sonraki mesajlara eklenmez. Panel geçmişi bellekte tutar. Pencere kapatıldığında o konuşma sona erer. Sunucu tarafı veri işleme koşullarını OpenAI belirler.

## Hesap güvenliği

OpenAI'nin [açık kaynak akışı](https://developers.openai.com/siwc/token-sharing-open-source/sign-in) kullanılır. Parola tarayıcıda OpenAI’ye girilir. Panel çerezleri okumaz. Tarayıcı dönüşü için yalnızca geçici bir 127.0.0.1 portu açılır. Kimlik ve izinler doğrulanmadan sohbet etkinleştirilmez. Sohbet yalnızca HTTPS üzerinden api.openai.com adresine gider. Yanıt metinleri komut olarak çalıştırılmaz.

Yerel kullanıcıya ait `~/.local/state/astra/chat/accounts.json` dosyası hesap bilgisi, istemci kimliği, oturum belirteçleri ve rastgele kurulum kimliğini içerir. Dizin izinleri 0700, dosya izinleri 0600'dür. **Dosya ayrıca şifrelenmez.** Aynı Linux hesabına veya yedeklerine erişebilen biri belirteçleri okuyabilir. Bu dosyayı paylaşmayın. Ortak kullanıcı hesabında giriş yapmayın.

Çıkış sırasında yenileme yetkisi iptal edilmeye çalışılır ve yerel belirteçler temizlenir. Hesap seçimi için kayıt kimliği ve e-posta kalabilir. Uzaktan iptal doğrulanamazsa ChatGPT ayarlarından uygulama bağlantısını kaldırın. Tarayıcı oturumu ayrıca kapatılmalıdır. [Hesaplar ve oturumlar](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions) · [Kullanım ayarları](https://chatgpt.com/settings/usage)

## Doğrulama

[Çevrimdışı tümleşik test](../tests/ask-session.py) geçici anahtar, örnek OpenAI yanıtları ve gerçek yerel dönüş bağlantısıyla çalışır. [Masaüstü testi](../tests/test-ask.py) seçim, onay, durdurma, hesap değişimi ve panoyu denetler. Gerçek hesapla giriş ve yanıt doğrulanmadı. [Test raporu](../TEST_REPORT.md)

## Kaynak ve marka

Düğme ve pencere OpenAI’nin ChatGPT giriş sayfasında yayımlanan 48×48 site simgesini kullanır. Bu simge AstraOS kaynak kodunun MIT lisansı dışında kalır. SHA-256 `b113a53f2188572f0b56eb6a923198426864d816c7deab16d1dcb3dc96da1771`. [Özgün simge](https://chatgpt.com/cdn/assets/startup-v2/optimized/assets/favicon-48x48.7d42b2e65f.png)
