import math
from datetime import datetime

import data_master
import storage

# Fungsi dan variabel untuk fitur evaluasi tumbuh kembang
FILE_EVALUASI = "tumbuh_kembang.txt"  #file storage text data evaluasi tumbuh kembang
HEADER_EVALUASI = [
    "nisn",
    "bulan_tahun",
    "usia_tahun",
    "tb",
    "bb",
    "lk",
    "zscore_tb",
    "status_gizi",
]

# Acuan Median (cm) dan Simpangan Baku / SD (cm) TB/U berdasarkan jenis kelamin dan usia (tahun)
ACUAN_TB = {
    ("P", 1): (74.0, 2.7),
    ("L", 1): (75.7, 2.6),
    ("P", 2): (85.7, 3.3),
    ("L", 2): (87.1, 3.2),
    ("P", 3): (95.1, 3.8),
    ("L", 3): (96.1, 3.7),
    ("P", 4): (100.3, 4.1),
    ("L", 4): (102.3, 4.2),
    ("P", 5): (109.4, 4.7),
    ("L", 5): (110.0, 4.6),
    ("P", 6): (115.1, 5.0),
    ("L", 6): (116.0, 4.9),
}

# fungsi menghitung Z-Score TB/U
def hitung_zscore_tb(tb, jenis_kelamin, usia_tahun):
    """
    Menghitung Z-Score TB/U dari acuan median dan simpangan baku berdasarkan usia (tahun).
    Mengembalikan None jika kelompok usia/jenis kelamin belum memiliki acuan.
    """
    kunci = (str(jenis_kelamin).strip().upper(), usia_tahun)
    if kunci not in ACUAN_TB:
        return None

    median, simpangan_baku = ACUAN_TB[kunci]
    return (tb - median) / simpangan_baku

# fungsi menentukan status gizi berdasarkan Z-Score TB/U
def tentukan_status_gizi(zscore_tb):
    if zscore_tb < -3:
        return "Sangat pendek"
    elif zscore_tb < -2:
        return "Pendek"
    elif zscore_tb <= 3:
        return "Normal"
    return "Tinggi"

#pencarian data siswa dari NISN
def _cari_siswa(nisn):
    if callable(getattr(data_master, "cari_siswa_by_nisn", None)):
        return True, data_master.cari_siswa_by_nisn(nisn)

    if callable(getattr(data_master, "muat_siswa", None)) and callable(
        getattr(data_master, "cari_siswa", None)
    ):
        daftar_siswa = data_master.muat_siswa()
        return True, data_master.cari_siswa(daftar_siswa, nisn)

    print(
        "[ERROR] Fungsi pencarian siswa belum tersedia. "
        "data_master.py harus menyediakan cari_siswa_by_nisn(nisn) "
        "atau muat_siswa() dan cari_siswa(daftar, kata_kunci)."
    )
    return False, None

#fungsi input ukuran (TB, BB, LK) dengan validasi
def _input_ukuran(label):
    nilai_teks = input(label).strip()
    try:
        nilai = float(nilai_teks)
    except ValueError:
        print("[ERROR] Input harus berupa angka.")
        return None

    if not math.isfinite(nilai) or nilai <= 0:
        print("[ERROR] Nilai ukuran harus berupa angka lebih besar dari 0.")
        return None
    return nilai

#utk input bulan & tahun pengukuran, default bulan sekarang jika tidak diisi
def _input_bulan_tahun():
    bulan_sekarang = datetime.now().strftime("%Y-%m")
    while True:
        bulan_tahun = input(
            f"Bulan pengukuran (YYYY-MM) [{bulan_sekarang}]: "
        ).strip()
        if bulan_tahun == "":
            return bulan_sekarang   #otomatis menggunakan bulan sekarang jika tidak diisi

        if _bulan_tahun_valid(bulan_tahun):
            return bulan_tahun

        print("[ERROR] Format bulan tidak valid. Gunakan format YYYY-MM.")

#fungsi validasi format bulan_tahun
def _bulan_tahun_valid(bulan_tahun):
    bagian = bulan_tahun.split("-")
    return (
        len(bagian) == 2
        and len(bagian[0]) == 4
        and bagian[0].isdecimal()
        and len(bagian[1]) == 2
        and bagian[1].isdecimal()
        and 1 <= int(bagian[1]) <= 12
        and int(bagian[0]) > 0
    )

# fungsi input usia dalam tahun (opsional default dari konversi data master)
def _input_usia_tahun(default_tahun=None):
    while True:
        if default_tahun is not None:
            nilai_teks = input(f"Usia anak (tahun) [{default_tahun}]: ").strip()
            if nilai_teks == "":
                return default_tahun
        else:
            nilai_teks = input("Usia anak (tahun): ").strip()

        if nilai_teks.isdecimal() and int(nilai_teks) > 0:
            return int(nilai_teks)
        print("[ERROR] Usia harus berupa bilangan bulat positif dalam tahun.")


