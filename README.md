# NutriKos

**Web Interaktif Perencana Kalori, 4 Sehat 5 Sempurna, & Penyeimbang Gizi Mingguan Anak Kos**  
Proyek Akhir Dasar-Dasar Pemrograman 1 (DDP 1) — Fakultas Ilmu Komputer Universitas Indonesia.

NutriKos dibangun menggunakan ekosistem **Python** (`Streamlit`, `Plotly`, serta pustaka standar `json`, `csv`, `hashlib`, `datetime`, dan `unittest`) lengkap dengan asisten maskot interaktif bergaya 2D retro pixel art **Si Ceplok (Telur Ceplok 32x32)** menggunakan Inline SVG dan `st.components.v2`.

## Fitur utama

1. **Kalkulator Kebutuhan Gizi Berbasis Sains**:
   - Menghitung **BMR** (persamaan Mifflin–St Jeor) dan **TDEE** berdasarkan tingkat aktivitas kuliah/olahraga serta tujuan (`Pertahankan BB`, `Turun BB`, `Naik BB`).
   - Menghitung target makronutrisi harian (50% Karbohidrat, 20% Protein, 30% Lemak) serta acuan serat harian (`25 g/hari`).
2. **Pencatatan Harian & Pemantauan 4 Sehat 5 Sempurna**:
   - Memantau keterpenuhan lima pilar **4 Sehat 5 Sempurna**: *Makanan Pokok*, *Lauk Pauk*, *Sayur-mayur*, *Buah-buahan*, dan *Susu*.
   - Mendukung pilih dari 28 menu katalog lokal anak kos, galeri kartu menu cepat, **Mode Ketat Kaya Serat**, input makanan manual, serta ubah/hapus porsi.
3. **Monitoring Mingguan & Penyeimbang Gizi Besok**:
   - Fitur ceklis cepat *"Minggu ini sudah makan apa saja?"* serta simulasi 1-klik pola makan anak kos.
   - Mengevaluasi konsumsi 7 hari terakhir untuk mendeteksi **makanan yang perlu dikurangi** (lauk digoreng/ayam berlemak berlebih, mie instan, minuman manis).
   - Menyusun **Rencana Menu Penyeimbang Besok**: jika minggu ini dominan ayam/gorengan dan kurang serat, sistem memprioritaskan menu kaya serat (*Sayur-mayur* & *Buah-buahan*) dan menyediakan penjadwalan langsung ke hari esok.
4. **Maskot Pixel-Art Interaktif "Si Ceplok" (32x32 Inline SVG)**:
   - Melayang di pojok kanan bawah layar (dapat di-*minimize*/*expand*) tanpa file gambar eksternal (`shape-rendering="crispEdges"`).
   - Empat ekspresi otomatis sesuai status gizi harian & mingguan:
     - `idle`: berkedip tiap 3 detik dengan animasi *breathing* halus.
     - `happy`: mata melengkung (`^ ^`), senyum lebar, *bounce* ceria, dan tangan melambai saat kalori ideal & komponen 4S5S seimbang.
     - `hungry`: mata sayu, mulut bergelombang (`~`), dan kuning telur meleleh ke bawah saat belum makan / kalori kurang.
     - `warning`: mata pusing (`> <`) dengan tetes keringat biru `#4FC3F7` dan animasi *wobble* saat kurang sayur/buah atau kalori berlebih.
   - Klik **Si Ceplok** untuk animasi lompat kecil sekaligus mengganti tips nutrisi anak kos secara acak pada *speech bubble* kotak pixel.

## Menjalankan aplikasi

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
3. Buka **Penyeimbang Mingguan & 4S5S**, lalu klik **Muat contoh minggu anak kos (dominan ayam)** atau ceklis menu yang sudah dimakan minggu ini.
4. Amati bagaimana sistem mendeteksi dominasi ayam/gorengan & minimnya serat, menampilkan daftar **Makanan yang perlu dikurangi**, mengubah ekspresi **Si Ceplok** menjadi pengingat penyeimbang serat, dan merekomendasikan menu sayur/buah kaya serat untuk besok.
5. Klik **+ Jadwalkan besok** pada menu sayur/buah rekomendasi, atau buka **Catatan Makanan** dan aktifkan **Mode ketat kaya serat** pada galeri menu cepat.
6. Tambahkan menu pelengkap 4 Sehat 5 Sempurna pada hari ini hingga skor 4S5S dan kalori ideal tercapai — ekspresi **Si Ceplok** otomatis berubah menjadi **`happy` (`^ ^`)** sambil melambaikan tangan!
7. Buka **Analisis & Riwayat** untuk melihat diagram donat energi makro, perbandingan target, serta mengunduh rekap CSV/JSON. Klik **Simpan semua perubahan** di sidebar untuk menyimpan secara atomik ke `data/user_data.json`.

## Arsitektur modul & pembagian kerja tim

| Berkas | Tanggung jawab |
|---|---|
| `app.py` | Antarmuka Streamlit (4 halaman), interaksi pengguna, dan Session State |
| `nutrikos/core.py` | Rumus sains BMR, TDEE, tujuan kalori, makro, evaluasi kalori/protein, snapshot porsi |
| `nutrikos/balance.py` | Evaluasi 5 komponen 4 Sehat 5 Sempurna, analisis 7 hari terakhir, aturan penyeimbang besok, & logika status maskot |
| `nutrikos/mascot.py` | Matriks pixel 32x32 Si Ceplok, generator Inline SVG `crispEdges`, dan komponen melayang Streamlit CCv2 |
| `nutrikos/validation.py` | Pemeriksaan tipe data, rentang input dewasa, skema katalog, dan skema JSON pengguna |
| `nutrikos/storage.py` | Penyimpanan JSON atomik (`tempfile` + `os.replace`), sidik SHA-256 pendeteksi konflik, ekspor CSV/JSON |
| `nutrikos/charts.py` | Visualisasi Plotly (donat energi makro, batang target, cakupan 4S5S mingguan, tren serat harian) |
| `data/katalog_makanan.json` | 28 menu contoh anak kos lengkap dengan makronutrisi, serat, dan pemetaan 4 Sehat 5 Sempurna |
| `tests/` | Rangkaian pengujian otomatis (`test_core.py`, `test_storage.py`, `test_balance.py`, `test_app.py`) |

Pembagian peran yang disarankan untuk 3–4 anggota kelompok:
- **Anggota 1 (Sains Gizi & Validasi)**: `nutrikos/core.py`, `nutrikos/validation.py`, `tests/test_core.py`.
- **Anggota 2 (Algoritma 4S5S & Penyeimbang Mingguan)**: `nutrikos/balance.py`, `tests/test_balance.py`.
- **Anggota 3 (UI Interaktif & Maskot Pixel)**: `app.py`, `nutrikos/mascot.py`, `.streamlit/config.toml`, `tests/test_app.py`.
- **Anggota 4 / Gabungan (Dataset, Penyimpanan & Visualisasi)**: `data/katalog_makanan.json`, `nutrikos/storage.py`, `nutrikos/charts.py`, `tests/test_storage.py`.

## Pengujian otomatis

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

Seluruh pengujian menggunakan direktori sementara sehingga tidak menyentuh `data/user_data.json` milik pengguna.
