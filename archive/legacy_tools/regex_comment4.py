import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox
import os

def konversi_ke_angka_waktu(waktu_str):
    waktu_str = waktu_str.lower().strip()
    if "-" in waktu_str: return 100
    if any(x in waktu_str for x in ['h', 'm', 's']): return 0
    res_day = re.search(r'(\d+)d', waktu_str)
    if res_day: return int(res_day.group(1))
    res_week = re.search(r'(\d+)w', waktu_str)
    if res_week: return int(res_week.group(1)) * 7
    return 999

def extract_tiktok_v18(input_file):
    if not os.path.exists(input_file): return []
    with open(input_file, 'r', encoding='utf-8', errors='ignore') as f:
        lines = [l.strip() for l in f.readlines() if l.strip()]

    data = []
    i = 0
    pola_waktu = re.compile(r'^(\d+-\d+|\d+[dahsw] ago|\d+[dahsw])$')
    pola_angka_likes = re.compile(r'^\d+$')
    # Menangkap "View 21 replies" ATAU "View 11 more"
    pola_replies = re.compile(r'View (\d+) (repl|more)', re.IGNORECASE)

    while i < len(lines):
        username = lines[i]
        
        if (username in ['Reply', 'Hide'] or username.startswith('View') or pola_angka_likes.match(username)):
            i += 1
            continue

        waktu = "-"
        idx_waktu = -1
        komentar_parts = []
        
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
            
            # Cari Likes
            likes = 0
            if idx_waktu + 2 < len(lines) and pola_angka_likes.match(lines[idx_waktu + 2]):
                likes = int(lines[idx_waktu + 2])
            
            # Cari Replies (Scan 12 baris ke bawah agar lebih aman)
            replies = 0
            for k in range(idx_waktu + 1, min(idx_waktu + 12, len(lines))):
                match_rep = pola_replies.search(lines[k])
                if match_rep:
                    replies = int(match_rep.group(1))
                    break 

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

def jalankan_v18():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(title="Pilih File TXT", filetypes=[("Text files", "*.txt")])
    if not file_path: return

    hasil = extract_tiktok_v18(file_path)
    if hasil:
        df = pd.DataFrame(hasil)
        # Urutkan: Waktu terbaru (Urutan_Sort kecil) dan Like terbanyak
        df = df.sort_values(by=['Urutan_Sort', 'Likes'], ascending=[True, False])
        
        output_name = "DATA_SENTINEL_FINAL_V18.xlsx"
        
        # Simpan dengan engine xlsxwriter agar format angka benar-benar murni angka
        writer = pd.ExcelWriter(output_name, engine='xlsxwriter')
        df.to_excel(writer, index=False, sheet_name='Data Komentar')
        writer.close()
        
        messagebox.showinfo("Berhasil", f"Data Sentinel Selesai!\nFormat: Excel Modern (XLSX)\nFile: {output_name}")
        os.startfile(os.getcwd())
    else:
        messagebox.showwarning("Gagal", "Format tidak ditemukan.")

if __name__ == "__main__":
    jalankan_v18()