# SIAP BSANP · Pembaruan tujuh komponen

**[Unduh SIAP_7_cdeab67b.zip](https://github.com/ichsanaliuici/siap-bsanp/raw/fe1e23e5bd7c9f548f7d4fc6f5309c079607ab3a/arsip/SIAP_7_cdeab67b.zip)**

Gunakan paket ini untuk SIAP versi **SIAP-20261211-111401-cdeab67b.tar** yang sudah berjalan di Linux dengan systemd. Pemasang sudah diuji pada salinan kode dari arsip. Jalankan simulasi di server tujuan untuk memastikan kecocokan.

> **Sebelum memasang**, pastikan cadangan terbaru database, unggahan, dan konfigurasi bisa dipulihkan. Pemasang hanya mencadangkan kode. Tidak perlu mengganti database atau memulihkan TAR lama.

## Langkah 1 — Unduh langsung dari server

Gunakan satu sesi Bash untuk ketiga langkah. Contoh ini memakai folder aplikasi `/opt/siap-kanpf/app` dan layanan `siap-kanpf`. Pastikan keduanya sesuai. Siapkan Python 3.9+, Git, wget, unzip dan sha256sum. Node.js disarankan untuk memeriksa JavaScript.

Blok ini membuat folder kerja baru di luar aplikasi, memeriksa SHA-256 ZIP, lalu mengekstraknya. Biarkan ZIP di dalam folder paket tetap terkompresi.

~~~bash
cd /opt/siap-kanpf &&
kerja=$(mktemp -d /opt/siap-kanpf/update-XXXXXXXX) &&
cd "$kerja" &&
wget -O SIAP_7_cdeab67b.zip https://github.com/ichsanaliuici/siap-bsanp/raw/fe1e23e5bd7c9f548f7d4fc6f5309c079607ab3a/arsip/SIAP_7_cdeab67b.zip &&
echo '12c81a9c0e7760bc27a3c7f10dd5b794a6093fa7be5742dd592f48825527b72f  SIAP_7_cdeab67b.zip' | sha256sum -c - &&
unzip -q SIAP_7_cdeab67b.zip &&
echo "Folder pemasang siap di $kerja/SIAP_7_cdeab67b"
~~~

Lanjutkan hanya jika lokasi folder pemasang tercetak tanpa kesalahan.

## Langkah 2 — Simulasi

~~~bash
cd "${kerja:?Ulangi langkah 1}/SIAP_7_cdeab67b" &&
sha256sum -c SHA256SUMS &&
sudo python3 siap.py /opt/siap-kanpf/app siap-kanpf
~~~

Simulasi memeriksa unit dan delapan berkas sumber, lalu mencoba pembaruan pada salinan sementara. Aplikasi aktif tetap berjalan.

- **Pemeriksaan selesai tanpa mengubah aplikasi** — periksa daftar perubahan. Jika kosong, tidak perlu memasang ulang.
- **Versi berbeda**, checksum gagal, atau pesan kesalahan lain — berhenti. Catat berkas yang disebutkan. Jangan memaksa pemasangan atau menimpa folder dist.

## Langkah 3 — Pemasangan

Setelah simulasi berhasil dan cadangan siap, pilih waktu ketika sekolah dan asesor tidak sedang mengirim data. Pastikan akun `admin.bsanp` memang berwenang mengelola akun.

~~~bash
cd "${kerja:?Ulangi langkah 1}/SIAP_7_cdeab67b" &&
sudo python3 siap.py /opt/siap-kanpf/app siap-kanpf --pasang
~~~

Ketik **PASANG** saat diminta. Catat lokasi cadangan kode di `/root`. Pemasang menargetkan satu kali restart layanan `siap-kanpf` dengan mode penggunaan skema yang sudah ada.

**Jika aktivasi gagal**, kode tidak otomatis dikembalikan. Hentikan proses dan periksa status layanan serta log sebelum memulihkan kode dari cadangan.

~~~bash
systemctl is-active siap-kanpf
sudo journalctl -u siap-kanpf -n 40 --no-pager
~~~

## Periksa hasil

Jika layanan aktif, muat ulang dengan **Ctrl+F5**. Gunakan data yang sudah ada untuk memeriksa hasil.

| Komponen | Yang diperiksa |
|---|---|
| 1. Unggah dan progres | Progres sekolah serta kedua asesor sesuai data tersimpan. |
| 2. Rekap BAN-P | Laporan Provinsi menampilkan rekap per NPSN. |
| 3. Word dan Excel | Bukti Dukung menampilkan pilihan dokumen hingga 5 MB. |
| 4. Susulan sekolah v2 | Formulir tersedia pada butir terkirim sebelum dan setelah finalisasi. |
| 5. Penugasan | Nama sekolah sesuai NPSN pada tampilan asesor. |
| 6. Manajemen Akun | admin.bsanp dengan peran admin memperoleh akses bersama superadmin terkonfigurasi. Pastikan pengguna nonadmin tetap ditolak. |
| 7. Ekspor asesor | Ekspor_Akun_Asesor.py disalin tanpa menjalankan ekspor atau menghasilkan data akun. |

## Paket sebelumnya

[SIAP_Terpadu.zip](./SIAP_Terpadu.zip) · [Panduan paket sebelumnya](./BACA_DULU.md) · [Arsip](./arsip/)

Gunakan satu paket sesuai versi aplikasi. Jangan menjalankan kedua pemasang secara berurutan.
