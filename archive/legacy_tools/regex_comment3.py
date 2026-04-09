import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox
import os

def konversi_ke_angka_waktu(waktu_str):
    """Mengubah teks TikTok menjadi angka hari agar bisa di-sort."""
    waktu_str = waktu_str.lower().strip()
    # Jika format 2-3 (Tanggal-Bulan) -> Beri nilai tinggi (dianggap data lama)
    if "-" in waktu_str: return 100
    # Jika format jam/menit/detik -> Nilai 0 (paling baru)
    if any(x in waktu_str for x in ['h', 'm', 's']): return 0
    # Jika format hari (d)
    res_day = re.search(r'(\d+)d', waktu_str)
    if res_day: return int(res_day.group(1))
    # Jika format minggu (w)
    res_week = re.search(r'(\d+)w', waktu_str)
    if res_week: return int(res_week.group(1)) * 7
    return 999

def extract_tiktok_v17(input_file):
    if not os.path.exists(input_file): return []
    with open(input_file, 'r', encoding='utf-8', errors='ignore') as f:
        lines = [l.strip() for l in f.readlines() if l.strip()]

    data = []
    i = 0
    pola_waktu = re.compile(r'^(\d+-\d+|\d+[dahsw] ago|\d+[dahsw])$')
    pola_angka_likes = re.compile(r'^\d+$')
    pola_replies = re.compile(r'View (\d+) repl', re.IGNORECASE)

    while i < len(lines):
        username = lines[i]
        
        # Skip baris sampah
        if (username in ['Reply', 'Hide'] or username.startswith('View') or pola_angka_likes.match(username)):
            i += 1
            continue

        waktu = "-"
        idx_waktu = -1
        komentar_parts = []
        
        # 1. Cari Waktu (Anchor)
        for j in range(i + 1, min(i + 10, len(lines))):
            if pola_waktu.match(lines[j]):
                waktu = lines[j]
                idx_waktu = j
                break
            else:
                if lines[j] not in ['Reply', 'Hide'] and not lines[j].startswith('View'):
                    komentar_parts.append(lines[j])
        
        if idx_waktu != -1:
            isi_komentar = " ".join(komentar_parts)
            
            # 2. Cari Likes (Biasanya tepat setelah 'Reply' di bawah waktu)
            likes = 0
            if idx_waktu + 2 < len(lines) and pola_angka_likes.match(lines[idx_waktu + 2]):
                likes = int(lines[idx_waktu + 2])
            
            # 3. Cari Replies (Scan lebih luas, sampai 8 baris setelah waktu)
            replies = 0
            for k in range(idx_waktu + 1, min(idx_waktu + 10, len(lines))):
                match_rep = pola_replies.search(lines[k])
                if match_rep:
                    replies = int(match_rep.group(1))
                    break # Berhenti jika sudah ketemu jumlah reply

            if isi_komentar:
                data.append({
                    "Username": username,
                    "Isi Komentar": isi_komentar,
                    "Waktu": waktu,
                    "Urutan_Sort": konversi_ke_angka_waktu(waktu),
                    "Likes": likes,
                    "Replies": replies
                })
            i = idx_waktu + 2 
        else:
            i += 1
    return data

def jalankan_v17():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(title="Pilih File TXT", filetypes=[("Text files", "*.txt")])
    if not file_path: return

    hasil = extract_tiktok_v17(file_path)
    if hasil:
        df = pd.DataFrame(hasil)
        # Sort: Waktu Terbaru di atas, jika waktu sama, Like terbanyak di atas
        df = df.sort_values(by=['Urutan_Sort', 'Likes'], ascending=[True, False])
        
        output_name = "DATA_SENTINEL_FINAL_V17.xlsx"
        df.to_excel(output_name, index=False)
        messagebox.showinfo("Berhasil", f"Data Berhasil Disusun!\nJumlah Replies & Sort sudah diperbaiki.\nFile: {output_name}")
        os.startfile(os.getcwd())
    else:
        messagebox.showwarning("Gagal", "Format tidak ditemukan.")

if __name__ == "__main__":
    jalankan_v17()