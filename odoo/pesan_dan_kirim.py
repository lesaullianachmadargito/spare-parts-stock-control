"""Sesudah catatan benar: pesan barang yang kurang, terima satu pesanan pembelian, dan kirim satu pesanan pelanggan.

Jalankan: python pesan_dan_kirim.py http://127.0.0.1:8069 gudang admin <kata sandi>
"""
import json, sys
from pathlib import Path
from urllib.request import Request, urlopen
url, db, user, pw = sys.argv[1:5]
def panggil(layanan, metode, *a):
    q = Request(f"{url}/jsonrpc", json.dumps(dict(jsonrpc="2.0", method="call", id=1, params=dict(service=layanan, method=metode, args=a))).encode(), {"Content-Type": "application/json"}); h = json.load(urlopen(q, timeout=300))
    if "error" in h: raise SystemExit(h["error"]["data"]["debug"][-1500:])
    return h.get("result")
uid = panggil("common", "authenticate", db, user, pw, {}); x = lambda m, f, *a, **k: panggil("object", "execute_kw", db, uid, pw, m, f, a, k)
perlu = [r["id"] for r in x("stock.warehouse.orderpoint", "search_read", [], fields=["qty_to_order"]) if r["qty_to_order"] > 0]; awal = x("purchase.order", "search_count", [])
x("stock.warehouse.orderpoint", "action_replenish", perlu); draf = x("purchase.order", "search_read", [["state", "=", "draft"]], fields=["name", "partner_id", "amount_total"])
def selesai(jenis, urut):
    p = x("stock.picking", "search_read", [["picking_type_code", "=", jenis], ["state", "=", "assigned"]], fields=["name", "partner_id"], limit=1, order=urut)[0]; m = x("stock.move", "search_read", [["picking_id", "=", p["id"]]], fields=["product_uom_qty"])
    for r in m: x("stock.move", "write", [r["id"]], {"quantity": r["product_uom_qty"], "picked": True})
    x("stock.picking", "button_validate", [p["id"]]); return p["name"], p["partner_id"][1], x("stock.picking", "read", [p["id"]], fields=["state"])[0]["state"]
h = dict(barang_dipesan=len(perlu), pesanan_baru=x("purchase.order", "search_count", []) - awal, draf=len(draf), nilai_draf_juta=round(sum(d["amount_total"] for d in draf) / 1e6, 1), terima=selesai("incoming", "scheduled_date"), kirim=selesai("outgoing", "id")); json.dump(h, open(Path(__file__).resolve().parent.parent / "data" / "odoo_pesan.json", "w", encoding="utf-8"), indent=0); print(h)