def _tampilkan_rincian_perhitungan(
    nama_siswa, jenis_kelamin, usia_tahun, tb, bb, lk, zscore_tb, status_gizi
):
    """
    Menampilkan komponen dan langkah perhitungan Z-Score TB/U secara transparan.
    """
    jk = str(jenis_kelamin).strip().upper()
    print(f"  Siswa / JK         : {nama_siswa} ({jk})")
    if usia_tahun is not None:
        print(f"  Usia Evaluasi      : {usia_tahun} tahun")
    else:
        print("  Usia Evaluasi      : Tidak tercatat")
    print(f"  Input Pengukuran   : TB = {tb:.2f} cm | BB = {bb:.2f} kg | LK = {lk:.2f} cm")

    kunci = (jk, usia_tahun)
    if usia_tahun is not None and kunci in ACUAN_TB:
        median, sd = ACUAN_TB[kunci]
        selisih = tb - median
        tanda = "+" if selisih >= 0 else ""
        print(
            f"  Acuan Standar TB/U : Median = {median:.2f} cm | "
            f"Simpangan Baku (SD) = {sd:.2f} cm"
        )
        print(f"  Selisih (TB - Med) : {tb:.2f} - {median:.2f} = {tanda}{selisih:.2f} cm")
        print(
            f"  Rumus Z-Score TB/U : (TB - Median) / SD = "
            f"({tb:.2f} - {median:.2f}) / {sd:.2f} = {zscore_tb:.2f}"
        )
    else:
        print(f"  Z-Score TB/U       : {zscore_tb:.2f}")
    print(
        f"  Kesimpulan Status  : {status_gizi} "
        "(Normal jika -2.00 <= Z-Score <= 3.00)"
    )


#fungsi utk membaca data evaluasi dari file tumbuh_kembang.txt
def input_tumbuh_kembang():
    print("\n--- INPUT EVALUASI TUMBUH KEMBANG ---")
    nisn = input("Masukkan NISN siswa: ").strip()
    if nisn == "" or "|" in nisn:
        print("[ERROR] NISN wajib diisi dan tidak boleh mengandung karakter '|'.")
        return

    pencarian_tersedia, siswa = _cari_siswa(nisn)
    if not pencarian_tersedia:
        return
    if siswa is None:
        print("[INFO] Siswa dengan NISN tersebut tidak ditemukan.")
        return

    if "jenis_kelamin" not in siswa:
        print(
            "[ERROR] Data siswa harus memiliki kunci 'jenis_kelamin' "
            "untuk menghitung Z-Score."
        )
        return

    jenis_kelamin = str(siswa["jenis_kelamin"]).strip().upper()
    if jenis_kelamin not in ("L", "P"):
        print("[ERROR] Jenis kelamin pada data master tidak valid.")
        return

    default_tahun = None
    usia_master_teks = str(siswa.get("usia_bulan", "")).strip()
    if usia_master_teks.isdecimal() and int(usia_master_teks) > 0:
        default_tahun = round(int(usia_master_teks) / 12)
        if default_tahun < 1:
            default_tahun = 1

    usia_tahun = _input_usia_tahun(default_tahun)

    tb = _input_ukuran("Tinggi badan (cm): ")
    if tb is None:
        return
    bb = _input_ukuran("Berat badan (kg): ")
    if bb is None:
        return
    lk = _input_ukuran("Lingkar kepala (cm): ")
    if lk is None:
        return

    zscore_tb = hitung_zscore_tb(tb, jenis_kelamin, usia_tahun)
    if zscore_tb is None:
        print(
            "[ERROR] Acuan Z-Score belum tersedia untuk jenis kelamin "
            f"{jenis_kelamin} dan usia {usia_tahun} tahun. Data tidak disimpan."
        )
        return

    zscore_tersimpan = round(zscore_tb, 2)
    status_gizi = tentukan_status_gizi(zscore_tersimpan)
    bulan_tahun = _input_bulan_tahun()

    baris = "|".join(
        [
            nisn,
            bulan_tahun,
            str(usia_tahun),
            str(tb),
            str(bb),
            str(lk),
            str(zscore_tersimpan),
            status_gizi,
        ]
    )
    if not storage.simpan_data_txt(FILE_EVALUASI, baris):
        print("[ERROR] Evaluasi gagal disimpan.")
        return

    print("\n--- RINCIAN PERHITUNGAN EVALUASI TUMBUH KEMBANG ---")
    _tampilkan_rincian_perhitungan(
        siswa.get("nama", nisn),
        jenis_kelamin,
        usia_tahun,
        tb,
        bb,
        lk,
        zscore_tersimpan,
        status_gizi,
    )
    print("-" * 53)
    print("[INFO] Data evaluasi berhasil disimpan.")

