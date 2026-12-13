# suci_resiko_iceice

Klasifikasi risiko ice-ice rumput laut Sulawesi Tenggara menggunakan Gaussian Process, Nearest Centroid, dan Forward Chaining Certainty Factor (UAS Kecerdasan Buatan, UHO)

**Nama:**  Suci Agista Ramadani Lubis
**NIM:** E1E125102
**Kelas:** A  
**Dosen pengampu:** Rizal Adi Saputra,S.T.,M.Kom.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nia643317-dotcom/suci_resiko_iceice/blob/main/Klasifikasi_Risiko_IceIce_UAS.ipynb)

## 1. Latar belakang singkat
Ice-ice adalah penyakit yang mengancam budidaya rumput laut dan ditandai pemutihan thallus. Penyebabnya berbeda-beda antar studi dan lokasi, sehingga aturan pakar dan model berbasis data sama-sama berguna. Proyek ini membangun sistem yang mengklasifikasikan risiko ice-ice ke tiga kelas (Rendah, Sedang, Tinggi) dengan menggabungkan dua model pembelajaran mesin (Gaussian Process dan Nearest Centroid) dan komponen AI klasik (forward chaining dengan Certainty Factor).

**Rumusan masalah:**
1. Bagaimana kinerja Gaussian Process dibandingkan Nearest Centroid dalam mengklasifikasikan risiko ice-ice?
2. Bagaimana mengintegrasikan keluaran model dengan aturan forward chaining dan Certainty Factor?
3. Bagaimana aspek etika penggunaan data dan transparansi sistem ditangani?

## 2. Cara menjalankan
**Google Colab (disarankan):**
1. Klik tombol "Open In Colab" di atas.
2. Pilih **Runtime > Run all** dan tunggu semua sel selesai.
3. Untuk mencoba masukan baru, jalankan sel demo (fungsi `prediksi_risiko` atau formulir interaktif) di bagian akhir notebook.

**Lokal (opsional):**
```bash
pip install -r requirements.txt
jupyter notebook Klasifikasi_Risiko_IceIce_UAS.ipynb
```

## 3. Struktur repositori
```
suci_resiko_iceice/
├── README.md
├── Klasifikasi_Risiko_IceIce_UAS.ipynb   # kode utama
├── requirements.txt
├── config/
│   └── config.json                        # aturan, nilai CF pakar, bobot fusi (w)
├── data/                                  # dokumentasi sumber data (lihat data/README.md)
│   ├── 1_Dataset_Prevalensi_Ice_Ice.xlsx
│   ├── 2_Dataset_Intensitas_Ice_Ice.xlsx
│   ├── 3_Dataset_Kualitas_Air.xlsx
│   ├── 4_Dataset_Kondisi_Budidaya.xlsx
│   └── 5_Dataset_Terintegrasi.xlsx
├── results/                               # keluaran evaluasi
│   ├── hasil_evaluasi.csv
│   ├── hasil_prediksi.csv
│   └── confusion_matrix.png
└── docs/                                  # draf paper dan poster
```

## 4. Alur sistem
Data → pra-pemrosesan dan label risiko → (a) Gaussian Process dan Nearest Centroid, (b) forward chaining + Certainty Factor → integrasi skor → keluaran risiko beserta aturan yang aktif.

| Komponen | Keterangan |
|---|---|
| Gaussian Process | Kernel RBF, keluaran probabilitas kelas |
| Nearest Centroid | Klasifikasi berdasarkan centroid terdekat |
| Forward chaining + CF | Aturan JIKA-MAKA di `config/config.json`; CF = CF pakar × min(CF premis); beberapa aturan digabung dengan CF1 + CF2 × (1 − CF1) |
| Integrasi | S = w · S_CF + (1 − w) · P_GP; bila tidak ada aturan terpicu, model dipakai sendiri; kasus yang aturan dan modelnya berbeda ditandai "perlu verifikasi pakar" |
| Validasi | Leave-one-group-out per kelompok lokasi; bobot w dipilih hanya dari data latih |

## 5. Data
Notebook memakai **9 baris data prevalensi** dari Safia (2021) yang tertanam di dalam kode (Buton Tengah, tiga kelompok × tiga kedalaman). Berkas Excel di `data/` berfungsi sebagai dokumentasi sumber data. Rincian ada di [`data/README.md`](data/README.md).

