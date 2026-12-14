#Felya Nashita Sam Pridita
# Fitur: presensi, jurnal harian (makan & aktivitas), verifikasi penjemputan, timestamp, serta tampilan baca-saja untuk Orang Tua.

import datetime
import os
import storage
import data_master

KOLOM_JURNAL = [
    'nisn',
    'tanggal',
    'status_presensi',
    'catatan_makan',
    'aktivitas',
]
KOLOM_JEMPUT = [
    'nisn',
    'tanggal',
    'status_jemput',
    'nama_penjemput',
    'waktu_jemput',
]

FILE_JURNAL = 'jurnal.txt'
FILE_JEMPUT = 'penjemputan.txt'

STATUS_BELUM = 'BELUM_DIJEMPUT'
STATUS_SUDAH = 'SUDAH_DIJEMPUT'

# Kode menu -> teks presensi
DAFTAR_PRESENSI = {'1': 'HADIR', '2': 'IZIN', '3': 'SAKIT', '4': 'ALPA'}


# ---------------------------------------------------------------------------
# FUNGSI BANTU
# ---------------------------------------------------------------------------
def waktu_sekarang():
    # Contoh hasil: '2026-11-11 08:30:15'
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def tanggal_hari_ini():
    return waktu_sekarang()[:10]


def bersihkan_teks(teks):
    return teks.strip()


def _input_catatan_opsional(label, default='Tidak diisi'):
    while True:
        nilai = bersihkan_teks(input(label))
        if '|' in nilai:
            print("Karakter '|' tidak boleh digunakan.")
            continue
        return nilai if nilai else default


def _daftar_penjemput_resmi(penjemput_resmi):
    if isinstance(penjemput_resmi, (list, tuple)):
        return [str(nama).strip() for nama in penjemput_resmi if str(nama).strip()]
    return [nama.strip() for nama in str(penjemput_resmi).split(',') if nama.strip()]


def input_wajib(label):
    # Input teks yang tidak boleh kosong; diulang sampai diisi.
    while True:
        nilai = bersihkan_teks(input(label))
        if nilai == '':
            print('Isian tidak boleh kosong.')
        elif '|' in nilai:
            print("Karakter '|' tidak boleh digunakan.")
        else:
            return nilai


def pilih_presensi():
    # Ulangi sampai pilihan valid (1-4).
    print('Presensi: 1.Hadir  2.Izin  3.Sakit  4.Alpa')
    while True:
        kode = input('Pilih: ').strip()
        if kode in DAFTAR_PRESENSI:
            return DAFTAR_PRESENSI[kode]
        print('Pilihan tidak valid, masukkan angka 1-4.')


def cari_siswa_input():
    # Minta NISN/Nama, kembalikan dict siswa atau None.
    kata_kunci = input('NISN/Nama siswa: ').strip()
    if kata_kunci == '' or '|' in kata_kunci:
        print('[ERROR] NISN/nama wajib diisi dan tidak boleh mengandung "|".')
        return None

    if not callable(getattr(data_master, 'muat_siswa', None)) or not callable(
        getattr(data_master, 'cari_siswa', None)
    ):
        print(
            '[ERROR] Fungsi pencarian siswa belum tersedia. '
            'data_master.py harus menyediakan muat_siswa() dan cari_siswa().'
        )
        return None

    siswa = data_master.cari_siswa(data_master.muat_siswa(), kata_kunci)
    if siswa is None:
        print('Siswa tidak ditemukan.')
        return None

    if not isinstance(siswa, dict) or any(
        siswa.get(kunci) is None or str(siswa.get(kunci)).strip() == ''
        for kunci in ('nisn', 'nama')
    ):
        print("[ERROR] Data siswa harus memiliki NISN dan nama yang valid.")
        return None
    return siswa


