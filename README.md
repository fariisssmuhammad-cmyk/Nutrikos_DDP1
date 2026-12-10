# NutriKos

> **Video Demonstrasi (YouTube):** https://youtu.be/syWqJOgbmGQ?si=r4OkzAHe7oKiGxHm

### Kelompok 6
* **Muhammad Nabil Syazi** - 2606806673
* **Faris Muhammad Firhan Putra Indriya** - 2606859162 
* **Falisha Rheinandra Ayudhiamirza** - 2606859156 

## Deploy ke Streamlit Community Cloud

Repositori ini memakai `app.py` sebagai entrypoint, `requirements.txt` untuk dependensi Python, dan `.streamlit/config.toml` untuk tema. `assets/cozy_kitchen_bg.jpg`, CSS, dan katalog makanan sudah disertakan di Git. Tidak diperlukan `packages.txt` atau secrets untuk menjalankan demo.

1. Push seluruh perubahan kode dan aset ke repositori GitHub. Pastikan `data/users.json`, `data/active_sessions.json`, `data/accounts/`, `data/avatars/`, dan `data/meal_photos/` **tidak** ikut di-commit.
2. Di [Streamlit Community Cloud](https://share.streamlit.io/), pilih **Create app** lalu tentukan repositori, branch, dan file utama `app.py`.
3. Buka **Advanced settings** dan pilih Python **3.14** agar sesuai dengan lingkungan proyek yang diuji. Versi pustaka dipasang dari `requirements.txt`; aplikasi tidak memerlukan secrets untuk mode demo.
4. Deploy, lalu buka URL `*.streamlit.app` yang diberikan. Pilih **Masuk Cepat (Akun Demo: NUTLOR)** untuk memeriksa Beranda, kalender, galeri, dan grafik. Jika build gagal, lihat **Manage app → Logs**.

**Batas penting penyimpanan:** akun, password hash, token login, catatan, dan foto saat ini ditulis ke berkas lokal instance. Streamlit Community Cloud tidak menjamin berkas yang dibuat saat aplikasi berjalan tetap ada setelah reboot, redeploy, atau perpindahan instance. Karena itu deployment ini cocok untuk **demo sementara**, bukan penyimpanan akun atau jurnal pribadi jangka panjang. Akun demo juga dapat dibuka dan diubah oleh siapa pun yang memiliki akses ke aplikasi. Untuk penggunaan publik dengan data yang harus bertahan, pindahkan akun/sesi/jurnal ke database dan foto ke object storage sebelum mengundang pengguna menyimpan data pribadi. Jangan membagikan URL yang memuat parameter `session`.

Uji lokal sebelum push dari folder proyek:

```powershell
.\venv\Scripts\python.exe -m unittest
.\venv\Scripts\python.exe -m streamlit run app.py
```

**Web Interaktif Perencana Kalori, Isi Piringku, & Penyeimbang Gizi Mingguan Anak Kos**  
Proyek Akhir Dasar-Dasar Pemrograman 1 (DDP 1) — Fakultas Ilmu Komputer Universitas Indonesia.

NutriKos dibangun menggunakan ekosistem **Python** (`Streamlit`, `Plotly`, serta pustaka standar `json`, `csv`, `hashlib`, `datetime`, dan `unittest`) lengkap dengan asisten maskot interaktif bergaya 2D retro pixel art **Si Ceplok (Telur Ceplok 32x32)** menggunakan Inline SVG dan `st.components.v2`.

## Fitur utama

1. **Kalkulator Kebutuhan Gizi Berbasis Sains**:
   - Menghitung **BMR** (persamaan Mifflin–St Jeor) dan **TDEE** berdasarkan tingkat aktivitas kuliah/olahraga serta tujuan (`Pertahankan BB`, `Turun BB`, `Naik BB`).
   - Menghitung target makronutrisi harian (50% Karbohidrat, 20% Protein, 30% Lemak) serta acuan serat harian (`25 g/hari`).
2. **Pencatatan Harian & Pemantauan Isi Piringku**:
   - Di Folder 02, pilih **Racik dari Bahan** untuk menghitung dan menyimpan hidangan dari 250 bahan berdasarkan berat gram.
   - Memantau keterpenuhan empat komponen **Isi Piringku**: *Makanan Pokok*, *Lauk-Pauk*, *Sayuran*, dan *Buah-buahan*.
   - Mendukung pilih dari 28 menu katalog lokal anak kos, galeri kartu menu cepat, **Mode Ketat Kaya Serat**, input makanan manual, serta ubah/hapus porsi.
3. **Monitoring Mingguan & Penyeimbang Gizi Besok**:
   - Fitur ceklis cepat *"Minggu ini sudah makan apa saja?"* serta simulasi 1-klik pola makan anak kos.
   - Mengevaluasi konsumsi 7 hari terakhir untuk mendeteksi **makanan yang perlu dikurangi** (lauk digoreng/ayam berlemak berlebih, mie instan, minuman manis).
   - Menyusun **Rencana Menu Penyeimbang Besok**: jika minggu ini dominan ayam/gorengan dan kurang serat, sistem memprioritaskan menu kaya serat (*Sayur-mayur* & *Buah-buahan*) dan menyediakan penjadwalan langsung ke hari esok.
4. **Maskot Pixel-Art Interaktif "Si Ceplok" (32x32 Inline SVG)**:
   - Melayang di pojok kanan bawah layar (dapat di-*minimize*/*expand*) tanpa file gambar eksternal (`shape-rendering="crispEdges"`).
   - Empat ekspresi otomatis sesuai status gizi harian & mingguan:
     - `idle`: berkedip tiap 3 detik dengan animasi *breathing* halus.
     - `happy`: mata melengkung (`^ ^`), senyum lebar, *bounce* ceria, dan tangan melambai saat kalori ideal & komponen Isi Piringku seimbang.
     - `hungry`: mata sayu, mulut bergelombang (`~`), dan kuning telur meleleh ke bawah saat belum makan / kalori kurang.
     - `warning`: mata pusing (`> <`) dengan tetes keringat biru `#4FC3F7` dan animasi *wobble* saat kurang sayur/buah atau kalori berlebih.
   - Klik **Si Ceplok** untuk animasi lompat kecil sekaligus mengganti tips nutrisi anak kos secara acak pada *speech bubble* kotak pixel.

## Menjalankan aplikasi

### Akun dan tampilan Sanctuary

- Daftar melalui **Buat Akun Baru**, atau gunakan **⚡ Masuk Cepat** untuk akun demo NUTLOR dengan enam hari catatan fiktif. Akun demo bersifat bersama pada instalasi lokal tersebut.
- Beranda memakai tiga kartu Bento: kalender bulanan, Si Ceplok dan progres harian, serta foto terbaru. Empat folder di bawahnya membuka fitur utama. Klik tanggal kalender untuk mengganti tanggal aktif; panah bulan dapat dipakai untuk menelusuri riwayat.
- **Jurnal Foto & Cerita Makan** di Catatan Makanan menerima JPG, JPEG, PNG, dan WebP maksimal 8 MB / 20 megapiksel. Nama makanan dapat dipilih dari catatan tanggal aktif atau diketik. Foto disimpan segera dan tampil pada galeri Analisis & Riwayat; ini tidak menambah entri gizi secara otomatis.
- Password disimpan sebagai hash PBKDF2 dengan salt acak. `data/users.json` menyimpan identitas akun; `data/accounts/<id>/nutrition.json` menyimpan profil dan riwayat gizi, sedangkan `journal.json` menyimpan metadata foto per akun. Media berada di `data/avatars/<id>/` dan `data/meal_photos/<id>/`. Seluruh data pribadi ini diabaikan Git.
- Tombol **Simpan semua perubahan** menyimpan catatan gizi. **Keluar / Ganti Akun** juga menyimpannya sebelum membersihkan sesi; jika terjadi konflik penyimpanan, sesi tetap terbuka agar cadangan dapat diekspor. Login dipulihkan saat refresh melalui token URL `session` yang tersimpan di `data/active_sessions.json`. Logout mencabut token dan membersihkan parameter URL. Buka URL tanpa token untuk menampilkan layar login. Jangan membagikan URL bertoken karena pemegangnya dapat membuka akun tersebut. Pemulihan login tidak menyimpan perubahan catatan yang belum disimpan.
- Berkas lama `data/user_data.json` tetap tersedia dan tidak otomatis dipindahkan ke akun mana pun. Ekspor JSON/CSV tetap menggunakan kontrak data gizi lama; foto tidak disertakan. Untuk mencadangkan foto dan akun, salin folder `data/` secara lokal.

Indikator kalender memprioritaskan merah (kalori <70% atau >115% target, atau maksimal dua komponen), kemudian kuning (tag manis/gorengan/instan mencakup lebih dari separuh total porsi, atau serat belum terpenuhi saat kalori minimal 80%). Toska memerlukan minimal empat komponen dan kalori 80–115%; catatan lain berwarna kuning, dan tanggal tanpa entri berwarna abu-abu. Warna adalah ringkasan edukatif dari data tercatat, bukan diagnosis.

Penyimpanan JSON dan akun ini ditujukan untuk demonstrasi lokal dalam satu proses Streamlit. Logika BMR/TDEE, validasi, grafik, dan penyimpanan gizi tetap menggunakan modul sebelumnya.

Disarankan Python 3.11 atau lebih baru. Buka terminal di folder proyek ini:

```powershell
# Jika sudah tersedia folder venv di proyek ini:
.\venv\Scripts\python.exe -m streamlit run app.py

# Atau instalasi baru dengan virtual environment:
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Alternatif pada Windows: klik kanan `jalankan.ps1` lalu pilih *Run with PowerShell*, atau jalankan `powershell -File .\jalankan.ps1`.

## Alur penggunaan & skenario demo video

1. Buka aplikasi, perhatikan maskot **Si Ceplok** menyapa sesuai waktu WIB di pojok kanan bawah.
2. Klik **Coba profil contoh** di sidebar (atau isi form **Profil** lalu klik **Hitung & gunakan profil**).
3. Buka **Penyeimbang Gizi**, lalu klik **Muat contoh minggu anak kos (dominan ayam)** atau ceklis menu yang sudah dimakan minggu ini.
4. Amati bagaimana sistem mendeteksi dominasi ayam/gorengan & minimnya serat, menampilkan daftar **Makanan yang perlu dikurangi**, mengubah ekspresi **Si Ceplok** menjadi pengingat penyeimbang serat, dan merekomendasikan menu sayur/buah kaya serat untuk besok.
5. Klik **+ Jadwalkan besok** pada menu sayur/buah rekomendasi, atau buka **Catatan Makanan** dan aktifkan **Mode ketat kaya serat** pada galeri menu cepat.
6. Tambahkan menu pelengkap Isi Piringku pada hari ini hingga skor Isi Piringku dan kalori ideal tercapai — ekspresi **Si Ceplok** otomatis berubah menjadi **`happy` (`^ ^`)** sambil melambaikan tangan!
7. Buka **Analisis & Riwayat** untuk melihat diagram donat energi makro, perbandingan target, serta mengunduh rekap CSV/JSON. Klik **Simpan semua perubahan** di sidebar untuk menyimpan secara atomik ke `data/user_data.json`.

## Arsitektur modul & pembagian kerja tim

| Berkas | Tanggung jawab |
|---|---|
| `app.py` | Antarmuka Streamlit (4 halaman), interaksi pengguna, dan Session State |
| `nutrikos/core.py` | Rumus sains BMR, TDEE, tujuan kalori, makro, evaluasi kalori/protein, snapshot porsi |
| `nutrikos/balance.py` | Evaluasi 4 komponen Isi Piringku, analisis 7 hari terakhir, aturan penyeimbang besok, & logika status maskot |
| `nutrikos/mascot.py` | Matriks pixel 32x32 Si Ceplok, generator Inline SVG `crispEdges`, dan komponen melayang Streamlit CCv2 |
| `nutrikos/validation.py` | Pemeriksaan tipe data, rentang input dewasa, skema katalog, dan skema JSON pengguna |
| `nutrikos/storage.py` | Penyimpanan JSON atomik (`tempfile` + `os.replace`), sidik SHA-256 pendeteksi konflik, ekspor CSV/JSON |
| `nutrikos/charts.py` | Visualisasi Plotly (donat energi makro, batang target, cakupan Isi Piringku mingguan, tren serat harian) |
| `data/katalog_makanan.json` | 28 menu contoh anak kos lengkap dengan makronutrisi, serat, dan pemetaan Isi Piringku |
| `tests/` | Rangkaian pengujian otomatis (`test_core.py`, `test_storage.py`, `test_balance.py`, `test_app.py`) |

Pembagian peran yang disarankan untuk 3–4 anggota kelompok:
- **Anggota 1 (Sains Gizi & Validasi)**: `nutrikos/core.py`, `nutrikos/validation.py`, `tests/test_core.py`.
- **Anggota 2 (Algoritma Isi Piringku & Penyeimbang Mingguan)**: `nutrikos/balance.py`, `tests/test_balance.py`.
- **Anggota 3 (UI Interaktif & Maskot Pixel)**: `app.py`, `nutrikos/mascot.py`, `.streamlit/config.toml`, `tests/test_app.py`.
- **Anggota 4 / Gabungan (Dataset, Penyimpanan & Visualisasi)**: `data/katalog_makanan.json`, `nutrikos/storage.py`, `nutrikos/charts.py`, `tests/test_storage.py`.

## Pengujian otomatis

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

Seluruh pengujian menggunakan direktori sementara sehingga tidak menyentuh `data/user_data.json` milik pengguna.
