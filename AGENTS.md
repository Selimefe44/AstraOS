# AstraOS geliştirme kuralları

- Yalnızca izole bulut çalışma alanını kullan. Ana sisteme paket kurma, fiziksel aygıtlara erişme. Derlemeyi normal kullanıcıyla yürüt.
- Önce README.md ve ARCHITECTURE.md dosyalarını oku. Derleme girdisi olan overlay dizininde gerçek parola, oturum, çerez veya kişisel veri bulunmamalı.
- Masaüstü, bağlam menüsü ve kısayol aynı astra-ask uygulamasını açmalı. Seçili metni standart girdiden ilet. Paylaşımı kullanıcı yönetir. Tarayıcı oturumunu okuma.
- Gömülü üçüncü taraf kod ve varlıkların lisans kayıtlarını koru. Kaynağı değiştirince yeniden derle, iki sanal makine profilini sırayla çalıştır. Raporlarda ISO sağlama değerini, ortamı ve ölçüm sınırlarını belirt.
- Testler için tests/vm.py ve boş sanal disk kullan. Kurulum sihirbazında hedefin yalnızca o test için oluşturulmuş geçici disk olduğunu doğrula. Kullanıcı bilgisayarına yönelme.