def _baca_data_txt(nama_file, kolom):
    data = []
    for nomor_baris, baris in enumerate(storage.baca_data_txt(nama_file), start=1):
        nilai = baris.split('|')
        if len(nilai) != len(kolom):
            print(
                f'[ERROR] Format baris {nomor_baris} pada {nama_file} '
                'tidak valid dan dilewati.'
            )
            continue
        data.append(dict(zip(kolom, nilai)))
    return data


def _format_baris(data, kolom):
    nilai = [str(data[kunci]) for kunci in kolom]
    if any('|' in item or '\n' in item or '\r' in item for item in nilai):
        raise ValueError("Nilai data tidak boleh mengandung '|'.")
    return '|'.join(nilai)


def _tulis_data_txt(nama_file, data, kolom):
    try:
        if os.path.exists(nama_file):
            with open(nama_file, 'r', encoding='utf-8') as file:
                for nomor_baris, baris in enumerate(file, start=1):
                    jumlah_kolom = len(baris.rstrip('\r\n').split('|'))
                    if baris.strip() and jumlah_kolom != len(kolom):
                        print(
                            f'[ERROR] Format baris {nomor_baris} pada {nama_file} '
                            'tidak valid; perubahan dibatalkan.'
                        )
                        return False

        isi_baru = [_format_baris(baris, kolom) for baris in data]
        with open(nama_file, 'w', encoding='utf-8') as file:
            for baris in isi_baru:
                file.write(baris + '\n')
        return True
    except (OSError, KeyError, ValueError) as error:
        print(f'[ERROR] Gagal memperbarui {nama_file}: {error}')
        return False


def _simpan_baris_baru(nama_file, data, kolom):
    try:
        baris = _format_baris(data, kolom)
    except (KeyError, ValueError) as error:
        print(f'[ERROR] Data tidak dapat disimpan: {error}')
        return False
    if not storage.simpan_data_txt(nama_file, baris):
        print(f'[ERROR] Gagal menyimpan data ke {nama_file}.')
        return False
    return True


def cari_jurnal_hari_ini(data, nisn):
    # LINEAR SEARCH: kembalikan indeks jurnal siswa pada hari ini, atau -1.
    hari_ini = tanggal_hari_ini()
    for i in range(len(data)):
        if data[i]['nisn'] == nisn and data[i]['tanggal'] == hari_ini:
            return i
    return -1


def sudah_hadir_hari_ini(nisn):
    # Boolean: apakah siswa tercatat HADIR pada hari ini?
    for j in _baca_data_txt(FILE_JURNAL, KOLOM_JURNAL):
        if j['nisn'] == nisn and j['tanggal'] == tanggal_hari_ini():
            if j['status_presensi'] == 'HADIR':
                return True
    return False


# ---------------------------------------------------------------------------
# PRESENSI & JURNAL HARIAN (GURU)
# ---------------------------------------------------------------------------
def menu_presensi_jurnal():
    siswa = cari_siswa_input()
    if siswa is None:
        return

    data = _baca_data_txt(FILE_JURNAL, KOLOM_JURNAL)
    indeks = cari_jurnal_hari_ini(data, siswa['nisn'])

    # Cegah data ganda: satu siswa satu jurnal per hari.
    if indeks != -1:
        print('Jurnal hari ini untuk', siswa['nama'], 'sudah ada:',
              data[indeks]['status_presensi'])
        jawab = input('Timpa dengan data baru? (y/t): ').strip().lower()
        if jawab != 'y':
            print('Dibatalkan, data lama dipertahankan.')
            return

    presensi = pilih_presensi()
    makan = 'Tidak diisi'
    aktivitas = 'Tidak diisi'
    if presensi == 'HADIR':
        makan = input_wajib('Menu makan   : ')
        aktivitas = input_wajib('Aktivitas    : ')
    elif presensi == 'IZIN':
        aktivitas = _input_catatan_opsional('Keterangan izin: ')
    elif presensi == 'SAKIT':
        aktivitas = _input_catatan_opsional('Catatan kondisi kesehatan: ')

    baris = {'tanggal': tanggal_hari_ini(), 'nisn': siswa['nisn'],
             'status_presensi': presensi, 'catatan_makan': makan,
             'aktivitas': aktivitas}

    if indeks != -1:
        data[indeks] = baris
        berhasil = _tulis_data_txt(FILE_JURNAL, data, KOLOM_JURNAL)
    else:
        berhasil = _simpan_baris_baru(FILE_JURNAL, baris, KOLOM_JURNAL)
    if not berhasil:
        return
    print('Jurnal tersimpan untuk', siswa['nama'], '(' + presensi + ')')


