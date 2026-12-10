# 🍳 NutriKos — Asisten Gizi & Jurnal Makan Anak Kos

**Web Interaktif Perencana Kalori, Pemantau *Isi Piringku*, Peracik Bahan Makanan, & Penyeimbang Gizi Mingguan Anak Kos**  
Proyek Akhir Mata Kuliah **Dasar-Dasar Pemrograman 1 (DDP 1)** — Fakultas Ilmu Komputer, Universitas Indonesia.

> 🎬 **Video Demonstrasi (YouTube):** https://youtu.be/syWqJOgbmGQ?si=r4OkzAHe7oKiGxHm

---

## 👥 Identitas Kelompok — Kelompok 6

| No | Nama Lengkap | NPM | Peran & Tanggung Jawab Utama |
| :-: | :--- | :---: | :--- |
| 1 | **Muhammad Nabil Syazi** | `2606806673` | Mesin Sains Gizi (BMR/TDEE/Makro), Validasi & Penyimpanan Atomik, serta *Meal Builder* (250 Bahan Pangan) |
| 2 | **Faris Muhammad Firhan Putra Indriya** | `2606859162` | Arsitektur UI/UX *Cozy Kitchen Sanctuary*, Navigasi Folder, Kalender & Mini-Map Kuliner, serta Sistem Akun & Sesi |
| 3 | **Falisha Rheinandra Ayudhiamirza** | `2606859156` | Algoritma *Isi Piringku* & Penyeimbang Gizi Mingguan, Visualisasi Grafik Plotly, Katalog Menu, serta Maskot Pixel *Si Ceplok* |

---

## 📖 Gambaran Umum Proyek

**NutriKos** adalah aplikasi web interaktif bertema *Cozy Kitchen Sanctuary* yang dirancang untuk membantu mahasiswa kos merencanakan kebutuhan energi harian, memantau kelengkapan gizi seimbang berdasarkan pedoman **Isi Piringku**, meracik hidangan dari bahan pangan berdasarkan berat gram, mendokumentasikan cerita & lokasi makan, serta menyeimbangkan pola konsumsi mingguan yang sering didominasi makanan cepat saji atau gorengan.

Aplikasi ini dibangun menggunakan ekosistem **Python** (`Streamlit 1.67.0`, `Plotly 7.1.0`, `Pillow 13.0.0`, serta pustaka standar `json`, `csv`, `hashlib`, `hmac`, `secrets`, `datetime`, `pathlib`, dan `unittest`), dilengkapi asisten maskot interaktif bergaya *2D retro pixel-art* **Si Ceplok (32×32 Inline SVG)** dan komponen interaktif **Streamlit Custom Components v2 (`st.components.v2`)**.

---

## ✨ Fitur Utama

### 1. Beranda *Cozy Kitchen Sanctuary* (Bento Grid Asimetris & Panduan Multi-Toggle)
- **01 · Kalender Kesehatan Interaktif (`st.components.v2`)**: Kalender bulanan klik-langsung dengan indikator warna edukatif harian (*Sehat*, *Terlalu manis / kurang seimbang*, *Kurang sehat*, *Kosong*), lengkap dengan kartu **Intip Catatan Tanggal Terpilih**, lencana **🔥 Streak Catat**, dan **🌿 Hari Sehat**.
- **02 · Teman Dapurmu (Si Ceplok & Progres Harian)**: Menampilkan maskot pixel-art **Si Ceplok**, bar progres *Kalori*, *Serat*, dan *Kelengkapan Isi Piringku*, pelacak hidrasi **💧 Minum Air (0–8 Gelas)**, tombol cepat (*Ide Menu Kos* & *Sapa Si Ceplok*), serta daftar **Misi Gizi Hari Ini**.
- **03 · Cerita di Meja Makan (Jurnal Foto Pribadi)**: Menampilkan foto momen makan terbaru, judul hidangan, cerita singkat, serta strip galeri *thumbnail* 1 baris *scroll* horizontal untuk bertukar foto utama secara instan.
- **04 · Jejak Kuliner (Mini-Map Cozy SVG & Google Maps)**: Menampilkan ilustrasi peta vektor *cozy* beserta catatan lokasi tempat makan (warung, kantin, atau kafe), tautan langsung **🗺️ Lihat di Google Maps**, serta fitur tambah/ubah lokasi langsung dari Beranda.
- **Ringkasan & Panduan Gizi (*Multi-Open Accordion*)**: Tiga kartu panduan (*Target Kalori Harian*, *Pantauan Isi Piringku*, dan *Evaluasi Mingguan*) yang dapat dibuka bersamaan dengan animasi *slide-down* halus.
- **4 Kartu Navigasi *Physical Folder Sheet***: Sistem navigasi empat folder dengan kode warna identitas seragam antara kartu mini di Beranda, tab halaman sub-folder tanpa celah, dan indikator aktif di sidebar.

