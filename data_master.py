# data_master.py
import os
import storage

FILE_SISWA = 'siswa.txt'
FILE_USERS = 'users.txt'
PASSWORD_DEFAULT_ORTU = 'ortu123'
ROLE_ORTU = 'orang_tua'

def muat_siswa():
    # Jika file belum ada sama sekali, inisialisasi file dasar terlebih dahulu
    if not os.path.exists(FILE_SISWA):
        storage.inisialisasi_file_dasar()

    # Membaca baris teks dari file menggunakan storage
    baris_teks = storage.baca_data_txt(FILE_SISWA)
    daftar = []
    
    for baris in baris_teks:
        # Format teks: nisn|nama|jenis_kelamin|usia_bulan|nama_ortu|penjemput_resmi
        data_kolom = baris.split('|')
        if len(data_kolom) == 6:
            siswa = {
                'nisn': data_kolom[0],
                'nama': data_kolom[1],
                'jenis_kelamin': data_kolom[2],
                'usia_bulan': data_kolom[3],
                'nama_ortu': data_kolom[4],
                'penjemput_resmi': data_kolom[5]
            }
            daftar.append(siswa)
        
    return daftar

def _simpan_semua_siswa(daftar):
    try:
        with open(FILE_SISWA, 'w', encoding='utf-8') as f:
            for s in daftar:
                baris = f"{s['nisn']}|{s['nama']}|{s['jenis_kelamin']}|{s['usia_bulan']}|{s['nama_ortu']}|{s['penjemput_resmi']}"
                f.write(baris + '\n')
        return True
    except OSError as e:
        print(f"[ERROR Storage] Gagal menyimpan ke {FILE_SISWA}: {e}")
        return False

def cari_siswa_by_nisn(nisn):
    # Mencari satu siswa berdasarkan NISN persis
    target = str(nisn).strip()
    if not target:
        return None
    daftar = muat_siswa()
    for s in daftar:
        if s['nisn'] == target:
            return s
    return None

def cari_siswa(daftar, kata_kunci):
    # Menggunakan Linear Search: prioritaskan NISN persis, lalu kecocokan nama parsial (case-insensitive)
    kata = kata_kunci.strip().lower()
    if not kata:
        return None
    for s in daftar:
        if s['nisn'] == kata_kunci.strip():
            return s
    for s in daftar:
        if kata in s['nama'].lower():
            return s
    return None

def cari_semua_siswa(daftar, kata_kunci):
    # Mengembalikan semua siswa yang cocok substring NISN atau nama (case-insensitive)
    kata = kata_kunci.strip().lower()
    if not kata:
        return []
    hasil = []
    
    # Baca langsung dari siswa.txt untuk partial match
    baris_teks = storage.baca_data_txt(FILE_SISWA)
    for baris in baris_teks:
        parts = baris.split('|')
        if len(parts) == 6:
            # Pencocokan substring pada NISN (parts[0]) atau Nama (parts[1])
            if kata in parts[0].lower() or kata in parts[1].lower():
                siswa = {
                    'nisn': parts[0],
                    'nama': parts[1],
                    'jenis_kelamin': parts[2],
                    'usia_bulan': parts[3],
                    'nama_ortu': parts[4],
                    'penjemput_resmi': parts[5]
                }
                hasil.append(siswa)
    return hasil

def tampilkan_tabel_siswa():
    # Menampilkan data siswa dalam bentuk tabel rapi di terminal
    daftar = muat_siswa()
    if len(daftar) == 0:
        print("[INFO] Data siswa masih kosong.")
        return

    garis = '+' + '-' * 12 + '+' + '-' * 20 + '+' + '-' * 4 + '+' + '-' * 9 + '+' + '-' * 18 + '+' + '-' * 25 + '+'
    print(garis)
    print(f"|{'NISN':<12}|{'Nama':<20}|{'JK':<4}|{'Usia(bln)':<9}|{'Nama Ortu':<18}|{'Penjemput Resmi':<25}|")
    print(garis)
    for s in daftar:
        print(f"|{s['nisn']:<12}|{s['nama']:<20}|{s['jenis_kelamin']:<4}|{s['usia_bulan']:<9}|{s['nama_ortu']:<18}|{s['penjemput_resmi']:<25}|")
    print(garis)
    print('Total siswa:', len(daftar))

