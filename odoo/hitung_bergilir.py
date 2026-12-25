"""Hitungan pertama: 35 barang kelas A dihitung di rak, selisihnya dicatat di Odoo, lalu daftar pesan dibandingkan sebelum dan sesudah.

Barang yang tersimpan di rak lain dikembalikan saat dihitung, jadi jumlahnya ikut dihitung.
Dua langkah: "catat" menulis hasil hitungan, "terapkan" mengubah stok.
Jalankan: python hitung_bergilir.py http://127.0.0.1:8069 gudang admin <kata sandi> catat
"""
import csv, json, sys
from pathlib import Path
from urllib.request import Request, urlopen
R = Path(__file__).resolve().parent.parent / "data"; url, db, user, pw = sys.argv[1:5]; langkah = sys.argv[5]
def panggil(layanan, metode, *a):
    q = Request(f"{url}/jsonrpc", json.dumps(dict(jsonrpc="2.0", method="call", id=1, params=dict(service=layanan, method=metode, args=a))).encode(), {"Content-Type": "application/json"}); h = json.load(urlopen(q, timeout=300))
    if "error" in h: raise SystemExit(h["error"]["data"]["debug"][-1500:])
    return h.get("result")
uid = panggil("common", "authenticate", db, user, pw, {})
x = lambda m, f, *a, **k: panggil("object", "execute_kw", db, uid, pw, m, f, a, k)
B = {b["kode"]: b for b in csv.DictReader(open(R / "barang.csv", encoding="utf-8"))}; kode = {p["id"]: p["default_code"] for p in x("product.product", "search_read", [["default_code", "!=", False]], fields=["default_code"])}
def saran(): return {kode[r["product_id"][0]]: r["qty_to_order"] for r in x("stock.warehouse.orderpoint", "search_read", [], fields=["product_id", "qty_to_order"])}
lama = saran(); Q = {kode[q["product_id"][0]]: q for q in x("stock.quant", "search_read", [["location_id.usage", "=", "internal"]], fields=["product_id", "location_id", "quantity"])}
A = [k for k, b in B.items() if b["kelas"] == "A" and k in Q]; beda = []
nyata = {k: int(B[k]["stok_di_rak"]) + int(B[k]["stok_salah_rak"]) for k in A}; beda = [(k, B[k]["nama"], Q[k]["quantity"], nyata[k]) for k in A if nyata[k] != Q[k]["quantity"]]
if langkah == "catat":
    for k in A: x("stock.quant", "write", [Q[k]["id"]], {"inventory_quantity": nyata[k]}, context={"inventory_mode": True})
    print(len(A), "dihitung,", len(beda), "berbeda"); raise SystemExit
x("stock.quant", "action_apply_inventory", [Q[k]["id"] for k in A], context={"inventory_mode": True, "inventory_name": "Hitung bergilir kelas A, minggu 1"})
baru = saran(); tambah = [k for k in baru if baru[k] > 0 and lama[k] <= 0]; berubah = [k for k in baru if baru[k] != lama[k]]
h = dict(dihitung=len(A), berbeda=len(beda), muncul=len(tambah), berubah=len(berubah), nilai_koreksi_juta=round(sum(abs(n - s) * float(B[k]["pokok_juta"]) for k, _, s, n in beda), 1), pesan_sebelum=sum(v > 0 for v in lama.values()), pesan_sesudah=sum(v > 0 for v in baru.values()), barang_muncul=[[k, B[k]["nama"], int(B[k]["menghentikan_mesin"])] for k in tambah])
json.dump(h, open(R / "odoo_hitung.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(h)
