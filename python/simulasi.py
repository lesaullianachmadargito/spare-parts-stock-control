"""Gudang suku cadang harian: stok menurut sistem dan stok yang benar-benar ada di rak dihitung terpisah."""
import csv, sys
from datetime import timedelta
from pathlib import Path
import numpy as np
from asumsi import *
R = Path(__file__).resolve().parent.parent / "data"; g = np.random.default_rng(BENIH)
def tulis(n, k, b):
    with open(R / n, "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(k); w.writerows(b)
hari = lambda i: MULAI + timedelta(days=int(i) // 6 * 7 + int(i) % 6)
NAMA = {"TR": ["Pisau rotary kiri", "Pisau rotary kanan", "Baut pisau rotary", "Poros rotary", "Bantalan poros rotary", "Sekat lumpur rotary", "Rantai rotary", "Sproket rotary", "Pelat samping rotary", "Mata singkal", "Baut geser"], "TF": ["Filter oli mesin", "Filter solar", "Filter udara luar", "Filter udara dalam", "Filter hidrolik", "Oli mesin 10 liter", "Oli hidrolik 20 liter", "Gemuk 1 kg", "Paking karter"], "TK": ["Pelat kopling", "Dekrup kopling", "Bantalan kopling", "Gigi maju mundur", "Sinkromes", "Poros PTO", "Sil transmisi", "Garpu persneling"], "TH": ["Pompa hidrolik", "Sil silinder", "Selang tekanan tinggi", "Katup kendali", "Lengan gandengan", "Pin gandengan", "Rantai penahan", "Bola sambungan"], "FR": ["Ban padat depan", "Ban padat belakang", "Kampas rem", "Silinder rem roda", "Rantai garpu", "Rol tiang", "Garpu", "Bantalan roda", "Velg", "Tie rod"], "FB": ["Aki traksi", "Sikat arang", "Kontaktor", "Kabel aki", "Sakelar kunci", "Lampu kerja", "Klakson mundur"], "GF": ["Filter oli genset", "Filter solar genset", "Pemisah air", "V-belt kipas", "V-belt alternator", "Busi pijar", "Paking kepala silinder", "Termostat", "Saringan udara genset"], "GA": ["AVR", "Pompa injeksi", "Nosel injeksi", "Solenoid stop", "Modul kendali", "Dioda putar"]}
P = []
for kel, (k, n, h0, h1, d0, d1, t0, t1, henti) in KELOMPOK.items():
    for i in range(n):
        nm = NAMA[k][i % len(NAMA[k])]; tipe = ["tipe A", "tipe B", "tipe C"][i // len(NAMA[k])]
        P.append(dict(kode=f"{k}{i+1:02d}", nama=f"{nm} {tipe}", kelompok=kel, mesin=kel.split(":")[0], pokok=round(float(np.exp(g.uniform(np.log(h0), np.log(h1)))), 3), laju=float(np.exp(g.uniform(np.log(d0), np.log(d1)))) / 6, kirim=int(g.integers(t0, t1 + 1)), henti=int(g.random() < henti)))
lama = set(g.choice([i for i, p in enumerate(P) if p["kode"][:2] not in ("TF", "GF")], BARANG_LAMA, replace=False).tolist())
for i in lama: P[i]["laju"] = .008; P[i]["nama"] = P[i]["nama"].replace("tipe", "model lama")
N = len(P); laju = np.array([p["laju"] for p in P]); pokok = np.array([p["pokok"] for p in P]); kirim = np.array([p["kirim"] for p in P])
u = laju * pokok; o = np.argsort(-u); kum = np.cumsum(u[o]) / u.sum(); kelas = np.empty(N, object)
for r, i in enumerate(o): kelas[i] = "A" if kum[r] <= .72 else "B" if kum[r] <= .92 else "C"
BESAR = 2.1                                    # rata-rata jumlah per baris pesanan
s_hari = np.sqrt(laju * BESAR * 1.7)
rop0 = np.maximum(1, np.ceil(laju * PESAN_SEKARANG)); isi0 = np.maximum(2, np.ceil(laju * ISI_SEKARANG))
z = np.array([LAYAN[k] for k in kelas]); rop1 = np.maximum(1, np.ceil(laju * (kirim + 1) + z * s_hari * np.sqrt(kirim + 1))); isi1 = np.maximum(rop1 + 1, np.ceil(rop1 + laju * np.array([ISI_USUL[k] for k in kelas])))
for i in lama: rop1[i], isi1[i] = 0, 1
sebelah = [(i + 1) if (i + 1 < N and P[i + 1]["kode"][:2] == P[i]["kode"][:2]) else i - 1 for i in range(N)]
PEL = list(PELANGGAN); bobot = np.array([PELANGGAN[p][2] for p in PEL]); pel_mesin = [PELANGGAN[p][1] for p in PEL]
def jalan(fis, salah, sis, rop, isi, n, g, hitung=None, cek_nol=False, betul=DIBETULKAN, catat=None, po=None, geser=0):
    """fis: di rak yang benar; salah: di rak yang salah; sis: menurut sistem. Hasil: baris pesanan, hitungan, ongkos."""
    fis, salah, sis = fis.copy(), salah.copy(), sis.copy(); po = [list(x) for x in (po or [])]; H = dict(baris=0, tepat=0, kosong=0, hantu=0, salah_rak=0, menit=0., dadak=0., nilai=0.); jadwal = {}
    if hitung:
        for i in range(N): jadwal.setdefault(int(g.integers(hitung[kelas[i]])), []).append(i)
    def hitung_rak(i, t, sebab):
        beda = fis[i] + salah[i] - sis[i]; H["menit"] += MENIT_HITUNG * (1 if sebab == "jadwal" else 2)
        if catat: catat["hitung"].append((hari(t), P[i]["kode"], sebab, int(sis[i]), int(fis[i] + salah[i]), int(beda)))
        sis[i] = fis[i] + salah[i]; fis[i] += salah[i]; salah[i] = 0
    for t in range(geser, geser + n):
        for x in [x for x in po if x[0] <= t]:
            po.remove(x); _, i, q, tp = x; sis[i] += q
            if g.random() < SALAH_SIMPAN: b = int(np.ceil(q * g.uniform(.3, 1))); salah[i] += b; fis[i] += q - b
            else: fis[i] += q
            if catat: catat["terima"].append((hari(t), P[i]["kode"], int(q), hari(tp)))
        for i in np.nonzero(g.random(N) < 1 - np.exp(-laju / BESAR))[0]:
            q = int(g.geometric(1 / BESAR)); cal = [k for k in range(len(PEL)) if pel_mesin[k] in (P[i]["mesin"], "Semua")]; b = bobot[cal]; c = cal[int(g.choice(len(cal), p=b / b.sum()))]; batas = PELANGGAN[PEL[c]][3]; H["baris"] += 1
            if g.random() < AMBIL_TANPA_CATAT and fis[i] >= 1: fis[i] -= 1
            if sis[i] >= q and fis[i] >= q:
                sebab, tunda = "tepat", 0; j = sebelah[i] if g.random() < SALAH_AMBIL and fis[sebelah[i]] >= q else i; fis[j] -= q; sis[i] -= q
                if j != i: sebab, tunda = "salah kirim", 2
            elif sis[i] >= q:
                ada = fis[i] + salah[i] >= q; H["menit"] += MENIT_CARI; sebab = "salah rak" if ada else "stok hantu"
                if ada: tunda = min(1 + int(g.geometric(KETEMU)), 9); amb = min(fis[i], q); fis[i] -= amb; salah[i] -= q - amb; sis[i] -= q
                else: tunda = int(np.ceil(kirim[i] * g.uniform(.3, .6))); H["dadak"] += BELI_MENDADAK * pokok[i] * q
                if cek_nol or g.random() < betul: hitung_rak(i, t, "rak kosong")
            else: sebab = "stok habis"; tunda = int(np.ceil(kirim[i] * g.uniform(.3, .7))); H["dadak"] += BELI_MENDADAK * pokok[i] * q
            ok = tunda <= batas - 1 if sebab != "tepat" else True; H["tepat"] += ok
            if not ok: H[{"stok habis": "kosong", "stok hantu": "hantu"}.get(sebab, "salah_rak")] += 1
            if catat: catat["pesan"].append((hari(t), PEL[c], P[i]["kode"], q, sebab, tunda, int(ok)))
            if q <= 0: raise ValueError
        if hitung:
            for i in jadwal.get((t - geser) % hitung["A"], []) if False else [i for d, L in jadwal.items() for i in L if (t - geser) % hitung[kelas[i]] == d % hitung[kelas[i]]]: hitung_rak(i, t, "jadwal")
        jalan_po = np.zeros(N)
        for x in po: jalan_po[x[1]] += x[2]
        for i in np.nonzero(sis + jalan_po <= rop)[0]:
            q = int(isi[i] - sis[i] - jalan_po[i])
            if q > 0 and (laju[i] > .01 or sis[i] + jalan_po[i] < rop[i]): po.append([t + max(2, int(round(kirim[i] * g.lognormal(0, .22)))), int(i), q, t])
        H["nilai"] += float(((fis + salah) * pokok).sum()) / n
    return H, fis, salah, sis, po
# keadaan awal: barang lama menumpuk, barang lain acak di antara batas pesan dan batas isi
awal = np.round(g.uniform(rop0 * .8, isi0)).astype(float)
for i in lama: awal[i] = g.integers(4, 22)
_, f0, s0, y0, po0 = jalan(awal, np.zeros(N), awal.copy(), rop0, isi0, 130, np.random.default_rng(BENIH + 1))           # pemanasan
catat = dict(hitung=[], terima=[], pesan=[]); po0 = [[x[0] - 130, x[1], x[2], x[3] - 130] for x in po0]
H, f1, s1, y1, po1 = jalan(f0, s0, y0, rop0, isi0, HARI_CATAT, np.random.default_rng(BENIH + 2), catat=catat, po=po0)
if __name__ == "__main__":
    print({k: round(v, 1) for k, v in H.items()}, "tepat", round(H["tepat"] / H["baris"], 3)); fis = f1 + s1; print("akurat", round(float((fis == y1).mean()), 3), "nilai sistem", round(float((y1 * pokok).sum())), "fisik", round(float((fis * pokok).sum())), "kelas", {k: int((kelas == k).sum()) for k in "ABC"})
    if "coba" in sys.argv: ulang = 6
    else: ulang = ULANGAN
    po2 = [[x[0] - HARI_CATAT, x[1], x[2], x[3] - HARI_CATAT] for x in po1]
    # skala usulan supaya nilai stok target sama dengan aturan sekarang
    PIL = [("Cara sekarang", rop0, isi0, None, False), ("Semua stok ditambah 15%", np.ceil(rop0 * 1.15), np.ceil(isi0 * 1.15), None, False), ("Batas pesan menurut waktu kirim", rop1, isi1, None, False), ("Hitung rak bergilir", rop0, isi0, HITUNG_USUL, True), ("Hitung bergilir dan batas pesan baru", rop1, isi1, HITUNG_USUL, True)]
    out = []
    for nm, a, b, h, c in PIL:
        X = [jalan(f1, s1, y1, a, b, HARI_UJI, np.random.default_rng(BENIH + 100 + r), hitung=h, cek_nol=c, po=po2) for r in range(ulang)]; t = np.array([x[0]["tepat"] / x[0]["baris"] for x in X]); m = lambda k: float(np.mean([x[0][k] for x in X])); ak = float(np.mean([((x[1] + x[2]) == x[3]).mean() for x in X])); n = m("baris")
        out.append((nm, round(t.mean(), 4), round(float(np.quantile(t, .05)), 4), round(float(np.quantile(t, .95)), 4), round(m("kosong") / n, 4), round(m("hantu") / n, 4), round(m("salah_rak") / n, 4), round(ak, 4), round(m("nilai"), 1), round(m("menit") / 60 / 26, 2), round(m("dadak"), 1))); print(out[-1])
    tulis("uji_pilihan.csv", "pilihan tepat_rata tepat_p5 tepat_p95 gagal_stok_habis gagal_stok_hantu gagal_salah_rak catatan_benar nilai_stok_juta jam_per_minggu ongkos_mendadak_juta".split(), out)
    # umur stok: penerimaan terakhir menutup stok fisik, sisanya dari sebelum masa catat
    akhir = hari(HARI_CATAT - 1); ter = {}
    for d, k, q, _ in catat["terima"]: ter.setdefault(k, []).append((d, q))
    gu = np.random.default_rng(BENIH + 5); umur = []
    for i, p in enumerate(P):
        sisa = int(fis[i])
        for d, q in sorted(ter.get(p["kode"], []), reverse=True):
            if sisa <= 0: break
            a = min(sisa, q); umur.append((p["kode"], a, (akhir - d).days)); sisa -= a
        if sisa > 0: umur.append((p["kode"], sisa, 182 + int(gu.integers(240, 900) if i in lama else gu.integers(5, 120))))
    tulis("umur_stok.csv", "kode jumlah umur_hari".split(), umur)
    rak = {}; c = 0
    for i, p in enumerate(P): rak[p["kode"]] = f"{'ABCDEF'[i // 24]}{i % 24 // 6 + 1}-{i % 6 + 1}"
    tulis("barang.csv", "kode nama kelompok mesin rak kelas pokok_juta pakai_per_hari simpangan_harian kirim_hari menghentikan_mesin pesan_sekarang isi_sekarang pesan_usulan isi_usulan stok_sistem stok_di_rak stok_salah_rak".split(), [(p["kode"], p["nama"], p["kelompok"], p["mesin"], rak[p["kode"]], kelas[i], p["pokok"], round(p["laju"], 4), round(float(s_hari[i]), 4), p["kirim"], p["henti"], int(rop0[i]), int(isi0[i]), int(rop1[i]), int(isi1[i]), int(y1[i]), int(f1[i]), int(s1[i])) for i, p in enumerate(P)])
    tulis("baris_pesanan.csv", "tanggal pelanggan kode jumlah sebab tunda_hari tepat".split(), catat["pesan"]); tulis("penerimaan.csv", "tanggal kode jumlah tanggal_pesan".split(), catat["terima"])
    tulis("pesanan_berjalan.csv", "kode jumlah tanggal_pesan perkiraan_datang".split(), [(P[x[1]]["kode"], x[2], hari(x[3]), hari(x[0])) for x in po1]); tulis("pelanggan.csv", "pelanggan jenis mesin batas_hari janji".split(), [(k, v[0], v[1], v[3], v[4]) for k, v in PELANGGAN.items()])
