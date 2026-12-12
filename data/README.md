# Data dan Kamus Data

## 1. Berkas di folder ini
| Berkas | Isi | Jumlah baris | Cakupan |
|---|---|---|---|
| 1_Dataset_Prevalensi_Ice_Ice.xlsx | Prevalensi ice-ice per kelompok dan kedalaman, plus label risiko sementara | 9 | Doda Bahari, Buton Tengah |
| 2_Dataset_Intensitas_Ice_Ice.xlsx | Intensitas ice-ice dari literatur | [ISI] | [ISI: sumber dan lokasi] |
| 3_Dataset_Kualitas_Air.xlsx | Kualitas air per lokasi | [ISI] | Doda Bahari, Tapi-Tapi, Sampolawa, dan pembanding Sibutu |
| 4_Dataset_Kondisi_Budidaya.xlsx | Kondisi budidaya per lokasi | [ISI] | [ISI] |
| 5_Dataset_Terintegrasi.xlsx | Gabungan data 1-4 per lokasi dan periode | [ISI] | [ISI] |

Berkas yang dipakai langsung oleh notebook hanyalah data prevalensi (9 baris) yang tertanam di dalam kode. Berkas Excel ini berfungsi sebagai dokumentasi sumber data.

## 2. Sumber dan lisensi
| Data | Sumber | Lisensi |
|---|---|---|
| Prevalensi, arus, nitrat, fosfat | Safia (2021), Aquamarine, 8(1), 20-26, https://doi.org/10.55340/aqmj.v8i1.414 | [CEK lisensi artikel] |
| Kualitas air Tapi-Tapi | Muliyadi (2023), Jurnal Perikanan, 13(3), 682-689, https://doi.org/10.29303/jp.v13i3.605 | [CEK] |
| Kualitas air Sampolawa | Afandi dkk. (2026), Akuatikisle, 10(1), 43-50, https://doi.org/10.29239/j.akuatikisle.10.1.43-50 | [CEK] |
| Pembanding Sibutu (Filipina) | Tahiluddin & Damsik (2023), Aquaculture Studies, 23, AQUAST1137 | [CEK] |

Semua angka diambil dari artikel di atas dan dikutip sebagai sumber, bukan data hasil pengukuran sendiri. Cocokkan tiap angka dengan artikel asli sebelum dipakai di paper.

## 3. Kamus data: prevalensi (data bawaan notebook)
| Kolom | Keterangan | Satuan |
|---|---|---|
| Kelompok | Posisi lokasi rakit: I di batas pantai saat surut terendah, II berjarak 100 m dari I, III berjarak 100 m dari II. Dipakai sebagai ulangan | I / II / III |
| Perlakuan | Kode kedalaman rakit gantung: A = 0,5 m, B = 1 m, C = 2 m | A / B / C |
| Kedalaman_cm | Kedalaman penempatan rakit (isi sama dengan Perlakuan) | cm |
| Prevalensi_persen | Prevalensi ice-ice. Dasar pembuatan label, bukan fitur model | % |
| Arus_cm_s | Kecepatan arus per kedalaman | cm/s |
| Nitrat_ppm | Kadar nitrat per kedalaman | ppm |
| Fosfat_ppm | Kadar fosfat per kedalaman | ppm |
| Label_Risiko | Rendah / Sedang / Tinggi | kelas |

Catatan: file Excel mungkin memakai nama kolom `Kedalaman_m` (meter), sedangkan notebook memakai `Kedalaman_cm` (sentimeter). Samakan satuannya.

## 4. Label risiko
- Tidak ada standar baku untuk kategori risiko ice-ice.
- Label dibuat dari kuantil 1/3 dan 2/3 prevalensi: Rendah jika prevalensi <= 7,905%, Sedang jika di atasnya sampai <= 8,662%, Tinggi jika di atas 8,662%.
- Ini **asumsi penelitian** dan bersifat relatif terhadap data: seluruh prevalensi hanya 6,27% sampai 10,89%. "Tinggi" berarti tertinggi di antara 9 data ini saja.
- Batas ini perlu dikonfirmasi ke pakar perikanan atau dosen pembimbing.

## 5. Kolom tambahan untuk data survei (opsional)
Jika berkas `survei_wakatobi.csv` tersedia, notebook memakainya menggantikan data bawaan:

| Kolom | Keterangan |
|---|---|
| Kelompok | Boleh kosong |
| Kedalaman_cm, Arus_cm_s, Nitrat_ppm, Fosfat_ppm | Parameter lingkungan |
| Pemutihan | Tingkat pemutihan thallus, 0-3 |
| Lunak_Patah | Tingkat thallus lunak atau patah, 0-3 |
| Musim | hujan / kemarau |
| Air_Keruh | Ya / Tidak |
| Label_Risiko | Rendah / Sedang / Tinggi, ditetapkan pakar |

Status: [ISI: belum ada / ada, n = ...].

## 6. Keterbatasan data
- Hanya 9 baris, berupa rata-rata, dari satu lokasi.
- Fitur lingkungan hanya punya 3 kombinasi nilai unik (satu per kedalaman), jadi model pada dasarnya membaca kedalaman.
- Tidak ada data gejala visual pada data bawaan, sehingga aturan Certainty Factor belum teruji pada data lapangan.
- Data tidak mewakili seluruh Sulawesi Tenggara.

## 7. Privasi
Data bawaan berasal dari artikel terbitan dan tidak memuat data pribadi. Jika data survei ditambahkan, identitas responden dianonimkan (kode responden, tanpa nama dan kontak) sesuai UU No. 27 Tahun 2022.
