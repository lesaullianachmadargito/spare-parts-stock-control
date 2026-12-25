"""Memuat gudang suku cadang ke Odoo 18 Community lewat JSON-RPC: rak, barang, pemasok, stok awal, aturan pesan ulang, pesanan pembelian, dan pesanan pelanggan.

Jalankan: python muat_odoo.py http://127.0.0.1:8069 gudang admin <kata sandi>
"""
import csv, json, sys
from urllib.request import Request, urlopen
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "data"; url, db, user, pw = sys.argv[1:5]
baca = lambda n: list(csv.DictReader(open(R / n, encoding="utf-8")))
def panggil(layanan, metode, *a):
    q = Request(f"{url}/jsonrpc", json.dumps(dict(jsonrpc="2.0", method="call", id=1, params=dict(service=layanan, method=metode, args=a))).encode(), {"Content-Type": "application/json"}); h = json.load(urlopen(q, timeout=300))
    if "error" in h: raise SystemExit(h["error"]["data"]["debug"][-1500:])
    return h.get("result")
uid = panggil("common", "authenticate", db, user, pw, {})
x = lambda m, f, *a, **k: panggil("object", "execute_kw", db, uid, pw, m, f, a, k)
def cari(m, d): r = x(m, "search", d, limit=1); return r[0] if r else None
def ada(m, d, v): return cari(m, d) or x(m, "create", v)

B, P = baca("barang.csv"), baca("pelanggan.csv")
# 1. pengaturan: lokasi rak dan mata uang rupiah
idr = x("res.currency", "search", [["name", "=", "IDR"]], context={"active_test": False})[0]; x("res.currency", "write", [idr], {"active": True}); pt = cari("res.company", [])
if not x("account.move.line", "search_count", []) if cari("ir.model", [["model", "=", "account.move.line"]]) else True: x("res.company", "write", [pt], {"name": "Gudang Suku Cadang (data fiktif)", "currency_id": idr})
s = x("res.config.settings", "create", {"group_stock_multi_locations": True, "group_uom": False}); x("res.config.settings", "execute", [s])
wh = x("stock.warehouse", "search_read", [], fields=["lot_stock_id", "code"], limit=1)[0]; induk = wh["lot_stock_id"][0]
# 2. rak, kelompok, pemasok
rak = {r: ada("stock.location", [["name", "=", r], ["location_id", "=", induk]], {"name": r, "location_id": induk, "usage": "internal"}) for r in sorted({b["rak"].split("-")[0] for b in B})}
bin_ = {b["rak"]: ada("stock.location", [["name", "=", b["rak"]], ["location_id", "=", rak[b["rak"].split("-")[0]]]], {"name": b["rak"], "location_id": rak[b["rak"].split("-")[0]], "usage": "internal"}) for b in B}
kel = {k: ada("product.category", [["name", "=", k]], {"name": k}) for k in sorted({b["kelompok"] for b in B})}
pem = {k: ada("res.partner", [["name", "=", f"Pemasok {k.split(':')[0].lower()}, {k.split(': ')[1]}"]], {"name": f"Pemasok {k.split(':')[0].lower()}, {k.split(': ')[1]}", "is_company": True, "supplier_rank": 1}) for k in kel}
# 3. barang dengan pemasok dan waktu kirim
ada_ = {p["default_code"]: p["id"] for p in x("product.product", "search_read", [["default_code", "!=", False]], fields=["default_code"])}
baru = [b for b in B if b["kode"] not in ada_]
if baru:
    ids = x("product.product", "create", [{"name": b["nama"], "default_code": b["kode"], "categ_id": kel[b["kelompok"]], "is_storable": True, "standard_price": round(float(b["pokok_juta"]) * 1e6), "list_price": round(float(b["pokok_juta"]) * 1.28e6), "seller_ids": [(0, 0, {"partner_id": pem[b["kelompok"]], "delay": int(b["kirim_hari"]), "price": round(float(b["pokok_juta"]) * 1e6), "currency_id": idr})]} for b in baru]); ada_ |= {b["kode"]: i for b, i in zip(baru, ids)}