### 2. Folder 01 · Profil, Kalkulator Gizi & Kartu Warga Kos (`#2A9D8F`)
- **Identitas & Foto Profil Akun**: Mendukung unggah, pratinjau, penggantian, dan penghapusan foto profil (`PNG`, `JPG`, `JPEG`, `WebP` maks. 8 MB, di-*encode* ulang secara aman dengan `Pillow` untuk membersihkan metadata EXIF) dengan *fallback* avatar inisial otomatis.
- **Kalkulator Sains Gizi**: Menghitung **BMR** (persamaan *Mifflin–St Jeor* pria/wanita) dan **TDEE** berdasarkan 4 tingkat aktivitas serta tujuan model (`Pertahankan BB`, `Turun BB`, `Naik BB` ±300 kkal dengan batas bawah BMR).
- **Target Makronutrisi & Serat**: Membagi kebutuhan energi harian ke proporsi model (50% Karbohidrat, 20% Protein, 30% Lemak dengan konversi 4/4/9 kkal/g) serta acuan serat harian (`25 g/hari`).
- **🎮 Kartu Warga Kos & Statistik Perjalanan Gizi**: Menampilkan level konsistensi mencatat (`Lv. 1` s.d. `Lv. 4`), total hari tercatat, total porsi, rata-rata kalori & kelengkapan komponen, *streak* terbaik, jumlah foto kuliner, serta daftar **Top 5 Makanan Paling Sering Dimakan**.

### 3. Folder 02 · Catatan Makanan, Peracik Bahan & Jurnal Foto (`#E76F51`)
- **Racik dari Bahan (*Ingredient & Meal Builder*)**: Menghitung total kalori, protein, karbohidrat, lemak, serat, dan komponen *Isi Piringku* secara presisi dari **250 bahan pangan lokal** berdasarkan berat gram per bahan, serta mendukung pencarian bahan langsung dengan waktu makan & takaran opsional.
- **Katalog Menu Cepat & Mode Ketat Kaya Serat**: Memilih dari **28 menu contoh anak kos**, kartu pilih cepat 1-klik dengan filter komponen, serta *toggle* **Mode ketat kaya serat** yang mengunci sementara menu tinggi gorengan/mie instan/minuman manis ketika asupan mingguan kurang seimbang.
- **Input Manual & Kelola Porsi**: Menambahkan makanan di luar katalog dengan validasi numerik ketat, mengubah jumlah porsi tanpa menggandakan pengali, atau menghapus entri pada riwayat gabungan harian.
- **Pemantauan *Isi Piringku* Harian**: Mengevaluasi keterpenuhan 4 komponen utama (*Makanan Pokok*, *Lauk-Pauk*, *Sayuran*, dan *Buah-buahan*) beserta progres serat harian dan jurnal foto makanan + lokasi tempat makan.

### 4. Folder 03 · Monitoring Mingguan & Penyeimbang Gizi Besok (`#8AB17D`)
- **Ceklis Cepat Mingguan & Simulasi Anak Kos**: Memasukkan frekuensi menu selama 7 hari terakhir atau memuat simulasi 1-klik *"Minggu anak kos (dominan ayam)"*.
- **Deteksi Makanan yang Perlu Dikurangi**: Mengevaluasi jendela 7 hari terakhir untuk mendeteksi dominasi gorengan/lemak jenuh, olahan instan, atau minuman manis beserta alasan dan saran penggantinya.
- **Rekomendasi & Penjadwalan Menu Penyeimbang Besok**: Menyusun rekomendasi menu kaya serat (*Sayuran* & *Buah-buahan*) dan menyediakan tombol **+ Jadwalkan besok** dalam satu klik.

