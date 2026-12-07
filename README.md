# Rencana Pembagian Wilayah Kerja — Kantor Pertanahan Kabupaten Tabanan

Peta interaktif pembagian seksi wilayah s.d. tingkat desa/kelurahan (133 desa, 10 kecamatan), membandingkan tiga skema:

| Skema | Ringkasan |
|---|---|
| **Eksisting** | Pembagian berbasis kecamatan utuh |
| **Versi A** | Proporsional per kecamatan: 2–4 desa per wilayah di setiap kecamatan |
| **Versi B** | Proporsional berkelompok: satu kelompok desa bersebelahan per wilayah di setiap kecamatan |

Buka `index.html` langsung di browser (tidak perlu internet). Tab **Komparasi** merangkum ketiga skema.

## Struktur

```
index.html                  hasil akhir (dibangun ulang dari skrip)
data/desa_wilayah.geojson   batas desa (topologi dibersihkan) + atribut beban + penugasan wilayah
scripts/build_peta.py       membangun index.html dari data + template
scripts/peta_template.html  tampilan, gaya, dan logika interaktif
```

## Membangun ulang

```bash
pip install geopandas shapely networkx
python scripts/build_peta.py
```

Ubah tampilan di `scripts/peta_template.html`; ubah data atau penugasan wilayah di `data/desa_wilayah.geojson`; lalu jalankan ulang skrip.

## Data dan metode

- **Batas desa**: ADM_DESA.shp, EPSG:23837 (DGN95 / Indonesia TM-3 zone 50.2). Celah dan titik batas yang tidak bertemu antar desa telah dibersihkan sehingga desa bertetangga berbagi satu garis batas; luas tidak berubah.
- **Atribut** (dari `Tabanan_Versi Ideal.xlsx`): pelayanan rutin 2025, bidang KW456 2025, prasertel 2025, luas desa, masalah pertanahan 2015–2025.
- **IBWK** = 0,35·N rutin + 0,20·N KW456 + 0,15·N prasertel + 0,15·N luas + 0,15·N masalah, dengan normalisasi min–max atas seluruh 133 desa (Nota Dinas Setjen ATR/BPN 243/ND-100.OT.01/VI/2026). Kolom `ibwk_file_awal` menyimpan nilai dari file awal yang rentang normalisasi masalahnya hanya s.d. baris 101.
- **Kriteria deviasi IBWK**: ≤10% Ideal · >10–15% Dapat diterima · >15–20% Dapat diterima dengan justifikasi · >20% Perlu penyesuaian ulang.
- **Versi A dan B** disusun dengan optimasi Mixed Integer Linear Programming (SciPy/HiGHS) yang meminimalkan selisih beban (prioritas pelayanan rutin, lalu IBWK, KW456, prasertel, luas), dengan syarat setiap wilayah hadir di seluruh 10 kecamatan. Versi B menambah syarat desa satu wilayah dalam satu kecamatan harus bersebelahan.
- **Peluang timpang lagi**: simulasi 5.000 kali dengan volume berkas tiap kecamatan dan desa diubah acak (lognormal σ=0,20 dan σ=0,15).

Data bersifat internal kantor — simpan repo ini sebagai **private**.
