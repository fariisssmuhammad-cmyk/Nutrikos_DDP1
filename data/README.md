# Status katalog

`ingredients.json` memuat 250 bahan dari sheet `template_gizi_bahan`. Nilai gizi mengacu pada 100 g bahan sesuai deskripsi sumber. Racik dari Bahan menyimpan berat tiap bahan per porsi dan total gizi hidangan di catatan akun.

Seluruh 28 entri dalam `katalog_makanan.json` merupakan **angka ilustratif untuk
pengujian dan demonstrasi perangkat lunak**, bukan hasil pengukuran laboratorium
menu kantin tertentu dan bukan dataset gizi terverifikasi klinis.

Setiap entri katalog memiliki atribut wajib:
- `id_makanan`, `nama_makanan`, `kategori`
- `kalori_kkal`, `protein_gram`, `karbo_gram`, `lemak_gram`

Serta atribut opsional pendukung keseimbangan gizi:
- `serat_gram`: perkiraan gram serat pangan per satu porsi contoh
- `komponen_4s5s`: label lama yang dinormalisasi ketika dibaca untuk **Isi Piringku** (`Makanan Pokok`,
  `Lauk Pauk`, `Sayur-mayur`, `Buah-buahan`, `Susu`)
- `tag_pola`: penanda pola makan (`kaya_serat`, `tinggi_protein`,
  `gorengan_lemak`, `olahan_instan`, `minuman_manis`, `seimbang`)

Seluruh angka pada katalog adalah gizi **per satu porsi contoh**, sedangkan
snapshot catatan pada `user_data.json` menyimpan total yang **sudah dikali porsi**.
Sebelum digunakan untuk pencatatan gizi nyata, tim disarankan memverifikasi
berat takaran saji terhadap Tabel Komposisi Pangan Indonesia (TKPI) atau label
kemasan produk terkait.

`user_data.json` awal kosong (`{"profil": {}, "riwayat_log": {}}`). Jangan
mengunggah data pribadi ke repositori publik GitHub.
