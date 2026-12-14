# EduParent CLI

Sistem manajemen PAUD berbasis CLI (Command Line Interface) untuk mengelola data siswa, jurnal harian, penjemputan, dan evaluasi tumbuh kembang anak.

## Fitur Utama

### Untuk Guru:
1. **Data Master Siswa**
   - Lihat semua data siswa
   - Cari siswa berdasarkan NISN/Nama
   - Tambah siswa baru (otomatis membuat akun orang tua)
   - Edit & hapus data siswa (*cascade delete* akun orang tua terkait)

2. **Presensi & Jurnal Harian**
   - Input presensi (Hadir/Izin/Sakit/Alpa)
   - Catat menu makan dan aktivitas harian
   - Timestamp otomatis

3. **Verifikasi Penjemputan**
   - Verifikasi penjemput dengan daftar resmi (*case-insensitive*)
   - Penolakan otomatis jika penjemput tidak terdaftar (status tetap `BELUM_DIJEMPUT`)
   - Notifikasi otomatis ke orang tua

4. **Evaluasi Tumbuh Kembang**
   - Input usia (tahun), TB, BB, dan LK
   - Hitung Z-Score TB/U otomatis beserta rincian perhitungannya
   - Tentukan status gizi

5. **Ranking Z-Score**
   - Lihat peringkat siswa berdasarkan Z-Score
   - Sorting otomatis (Bubble Sort)

### Untuk Orang Tua:
1. Lihat jurnal dan presensi anak (otomatis sesuai akun anak)
2. Cek status penjemputan hari ini (otomatis sesuai akun anak)
3. Pantau perkembangan tumbuh kembang anak (otomatis sesuai akun anak)
4. Ubah password mandiri

## Cara Menjalankan

```bash
py main.py
```

atau

```bash
python main.py
```

## Akun Default

**Guru:**
- Username: `guru`
- Password: `123`

**Orang Tua:**
- Username: `<NISN siswa>` (contoh dummy: `0012345678` / `0012345679`)
- Password default: `ortu123` (otomatis dibuat saat guru menambah siswa baru)

## Struktur File

```
eduparent-cli/
├── main.py                 # Program utama
├── storage.py              # Modul penyimpanan data
├── data_master.py          # Modul data siswa
├── fitur_harian.py         # Modul presensi, jurnal, penjemputan
├── fitur_evaluasi.py       # Modul tumbuh kembang
├── users.txt               # Data user (auto-generated)
├── siswa.txt               # Data siswa (auto-generated)
├── jurnal.txt              # Data jurnal harian (auto-generated)
├── penjemputan.txt         # Data penjemputan (auto-generated)
└── tumbuh_kembang.txt      # Data evaluasi (auto-generated)
```

## Format Data

### siswa.txt
```
nisn|nama|jenis_kelamin|usia_bulan|nama_ortu|penjemput_resmi
```

### jurnal.txt
```
nisn|tanggal|status_presensi|catatan_makan|aktivitas
```

### penjemputan.txt
```
nisn|tanggal|status_jemput|nama_penjemput|waktu_jemput
```

### tumbuh_kembang.txt
```
nisn|bulan_tahun|usia_tahun|tb|bb|lk|zscore_tb|status_gizi
```

## Algoritma yang Digunakan

1. **Linear Search** - Pencarian siswa berdasarkan NISN/Nama
2. **Bubble Sort** - Pengurutan ranking Z-Score
3. **Z-Score Calculation** - Perhitungan status gizi

## Catatan Penting

- File data akan dibuat otomatis saat pertama kali menjalankan program
- Data dummy siswa akan dibuat otomatis jika `siswa.txt` kosong
- Acuan Z-Score saat ini masih menggunakan contoh dari dokumen panduan
- Semua data disimpan dalam format text (.txt) dengan delimiter `|`

## Lisensi

Project ini dibuat untuk keperluan tugas kuliah LTIK.
Sistem Manajemen PAUD/TK Berbasis Python CLI - Tugas Daspro
