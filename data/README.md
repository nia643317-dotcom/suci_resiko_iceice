## 1. Berkas di folder ini
| Berkas | Isi | Jumlah baris | Cakupan |
|---|---|---|---|
| 1_Dataset_Prevalensi_Ice_Ice.xlsx | Prevalensi ice-ice per kelompok dan kedalaman, plus label risiko sementara | 9 | Doda Bahari, Buton Tengah |
| 2_Dataset_Intensitas_Ice_Ice.xlsx | Intensitas ice-ice dari literatur; lokasi Sulawesi Tenggara belum tersedia | 6 | Sulamu (NTT), Sibutu (Filipina), plus 3 baris Sultra tanpa data intensitas |
| 3_Dataset_Kualitas_Air.xlsx | Kualitas air per lokasi | 8 | Doda Bahari (3), Tapi-Tapi (1), Sampolawa (3), pembanding Sibutu (1) |
| 4_Dataset_Kondisi_Budidaya.xlsx | Kondisi budidaya per lokasi | 13 | Doda Bahari (3), Tapi-Tapi (1), Sampolawa (3), Sulamu (2), Sibutu (4) |
| 5_Dataset_Terintegrasi.xlsx | Gabungan data 1-4 per unit pengamatan | 9 | Hanya Doda Bahari yang memenuhi syarat (ada label, kualitas air, dan budidaya) |

Berkas yang dipakai langsung oleh notebook hanyalah data prevalensi (9 baris) yang tertanam di dalam kode. Berkas Excel ini berfungsi sebagai dokumentasi sumber data.

## 2. Sumber dan lisensi
| Data | Sumber | Lisensi |
|---|---|---|
| Prevalensi, arus, nitrat, fosfat (Doda Bahari) | Safia (2021), Aquamarine, 8(1), 20-26, https://doi.org/10.55340/aqmj.v8i1.414 | Hak cipta pada penulis/penerbit; dikutip untuk keperluan akademik |
| Kualitas air Tapi-Tapi | Muliyadi (2023), Jurnal Perikanan, 13(3), 682-689, https://doi.org/10.29303/jp.v13i3.605 | Sama |
| Kualitas air Sampolawa | Afandi dkk. (2026), Akuatikisle, 10(1), 43-50, https://doi.org/10.29239/j.akuatikisle.10.1.43-50 | Sama |
| Kualitas air, prevalensi, dan intensitas Sibutu (pembanding, Filipina) | Tahiluddin & Terzi (2024), Plants, 13(15), 2157, https://doi.org/10.3390/plants13152157 | Akses terbuka; ikuti ketentuan lisensi di halaman artikel |
| Intensitas dan pertumbuhan Sulamu (pembanding, NTT) | Tisera dkk. (2024), Saintek Perikanan, 20(1), 30-34 | Hak cipta pada penulis/penerbit |

Semua angka diambil dari artikel di atas dan dikutip sebagai sumber, bukan data hasil pengukuran sendiri.

## 3. Kamus data: prevalensi (data bawaan notebook)
| Kolom | Keterangan | Satuan |
|---|---|---|
| Kelompok | Posisi lokasi rakit: I di batas pantai saat surut terendah, II berjarak 100 m dari I, III berjarak 100 m dari II. Dipakai sebagai ulangan | I / II / III |
| Perlakuan | Kode kedalaman rakit gantung: A = 0,5 m, B = 1 m, C = 2 m | A / B / C |
| Kedalaman_cm | Kedalaman penempatan rakit (isi setara dengan Perlakuan) | cm |
| Prevalensi_persen | Prevalensi ice-ice. Dasar pembuatan label, bukan fitur model | % |
| Arus_cm_s | Kecepatan arus per kedalaman | cm/s |
| Nitrat_ppm | Kadar nitrat per kedalaman | ppm |
| Fosfat_ppm | Kadar fosfat per kedalaman | ppm |
| Label | Rendah / Sedang / Tinggi | kelas |

Catatan penamaan: berkas Excel nomor 1 memakai kolom `Kedalaman_m` (meter: 0,5; 1; 2) dan `Label_Risiko_Sementara`, sedangkan notebook memakai `Kedalaman_cm` (50; 100; 200) dan `Label`. Isinya sama, hanya nama dan satuan yang berbeda.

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

Status: belum tersedia pada versi ini; notebook memakai data literatur.

## 6. Keterbatasan data
- Hanya 9 baris, berupa rata-rata, dari satu lokasi.
- Fitur lingkungan hanya punya 3 kombinasi nilai unik (satu per kedalaman), jadi model pada dasarnya membaca kedalaman.
- Tidak ada data gejala visual pada data bawaan, sehingga aturan Certainty Factor belum teruji pada data lapangan.
- Data tidak mewakili seluruh Sulawesi Tenggara.

## 7. Privasi
Data bawaan berasal dari artikel terbitan dan tidak memuat data pribadi. Jika data survei ditambahkan, identitas responden dianonimkan (kode responden, tanpa nama dan kontak) sesuai UU No. 27 Tahun 2022.
