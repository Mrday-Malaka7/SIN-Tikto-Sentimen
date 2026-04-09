import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox
import os

def extract_tiktok_v15(input_file):
    if not os.path.exists(input_file):
        return []

    with open(input_file, 'r', encoding='utf-8', errors='ignore') as f:
        # Ambil semua baris yang tidak kosong
        lines = [l.strip() for l in f.readlines() if l.strip()]

    data = []
    i = 0
    
    # Pola untuk mendeteksi Waktu (Contoh: 2-3, 2-11, 1d ago, 3h ago)
    pola_waktu = re.compile(r'^(\d+-\d+|\d+[dahs] ago)$')
    pola_angka_likes = re.compile(r'^\d+$')

    while i < len(lines):
        # 1. Tentukan Username
        username = lines[i]
        
        # Abaikan jika baris ini adalah instruksi sistem atau angka
        if (username in ['Reply', 'Hide'] or 
            username.startswith('View') or 
            pola_angka_likes.match(username)):
            i += 1
            continue

        # 2. Cari Waktu sebagai penanda akhir komentar
        # Kita tahu Waktu ada di bawah komentar. Kita cari pola waktu dalam 6 baris ke depan.
        waktu = "-"
        idx_waktu = -1
        komentar_parts = []
        
        for j in range(i + 1, min(i + 8, len(lines))):
            if pola_waktu.match(lines[j]):
                waktu = lines[j]
                idx_waktu = j
                break
            else:
                # Baris di antara Username dan Waktu adalah isi komentar
                if lines[j] not in ['Reply', 'Hide'] and not lines[j].startswith('View'):
                    komentar_parts.append(lines[j])
        
        # 3. Jika Waktu ditemukan, proses blok tersebut
        if idx_waktu != -1:
            isi_komentar = " ".join(komentar_parts)
            
            # Cari Likes: Biasanya ada angka di bawah kata "Reply"
            # Urutan di file: [Komentar] -> [Waktu] -> [Reply] -> [Likes]
            likes = "0"
            if idx_waktu + 2 < len(lines):
                if pola_angka_likes.match(lines[idx_waktu + 2]):
                    likes = lines[idx_waktu + 2]
            
            # Cari Replies: Cari teks "View X replies" di sekitar blok
            replies = "0"
            for k in range(idx_waktu, min(idx_waktu + 5, len(lines))):
                if "View" in lines[k] and "repl" in lines[k]:
                    res = re.search(r'(\d+)', lines[k])
                    if res:
                        replies = res.group(1)
                    break

            if isi_komentar:
                data.append({
                    "Username": username,
                    "Isi Komentar": isi_komentar,
                    "Waktu": waktu,
                    "Likes": likes,
                    "Replies": replies
                })
            
            # Pindah ke baris setelah Waktu/Reply/Likes yang ditemukan
            i = idx_waktu + 2 
        else:
            i += 1

    return data

def jalankan_v15():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(title="Pilih File TXT", filetypes=[("Text files", "*.txt")])
    if not file_path: return

    print("Proses: Ekstraksi Berdasarkan Posisi Waktu...")
    hasil = extract_tiktok_v15(file_path)
    
    if hasil:
        df = pd.DataFrame(hasil)
        output_name = "DATA_SENTINEL_FINAL_V15.xlsx"
        df.to_excel(output_name, index=False)
        messagebox.showinfo("Berhasil", f"Data Berhasil Disusun!\nKolom Waktu sudah terpisah sempurna.\nFile: {output_name}")
        os.startfile(os.getcwd())
    else:
        messagebox.showwarning("Gagal", "Format tidak dikenali. Pastikan file TXT sesuai.")

if __name__ == "__main__":
    jalankan_v15()