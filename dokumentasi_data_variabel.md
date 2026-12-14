# 📖 DOKUMENTASI VARIABEL & STRUKTUR DATA EDUPARENT CLI

Dokumen ini adalah acuan resmi (*Single Source of Truth*) nama variabel, kunci (*key*) dictionary, format file storage, dan kontrak fungsi yang **WAJIB** digunakan oleh seluruh anggota kelompok (Firdaus, Dzaky, Felya, Dzakwan).

---

## 🚦 1. STATUS IMPLEMENTASI PROGRAM SAAT INI

| Modul File | Penanggung Jawab | Status Integrasi di `main.py` | Keterangan Lengkap |
| :--- | :--- | :--- | :--- |
| `storage.py` | **Firdaus** | **Aktif (100%)** | Operasi baca/tulis/timpa file teks & inisialisasi file default berjalan lancar. |
| `main.py` | **Firdaus** | **Aktif (100%)** | Menu Utama, Routing Akses, Autentikasi Login, Binding Sesi Orang Tua, & Ubah Password aktif. |
| `data_master.py` | Dzaky | **Aktif (100%)** | CRUD data master siswa serta auto-generate akun orang tua di `users.txt` saat tambah siswa. |
| `fitur_harian.py` | Felya | **Aktif (100%)** | Presensi, jurnal harian, verifikasi penjemputan, serta tampilan baca-saja terikat NISN anak untuk Orang Tua. |
| `fitur_evaluasi.py` | Dzakwan | **Aktif (100%)** | Input & kalkulasi Z-Score TB/U, ranking Z-Score, serta tampilan tumbuh kembang terikat NISN anak. |

---

## 📁 2. FORMAT FILE STORAGE TEKS (DATABASE FILE)

Data disimpan menggunakan format file teks sederhana dengan pemisah karakter garis tegak (`|`).

### 2.1 `users.txt` (Sudah Aktif & Terverifikasi Kode)
* **Format:** `username|password|role|nama_lengkap`
* **Aturan Akun Orang Tua:** `username` menggunakan **NISN siswa** yang bersangkutan dan `password` default awal adalah `ortu123` (otomatis dibuat saat guru menambahkan siswa baru, dan dapat diubah secara mandiri oleh orang tua melalui menu **Ubah Password**).
* **Contoh Data:**
  ```text
  guru|123|guru|Ibu Guru Ani
  0012345678|ortu123|orang_tua|Budi Santoso
  0012345679|ortu123|orang_tua|Sari Dewi
  ```

### 2.2 `jurnal.txt` (Rancangan Format Modul Harian)
* **Format:** `nisn|tanggal|status_presensi|catatan_makan|aktivitas`
* **Contoh Data:**
  ```text
  1001|2026-11-01|Hadir|Makan Nasi Ayam|Bermain Balok Teks
  ```

### 2.3 `penjemputan.txt` (Rancangan Format Modul Penjemputan)
* **Format:** `nisn|tanggal|status_jemput|nama_penjemput|waktu_jemput`
* **Contoh Data:**
  ```text
  1001|2026-11-01|SUDAH_DIJEMPUT|Budi (Paman)|14:30
  ```

### 2.4 `tumbuh_kembang.txt` (Rancangan Format Modul Evaluasi)
* **Format:** `nisn|bulan_tahun|tb|bb|lk|zscore_tb|status_gizi`
* **Contoh Data:**
  ```text
  1001|2026-10|95.5|14.2|48.0|0.25|Gizi Baik
  ```

---

## 🗂️ 3. STANDAR STRUKTUR DATA (DICTIONARY KEYS)

Saat membaca data dari file teks ke memori program, anggota kelompok **WAJIB** menggunakan kunci *Dictionary* berikut:

