# Hasil validasi NutriKos

Diperiksa terakhir pada 5 Desember 2026.

- Runtime pengujian: Python 3.14, Streamlit 1.67.0, Plotly 7.1.0.
- `unittest`: **27 metode pengujian lulus** (`test_core`, `test_storage`, `test_balance`, `test_app`), mencakup batas persentase evaluasi, 4 Sehat 5 Sempurna, penyeimbang mingguan, spesifikasi maskot pixel 32x32, dan alur antarmuka Streamlit `AppTest`.
- Pemeriksaan AST: seluruh 13 berkas Python proyek memiliki docstring Bahasa Indonesia pada setiap modul/class/fungsi serta anotasi tipe (*type hints*) lengkap pada seluruh parameter dan nilai kembalian fungsi.

Ringkasan cakupan pengujian:
1. Rumus BMR pria/wanita (Mifflin–St Jeor), empat faktor aktivitas TDEE, dan tiga tujuan kalori.
2. Konversi makronutrisi (50/20/30), presisi perhitungan tanpa pembulatan antara, dan akumulasi serat harian.
3. Rentang kontinu status kalori (`<70%`, `70–<90%`, `90–110%`, `>110–115%`, `>115%`) dan batas protein `75%`.
4. Evaluasi harian 5 pilar **4 Sehat 5 Sempurna** (*Makanan Pokok*, *Lauk Pauk*, *Sayur-mayur*, *Buah-buahan*, *Susu*).
5. Analisis 7 hari terakhir: deteksi makanan berlebih (ayam/gorengan, mie instan, minuman manis) serta pengaktifan otomatis **Mode Wajib Penyeimbang Kaya Serat** untuk esok hari.
6. Validasi grid pixel **32x32** maskot **Si Ceplok** (`shape-rendering="crispEdges"`, 10 kode warna spesifikasi, dan transisi otomatis empat ekspresi `hungry`, `warning`, `idle`, `happy`).
7. Penyimpanan JSON atomik, deteksi konflik sesi via SHA-256, perlindungan file rusak, serta netralisasi formula pada ekspor CSV.
8. Simulasi alur `AppTest` lintas 4 halaman: profil contoh, tambah/ubah/hapus makanan, simulasi minggu anak kos, penjadwalan menu penyeimbang besok, grafik Plotly, serta simpan & muat ulang sesi.

Jalankan ulang pengujian kapan saja dengan perintah:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```
