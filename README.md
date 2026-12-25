# Kendali stok suku cadang: rak yang kosong di balik angka

Halaman: https://lesaullianachmadargito.github.io/spare-parts-stock-control/

Stok 136 suku cadang traktor, forklift, dan genset selama 26 minggu: 3.846 baris pesanan dari enam pelanggan. Semua data berasal dari simulasi.

## Temuan

- 325 baris terlambat. 170 di antaranya terlambat saat sistem menyatakan barangnya ada.
- Isi rak sama dengan catatan hanya untuk 31% barang, atau 37% bila barang yang tersimpan di rak lain ikut dihitung.
- Dalam 40 kali percobaan, menghitung rak bergilir menaikkan ketepatan dari 91,2% ke 93,5%. Menambah semua stok 15% hanya mencapai 93,2% dan menahan Rp180 juta lebih banyak.
- Hitung bergilir ditambah batas pesan baru mencapai 95,9%.

## Penerapan di Odoo 18 Community

Gudang ini dimuat ke Odoo lokal: 23 rak, 136 kotak, 136 aturan pesan ulang, dan 39 pesanan pembelian. Setelah 35 barang kelas A dihitung, 28 catatan dibetulkan dan lima barang masuk ke daftar pesan. Saran pembelian Odoo sama dengan hitungan terpisah untuk 136 barang.

## Isi

| Berkas | Isi |
|---|---|
| `python/simulasi.py` | Data 26 minggu dan uji lima cara, masing-masing 40 kali |
| `sql/angka.sql`, `python/angka.py` | Kueri DuckDB untuk semua angka |
| `files/buku-kerja-stok.xlsx` | Batas pesan, hitung bergilir, umur stok, janji kontrak, papan harian; 3.860 rumus |
| `odoo/` | Memuat gudang, hitung bergilir, pesan dan kirim lewat JSON-RPC |

```
python python/simulasi.py
python python/angka.py
python python/buat_excel.py
python python/buat_halaman.py
```

## Batasan

Tingkat kesalahan catatan, waktu kirim, dan harga adalah anggapan, jadi angkanya bukan bukti untuk gudang nyata.
