# storage.py
import os

def simpan_data_txt(filename, data_string):
    """
    Menyimpan atau menambahkan baris teks baru ke dalam file.
    """
    try:
        with open(filename, 'a', encoding='utf-8') as file:
            file.write(data_string + '\n')
        return True
    except Exception as e:
        print(f"[ERROR Storage] Gagal menyimpan ke {filename}: {e}")
        return False

def baca_data_txt(filename):
    """
    Membaca semua baris dari fille teks dan mengembalikannya dalam bentuk list.
    """
    lines = []
    if not os.path.exists(filename):
        print(f"[ERROR Storage] File {filename} tidak ditemukan.")
        return lines
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            for line in file:
                cleaned_line = line.strip()
                if cleaned_line:  # Hanya tambahkan baris yang tidak kosong
                    lines.append(cleaned_line)
    except Exception as e:
        print(f"[ERROR Storage] Gagal membaca file {filename}: {e}")
    return lines

def simpan_semua_data_txt(filename, daftar_baris):
    """
    Menulis ulang seluruh isi file teks dari list baris menggunakan mode 'w'.
    """
    try:
        with open(filename, 'w', encoding='utf-8') as file:
            for baris in daftar_baris:
                file.write(baris + '\n')
        return True
    except Exception as e:
        print(f"[ERROR Storage] Gagal memperbarui {filename}: {e}")
        return False

def inisialisasi_file_dasar():
    """
    Membuat file penyimpanan default jika file belum ada di komputer.
    """
    files_default = {
        "users.txt": (
            "guru|123|guru|Ibu Guru Ani\n"
            "0012345678|ortu123|orang_tua|Budi Santoso\n"
            "0012345679|ortu123|orang_tua|Sari Dewi"
        ),
        "siswa.txt": (
            "0012345678|Aisyah Putri|P|48|Budi Santoso|Budi Santoso\n"
            "0012345679|Rafi Pratama|L|52|Sari Dewi|Sari Dewi"
        ),
        "jurnal.txt": "",
        "penjemputan.txt": "",
        "tumbuh_kembang.txt": ""
    }
    
    for filename, content in files_default.items():
        if not os.path.exists(filename):
            with open(filename, 'w', encoding='utf-8') as file:
                if content:
                    file.write(content + '\n')