# Proyek Analisis Data Pemesanan Hotel (*Hotel Booking Demand*)

Proyek ini berisi analisis data *end-to-end* (tanpa *Machine Learning*) terhadap dataset `hotel_bookings.csv` untuk memahami karakteristik pemesanan hotel, tingkat pembatalan antar segmen, pola musiman (*peak season*), distribusi tarif kamar (`ADR`), kontribusi negara asal tamu, serta anomali jenis deposit.

## Struktur File
- `notebook.ipynb` — Jupyter Notebook lengkap berisi Landasan Teori, *Data Preparation & Cleaning*, *Exploratory Data Analysis* (EDA) + visualisasi, serta *Insight & Kesimpulan* (seluruh sel sudah dieksekusi beserta output dan grafiknya).
- `dashboard.py` — Dashboard interaktif berbasis Streamlit untuk memfilter data berdasarkan jenis hotel dan memantau KPI serta grafik utama.
- `requirements.txt` — Daftar library Python yang dibutuhkan.
- `README.md` — Dokumentasi proyek, petunjuk instalasi, cara menjalankan, dan ringkasan hasil analisis.

## Informasi Dataset
- **Sumber File:** `hotel_bookings.csv`
- **Dimensi Awal:** 119.390 baris × 32 kolom
- **Proses Cleaning:**
  - Menghapus **31.994** baris duplikat.
  - Mengisi *missing values*: `children` → `0`, `country` → `'Unknown'`, `agent` → `0`, `company` → `0`.
  - Menghapus **166** baris dengan total tamu (`adults + children + babies`) == 0, **1** baris dengan `adr` negatif (`-6.38`), dan **1** baris dengan `adr` ekstrem >= 1000 (`5400.0`).
  - Menambahkan kolom turunan `total_nights` dan `total_guests`, serta mengurutkan `arrival_date_month` secara kronologis (`January`–`December`).
- **Dimensi Bersih:** **87.228** baris × 34 kolom.

## Instalasi & Cara Menjalankan

1. **Instal seluruh dependensi:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Membuka / menjalankan Jupyter Notebook:**
   ```bash
   jupyter notebook notebook.ipynb
   ```

3. **Menjalankan Dashboard Streamlit:**
   ```bash
   streamlit run dashboard.py
   ```

## Ringkasan Insight Hasil Analisis
- **Tingkat Pembatalan Keseluruhan:** **27,52%** (24.008 batal dari 87.228 pemesanan bersih). **City Hotel** memiliki tingkat pembatalan lebih tinggi (**30,10%**) daripada **Resort Hotel** (**23,48%**).
- **Segmen Paling Berisiko:** Dari segmen bervolume besar, **Online TA** (51.553 pemesanan) memiliki tingkat pembatalan tertinggi sebesar **35,38%**, diikuti **Groups** (**27,07%**). Segmen **Corporate** (**12,12%**) dan **Direct** (**14,75%**) jauh lebih stabil.
- **Musim Puncak (*Peak Season*):** Kedatangan tamu aktual (`is_canceled == 0`) pada kedua jenis hotel memuncak pada **Agustus** (City Hotel: **4.467**; Resort Hotel: **3.153**) dan **Juli** (City Hotel: **3.834**; Resort Hotel: **3.013**).
- **Distribusi ADR Pesanan Berhasil:** Rata-rata ADR keseluruhan pesanan berhasil adalah **102,22** (median **94,89**). **City Hotel** rata-rata **108,64** (median **102,41**), lebih tinggi daripada **Resort Hotel** (**93,00**, median **74,25**), namun Resort Hotel memiliki sebaran tarif yang jauh lebih bervariasi antar musim.
- **Top 5 Negara Penyumbang Tamu:** **PRT** (27.354 / 31,36%), **GBR** (10.423 / 11,95%), **FRA** (8.823 / 10,11%), **ESP** (7.244 / 8,30%), dan **DEU** (5.385 / 6,17%).
- **Anomali `deposit_type` (`Non Refund`):** Sebanyak **94,70%** (982 dari 1.037) pesanan bertipe *Non Refund* berakhir dibatalkan, dengan konsentrasi tinggi pada segmen *Groups* dan *Offline TA/TO* serta rata-rata `lead_time` **211,47 hari**.