### 5. Folder 04 · Analisis Visual, Galeri & Ekspor Riwayat (`#F4A261`)
- **Visualisasi Interaktif Plotly**: Diagram donat proporsi energi makronutrisi (4/4/9), grafik batang pencapaian gram makronutrisi terhadap target harian, grafik keterpenuhan komponen *Isi Piringku* 7 hari, serta grafik tren serat harian.
- **Galeri Cerita Makan & Rekap Harian**: Menampilkan seluruh koleksi jurnal foto dan tabel rekap riwayat per tanggal yang benar-benar dicatat (hari tanpa catatan tidak diasumsikan nol konsumsi).
- **Ekspor & Cadangan Aman**: Unduh rekap dalam format **CSV** (dilengkapi BOM UTF-8 untuk Excel dan netralisasi karakter pemicu *spreadsheet formula injection*) maupun cadangan **JSON**.

### 6. Maskot Pixel-Art Interaktif "Si Ceplok" (32×32 Inline SVG)
- Dirender murni dari matriks kode Python ke Inline SVG (`shape-rendering="crispEdges"`) di dalam Shadow DOM `st.components.v2` tanpa aset gambar eksternal.
- Memiliki ekspresi kontekstual dinamis (`idle`, `happy`, `hungry`, `warning`, serta respons hidrasi/pedas/waktu WIB), animasi CSS GPU-accelerated ringan, aksesoris progres/streak, dan *speech bubble* interaktif berisi tips gizi anak kos saat diklik.

---

## 🚀 Cara Instalasi & Menjalankan Aplikasi secara Lokal

Disarankan menggunakan **Python 3.11 – 3.14**. Buka terminal (*PowerShell* / *Command Prompt*) pada direktori proyek ini:

### Opsi 1 — Menggunakan Virtual Environment Baru
```powershell
# 1. Buat virtual environment
py -m venv venv

# 2. Pasang seluruh dependensi dari requirements.txt
.\venv\Scripts\python.exe -m pip install -r requirements.txt

# 3. Jalankan aplikasi Streamlit
.\venv\Scripts\python.exe -m streamlit run app.py
```