#fungsi membaca data evaluasi dari file tumbuh_kembang.txt
def _baca_data_evaluasi():
    data_evaluasi = []
    for nomor_baris, baris in enumerate(
        storage.baca_data_txt(FILE_EVALUASI), start=1
    ):
        bagian = baris.split("|")
        if len(bagian) == len(HEADER_EVALUASI):
            nisn_val = bagian[0].strip()
            bulan_val = bagian[1].strip()
            usia_teks = bagian[2].strip()
            tb_teks, bb_teks, lk_teks, zs_teks = bagian[3], bagian[4], bagian[5], bagian[6]
            status_val = bagian[7].strip()
            if (
                nisn_val == ""
                or not _bulan_tahun_valid(bulan_val)
                or not usia_teks.isdecimal()
                or int(usia_teks) <= 0
                or status_val == ""
            ):
                print(
                    f"[ERROR] Baris {nomor_baris} pada {FILE_EVALUASI} "
                    "tidak sesuai format dan dilewati."
                )
                continue
            usia_tahun = int(usia_teks)
        elif len(bagian) == 7:
            # Dukungan kompatibilitas jika ada baris format lama (7 kolom tanpa usia_tahun)
            nisn_val = bagian[0].strip()
            bulan_val = bagian[1].strip()
            tb_teks, bb_teks, lk_teks, zs_teks = bagian[2], bagian[3], bagian[4], bagian[5]
            status_val = bagian[6].strip()
            if nisn_val == "" or not _bulan_tahun_valid(bulan_val) or status_val == "":
                print(
                    f"[ERROR] Baris {nomor_baris} pada {FILE_EVALUASI} "
                    "tidak sesuai format dan dilewati."
                )
                continue
            usia_tahun = None
        else:
            print(
                f"[ERROR] Baris {nomor_baris} pada {FILE_EVALUASI} "
                "tidak sesuai format dan dilewati."
            )
            continue

        try:
            tb = float(tb_teks)
            bb = float(bb_teks)
            lk = float(lk_teks)
            zscore_tb = float(zs_teks)
        except ValueError:
            print(
                f"[ERROR] Nilai TB, BB, LK, atau Z-Score pada baris {nomor_baris} "
                "tidak valid dan dilewati."
            )
            continue

        if (
            not math.isfinite(zscore_tb)
            or not math.isfinite(tb)
            or not math.isfinite(bb)
            or not math.isfinite(lk)
            or tb <= 0
            or bb <= 0
            or lk <= 0
        ):
            print(
                f"[ERROR] Nilai TB, BB, LK, atau Z-Score pada baris {nomor_baris} "
                "tidak valid dan dilewati."
            )
            continue

        data_evaluasi.append(
            {
                "nisn": nisn_val,
                "bulan_tahun": bulan_val,
                "usia_tahun": usia_tahun,
                "tb": tb,
                "bb": bb,
                "lk": lk,
                "zscore_tb": zscore_tb,
                "status_gizi": status_val,
            }
        )
    return data_evaluasi

#fungsi mengurutkan data evaluasi berdasarkan zscore_tb secara menurun
def _urutkan_zscore_menurun(data_evaluasi):
    jumlah_data = len(data_evaluasi)
    for i in range(jumlah_data - 1):
        for j in range(jumlah_data - 1 - i):
            if data_evaluasi[j]["zscore_tb"] < data_evaluasi[j + 1]["zscore_tb"]:
                sementara = data_evaluasi[j]
                data_evaluasi[j] = data_evaluasi[j + 1]
                data_evaluasi[j + 1] = sementara
    return data_evaluasi

