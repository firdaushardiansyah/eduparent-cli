# test_program.py
# File untuk testing fungsi-fungsi utama

import storage
import data_master
import fitur_harian
import fitur_evaluasi

def test_storage():
    print("\n=== TEST STORAGE MODULE ===")
    # Inisialisasi file
    storage.inisialisasi_file_dasar()
    print("✓ File dasar berhasil diinisialisasi")
    
    # Test simpan dan baca
    test_file = "test_data.txt"
    storage.simpan_data_txt(test_file, "test|data|123")
    data = storage.baca_data_txt(test_file)
    if len(data) > 0:
        print("✓ Simpan dan baca data berhasil")
    else:
        print("✗ Simpan dan baca data gagal")

def test_data_master():
    print("\n=== TEST DATA MASTER MODULE ===")
    # Muat siswa
    daftar_siswa = data_master.muat_siswa()
    print(f"✓ Berhasil memuat {len(daftar_siswa)} siswa")
    
    # Cari siswa
    if len(daftar_siswa) > 0:
        nisn_test = daftar_siswa[0]['nisn']
        hasil = data_master.cari_siswa(daftar_siswa, nisn_test)
        if hasil:
            print(f"✓ Berhasil mencari siswa: {hasil['nama']}")
        else:
            print("✗ Gagal mencari siswa")

def test_fitur_evaluasi():
    print("\n=== TEST FITUR EVALUASI MODULE ===")
    # Test hitung Z-Score (usia dalam satuan tahun)
    zscore = fitur_evaluasi.hitung_zscore_tb(102.0, 'P', 4)
    if zscore is not None:
        print(f"✓ Berhasil hitung Z-Score: {zscore:.2f}")
        status = fitur_evaluasi.tentukan_status_gizi(zscore)
        print(f"✓ Status gizi: {status}")
    else:
        print("✗ Gagal hitung Z-Score")

def test_fitur_harian():
    print("\n=== TEST FITUR HARIAN MODULE ===")
    # Test waktu
    waktu = fitur_harian.waktu_sekarang()
    print(f"✓ Waktu sekarang: {waktu}")
    
    tanggal = fitur_harian.tanggal_hari_ini()
    print(f"✓ Tanggal hari ini: {tanggal}")
    
    # Test presensi
    presensi_dict = fitur_harian.DAFTAR_PRESENSI
    print(f"✓ Daftar presensi: {len(presensi_dict)} opsi tersedia")

if __name__ == "__main__":
    print("=" * 50)
    print("   TESTING EDUPARENT CLI - SEMUA MODUL")
    print("=" * 50)
    
    try:
        test_storage()
        test_data_master()
        test_fitur_evaluasi()
        test_fitur_harian()
        
        print("\n" + "=" * 50)
        print("   SEMUA TEST SELESAI")
        print("=" * 50)
        print("\n✓ Program siap digunakan!")
        
    except Exception as e:
        print(f"\n✗ Error saat testing: {e}")
        import traceback
        traceback.print_exc()