def input_presensi_jurnal():
    menu_presensi_jurnal()


# ---------------------------------------------------------------------------
# VERIFIKASI PENJEMPUTAN (GURU)
# ---------------------------------------------------------------------------
def menu_penjemputan():
    siswa = cari_siswa_input()
    if siswa is None:
        return

    penjemput_resmi = siswa.get('penjemput_resmi')
    if (
        penjemput_resmi is None
        or penjemput_resmi == ''
        or siswa.get('nama_ortu') is None
        or str(siswa.get('nama_ortu')).strip() == ''
    ):
        print(
            "[ERROR] Data siswa harus memiliki 'penjemput_resmi' "
            "dan 'nama_ortu' untuk verifikasi penjemputan."
        )
        return

    # Anak yang tidak hadir hari ini tidak perlu dijemput.
    if not sudah_hadir_hari_ini(siswa['nisn']):
        print('Siswa belum tercatat HADIR hari ini. Isi presensi terlebih dahulu.')
        return

    data = _baca_data_txt(FILE_JEMPUT, KOLOM_JEMPUT)
    indeks = -1
    for i in range(len(data)):
        if (
            data[i]['nisn'] == siswa['nisn']
            and data[i]['tanggal'] == tanggal_hari_ini()
        ):
            indeks = i
            break

    if indeks != -1 and data[indeks]['status_jemput'] == STATUS_SUDAH:
        baris = data[indeks]
        print(
            'Anak sudah dijemput oleh', baris['nama_penjemput'],
            'pada', baris['tanggal'], baris['waktu_jemput']
        )
        return

    penjemput = input_wajib('Nama penjemput: ')
    nama_resmi = _daftar_penjemput_resmi(penjemput_resmi)
    penjemput_cocok = False
    for nama in nama_resmi:
        if penjemput.strip().lower() == nama.lower():
            penjemput_cocok = True
            break

    if not penjemput_cocok:
        print('\n[PERINGATAN KEAMANAN] Penjemput tidak terdaftar / tidak sah!')
        print(f"Nama '{penjemput}' tidak termasuk dalam daftar penjemput resmi.")
        print('Daftar penjemput resmi:', ', '.join(nama_resmi))
        print(f'Verifikasi DITOLAK! Status penjemputan tetap: {STATUS_BELUM}')

        baris_belum = {
            'nisn': siswa['nisn'],
            'tanggal': tanggal_hari_ini(),
            'status_jemput': STATUS_BELUM,
            'nama_penjemput': '-',
            'waktu_jemput': '-',
        }
        if indeks == -1:
            _simpan_baris_baru(FILE_JEMPUT, baris_belum, KOLOM_JEMPUT)
        else:
            data[indeks] = baris_belum
            _tulis_data_txt(FILE_JEMPUT, data, KOLOM_JEMPUT)
        return

    waktu_jemput = waktu_sekarang()[11:16]
    baris = {
        'nisn': siswa['nisn'],
        'tanggal': tanggal_hari_ini(),
        'status_jemput': STATUS_SUDAH,
        'nama_penjemput': penjemput,
        'waktu_jemput': waktu_jemput,
    }
    if indeks == -1:
        berhasil = _simpan_baris_baru(FILE_JEMPUT, baris, KOLOM_JEMPUT)
    else:
        data[indeks] = baris
        berhasil = _tulis_data_txt(FILE_JEMPUT, data, KOLOM_JEMPUT)
    if not berhasil:
        return

    print('Status diperbarui:', STATUS_SUDAH)
    print(
        '[NOTIFIKASI untuk', siswa['nama_ortu'] + ']',
        siswa['nama'], 'telah dijemput oleh', penjemput,
        'pukul', waktu_jemput
    )


