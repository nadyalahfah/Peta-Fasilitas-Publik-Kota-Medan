# Peta Fasilitas Publik Kota Medan — Tahap 2

## Jalankan
Ekstrak ZIP, buka folder ini di VS Code, buka terminal, jalankan `python -m http.server 8000`, lalu buka http://localhost:8000. Halaman awal tetap proyek asli. Klik Audit kualitas data untuk membuka halaman evaluasi. Halaman ini memuat peta audit, filter titik luar batas dan sampel, tabel atribut, metrik eksternal, penjelasan rumus, serta catatan sumber dan keterbatasan. Leaflet dan basemap memerlukan internet.

## Hasil nyata
- 693 titik, 693 nama/kategori/ID terisi; 0 ID duplikat; 1 koordinat berulang (bukan otomatis duplikasi entitas).
- 21 record poligon berhasil direkonstruksi dari file SHP pengguna. Panjang beberapa record tidak mencakup array M; pembacaan menggunakan jumlah vertex dan validasi header berikutnya. Tidak tersedia DBF, SHX, PRJ. Nama kecamatan tidak diketahui; CRS diasumsikan EPSG:4326 berdasarkan rentang lon/lat. Audit ini sementara hingga sumber dan CRS dikonfirmasi.
- 688 titik di dalam, 5 di luar batas rekonstruksi; 50 sampel acak berstrata (seed 241712051), 10 per kategori. Kelima titik luar batas tetap dipertahankan sebagai temuan, bukan dihapus.
- Dua pembanding resmi sekolah ditemukan: NPSN 10257969 dan 10209884. Keduanya belum memiliki dokumentasi ketelitian maupun definisi titik yang sama. Selisih RMS dua kandidat 1814,11 m; jangan menganggap ini RMSE akurasi proyek. Nilai besar dapat menandakan masalah pencocokan, sumber, atau definisi titik.
- Belum ada 100 poligon fasilitas: Overpass tidak dapat diakses dari lingkungan pengolahan. Tidak dibuat poligon buffer palsu. OA, PA, UA, Kappa, CE90 final belum tersedia. Presisi, ketepatan waktu, omission/commission dan autokorelasi residual belum dapat disimpulkan.

## QGIS
Buka `qgis/EvaluasiMedan.gpkg` melalui Browser QGIS dan tambahkan empat layer. CRS layer EPSG:32647. Tambahkan `quality/residual_lines.geojson` bila diperlukan. Untuk membuat QGZ otomatis, buka Python Console QGIS dan jalankan `exec(compile(open(r'C:\\lokasi\\Medan_Tahap2\\scripts\\create_qgis_project.py', encoding='utf-8').read(), r'C:\\lokasi\\Medan_Tahap2\\scripts\\create_qgis_project.py', 'exec'), {'__file__': r'C:\\lokasi\\Medan_Tahap2\\scripts\\create_qgis_project.py', 'iface': iface})` dengan jalur aktual. QGIS desktop tidak tersedia di lingkungan pembuatan sehingga QGZ tidak diklaim sudah dibuat atau diuji.

## Menyelesaikan data eksternal
1. Buka https://overpass-turbo.eu/, salin `scripts/polygons.overpassql`, Run, Export GeoJSON ke `data/poligon_fasilitas.geojson`. Jalankan `pip install -r requirements.txt`, lalu `python scripts/sample_polygons.py`. Sampel dipilih dari poligon asli, bukan titik yang dibuat buffer. Pastikan jumlah 100 dan distribusi strata layak.
2. Isi `quality/position_reference_template.csv` dengan koordinat independen dan sumber, tanggal pengukuran, definisi target identik (`same_target=yes`), ketelitian referensi dalam meter, `review_status=verified` hanya setelah verifikasi. Tanggal akses bukan tanggal survei. Referensi harus lebih teliti daripada data yang diuji. Kandidat yang belum layak jangan diubah menjadi verified.
3. Isi `quality/classification_reference_template.csv` dari referensi kategori independen, bukan tag OSM yang sama. Pastikan kategori, sumber, tanggal, dan identitas poligon diperiksa. Jalankan `python scripts/validate_reference.py` untuk hitung residual, matriks, OA/PA/UA/Kappa. Sampel yang belum diverifikasi tidak masuk skor final. P90 empiris tersedia pada metrik posisi; CE90 pendekatan hanya digunakan setelah asumsi distribusi sirkular normal tanpa bias diuji. OA sampel bukan estimasi populasi bila alokasi tidak proporsional.
4. `python scripts/evaluate.py` mengulang audit utama; `python scripts/validate_reference.py` harus dijalankan kembali setelahnya. `python scripts/visualize.py` menghasilkan peta PNG (perlu matplotlib). Dashboard membaca ringkasan hasil terbaru.

## Sumber
- Dataset asli pengguna, `data.geojson` (OpenStreetMap via Overpass Turbo), © OpenStreetMap contributors, ODbL: https://www.openstreetmap.org/copyright.
- SHP batas dari pengguna, `data/administrasi_asli.shp`; metadata resmi belum tersedia.
- Referensi sekolah: https://referensi.data.kemendikdasmen.go.id/pendidikan/npsn/10257969 dan https://referensi.data.kemendikdasmen.go.id/pendidikan/npsn/10209884 (diakses 26 November 2026; tanggal pengukuran tidak diketahui).
- Kandidat dataset tambahan, belum terunduh: https://satudata.medan.go.id/dataset/data-sekolah-adiwiyata-tahun-2023-berdasarkan-latitude-dan-longitude ; https://github.com/datawan-labs/schools (sekolah.parquet, sumber kementerian, perlu cek ketelitian). Kesehatan: https://satudata.kemkes.go.id/.
- Overpass query: https://overpass-turbo.eu/ (OSM, bukan ground truth independen).

## Publikasi
Belum dipublikasikan; unggah folder ke repositori sendiri setelah memeriksa lisensi dan data. Aktifkan GitHub Pages dari main/root. Jangan mengganti status menjadi tervalidasi tanpa bukti.