# 4. stok awal menurut catatan sistem lama
if not x("stock.quant", "search_count", [["location_id", "child_of", induk]]):
    q = x("stock.quant", "create", [{"product_id": ada_[b["kode"]], "location_id": bin_[b["rak"]], "inventory_quantity": int(b["stok_sistem"])} for b in B if int(b["stok_sistem"]) > 0], context={"inventory_mode": True}); x("stock.quant", "action_apply_inventory", q)
# 5. aturan pesan ulang usulan: titik pesan dan jumlah maksimum
if not x("stock.warehouse.orderpoint", "search_count", []):
    x("stock.warehouse.orderpoint", "create", [{"product_id": ada_[b["kode"]], "location_id": induk, "product_min_qty": int(b["pesan_usulan"]), "product_max_qty": max(int(b["pesan_usulan"]) + 1, int(b["isi_usulan"])), "trigger": "manual"} for b in B])
# 6. pesanan pembelian yang masih berjalan
jalan = defaultdict(list); kk = {b["kode"]: b for b in B}
for r in baca("pesanan_berjalan.csv"): jalan[(kk[r["kode"]]["kelompok"], r["tanggal_pesan"])].append(r)
if not x("purchase.order", "search_count", []):
    for (k, t), rr in jalan.items(): i = x("purchase.order", "create", {"partner_id": pem[k], "currency_id": idr, "date_order": f"{t} 01:00:00", "order_line": [(0, 0, {"product_id": ada_[r["kode"]], "product_qty": int(r["jumlah"]), "price_unit": round(float(kk[r["kode"]]["pokok_juta"]) * 1e6), "date_planned": f"{r['perkiraan_datang']} 01:00:00"}) for r in rr]}); x("purchase.order", "button_confirm", [i])
# 7. pelanggan dan pesanan hari terakhir
pel = {p["pelanggan"]: ada("res.partner", [["name", "=", p["pelanggan"]]], {"name": p["pelanggan"], "is_company": True, "customer_rank": 1}) for p in P}
S = baca("baris_pesanan.csv"); akhir = max(r["tanggal"] for r in S); so = defaultdict(list)
for r in S:
    if r["tanggal"] == akhir: so[r["pelanggan"]].append(r)
if not x("sale.order", "search_count", []):
    for c, rr in so.items(): i = x("sale.order", "create", {"partner_id": pel[c], "order_line": [(0, 0, {"product_id": ada_[r["kode"]], "product_uom_qty": int(r["jumlah"])}) for r in rr]}); x("sale.order", "action_confirm", [i])
h = {n: x(m, "search_count", d) for n, m, d in (("barang", "product.product", [["default_code", "!=", False]]), ("rak", "stock.location", [["location_id", "child_of", induk]]), ("aturan", "stock.warehouse.orderpoint", []), ("pembelian", "purchase.order", []), ("penjualan", "sale.order", []))}
# 8. bandingkan saran pembelian Odoo dengan buku kerja
o = x("stock.warehouse.orderpoint", "search_read", [], fields=["product_id", "qty_on_hand", "qty_forecast", "qty_to_order"]); kode = {v: k for k, v in ada_.items()}
saran = {kode[r["product_id"][0]]: (r["qty_on_hand"], r["qty_forecast"], r["qty_to_order"]) for r in o}; h["perlu_dipesan"] = sum(v[2] > 0 for v in saran.values()); h["nilai_pesan_juta"] = round(sum(v[2] * float(kk[k]["pokok_juta"]) for k, v in saran.items()), 1)
json.dump(dict(ringkas=h, saran=saran), open(R / "odoo.json", "w", encoding="utf-8"), indent=0); print(h)
