# main.py
import os
from storage import (
    simpan_data_txt,
    baca_data_txt,
    simpan_semua_data_txt,
    inisialisasi_file_dasar,
)

# Import modul-modul yang diperlukan
import data_master
import fitur_harian
import fitur_evaluasi

def autentikasi_login():
    """
    Fungsi untuk memvalidasi kredensial login penggunna dari file usenrs.txt.
    """
    print("\n===========================================")
    print("      AUTENTIKASI MASUK - EDUPARENT        ")
    print("===========================================")
    username_input = input("Masukkan Username : ").strip()
    password_input = input("Masukkan Password : ").strip()

    data_users = baca_data_txt("users.txt")

    for line in data_users:
        parts = line.split('|')
        if len(parts) >= 4:
            username, password, role, nama_lengkap = parts[0], parts[1], parts[2], parts[3]
            if username_input == username and password_input == password:
                return {"username": username, "role": role, "nama": nama_lengkap}
    print("\n[ERROR] Username atau password salah.")
    return None

def menu_guru(user_info):
    """
    Menampilkan menu untuk pengguna dengan peran guru.
    """
    while True:
        print("\n" +"="*45)
        print(f"   PANEL GURU - Selamat Datang, {user_info['nama']}!")
        print("="*45)
        print("1. Lihat & Cari Data Master Siswa")
        print("2. Presensi & Jurnal Harian")
        print("3. Verifikasi Status Penjemputan Anak")
        print("4. Input Evaluasi Tumbuh Kembang (TB/BB)")
        print("5. Lihat Urutan/Ranking Z-Score Siswa")
        print("6. Logout / Keluar")
        print("="*45)

        pilihan = input("Pilih menu (1-6): ").strip()

        if pilihan == '1':
            print("\n--- MENU DATA MASTER SISWA ---")
            print("a. Tampilkan Semua Siswa")
            print("b. Cari Siswa Berdasarkan NISN/Nama")
            print("c. Tambah Siswa Baru")
            print("d. Edit / Ubah Data Siswa")
            print("e. Hapus Data Siswa")
            sub_pilihan = input("Pilih menu (a/b/c/d/e): ").strip().lower()
            if sub_pilihan == 'a':
                data_master.tampilkan_tabel_siswa()
            elif sub_pilihan == 'b':
                kata_kunci = input("Masukkan NISN/Nama Siswa: ").strip()
                if not kata_kunci:
                    print("[ERROR] Kata kunci pencarian tidak boleh kosong.")
                else:
                    hasil = data_master.cari_semua_siswa(data_master.muat_siswa(), kata_kunci)
                    if hasil:
                        print(f"\nDitemukan {len(hasil)} data:")
                        for siswa in hasil:
                            print("-" * 35)
                            print(f"NISN           : {siswa['nisn']}")
                            print(f"Nama           : {siswa['nama']}")
                            print(f"Jenis Kelamin  : {siswa['jenis_kelamin']}")
                            print(f"Usia (bulan)   : {siswa['usia_bulan']}")
                            print(f"Nama Orang Tua : {siswa['nama_ortu']}")
                            print(f"Penjemput Resmi: {siswa['penjemput_resmi']}")
                    else:
                        print("[INFO] Siswa tidak ditemukan.")
            elif sub_pilihan == 'c':
                data_master.tambah_siswa()
            elif sub_pilihan == 'd':
                data_master.edit_siswa()
            elif sub_pilihan == 'e':
                data_master.hapus_siswa()
            else:
                print("[ERROR] Pilihan tidak valid. Silakan pilih 'a'-'e'.")
        elif pilihan == '2':
            print("\n--- MENU PRESENSI & JURNAL HARIAN ---")
            print("a. Input Presensi & Jurnal Harian")
            print("b. Lihat Rekap Jurnal Harian")
            sub_jurnal = input("Pilih menu (a/b): ").strip().lower()
            if sub_jurnal == 'a':
                fitur_harian.input_presensi_jurnal()
            elif sub_jurnal == 'b':
                fitur_harian.lihat_rekap_jurnal()
            else:
                print("[ERROR] Pilihan tidak valid. Silakan pilih 'a' atau 'b'.")
        elif pilihan == '3':
            fitur_harian.verifikasi_penjemputan()
        elif pilihan == '4':
            fitur_evaluasi.input_tumbuh_kembang()
        elif pilihan == '5':
            print("\n--- MENU EVALUASI ---")
            print("a. Tampilkan Semua Rangking Z-Score")
            print("b. Hanya tampilkan Z-Score rendah")
            sub_evaluasi = input("Pilih menu (a/b): ").strip().lower()
            if sub_evaluasi == 'a':
                fitur_evaluasi.tampilkan_rangking_zscore()
            elif sub_evaluasi == 'b':
                fitur_evaluasi.tampilkan_zscore_rendah()
            else:
                print("[ERROR] Pilihan tidak valid. Silakan pilih 'a' atau 'b'.")
        elif pilihan == '6':
            print("\n[INFO] Logout berhasil. Sampai jumpa!")
            break
        else:
            print("[ERROR] Pilihan tidak valid. Silakan pilih menu antara 1 hingga 6.")