| Berkas | Baris | Isi |
|---|---|---|
| 1_Dataset_Prevalensi_Ice_Ice | 9 | Prevalensi dan label risiko sementara, Doda Bahari |
| 2_Dataset_Intensitas_Ice_Ice | 6 | Intensitas ice-ice (Sulamu NTT dan Sibutu Filipina); lokasi Sultra belum tersedia |
| 3_Dataset_Kualitas_Air | 8 | Doda Bahari, Tapi-Tapi, Sampolawa (3 stasiun), pembanding Sibutu |
| 4_Dataset_Kondisi_Budidaya | 13 | Metode, kedalaman, lama pengamatan |
| 5_Dataset_Terintegrasi | 9 | Gabungan data per unit pengamatan (hanya Doda Bahari yang memenuhi syarat) |

**Label risiko** dibuat dari kuantil prevalensi (batas 7,905% dan 8,662%). Ini **asumsi penelitian**, bukan standar baku, dan bersifat relatif terhadap data. Prevalensi tidak dipakai sebagai fitur agar label tidak bocor.

## 6. Hasil evaluasi
Validasi *leave-one-group-out* pada 9 baris (`results/hasil_evaluasi.csv`):

| Model | Akurasi | F1 makro |
|---|---|---|
| Gaussian Process | 0,556 | 0,556 |
| Nearest Centroid | 0,667 | 0,657 |
| Aturan CF saja | 0,333 (cakupan 33%) | 0,333 |
| Hibrida (GP + CF) | 0,556 | 0,556 |

![Confusion matrix](results/confusion_matrix.png)

**Cara membaca hasil:** jumlah data sangat kecil dan fitur lingkungan hanya memiliki 3 kombinasi nilai unik (satu per kedalaman), sehingga selisih antar model **tidak bermakna secara statistik**. Hasil aturan dan hibrida bersifat ilustratif karena aturan R5 (kedalaman ≥ 200 cm) berasal dari temuan pada data yang sama.

## 7. Mengubah aturan dan parameter (untuk demo)
Aturan, nilai `cf_pakar`, dan bobot `bobot_w` ada di `CONFIG` (sel "Forward chaining dan Certainty Factor") dan tersimpan di `config/config.json`. Untuk mengubahnya: edit nilai di `CONFIG`, lalu jalankan ulang sel tersebut dan sel setelahnya (integrasi, ringkasan, dan demo).

## 8. Etika dan SDGs
- **Data:** data bawaan berasal dari artikel terpublikasi dan disitasi; tidak ada data pribadi. Bila data survei ditambahkan, dibutuhkan persetujuan responden dan identitas dianonimkan sesuai UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi.
- **Transparansi:** sistem menampilkan aturan yang terpicu dan menandai kasus yang perlu verifikasi pakar. Label risiko dan nilai CF dinyatakan sebagai asumsi/draf.
- **Keputusan akhir tetap pada manusia** (pembudidaya atau penyuluh perikanan). Sistem tidak boleh dipakai sebagai satu-satunya dasar keputusan budidaya.
- **SDGs:** SDG 14 (Ekosistem Lautan) dan SDG 8 (Pekerjaan Layak dan Pertumbuhan Ekonomi).

## 9. Keterbatasan
**Data**
- Data model hanya **9 baris rata-rata** (3 kelompok × 3 kedalaman) dari **satu lokasi** (Doda Bahari, Buton Tengah; Safia, 2021) selama 45 hari. Bulan pengamatan tidak dinyatakan di artikel sumber. Hasil tidak mewakili seluruh Sulawesi Tenggara.
- Setiap baris adalah rata-rata, bukan pengamatan individu. Tiga kelompok pada kedalaman yang sama berbagi nilai kualitas air yang sama, sehingga fitur hanya memiliki **3 kombinasi nilai unik** dan model pada dasarnya hanya membaca kedalaman.
- Tidak ada data gejala visual (pemutihan, thallus lunak atau patah), tidak ada data survei lapangan, dan tidak ada data intensitas ice-ice untuk Sulawesi Tenggara. Data kualitas air Tapi-Tapi dan Sampolawa tidak memiliki label penyakit, sehingga tidak dapat dipasangkan untuk klasifikasi.
- Data intensitas (Sulamu, NTT) dan data pembanding Sibutu (Filipina) berasal dari luar Sulawesi Tenggara dan hanya berupa rentang, bukan data per pengamatan.