def verifikasi_penjemputan():
    menu_penjemputan()


def lihat_rekap_jurnal():
    # Menampilkan rekap seluruh jurnal harian siswa untuk Guru
    data = _baca_data_txt(FILE_JURNAL, KOLOM_JURNAL)
    if not data:
        print('[INFO] Belum ada data jurnal harian.')
        return

    nama_by_nisn = {s['nisn']: s['nama'] for s in data_master.muat_siswa()}
    print('\n--- REKAP JURNAL HARIAN SISWA ---')
    print('-' * 75)
    for j in data:
        nama = nama_by_nisn.get(j['nisn'], '(Siswa dihapus)')
        print(
            f"{j['tanggal']} | {j['nisn']} | {nama} | {j['status_presensi']} | "
            f"Makan: {j['catatan_makan']} | Catatan/Aktivitas: {j['aktivitas']}"
        )
    print('-' * 75)
    print('Total catatan:', len(data))


# ---------------------------------------------------------------------------
# TAMPILAN UNTUK ORANG TUA (BACA-SAJA)
# ---------------------------------------------------------------------------
def _cari_siswa_by_nisn(nisn):
    nisn_bersih = str(nisn).strip()
    if not nisn_bersih:
        print('[ERROR] NISN siswa tidak valid.')
        return None
    siswa = data_master.cari_siswa_by_nisn(nisn_bersih)
    if siswa is None:
        print(f'[INFO] Data siswa dengan NISN {nisn_bersih} tidak ditemukan.')
        return None
    return siswa


def lihat_jurnal(nisn):
    siswa = _cari_siswa_by_nisn(nisn)
    if siswa is None:
        return

    # Hitung rekap presensi sekaligus menampilkan jurnal.
    rekap = {'HADIR': 0, 'IZIN': 0, 'SAKIT': 0, 'ALPA': 0}
    ada = False
    print('\nJurnal harian:', siswa['nama'])
    print('-' * 60)
    for j in _baca_data_txt(FILE_JURNAL, KOLOM_JURNAL):
        if j['nisn'] == siswa['nisn']:
            print(
                j['tanggal'], '|', j['status_presensi'],
                '| Makan:', j['catatan_makan'], '| Aktivitas:', j['aktivitas']
            )
            if j['status_presensi'] in rekap:
                rekap[j['status_presensi']] += 1
            ada = True

    if not ada:
        print('Belum ada jurnal.')
        return
    print('-' * 60)
    print('Rekap kehadiran -> Hadir:', rekap['HADIR'], '| Izin:', rekap['IZIN'],
          '| Sakit:', rekap['SAKIT'], '| Alpa:', rekap['ALPA'])


def lihat_status_penjemputan(nisn):
    siswa = _cari_siswa_by_nisn(nisn)
    if siswa is None:
        return

    for d in _baca_data_txt(FILE_JEMPUT, KOLOM_JEMPUT):
        if (
            d['nisn'] == siswa['nisn']
            and d['tanggal'] == tanggal_hari_ini()
        ):
            if d['status_jemput'] == STATUS_SUDAH:
                nama_resmi = [
                    nama.lower()
                    for nama in _daftar_penjemput_resmi(siswa.get('penjemput_resmi', ''))
                ]
                if d['nama_penjemput'].strip().lower() not in nama_resmi:
                    print(
                        f"[PERINGATAN KEAMANAN] Penjemput '{d['nama_penjemput']}' "
                        f"tidak sesuai daftar resmi! Waktu kejadian: {d['tanggal']} {d['waktu_jemput']}"
                    )
            print(
                'Status:', d['status_jemput'],
                '| Penjemput:', d['nama_penjemput'],
                '| Waktu:', d['waktu_jemput']
            )
            return
    print('Data penjemputan hari ini belum ada.')