def _input_teks_valid(label, default=None):
    while True:
        nilai = input(label).strip()
        if nilai == '' and default is not None:
            return default
        if nilai == '':
            print('[ERROR] Isian tidak boleh kosong.')
        elif '|' in nilai:
            print("[ERROR] Karakter '|' tidak boleh digunakan.")
        else:
            return nilai

def _input_jk_valid(label, default=None):
    while True:
        jk = input(label).strip().upper()
        if jk == '' and default is not None:
            return default
        if jk in ('L', 'P'):
            return jk
        print("[ERROR] Jenis kelamin harus 'L' atau 'P'.")

def _input_usia_valid(label, default=None):
    while True:
        usia = input(label).strip()
        if usia == '' and default is not None:
            return default
        if usia.isdecimal() and 1 <= int(usia) <= 84:
            return usia
        print("[ERROR] Usia harus berupa angka antara 1 hingga 84 bulan.")

def _username_sudah_ada(username):
    # Mengecek apakah username sudah terdaftar di file users.txt
    if not os.path.exists(FILE_USERS):
        return False
    daftar_users = storage.baca_data_txt(FILE_USERS)
    for baris in daftar_users:
        bagian = baris.split('|')
        if len(bagian) >= 1 and bagian[0].strip() == username:
            return True
    return False

def tambah_siswa():
    # Menambahkan data siswa baru ke file txt dan membuat akun orang tua otomatis
    daftar = muat_siswa()
    while True:
        nisn = input('NISN            : ').strip()
        if not nisn.isdecimal():
            print('[ERROR] NISN harus berupa angka dan tidak boleh kosong.')
            continue
        duplikat_siswa = False
        for s in daftar:
            if s['nisn'] == nisn:
                duplikat_siswa = True
                break
        if duplikat_siswa:
            print('[ERROR] NISN sudah terdaftar pada data siswa!')
            return
        if _username_sudah_ada(nisn):
            print('[ERROR] Username (NISN) sudah terdaftar pada data pengguna!')
            return
        break

    nama = _input_teks_valid('Nama            : ')
    jk = _input_jk_valid('Jenis kelamin (L/P): ')
    usia = _input_usia_valid('Usia (bulan)    : ')
    ortu = _input_teks_valid('Nama orang tua  : ')
    penjemput = _input_teks_valid('Penjemput resmi : ')
    
    # Gabungkan data dengan pemisah '|' sesuai format storage txt
    baris_baru = f"{nisn}|{nama}|{jk}|{usia}|{ortu}|{penjemput}"
    
    sukses = storage.simpan_data_txt(FILE_SISWA, baris_baru)
    if sukses:
        print('Siswa berhasil ditambahkan.')
        baris_akun = f"{nisn}|{PASSWORD_DEFAULT_ORTU}|{ROLE_ORTU}|{ortu}"
        if storage.simpan_data_txt(FILE_USERS, baris_akun):
            print('\n--- AKUN ORANG TUA OTOMATIS DIBUAT ---')
            print(f'Nama Orang Tua   : {ortu}')
            print(f'Username (NISN)  : {nisn}')
            print(f'Password Default : {PASSWORD_DEFAULT_ORTU}')
            print('--------------------------------------')
        else:
            print('[ERROR] Data siswa tersimpan, tetapi gagal membuat akun orang tua.')
    else:
        print('Gagal menyimpan siswa.')