### 3.1 Data Master Siswa (`data_master.py` - Dzaky)
```python
siswa = {
    "nisn": "0012345678",              # str
    "nama": "Aisyah Putri",            # str
    "jenis_kelamin": "P",              # str ("L" / "P")
    "usia_bulan": "48",                # str (1 - 84 bulan)
    "nama_ortu": "Budi Santoso",       # str
    "penjemput_resmi": "Budi Santoso"  # str (pisahkan koma jika lebih dari satu)
}
```

### 3.2 Data Jurnal & Penjemputan (`fitur_harian.py` - Felya)
```python
jurnal_harian = {
    "nisn": "1001",                   # str
    "tanggal": "2026-11-01",          # str (YYYY-MM-DD)
    "status_presensi": "Hadir",       # str ("Hadir"/"Sakit"/"Izin"/"Alpa")
    "catatan_makan": "Habis 1 porsi", # str
    "aktivitas": "Mewarnai gambar"    # str
}

penjemputan = {
    "nisn": "1001",                   # str
    "tanggal": "2026-11-01",          # str (YYYY-MM-DD)
    "status_jemput": "SUDAH_DIJEMPUT",# str ("BELUM_DIJEMPUT" / "SUDAH_DIJEMPUT")
    "nama_penjemput": "Budi (Paman)", # str ("-" jika belum dijemput)
    "waktu_jemput": "14:30"           # str ("-" jika belum dijemput)
}
```

### 3.3 Data Evaluasi Tumbuh Kembang (`fitur_evaluasi.py` - Dzakwan)
```python
evaluasi = {
    "nisn": "1001",                   # str
    "bulan_tahun": "2026-10",         # str (YYYY-MM)
    "tb": 95.5,                       # float (Input fisik pengguna)
    "bb": 14.2,                       # float (Input fisik pengguna)
    "lk": 48.0,                       # float (Input fisik pengguna)
    "zscore_tb": 0.25,                # float (Hasil kalkulasi rumus z-score)
    "status_gizi": "Gizi Baik"        # str (Hasil penentuan status)
}
```

---

## ⚙️ 4. KONTRAK NAMA FUNGSI INTERFACE MODUL

Agar `main.py` dapat mengintegrasikan seluruh file tanpa error, nama fungsi di modul kalian **WAJIB SAMA PERSIS** dengan deklarasi berikut:

### 🔹 Modul Dzaky (`data_master.py`)
1. `tampilkan_tabel_siswa()`
2. `cari_siswa_by_nisn(nisn)` $\rightarrow$ **Parameter wajib:** `nisn` (`str`). Mengembalikan `dict` data siswa atau `None` jika tidak ditemukan.
3. `tambah_siswa()`, `edit_siswa()`, `hapus_siswa()`

### 🔹 Modul Felya (`fitur_harian.py`)
1. `input_presensi_jurnal()`
2. `verifikasi_penjemputan()`
3. `lihat_jurnal(nisn)` & `lihat_status_penjemputan(nisn)` $\rightarrow$ **Parameter wajib:** `nisn` (`str`) dari sesi login orang tua.

### 🔹 Modul Dzakwan (`fitur_evaluasi.py`)
1. `input_tumbuh_kembang()`
2. `tampilkan_rangking_zscore()` $\rightarrow$ *(Catatan: Di-import di `main.py` dengan ejaan `rangking` menggunakan huruf 'g')*.
3. `tampilkan_tumbuh_kembang_anak(nisn)` $\rightarrow$ **Parameter wajib:** `nisn` (`str`) dari sesi login orang tua.

---

## 📌 5. ATURAN PENGEMBANGAN & TIPE DATA

1. **Aturan Tipe Data & Input Pengguna:**
   * Angka ukur fisik (`tb`, `bb`, `lk`) **wajib dikonversi ke `float`** saat menerima input dari pengguna: `float(input())`.
   * Nilai `zscore_tb` **bukan di-input pengguna**, melainkan **hasil kalkulasi fungsi** di `fitur_evaluasi.py`.
2. **Karakter Terlarang:** Dilarang menginput karakter pipe (`|`) di dalam teks input terminal pengguna untuk menghindari kesalahan parsing string (`.split('|')`).