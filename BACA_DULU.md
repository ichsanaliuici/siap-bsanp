# SIAP • Panduan pembaruan di server lain

Gunakan untuk SIAP yang sudah berjalan dengan Python 3.9+, Git, unzip dan systemd di Linux. Gunakan Node.js untuk cek sintaks JavaScript. Server kosong perlu instalasi lengkap. Untuk Docker jangan jalankan pemasang ini.

## 1. Unduh satu ZIP

Unduh SIAP_Terpadu.zip dari GitHub ke Downloads. Biarkan terkompresi. Pastikan ada cadangan database, unggahan dan konfigurasi yang bisa dipulihkan. Pilih waktu sepi. Pemasang hanya mencadangkan kode.

## 2. Kirim melalui Windows PowerShell

~~~powershell
$server = Read-Host 'SSH tujuan (pengguna@host)'
scp "$HOME\Downloads\SIAP_Terpadu.zip" "${server}:"
if ($LASTEXITCODE -ne 0) { throw 'Transfer gagal' }
ssh $server
~~~

## 3. Cek di terminal Linux

~~~bash
hostname
systemctl list-units --type=service --all | grep -Ei 'siap|instrumen'
~~~

Sesuaikan dua baris pertama dengan server tujuan. Gunakan satu sesi Bash hingga selesai. Jangan lanjut jika host atau unit salah.

~~~bash
app=/opt/instrumen-sd-mi
unit=instrumen-sd-mi
systemctl is-active "$unit"
systemctl show "$unit" -p WorkingDirectory -p MainPID
ls -l "$app/server.py" "$app/dist/portal.js"
~~~

## 4. Simulasi tanpa mengganti kode aktif

~~~bash
kerja=$(mktemp -d) &&
unzip -q "$HOME/SIAP_Terpadu.zip" -d "$kerja" &&
cd "$kerja/SIAP_Terpadu" &&
sha256sum -c SHA256SUMS &&
sudo python3 siap.py "$app" "$unit"
~~~

Empat paket diproses pada salinan sementara sesuai urutan progres, rekap BAN-P, Word/Excel dan susulan v2. Bila versi berbeda, hentikan. Jangan menyalin berkas secara manual. Bila daftar perubahan kosong, lewati pemasangan.

## 5. Pasang saat simulasi berhasil

~~~bash
sudo python3 siap.py "$app" "$unit" --pasang
~~~

Periksa nama host, folder dan layanan. Ketik PASANG hanya jika benar. Catat lokasi cadangan kode di /root. Pemasang memeriksa ulang, mencadangkan kode, mengganti berkas yang berubah, lalu memulai ulang layanan satu kali menggunakan SIAP_SERVE_EXISTING_SCHEMA=1 untuk restart ini. Tidak ada impor database. Kegagalan aktivasi setelah penyalinan tidak otomatis mengembalikan kode. Jika terjadi kesalahan, berhenti dan periksa status berikut bersama pengelola server sebelum memulihkan berkas dari cadangan mode terkait.

~~~bash
systemctl is-active "$unit"
sudo journalctl -u "$unit" -n 40 --no-pager
~~~

## 6. Verifikasi

Tekan Ctrl+F5. Cocokkan progres sekolah, Asesor 1 dan Asesor 2 pada Laporan Provinsi untuk NPSN yang dikenal. Periksa petunjuk Word dan Excel maksimal 5 MB di Bukti Dukung serta formulir Susulan sekolah pada butir terkirim sebelum dan setelah finalisasi. Jangan kirim data uji ke produksi.

## 7. Tiga pilihan tambahan

Jalankan hanya bila diperlukan, setelah mode utama selesai. Perintah berikut hanya simulasi. Tambahkan --pasang di ujung perintah pilihan bila cocok dan perubahan memang diinginkan. Setiap pemasangan yang mengubah kode melakukan restart tersendiri.

- Nama sekolah di penugasan asesor — gunakan **sudo python3 siap.py "$app" "$unit" --mode nama**. Pemasang menggunakan folder dan unit yang Anda tentukan.
- Manajemen Akun — gunakan **sudo python3 siap.py "$app" "$unit" --mode admin**. Ini memberikan akses tambahan kepada admin.bsanp dengan peran admin, termasuk jika superadmin khusus telah ditetapkan. Lewati jika tidak diperlukan.
- Ekspor akun asesor — lihat opsi dengan **python3 paket/Ekspor_Akun_Asesor.py --help**. Ekspor terpisah untuk PostgreSQL lokal dengan psql dan akses yang sesuai. Contoh berikut meminta nama database dan skema aktual. Hasil berisi data pribadi tanpa sandi asli. Simpan secara terbatas dan jangan unggah ke GitHub.

~~~bash
read -r -p 'Nama database SIAP: ' db
read -r -p 'Skema aktif SIAP: ' schema
sudo python3 paket/Ekspor_Akun_Asesor.py --database "$db" --schema "$schema" --output "/root/Akun_Asesor_$(date +%Y%m%d_%H%M%S).csv"
~~~