def edit_siswa():
    # Memperbarui data siswa berdasarkan NISN tanpa menduplikasi baris
    daftar = muat_siswa()
    nisn = input('Masukkan NISN siswa yang akan diubah: ').strip()
    target = None
    for s in daftar:
        if s['nisn'] == nisn:
            target = s
            break
    if target is None:
        print('[INFO] Siswa dengan NISN tersebut tidak ditemukan.')
        return

    print(f"Mengubah data: {target['nama']} (Tekan Enter jika tidak ingin mengubah)")
    target['nama'] = _input_teks_valid(f"Nama [{target['nama']}]: ", target['nama'])
    target['jenis_kelamin'] = _input_jk_valid(f"Jenis kelamin (L/P) [{target['jenis_kelamin']}]: ", target['jenis_kelamin'])
    target['usia_bulan'] = _input_usia_valid(f"Usia (bulan) [{target['usia_bulan']}]: ", target['usia_bulan'])
    target['nama_ortu'] = _input_teks_valid(f"Nama orang tua [{target['nama_ortu']}]: ", target['nama_ortu'])
    target['penjemput_resmi'] = _input_teks_valid(f"Penjemput resmi [{target['penjemput_resmi']}]: ", target['penjemput_resmi'])

    if _simpan_semua_siswa(daftar):
        print('Data siswa berhasil diperbarui.')
    else:
        print('Gagal memperbarui data siswa.')

def _hapus_akun_ortu_by_nisn(nisn):
    # Menghapus baris akun orang tua dengan username == nisn dari users.txt (mode 'w')
    if not os.path.exists(FILE_USERS):
        return False, True

    daftar_users = storage.baca_data_txt(FILE_USERS)
    users_baru = []
    akun_ditemukan = False
    for baris in daftar_users:
        bagian = baris.split('|')
        if (
            len(bagian) >= 3
            and bagian[0].strip() == nisn
            and bagian[2].strip() == ROLE_ORTU
        ):
            akun_ditemukan = True
        else:
            users_baru.append(baris)

    if not akun_ditemukan:
        return False, True

    berhasil = storage.simpan_semua_data_txt(FILE_USERS, users_baru)
    return True, berhasil

def hapus_siswa():
    # Menghapus data siswa berdasarkan NISN beserta akun login orang tua terkait
    daftar = muat_siswa()
    nisn = input('Masukkan NISN siswa yang akan dihapus: ').strip()
    indeks = -1
    for i, s in enumerate(daftar):
        if s['nisn'] == nisn:
            indeks = i
            break
    if indeks == -1:
        print('[INFO] Siswa dengan NISN tersebut tidak ditemukan.')
        return

    konfirmasi = input(
        f"Hapus siswa '{daftar[indeks]['nama']}' ({nisn}) beserta akun orang tuanya? (y/t): "
    ).strip().lower()
    if konfirmasi != 'y':
        print('Penghapusan dibatalkan.')
        return

    daftar.pop(indeks)
    if _simpan_semua_siswa(daftar):
        print('Data siswa berhasil dihapus.')
        ada_akun, sukses_akun = _hapus_akun_ortu_by_nisn(nisn)
        if ada_akun and sukses_akun:
            print(f"Akun login orang tua (username: {nisn}) berhasil ikut dihapus dari {FILE_USERS}.")
        elif ada_akun and not sukses_akun:
            print(f"[ERROR] Data siswa terhapus, tetapi gagal menghapus akun orang tua ({nisn}).")
        else:
            print(f"[INFO] Tidak ada akun orang tua dengan username '{nisn}' di {FILE_USERS}.")
    else:
        print('Gagal menghapus data siswa.')

def menu_data_master():
    # Menu interaktif berbasis teks
    while True:
        print('\n--- DATA MASTER ---')
        print('1. Lihat semua siswa')
        print('2. Cari siswa (NISN/Nama)')
        print('3. Tambah siswa')
        print('4. Edit siswa')
        print('5. Hapus siswa')
        print('0. Kembali')
        p = input('Pilih: ').strip()
        if p == '1':
            tampilkan_tabel_siswa()
        elif p == '2':
            hasil = cari_semua_siswa(muat_siswa(), input('Kata kunci: '))
            print(hasil if hasil else 'Siswa tidak ditemukan.')
        elif p == '3':
            tambah_siswa()
        elif p == '4':
            edit_siswa()
        elif p == '5':
            hapus_siswa()
        elif p == '0':
            print('Keluar dari menu Data Master.')
            break
        else:
            print('Pilihan tidak valid. Silakan pilih 0-5.')

if __name__ == '__main__':
    print(">>> Membuka Menu Data Master...")
    menu_data_master()