def ubah_password(username):
    """
    Mengubah password pengguna yang sedang login dengan memperbarui baris pada users.txt.
    """
    print("\n--- UBAH PASSWORD ---")
    password_lama = input("Masukkan Password Lama : ").strip()
    password_baru = input("Masukkan Password Baru : ").strip()

    if not password_baru:
        print("[ERROR] Password baru tidak boleh kosong.")
        return
    if '|' in password_baru:
        print("[ERROR] Password baru tidak boleh mengandung karakter '|'.")
        return

    daftar_baris = baca_data_txt("users.txt")
    ditemukan = False
    for i in range(len(daftar_baris)):
        parts = daftar_baris[i].split('|')
        if len(parts) >= 4 and parts[0] == username:
            ditemukan = True
            if parts[1] != password_lama:
                print("[ERROR] Password lama salah. Password gagal diubah.")
                return
            parts[1] = password_baru
            daftar_baris[i] = f"{parts[0]}|{parts[1]}|{parts[2]}|{parts[3]}"
            break

    if not ditemukan:
        print("[ERROR] Data akun tidak ditemukan.")
        return

    if simpan_semua_data_txt("users.txt", daftar_baris):
        print("[INFO] Password berhasil diubah! Silakan gunakan password baru saat login berikutnya.")
    else:
        print("[ERROR] Gagal menyimpan password baru.")


def menu_orangtua(user_info):
    """
    Menampilkan menu untuk pengguna dengan peran orangtua.
    """
    nisn_anak = user_info['username']
    data_anak = data_master.cari_siswa_by_nisn(nisn_anak)
    nama_anak = data_anak['nama'] if data_anak else f"NISN {nisn_anak}"

    while True:
        print("\n" + "=" * 45)
        print(f"   PANEL ORANGTUA - Selamat Datang, {user_info['nama']}!")
        print(f"   Anak Terhubung: {nama_anak} (NISN: {nisn_anak})")
        print("=" * 45)
        print("1. Lihat Laporan Jurnal & Presensi Anak")
        print("2. Cek Status Penjemputan Anak Hari Ini")
        print("3. Lihat Perkembangan Tumbuh Kembang Anak")
        print("4. Ubah Password")
        print("5. Logout / Keluar")
        print("=" * 45)

        pilihan = input("Pilih menu (1-5): ").strip()

        if pilihan == '1':
            fitur_harian.lihat_jurnal(nisn_anak)
        elif pilihan == '2':
            fitur_harian.lihat_status_penjemputan(nisn_anak)
        elif pilihan == '3':
            fitur_evaluasi.tampilkan_tumbuh_kembang_anak(nisn_anak)
        elif pilihan == '4':
            ubah_password(user_info['username'])
        elif pilihan == '5':
            print("\n[INFO] Logout berhasil. Sampai jumpa!")
            break
        else:
            print("[ERROR] Pilihan tidak valid. Silakan pilih menu antara 1 hingga 5.")

def main():
    """
    Fungsi utama untuk menjalankan program EduParent.
    """
    inisialisasi_file_dasar()  # Pastikan file dasar tersedia sebelum login

    while True:
        print("\n" +"="*45)
        print("      SELAMAT DATANG DI EDUPARENT       ")
        print("="*45)
        print("1. Login Sistem")
        print("2. Keluar Sistem")
        print("="*45)

        opsi_awal = input("Pilih opsi (1-2): ").strip()

        if opsi_awal == '1':
            user_login = autentikasi_login()
            if user_login:
                print(f"\n[INFO] Login berhasil sebagai {user_login['role'].upper()}. Selamat datang, {user_login['nama']}!")
                if user_login['role'] == 'guru':
                    menu_guru(user_login)
                elif user_login['role'] == 'orang_tua':
                    menu_orangtua(user_login)
                else:
                    print("[ERROR] Username atau Password salah! Silakan coba lagi.")
        elif opsi_awal == '2':
            print("\n[INFO] Terima kasih telah menggunakan EduParent. Sampai jumpa!")
            break
        else:
            print("[ERROR] Pilihan tidak valid. Silakan pilih opsi 1 atau 2.")
if __name__ == "__main__":
    main()