# SIAP Terpadu • Mulai di sini

**[Unduh SIAP_Terpadu.zip](https://github.com/ichsanaliuici/siap-bsanp/raw/b3712d1ff2958668671e9c9a07c558417d39a526/SIAP_Terpadu.zip)** · **[Baca panduan langkah demi langkah](./BACA_DULU.md)**

Untuk server Linux dengan SIAP yang sudah berjalan melalui systemd, cukup unduh satu ZIP di atas. Jangan timpa folder aplikasi. Ikuti BACA_DULU.md untuk mengirim ZIP lewat PowerShell, memeriksa server dan menjalankan simulasi. Siapkan cadangan data sebelum pemasangan.

- Mode utama memproses progres, rekap BAN-P, unggahan Word/Excel dan susulan sekolah v2.
- Perbaikan nama sekolah dan akses admin dipilih terpisah. Ekspor akun asesor dijalankan hanya bila dibutuhkan.
- SHA-256 ZIP versi ini adalah `62685b276fdce6ff81317eba4a5d468cf2a75629235f3d48e9ea7d83c8962836`.

**Pilih satu cara saja.** Bagian di bawah untuk pengguna yang masih memakai empat ZIP terpisah. Lewati jika sudah menggunakan paket terpadu.

---

# Memperbarui SIAP di server lain

**Jangan menimpa folder aplikasi dengan tujuh berkas di repo ini.** Panduan ini berlaku untuk SIAP yang sudah berjalan dengan Python 3 dan systemd serta sudah memiliki data. Server kosong memerlukan instalasi lengkap terlebih dahulu. Untuk Docker, gunakan prosedur deployment kontainer setempat.

## 1. Unduh empat ZIP ke Downloads

Klik nama paket, lalu pilih **Download raw file**. Pertahankan nama asli dan biarkan ZIP tetap terkompresi.

| Urutan | Paket | Fungsi |
|---|---|---|
| 1 | [SIAP_Update_Unggah_Progres.zip](./SIAP_Update_Unggah_Progres.zip) | Memperbaiki unggah bukti dan hitungan progres sekolah serta asesor. |
| 2 | [SIAP_Rekap_BANP_Per_NPSN.zip](./SIAP_Rekap_BANP_Per_NPSN.zip) | Menampilkan rekap per NPSN dan menyediakan mode aktivasi tanpa inisialisasi database. |
| 3 | [SIAP_Unggah_Word_Excel_Sekolah.zip](./SIAP_Unggah_Word_Excel_Sekolah.zip) | Mengaktifkan unggahan Word dan Excel. |
| 4 | [SIAP_Susulan_Sekolah_v2.zip](./SIAP_Susulan_Sekolah_v2.zip) | Mengizinkan susulan pada butir terkirim sebelum dan sesudah finalisasi. |

Lewati patch akses admin, program ekspor akun asesor, dan paket nama sekolah. Beberapa paket mengubah berkas portal yang sama, sehingga urutan pemasangan penting. Tidak perlu mengimpor atau mengganti database.

## 2. Kirim dari PowerShell Windows

Masukkan alamat SSH server tujuan, misalnya pengguna@host. Jika ada berkas lama dengan nama sama di direktori rumah server, pindahkan dahulu agar tidak tertimpa.

~~~powershell
$server = Read-Host 'Alamat SSH server tujuan (pengguna@host)'
$nama = @(
    'SIAP_Update_Unggah_Progres.zip'
    'SIAP_Rekap_BANP_Per_NPSN.zip'
    'SIAP_Unggah_Word_Excel_Sekolah.zip'
    'SIAP_Susulan_Sekolah_v2.zip'
)
$berkas = foreach ($n in $nama) {
    $p = Join-Path "$HOME\Downloads" $n
    if (!(Test-Path -LiteralPath $p -PathType Leaf)) {
        throw "Berkas belum ditemukan: $p"
    }
    $p
}
scp @berkas "${server}:"
if ($LASTEXITCODE -ne 0) { throw 'Pengiriman gagal. Berhenti di sini.' }
ssh $server
~~~

## 3. Pastikan server dan layanan benar

Di Linux gunakan Bash. Sesuaikan dua baris pertama dengan lokasi dan unit aktual. Contoh di bawah mengikuti konfigurasi pemasang nama sekolah. Bila belum tahu nama unit, lihat daftar layanan dengan `systemctl list-units --type=service --state=running`.

~~~bash
app=/opt/instrumen-sd-mi
unit=instrumen-sd-mi

hostname
systemctl is-active "$unit"
systemctl show "$unit" -p WorkingDirectory -p MainPID
ls -l "$app/server.py" "$app/portfolio.py" "$app/bukti_files.py" "$app/dist/portal.js" "$app/dist/index.html"
~~~

**Berhenti** jika host keliru, layanan tidak aktif, atau ada berkas yang hilang. Gunakan sesi SSH yang sama untuk langkah berikutnya. Pastikan tersedia cadangan database dan unggahan yang dapat dipulihkan. Jadwalkan saat pengguna tidak sedang mengirim data karena layanan akan dimulai ulang hingga tiga kali.

## 4. Simulasikan dulu, lalu pasang berurutan

Tempel satu blok berikut. Skrip memeriksa identitas proses dan checksum empat ZIP, lalu mencoba semua perubahan pada salinan lima berkas. Ketik **PASANG** hanya setelah simulasi berhasil dan waktu pemeliharaan dimulai. Menekan Enter saja akan mengakhiri simulasi tanpa mengubah aplikasi aktif.

~~~bash
(
  set -eu
  : "${app:?Ulangi langkah 3}" "${unit:?Ulangi langkah 3}"
  for alat in python3 git unzip sha256sum sudo systemctl; do
    command -v "$alat" >/dev/null || { echo "Belum tersedia: $alat"; exit 1; }
  done
  systemctl is-active --quiet "$unit"
  pid=$(systemctl show "$unit" -p MainPID --value)
  sudo python3 - "$app" "$pid" <<'PY'
from pathlib import Path
import os, sys
app = Path(sys.argv[1]).resolve(strict=True)
proc = Path('/proc') / sys.argv[2]
args = (proc / 'cmdline').read_bytes().split(bytes(1))
if not any((proc / 'cwd' / os.fsdecode(a)).resolve() == app / 'server.py' for a in args if a.endswith(b'server.py')):
    sys.exit('Layanan dan direktori aplikasi tidak cocok.')
PY
  kerja=$(mktemp -d)
  echo "Folder kerja: $kerja"
  paket=(SIAP_Update_Unggah_Progres SIAP_Rekap_BANP_Per_NPSN SIAP_Unggah_Word_Excel_Sekolah SIAP_Susulan_Sekolah_v2)
  for nama in "${paket[@]}"; do
    cp "$HOME/$nama.zip" "$kerja/"
  done
  cd "$kerja"
  sha256sum -c - <<'SUM'
8db18077b69219fcd975bdd9bd5f9f630fbb32b1dcbc6b00fa82424fea356a64  SIAP_Update_Unggah_Progres.zip
f10ab87fc17f2dc6baee2c6fc3f59e3218d2370b7b7d685b678b71deb653368d  SIAP_Rekap_BANP_Per_NPSN.zip
5d2d3551cd1a0150d28d46144ab086b454b4f93cd123759a718293740ac410ea  SIAP_Unggah_Word_Excel_Sekolah.zip
87f6259c43c7e2aa599ad4f77ac41502015c36504b42b4ce8fe3d03155a33ac3  SIAP_Susulan_Sekolah_v2.zip
SUM
  berkas=(server.py portfolio.py bukti_files.py dist/portal.js dist/index.html)
  mkdir -p awal/dist uji/dist
  for f in "${berkas[@]}"; do
    sudo cp -a "$app/$f" "awal/$f"
    sudo cp -a "$app/$f" "uji/$f"
  done
  echo "Cadangan kode awal: $kerja/awal"
  for nama in "${paket[@]}"; do
    echo "Simulasi: $nama"
    unzip -q "$nama.zip" -d "$nama"
    sudo python3 "$kerja/$nama/pasang.py" "$kerja/uji" --pasang
  done
  echo 'Simulasi selesai. Cadangan di atas selama simulasi hanya untuk salinan uji.'
  read -r -p 'Ketik PASANG untuk memperbarui aplikasi aktif: ' jawab
  [ "$jawab" = PASANG ] || { echo 'Aplikasi aktif belum diubah.'; exit 0; }
  for f in "${berkas[@]}"; do
    sudo cmp "awal/$f" "$app/$f"
  done
  for nama in "${paket[@]}"; do
    echo "Pemasangan: $nama"
    sudo python3 "$kerja/$nama/pasang.py" "$app"
    if [ "$nama" = SIAP_Update_Unggah_Progres ]; then
      sudo python3 "$kerja/$nama/pasang.py" "$app" --pasang
    else
      sudo sh "$kerja/$nama/aktifkan.sh" "$app" "$unit"
    fi
  done
  systemctl is-active "$unit"
  echo 'Keempat paket selesai diproses. Lanjutkan ke langkah 5.'
)
~~~

**Jika terjadi kesalahan, berhenti.** Jika checksum gagal, cek versi unduhan. Jika muncul pesan versi berbeda atau patch gagal, jangan paksa menyalin berkas. Jika sudah mengetik PASANG, sebagian paket mungkin telah terpasang. Catat nama paket, pesan kesalahan, lokasi cadangan awal, dan cadangan saat pemasangan. Simpan cadangan awal di tempat aman karena folder sementara dapat dibersihkan sistem. Untuk pemeriksaan layanan gunakan perintah berikut di server, lalu samarkan data sensitif sebelum membagikan hasilnya.

~~~bash
systemctl is-active "$unit"
sudo journalctl -u "$unit" -n 40 --no-pager
~~~

## 5. Periksa tampilan tanpa mengirim data uji

Muat ulang dengan **Ctrl+F5**. Gunakan data yang sudah ada.

- **BAN-P → Laporan Provinsi** — pilih NPSN yang dikenal dan cocokkan isian sekolah, status kirim, serta progres Asesor 1 dan Asesor 2.
- **Sekolah → butir draf → Bukti Dukung** — pastikan Word dan Excel tercantum dengan batas 5 MB per berkas.
- **Sekolah → butir terkirim → Bukti Dukung** — cek formulir Susulan sekolah sebelum dan sesudah finalisasi jika kedua contoh tersedia. Cukup buka formulir tanpa menekan Kirim susulan.

Pemasang mencadangkan kode. Cadangan tersebut tidak mencakup database atau unggahan. Aktivasi melalui aktifkan.sh menggunakan SIAP_SERVE_EXISTING_SCHEMA=1 untuk restart tersebut. Pengiriman susulan oleh pengguna kemudian akan menyimpan data tambahan. Pemeriksaan tampilan belum menguji penyimpanan. Uji pengiriman lengkap di lingkungan uji terpisah.
