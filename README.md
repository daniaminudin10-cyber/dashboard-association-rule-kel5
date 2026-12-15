# Online Retail BI Dashboard — Flask

Dashboard Business Intelligence untuk dataset Online Retail dengan hasil analisis FP-Growth dan Association Rule Mining.

## Isi dashboard
- Ringkasan KPI: jumlah produk, transaksi, pendapatan, dan aturan asosiasi.
- Produk terlaris berdasarkan kuantitas dan pendapatan.
- Tren pendapatan dan transaksi bulanan.
- Association rules dengan support, confidence, dan lift.
- Rekomendasi pasangan produk berdasarkan aturan dengan lift tertinggi.

## Struktur data
Letakkan lima file hasil notebook di folder `data/`:
- `data_clean.csv.gz`
- `produk_terlaris.csv`
- `tren_transaksi.csv`
- `frequent_itemsets.csv`
- `association_rules.csv`

File `data_clean.csv.gz` dibaca sebagai CSV terkompresi gzip. Dashboard tetap bisa berjalan tanpa file tersebut, tetapi beberapa KPI akan memakai ringkasan data.

## Menjalankan di komputer lokal
1. Pastikan Python 3.10 atau lebih baru terpasang.
2. Buka terminal pada folder proyek.
3. Buat virtual environment:
   ```bash
   python -m venv .venv
   ```
4. Aktifkan:
   - Windows: `.venv\\Scripts\\activate`
   - Linux/macOS: `source .venv/bin/activate`
5. Install:
   ```bash
   pip install -r requirements.txt
   ```
6. Jalankan:
   ```bash
   python app.py
   ```
7. Buka `http://127.0.0.1:5000`.

## Deploy ke Render
1. Upload folder proyek ke repository GitHub.
2. Pastikan folder `data/` ikut masuk ke repository.
3. Buat Web Service baru di Render dan hubungkan repository.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn app:app`

Catatan: dataset utama terkompresi sekitar 9–10 MB dalam paket ini. Jika ukuran repository melewati batas layanan hosting, simpan file data di object storage dan sesuaikan lokasi pembacaan pada `app.py`.

## Catatan analisis
- Pendapatan dihitung dari `Quantity × UnitPrice`, bukan laba.
- Aturan asosiasi merupakan hasil preprocessing dan FP-Growth dari notebook; aplikasi Flask hanya menampilkan hasil CSV, bukan menjalankan ulang FP-Growth.