### Opsi 2 — Jika Folder `venv` Sudah Tersedia di Proyek
```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

### Opsi 3 — Skrip Pintas Windows PowerShell
Klik kanan berkas `jalankan.ps1` lalu pilih **Run with PowerShell**, atau jalankan:
```powershell
powershell -File .\jalankan.ps1
```

---

## 🎬 Alur Penggunaan & Skenario Demo

1. **Masuk ke Aplikasi**: Buat akun pribadi melalui tab **Buat Akun Baru**, atau klik **⚡ Masuk Cepat (Akun Demo: NUTLOR)** untuk langsung menjelajahi aplikasi dengan profil dan 6 hari catatan contoh fiktif.
2. **Atur Profil & Foto Akun (`Folder 01`)**: Buka **Profil & Target Gizi**, unggah foto profil (opsional), sesuaikan data fisik/aktivitas/tujuan lalu klik **Hitung & gunakan profil** untuk melihat BMR, TDEE, target makro, dan *Kartu Warga Kos*.
3. **Catat & Racik Makanan (`Folder 02`)**: Buka **Catatan Makanan**, coba meracik hidangan dari tab **Racik dari Bahan** (250 bahan per gram), pilih dari **Katalog Menu Cepat**, atau simpan foto beserta nama kantin/tempat makan pada **Jurnal Foto & Cerita Makan**.
4. **Cek Jejak Kuliner & Kalender di Beranda**: Kembali ke **Beranda Dapur**, klik *thumbnail* foto pada Kartu 03 untuk menukar cerita makan, lalu klik **🗺️ Lihat di Google Maps** pada Kartu 04 (*Jejak Kuliner*).
5. **Simulasi Penyeimbang Mingguan (`Folder 03`)**: Buka **Penyeimbang Gizi**, klik **Muat contoh minggu anak kos (dominan ayam)**, amati deteksi *Makanan yang perlu dikurangi*, lalu jadwalkan menu sayur/buah kaya serat untuk besok dengan tombol **+ Jadwalkan besok**.
6. **Analisis Grafik & Unduh Rekap (`Folder 04`)**: Buka **Analisis & Riwayat** untuk memeriksa grafik Plotly, galeri cerita makan, dan mengunduh rekap **CSV** atau cadangan **JSON** di sidebar.

---

## 🗂️ Struktur Direktori & Arsitektur Modul

```text
Nutrikos_DDP1/
├── app.py                              # Entrypoint utama Streamlit, navigasi 5 tampilan, & orkestrasi state
├── requirements.txt                    # Daftar dependensi tersemat (Streamlit, Plotly, Pillow)
├── jalankan.ps1                        # Skrip pintas menjalankan aplikasi di Windows PowerShell
├── .streamlit/
│   └── config.toml                     # Konfigurasi tema dasar Streamlit
├── assets/
│   ├── sanctuary.css                   # Desain Cozy Kitchen, Physical Folder Sheet, & animasi CSS @keyframes
│   └── cozy_kitchen_bg.jpg             # Ilustrasi latar dapur hangat HD-2D
├── nutrikos/
│   ├── __init__.py                     # Penanda paket modular NutriKos
│   ├── core.py                         # Rumus sains BMR, TDEE, makro 50/20/30, evaluasi gizi, & snapshot porsi
│   ├── balance.py                      # Evaluasi 4 komponen Isi Piringku, analisis 7 hari, & penyeimbang besok
│   ├── validation.py                   # Validasi tipe/rentang numerik, normalisasi Isi Piringku, & skema JSON
│   ├── storage.py                      # Penyimpanan JSON atomik, deteksi konflik SHA-256, & ekspor CSV/JSON
│   ├── accounts.py                     # Autentikasi PBKDF2-HMAC-SHA256, token sesi, avatar, & jurnal foto akun
│   ├── account_ui.py                   # Gerbang login/registrasi, akun demo NUTLOR, & header utama
│   ├── sanctuary.py                    # Bento Grid Beranda, Kalender CCv2, Mini-Map Cozy SVG, & statistik profil
│   ├── mascot.py                       # Matriks pixel 32x32 Si Ceplok, generator Inline SVG, & komponen CCv2
│   ├── charts.py                       # Visualisasi Plotly (donat energi makro, batang target, & tren mingguan)
│   ├── ingredients.py                  # Kalkulasi gizi hidangan racikan dari 250 bahan berdasarkan berat gram
│   ├── meal_builder.py                 # Mesin pencarian cepat bahan pangan berbasis awalan kata & alias
│   ├── meal_builder_storage.py         # Penyimpanan atomik jurnal komponen makanan & waktu makan per akun
│   ├── meal_builder_ui.py              # Komponen UI Meal Builder (@st.fragment) & tampilan riwayat gabungan
│   └── meal_builder_integration.py     # Penggabungan riwayat lintas sumber, matriks mingguan, & filter catatan
├── data/
│   ├── katalog_makanan.json            # 28 menu contoh anak kos beserta gizi, serat, & tag pola makan
│   ├── ingredients.json                # 250 bahan pangan dengan nilai gizi per 100 g & komponen Isi Piringku
│   ├── katalog_bahan.json              # 250 bahan pangan dengan alias & satuan takaran untuk pencarian cepat
│   └── README.md                       # Dokumentasi skema & status ilustratif dataset katalog
└── tests/
    ├── test_app.py                     # Pengujian integrasi antarmuka Streamlit (AppTest) lintas halaman & sesi
    ├── test_accounts.py                # Pengujian keamanan hash password, isolasi akun, avatar, & token sesi
    ├── test_core.py                    # Pengujian presisi rumus BMR, TDEE, makro, porsi, & batas status kalori
    ├── test_balance.py                 # Pengujian evaluasi Isi Piringku, analisis 7 hari, & aturan wajib serat
    ├── test_ingredients.py             # Pengujian dataset 250 bahan, normalisasi komponen, & bobot gram resep
    ├── test_mascot.py                  # Pengujian prioritas mood kontekstual, aksesoris, & validitas SVG maskot
    ├── test_sanctuary.py               # Pengujian ambang warna kalender, statistik perjalanan, & keamanan URL Maps
    └── test_storage.py                 # Pengujian penulisan atomik, konflik sesi, proteksi file rusak, & ekspor CSV
