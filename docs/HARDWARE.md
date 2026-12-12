# AstraOS donanım uyumluluğu

## Hedef bilgisayar

64 bit x86 işlemci, dört çekirdek ve 8 GB RAM hedefleniyor. Bir dizüstünün üretim yılı tek başına uyumluluk ölçütü değildir. Gerçek bilgisayarda test yapılmadı. 32 bit işlemci ve yalnızca 32 bit UEFI kullanan modeller bu kalıbın hedefi dışındadır.

| Bileşen | Yazılım ve kapsam |
| --- | --- |
| Önyükleme | BIOS için ISOLINUX, x86-64 UEFI için GRUB. Secure Boot ile donanım testi yapılmadı. |
| Grafik | Linux 6.12, Mesa, Xorg ve Xfwm4. Başlangıçta bileşim kapalıdır. Üçüncü açılış seçeneği yazılım çizimini zorlar. Fiziksel Intel, Radeon ve NVIDIA GPU testleri bekliyor. |
| Ağ | NetworkManager, nmtui ve kablosuz aygıt yazılımları. QEMU sanal Ethernet kullandı. Wi-Fi için örnek donanım aileleri Intel iwlwifi, Atheros, Broadcom ve Realtek. Model ve aygıt kimliğiyle doğrulama gerekir. |
| Bluetooth | BlueZ ve bluetoothctl kurulu. QEMU testinde Bluetooth adaptörü yoktu. Eşleştirme sınanmadı. |
| Ses | pavucontrol ve PulseAudio uyumlu hizmetler. Sanal HDA aygıtında fiziksel ses çıkışı sınanamaz. |
| Güç | Xfce güç yöneticisi, systemd-logind ve ACPI. Pil ömrü, parlaklık, uyku ve kapak davranışı donanıma bağlıdır. |
| Depolama | Calamares, en az 15 GiB alan ister. Deney için 24 GiB sanal VirtIO disk seçildi. |

## Sanallaştırma

QEMU TCG altında q35, standart VGA, USB tablet ve e1000e kullanıldı. Konuklara doğrudan fiziksel aygıt aktarılmadı. Hızlandırma olmadan çalışabilen bir masaüstü, eski bir iGPU üzerindeki kare hızını kanıtlamaz. Ölçümler [performans raporunda](PERFORMANCE.md), senaryo sonuçları [test raporunda](../TEST_REPORT.md).

[Aygıt yazılımları ve sürücü paketleri](../licenses/debian-packages.tsv) · [Debian firmware rehberi](https://wiki.debian.org/Firmware)
