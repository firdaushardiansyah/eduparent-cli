# main.py
import os
from storage import simpan_data_txt, baca_data_txt, inisialisasi_file_dasar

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
        print("2. Input Presensi & Jurnal Harian")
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
            sub_pilihan = input("Pilih menu (a/b/c): ").strip().lower()
            if sub_pilihan == 'a':
                data_master.tampilkan_tabel_siswa()
            elif sub_pilihan == 'b':
                kata_kunci = input("Masukkan NISN/Nama Siswa: ").strip()
                siswa = data_master.cari_siswa(data_master.muat_siswa(), kata_kunci)
                if siswa:
                    print(f"\nData ditemukan:")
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
            else:
                print("[ERROR] Pilihan tidak valid. Silakan pilih 'a', 'b', atau 'c'.")
        elif pilihan == '2':
            fitur_harian.input_presensi_jurnal()
        elif pilihan == '3':
            fitur_harian.verifikasi_penjemputan()
        elif pilihan == '4':
            fitur_evaluasi.input_tumbuh_kembang()
        elif pilihan == '5':
            fitur_evaluasi.tampilkan_rangking_zscore()
        elif pilihan == '6':
            print("\n[INFO] Logout berhasil. Sampai jumpa!")
            break
        else:
            print("[ERROR] Pilihan tidak valid. Silakan pilih menu antara 1 hingga 6.")


def menu_orangtua(user_info):
    """
    Menampilkan menu untuk pengguna dengan peran orangtua.
    """
    while True:
        print("\n" +"="*45)
        print(f"   PANEL ORANGTUA - Selamat Datang, {user_info['nama']}!")
        print("="*45)
        print("1. Lihat Laporan Jurnal & Presensi Anak")
        print("2. Cek Status Penjemputan Anak Hari Ini")
        print("3. Lihat Perkembangan Tumbuh Kembang Anak")
        print("4. Logout / Keluar")
        print("="*45)

        pilihan = input("Pilih menu (1-4): ").strip()

        if pilihan == '1':
            fitur_harian.lihat_jurnal()
        elif pilihan == '2':
            fitur_harian.lihat_status_penjemputan()
        elif pilihan == '3':
            # Tampilkan data tumbuh kembang untuk orang tua
            siswa = fitur_harian.cari_siswa_input()
            if siswa:
                print(f"\n--- PERKEMBANGAN TUMBUH KEMBANG: {siswa['nama']} ---")
                data_evaluasi = fitur_evaluasi._baca_data_evaluasi()
                ada_data = False
                for evaluasi in data_evaluasi:
                    if evaluasi['nisn'] == siswa['nisn']:
                        print(f"Bulan: {evaluasi['bulan_tahun']} | TB: {evaluasi['tb']:.2f} cm | "
                              f"Z-Score: {evaluasi['zscore_tb']:.2f} | Status: {evaluasi['status_gizi']}")
                        ada_data = True
                if not ada_data:
                    print("[INFO] Belum ada data tumbuh kembang untuk anak Anda.")
        elif pilihan == '4':
            print("\n[INFO] Logout berhasil. Sampai jumpa!")
            break
        else:
            print("[ERROR] Pilihan tidak valid. Silakan pilih menu antara 1 hingga 4.")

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