```

---

## 🤝 Pembagian Tugas 3 Anggota Kelompok 6

Kelompok 6 terdiri dari **3 anggota** yang berkolaborasi dalam perancangan konsep produk, penjaminan kualitas perangkat lunak, dan penyusunan dokumentasi akhir, dengan pembagian *job desk* teknis masing-masing anggota sebagai berikut:

### 1. Muhammad Nabil Syazi (`2606806673`)
**Job Desk: Mesin Sains Gizi, Validasi & Penyimpanan Atomik, serta Peracik Bahan (*Meal Builder*)**
- Mengimplementasikan perhitungan **BMR** (*Mifflin–St Jeor*), faktor aktivitas **TDEE**, penyesuaian target kalori (`Pertahankan BB`, `Turun BB`, `Naik BB` dengan batas bawah BMR), konversi makronutrisi (50/20/30), evaluasi kalori/protein, serta *snapshot* porsi di `nutrikos/core.py`.
- Membangun validasi tipe data, batas rentang fisiologis, normalisasi komponen *Isi Piringku*, dan pemeriksaan skema JSON di `nutrikos/validation.py`, serta mekanisme penulisan JSON atomik (`tempfile` + `os.replace`), deteksi konflik sesi SHA-256, dan ekspor CSV/JSON aman di `nutrikos/storage.py`.
- Mengembangkan modul peracik hidangan dari **250 bahan pangan** beserta mesin pencarian token/alias dan integrasi jurnal pangan gabungan (`nutrikos/ingredients.py`, `nutrikos/meal_builder.py`, `nutrikos/meal_builder_storage.py`, `nutrikos/meal_builder_ui.py`, `nutrikos/meal_builder_integration.py`, `data/ingredients.json`, `data/katalog_bahan.json`).
- Menyusun pengujian unit pada `tests/test_core.py`, `tests/test_storage.py`, dan `tests/test_ingredients.py`.

### 2. Faris Muhammad Firhan Putra Indriya (`2606859162`)
**Job Desk: Arsitektur Antarmuka *Cozy Kitchen Sanctuary*, Sistem Akun & Sesi, serta Integrasi Aplikasi Utama**
- Merancang arsitektur aplikasi utama di `app.py`, sistem navigasi **Physical Folder Sheet** 4 warna tanpa celah, tata letak Bento Grid asimetris Beranda, desain responsif & *micro-interactions* CSS di `assets/sanctuary.css`, serta konfigurasi tema `.streamlit/config.toml`.
- Mengembangkan komponen interaktif di `nutrikos/sanctuary.py`: Kalender Kesehatan bulanan (`st.components.v2`), Kartu *Jejak Kuliner* (ilustrasi Mini-Map Cozy SVG & integrasi pencarian Google Maps), galeri jurnal foto *scroll* horizontal, panduan gizi *multi-toggle*, pelacak hidrasi, serta *Kartu Warga Kos* & statistik perjalanan gizi.
- Membangun sistem manajemen akun lokal multi-pengguna (`PBKDF2-HMAC-SHA256` 600.000 iterasi + *salt* acak), pemulihan sesi login via token URL (`active_sessions.json`), akun demo publik `NUTLOR`, serta pengelolaan media foto profil & jurnal cerita makan di `nutrikos/accounts.py` dan `nutrikos/account_ui.py`.
- Menyusun pengujian integrasi antarmuka dan keamanan akun pada `tests/test_app.py`, `tests/test_accounts.py`, dan `tests/test_sanctuary.py`.

### 3. Falisha Rheinandra Ayudhiamirza (`2606859156`)
**Job Desk: Algoritma Keseimbangan *Isi Piringku* & Penyeimbang Mingguan, Visualisasi Plotly, Katalog Menu, serta Maskot Pixel *Si Ceplok***
- Merancang algoritma evaluasi harian 4 komponen **Isi Piringku** (*Makanan Pokok*, *Lauk-Pauk*, *Sayuran*, *Buah-buahan*), perhitungan skor keseimbangan 7 hari terakhir, deteksi kelompok makanan yang perlu dikurangi (gorengan/lemak berlebih, mie instan, minuman manis), serta sistem rekomendasi **Menu Penyeimbang Kaya Serat Besok** di `nutrikos/balance.py`.
- Mengembangkan asisten maskot pixel-art 32×32 **Si Ceplok** menggunakan generator Inline SVG (`shape-rendering="crispEdges"`) dan `st.components.v2`, lengkap dengan transisi ekspresi kontekstual, aksesoris progres/streak, animasi melayang antar-halaman, dan balon dialog tips nutrisi anak kos di `nutrikos/mascot.py`.
- Membangun modul visualisasi grafik interaktif **Plotly** di `nutrikos/charts.py` (diagram donat energi makro 4/4/9, grafik batang target makronutrisi, grafik cakupan *Isi Piringku* mingguan, dan grafik tren serat harian) serta menyusun kurasi dataset 28 menu contoh anak kos di `data/katalog_makanan.json` & `data/README.md`.
- Menyusun pengujian unit logika penyeimbang gizi dan spesifikasi maskot pada `tests/test_balance.py` dan `tests/test_mascot.py`.

---

## 🧪 Pengujian Otomatis

Seluruh pengujian otomatis dibangun menggunakan pustaka standar `unittest` dan `streamlit.testing.v1.AppTest`. Setiap pengujian berjalan di dalam direktori sementara (`tempfile.TemporaryDirectory`) sehingga **tidak pernah menyentuh atau mengubah data akun nyata** di folder `data/`.

Jalankan seluruh rangkaian pengujian dari direktori akar proyek:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

Atau secara ringkas:

```powershell
.\venv\Scripts\python.exe -m unittest
```

---

## ☁️ Panduan Deploy ke Streamlit Community Cloud

Repositori ini menggunakan `app.py` sebagai *entrypoint*, `requirements.txt` untuk dependensi Python, dan `.streamlit/config.toml` untuk tema dasar. Seluruh aset visual (`assets/cozy_kitchen_bg.jpg`, `assets/sanctuary.css`) serta katalog pangan (`data/katalog_makanan.json`, `data/ingredients.json`, `data/katalog_bahan.json`) sudah disertakan di repositori tanpa memerlukan `packages.txt` atau *secrets* tambahan untuk mode demo.

1. *Push* kode dan aset ke repositori GitHub. Pastikan berkas data pribadi lokal (`data/users.json`, `data/active_sessions.json`, `data/user_data.json`, `data/accounts/`, `data/avatars/`, dan `data/meal_photos/`) tetap diabaikan oleh `.gitignore` dan **tidak** ikut di-*commit*.
2. Buka [Streamlit Community Cloud](https://share.streamlit.io/), klik **Create app**, lalu pilih repositori, *branch*, dan berkas utama `app.py`.
3. Pada **Advanced settings**, pilih versi Python **3.11 – 3.14** (proyek diuji penuh pada Python **3.14**).
4. Klik **Deploy**, lalu gunakan tombol **⚡ Masuk Cepat (Akun Demo: NUTLOR)** untuk mendemonstrasikan seluruh fitur secara instan.

---

## 🔒 Catatan Privasi, Penyimpanan, & Batas Edukasi Model

- **Keamanan & Penyimpanan Lokal**: Kata sandi pengguna disimpan menggunakan hash `PBKDF2-HMAC-SHA256` dengan *salt* acak (tanpa pernah menyimpan *plaintext password*). Berkas akun, token sesi, catatan gizi (`data/accounts/<id>/nutrition.json`), serta foto disimpan pada sistem berkas lokal instance. Pada layanan *cloud* bersifat *ephemeral* seperti Streamlit Community Cloud, penyimpanan berkas lokal ditujukan untuk **demonstrasi aplikasi**, bukan penyimpanan data pribadi jangka panjang. Jangan membagikan URL browser yang memuat parameter `?session=...`.
- **Indikator Kalender & Batas Klinis**: Indikator warna pada Kalender Kesehatan memprioritaskan merah (*Kurang sehat*: kalori `<70%` atau `>115%` target, atau `≤2` komponen tercatat), kuning (*Terlalu manis / kurang seimbang*: porsi manis/gorengan/instan `>50%` total porsi, atau serat belum mencapai target saat kalori `≥80%`), dan toska (*Sehat*: 4 komponen *Isi Piringku* lengkap, serat terpenuhi, dan kalori `80–115%`). Seluruh angka katalog dan kategori evaluasi merupakan **model simulasi edukatif proyek pembelajaran DDP 1**, bukan alat diagnosis medis maupun pengganti konsultasi ahli gizi klinis.