#fungsi menampilkan rangking zscore_tb secara menurun
def tampilkan_rangking_zscore():
    print("\n--- RANGKING Z-SCORE TB/U ---")
    data_evaluasi = _baca_data_evaluasi()
    if len(data_evaluasi) == 0:
        print("[INFO] Belum ada data evaluasi yang dapat ditampilkan.")
        return

    siswa_by_nisn = {}
    if callable(getattr(data_master, "muat_siswa", None)):
        for s in data_master.muat_siswa():
            siswa_by_nisn[s["nisn"]] = s

    data_evaluasi = _urutkan_zscore_menurun(data_evaluasi)
    print("Rumus Z-Score TB/U = (TB - Median Acuan) / Simpangan Baku (SD)")
    print("-" * 86)
    print(
        f"{'No.':<5}{'NISN':<14}{'Bulan':<10}{'Usia':<8}"
        f"{'TB (cm)':<10}{'Acuan(Med/SD)':<16}{'Z-Score':<10}Status"
    )
    print("-" * 86)
    for indeks, evaluasi in enumerate(data_evaluasi, start=1):
        usia_th = evaluasi["usia_tahun"]
        usia_label = f"{usia_th} th" if usia_th is not None else "-"
        siswa_info = siswa_by_nisn.get(evaluasi["nisn"], {})
        jk = str(siswa_info.get("jenis_kelamin", "")).strip().upper()
        kunci = (jk, usia_th)
        if usia_th is not None and kunci in ACUAN_TB:
            med, sd = ACUAN_TB[kunci]
            acuan_label = f"{med:.1f}/{sd:.1f}"
        else:
            acuan_label = "-"

        print(
            f"{indeks:<5}{evaluasi['nisn']:<14}{evaluasi['bulan_tahun']:<10}"
            f"{usia_label:<8}{evaluasi['tb']:<10.2f}{acuan_label:<16}"
            f"{evaluasi['zscore_tb']:<10.2f}{evaluasi['status_gizi']}"
        )
    print("-" * 86)

#rendah n sangat rendah
def tampilkan_zscore_rendah():
    print("\n--- Z-SCORE TB/U RENDAH ---")
    data_evaluasi = _baca_data_evaluasi()
    if len(data_evaluasi) == 0:
        print("[INFO] Belum ada data evaluasi yang dapat ditampilkan.")
        return

    siswa_by_nisn = {}
    if callable(getattr(data_master, "muat_siswa", None)):
        for s in data_master.muat_siswa():
            siswa_by_nisn[s["nisn"]] = s

    data_rendah = [
        e for e in data_evaluasi if e["zscore_tb"] < -2
    ]
    if len(data_rendah) == 0:
        print("[INFO] Tidak ada siswa dengan Z-Score TB/U rendah.")
        return

    data_rendah = _urutkan_zscore_menurun(data_rendah)
    print("Rumus Z-Score TB/U = (TB - Median Acuan) / Simpangan Baku (SD)")
    print("-" * 86)
    print(
        f"{'No.':<5}{'NISN':<14}{'Bulan':<10}{'Usia':<8}"
        f"{'TB (cm)':<10}{'Acuan(Med/SD)':<16}{'Z-Score':<10}Status"
    )
    print("-" * 86)
    for indeks, evaluasi in enumerate(data_rendah, start=1):
        usia_th = evaluasi["usia_tahun"]
        usia_label = f"{usia_th} th" if usia_th is not None else "-"
        siswa_info = siswa_by_nisn.get(evaluasi["nisn"], {})
        jk = str(siswa_info.get("jenis_kelamin", "")).strip().upper()
        kunci = (jk, usia_th)
        if usia_th is not None and kunci in ACUAN_TB:
            med, sd = ACUAN_TB[kunci]
            acuan_label = f"{med:.1f}/{sd:.1f}"
        else:
            acuan_label = "-"

        print(
            f"{indeks:<5}{evaluasi['nisn']:<14}{evaluasi['bulan_tahun']:<10}"
            f"{usia_label:<8}{evaluasi['tb']:<10.2f}{acuan_label:<16}"
            f"{evaluasi['zscore_tb']:<10.2f}{evaluasi['status_gizi']}"
        )
    print("-" * 86)


def tampilkan_tumbuh_kembang_anak(nisn):
    """
    Menampilkan data evaluasi tumbuh kembang beserta rincian perhitungan untuk satu anak.
    """
    pencarian_tersedia, siswa = _cari_siswa(str(nisn).strip())
    if not pencarian_tersedia:
        return
    if siswa is None:
        print(f"[INFO] Data siswa dengan NISN {nisn} tidak ditemukan.")
        return

    print(f"\n--- PERKEMBANGAN TUMBUH KEMBANG: {siswa['nama']} ---")
    data_evaluasi = [
        evaluasi
        for evaluasi in _baca_data_evaluasi()
        if evaluasi["nisn"] == siswa["nisn"]
    ]
    data_evaluasi.sort(key=lambda evaluasi: evaluasi["bulan_tahun"])
    nomor = 0
    for evaluasi in data_evaluasi:
        nomor += 1
        print(f"\n[Catatan #{nomor} - Bulan Pengukuran: {evaluasi['bulan_tahun']}]")
        _tampilkan_rincian_perhitungan(
            siswa["nama"],
            siswa.get("jenis_kelamin", "-"),
            evaluasi["usia_tahun"],
            evaluasi["tb"],
            evaluasi["bb"],
            evaluasi["lk"],
            evaluasi["zscore_tb"],
            evaluasi["status_gizi"],
        )
    if nomor == 0:
        print("[INFO] Belum ada data tumbuh kembang untuk anak Anda.")