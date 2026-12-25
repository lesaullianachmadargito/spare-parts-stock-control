"""Semua anggapan. Perusahaan, pelanggan, barang, harga, dan data seluruhnya fiktif."""
from datetime import date
BENIH = 20261226
MULAI = date(2026, 5, 25)            # Senin
HARI_CATAT = 156                     # 26 minggu x 6 hari kerja yang tercatat
HARI_UJI = 156                       # 26 minggu berikutnya untuk menguji pilihan
ULANGAN = 40
# mesin: kelompok barang -> (kode, jumlah, harga pokok juta (min, maks), pemakaian per minggu (min, maks), waktu kirim hari kerja (min, maks), porsi yang menghentikan mesin)
KELOMPOK = {
    "Traktor: pisau dan rangka rotary": ("TR", 22, .06, .95, 2.0, 16.0, 6, 14, .55),
    "Traktor: filter dan oli": ("TF", 18, .05, .55, 3.0, 14.0, 5, 12, .20),
    "Traktor: kopling dan transmisi": ("TK", 16, .40, 6.5, .2, 1.6, 14, 34, .80),
    "Traktor: hidrolik dan gandengan": ("TH", 16, .15, 3.8, .5, 3.5, 10, 26, .65),
    "Forklift: roda, rem, dan rantai": ("FR", 20, .20, 5.2, .4, 3.0, 10, 28, .60),
    "Forklift: kelistrikan dan baterai": ("FB", 14, .10, 9.5, .3, 2.6, 8, 30, .60),
    "Genset: filter, belt, dan busi": ("GF", 18, .04, .75, 2.0, 9.0, 5, 14, .25),
    "Genset: sistem bahan bakar dan AVR": ("GA", 12, .60, 8.0, .15, 1.1, 16, 38, .85),
}
BARANG_LAMA = 24                     # barang untuk model yang sudah jarang dipakai, hampir tidak bergerak
# pelanggan: jenis, mesin yang dikontrak, porsi permintaan, batas kirim (hari kerja), janji
PELANGGAN = {
    "Tani Jaya Mekar": ("Jasa olah tanah", "Traktor", .24, 1, .95),
    "Gula Timur Lestari": ("Kebun tebu dan pabrik gula", "Traktor", .19, 1, .95),
    "Gudang Rantai Dingin Utama": ("Pergudangan", "Forklift", .17, 1, .97),
    "Kertas Brantas": ("Pabrik kertas", "Forklift", .13, 1, .95),
    "Menara Sinyal Nusa": ("Menara telekomunikasi", "Genset", .12, 2, .95),
    "Pembeli tanpa kontrak": ("Eceran", "Semua", .15, 3, .90),
}
# kesalahan catatan per kejadian
SALAH_SIMPAN = .055                  # penerimaan masuk ke rak yang salah
SALAH_AMBIL = .022                   # yang diambil barang mirip di rak sebelah
AMBIL_TANPA_CATAT = .026             # mekanik mengambil lebih dulu, bon menyusul lalu lupa
KETEMU = .28                         # peluang per hari barang salah rak ditemukan ketika dicari
DIBETULKAN = .20                     # catatan langsung dibetulkan setelah petugas menemukan rak kosong (cara sekarang)
# aturan sekarang: sama untuk semua barang
PESAN_SEKARANG, ISI_SEKARANG = 18, 40       # hari pemakaian
LAYAN = {"A": 1.05, "B": 1.25, "C": 1.15}    # faktor cadangan usulan, dipilih supaya nilai stok tetap
ISI_USUL = {"A": 6, "B": 12, "C": 24}        # hari pemakaian per pesanan
HITUNG_USUL = {"A": 24, "B": 48, "C": 156}   # hitung stok tiap sekian hari kerja
MENIT_HITUNG, MENIT_CARI = 5, 35
BELI_MENDADAK = .18                  # tambahan ongkos dari harga pokok saat barang dibeli mendadak
