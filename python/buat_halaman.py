"""Menulis data.js dari CSV, hasil SQL, uji pilihan, dan (bila ada) hasil Odoo."""
import csv, json
from pathlib import Path
R = Path(__file__).resolve().parent.parent; baca = lambda n: list(csv.DictReader(open(R / "data" / n, encoding="utf-8"))); A = json.load(open(R / "data" / "angka.json", encoding="utf-8"))
od = json.load(open(R / "data" / "odoo.json", encoding="utf-8")) if (R / "data" / "odoo.json").exists() else None
b = [[x["kode"], x["nama"], x["rak"], x["kelas"], int(x["menghentikan_mesin"]), int(x["stok_sistem"]), int(x["stok_di_rak"]), int(x["stok_salah_rak"]), float(x["pokok_juta"]), int(x["pesan_usulan"]), int(x["isi_usulan"]), float(x["pakai_per_hari"]), int(x["kirim_hari"])] for x in baca("barang.csv")]
o = dict(ringkas=A["ringkas"][0], hantu=A["hantu"][0], sebab=A["sebab"], pelanggan=A["pelanggan"], umur=A["umur"], diam=A["diam"][:8], barang=b, uji=[{k: (v if k == "pilihan" else float(v)) for k, v in r.items()} for r in baca("uji_pilihan.csv")], odoo=od and od["ringkas"])
(R / "data.js").write_text("const D=" + json.dumps(o, ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf-8"); print("data.js", (R / "data.js").stat().st_size, "odoo", bool(od))
