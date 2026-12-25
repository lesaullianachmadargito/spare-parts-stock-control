-- ringkas
SELECT count(*) baris, avg(tepat) tepat, count(*) FILTER (tepat=0) terlambat, count(*) FILTER (tepat=0 AND sebab<>'stok habis') sistem_ada, (SELECT avg((stok_sistem=stok_di_rak+stok_salah_rak)::int) FROM barang) catatan_benar, (SELECT sum(stok_sistem*pokok_juta) FROM barang) nilai_sistem, (SELECT sum((stok_di_rak+stok_salah_rak)*pokok_juta) FROM barang) nilai_fisik, (SELECT sum(abs(stok_di_rak+stok_salah_rak-stok_sistem)*pokok_juta) FROM barang) beda_mutlak FROM pesanan;
-- sebab
SELECT sebab, count(*) baris, count(*) FILTER (tepat=0) terlambat, round(avg(tunda_hari),1) tunda FROM pesanan GROUP BY 1 ORDER BY 3 DESC;
-- pelanggan
SELECT p.pelanggan, l.jenis, l.batas_hari, l.janji, count(*) baris, avg(tepat) tepat, count(*) FILTER (tepat=0) terlambat, count(*) FILTER (tepat=0 AND sebab<>'stok habis') sistem_ada FROM pesanan p JOIN pelanggan l USING(pelanggan) GROUP BY ALL ORDER BY avg(p.tepat)-any_value(l.janji);
-- bulan
SELECT strftime(tanggal,'%Y-%m') bulan, count(*) baris, avg(tepat) tepat, count(*) FILTER (tepat=0 AND sebab<>'stok habis')/count(*) sistem_ada FROM pesanan GROUP BY 1 ORDER BY 1;
-- kelas
SELECT kelas, count(*) barang, sum(pakai_per_hari*pokok_juta*26) pakai_juta_bulan, sum((stok_di_rak+stok_salah_rak)*pokok_juta) stok_juta, avg((stok_sistem=stok_di_rak+stok_salah_rak)::int) benar FROM barang GROUP BY 1 ORDER BY 1;
-- umur
SELECT CASE WHEN umur_hari<=60 THEN '0-60' WHEN umur_hari<=120 THEN '61-120' WHEN umur_hari<=182 THEN '121-182' WHEN umur_hari<=365 THEN '183-365' ELSE 'lebih dari 365' END umur, count(DISTINCT kode) barang, sum(jumlah*pokok_juta) juta FROM umur JOIN barang USING(kode) GROUP BY 1 ORDER BY min(umur_hari);
-- diam
SELECT kode, nama, kelompok, sum(jumlah) jumlah, sum(jumlah*pokok_juta) juta, max(umur_hari) umur, pakai_per_hari*312 pakai_setahun FROM umur JOIN barang USING(kode) WHERE umur_hari>182 GROUP BY ALL ORDER BY juta DESC;
-- selisih
SELECT kode, nama, rak, kelas, stok_sistem, stok_di_rak, stok_salah_rak, stok_di_rak+stok_salah_rak-stok_sistem beda, (stok_di_rak+stok_salah_rak-stok_sistem)*pokok_juta beda_juta, menghentikan_mesin FROM barang ORDER BY abs((stok_di_rak+stok_salah_rak-stok_sistem)*pokok_juta) DESC;
-- hantu
SELECT count(*) barang, sum(menghentikan_mesin) menghentikan FROM barang WHERE stok_di_rak=0 AND stok_sistem>0;