**Label dan aturan pakar**
- Label Rendah/Sedang/Tinggi berasal dari **asumsi kuantil** prevalensi (tiga kelas sama banyak), bukan standar baku. Kelas bersifat relatif terhadap data: seluruh prevalensi hanya 6,27% sampai 10,89%.
- Nilai `cf_pakar` dan enam aturan pada `config/config.json` adalah **draf contoh** dan belum divalidasi pakar atau penyuluh perikanan.
- Aturan R5 (kedalaman ≥ 200 cm) berasal dari temuan pada data yang sama, sehingga evaluasi aturan dan model hibrida bersifat **ilustratif**. Aturan CF lainnya belum teruji karena data bawaan tidak memuat gejala.

**Evaluasi**
- Validasi *leave-one-group-out* hanya memiliki 3 lipatan. Akurasi Gaussian Process (0,556) dan Nearest Centroid (0,667) berbeda satu sampel dari sembilan, sehingga selisihnya **tidak bermakna secara statistik** dan tidak boleh dibaca sebagai satu model lebih baik.
- Model hibrida (0,556) tidak lebih baik daripada Gaussian Process saja, dan aturan saja hanya mencakup 33% baris.

**Penggunaan**
- Sistem ini adalah prototipe akademik. Hasilnya tidak boleh dipakai sebagai satu-satunya dasar keputusan budidaya, dan keputusan akhir tetap pada pembudidaya atau penyuluh perikanan.

## 10. Pernyataan penggunaan AI
Saya menggunakan Claude (Anthropic) sebagai alat bantu untuk: mencari dan memeriksa sumber literatur dan data, menyusun templat dataset, menyusun kerangka draf paper dan daftar pustaka, menulis kerangka kode notebook, dan menyusun README ini.

Saya menjalankan notebook di Google Colab sendiri, membuat gambar confusion matrix dari hasil notebook, serta mengunggah dan menata repositori ini. Saya bertanggung jawab atas seluruh isi repositori ini, dan hasil yang dilaporkan adalah hasil dari kode di notebook.

Saya menjalankan notebook di Google Colab sendiri dan [mencocokkan angka data dengan artikel sumber]. Saya bertanggung jawab atas seluruh isi repositori ini, dan hasil yang dilaporkan adalah hasil dari kode di notebook.

## 11. Rujukan utama
- Safia, W. O. (2021). Pengaruh kedalaman penanaman rumput laut *Eucheuma cottonii* dengan metode rakit gantung (RATU) terhadap prevalensi serangan penyakit ice-ice. *Aquamarine, 8*(1), 20–26. https://doi.org/10.55340/aqmj.v8i1.414
- Muliyadi. (2023). Kajian kualitas air terhadap pertumbuhan rumput laut *Eucheuma cottonii*: Studi kasus di Desa Tapi-Tapi, Kecamatan Marobo, Sulawesi Tenggara. *Jurnal Perikanan, 13*(3), 682–689. https://doi.org/10.29303/jp.v13i3.605
- Afandi, A., dkk. (2026). Water quality of seaweed growth (*Eucheuma cottonii*) in Sampolawa Bay, South Buton Regency. *Akuatikisle, 10*(1), 43–50. https://doi.org/10.29239/j.akuatikisle.10.1.43-50
- Tahiluddin, A. B., & Terzi, E. (2024). Ice-ice disease prevalence and intensity in eucheumatoid seaweed farms. *Plants, 13*(15), 2157. https://doi.org/10.3390/plants13152157
- Tisera, W. L., dkk. (2024). Control of ice-ice disease and growth in farming red algae *Kappaphycus alvarezii* through the application of diversification method. *Saintek Perikanan, 20*(1), 30–34.
- Rasmussen, C. E., & Williams, C. K. I. (2006). *Gaussian processes for machine learning*. MIT Press.
- Tibshirani, R., Hastie, T., Narasimhan, B., & Chu, G. (2002). Diagnosis of multiple cancer types by shrunken centroids of gene expression. *PNAS, 99*(10), 6567–6572. https://doi.org/10.1073/pnas.082099299
- Shortliffe, E. H., & Buchanan, B. G. (1975). A model of inexact reasoning in medicine. *Mathematical Biosciences, 23*(3–4), 351–379.
- Sawjanya, S., & Sriram, K. (2026). Hybrid rule-based and machine learning decision-support framework for smart paddy farming. *Journal of Agro-Technology and Rural Sciences, 6*(1), 9–20. https://doi.org/10.4038/atrsj.v6i1.70
- Pedregosa, F., dkk. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.

Daftar pustaka lengkap ada di draf paper pada folder `docs/`.

## 12. Lisensi
Kode dilisensikan MIT (lihat `LICENSE`). Angka dan data yang berasal dari artikel jurnal tetap menjadi hak penerbit dan penulis aslinya dan dikutip untuk keperluan akademik.
