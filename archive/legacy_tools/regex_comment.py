import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox
import os

def extract_tiktok_blocks(input_file):
    if not os.path.exists(input_file):
        return []

    # Membaca file dengan aman
    with open(input_file, 'r', encoding='utf-8', errors='ignore') as f:
        # Hanya ambil baris yang ada isinya (bukan spasi kosong)
        lines = []
        for line in f:
            cleaned = line.strip()
            if cleaned:
                lines.append(cleaned)

    data = []
    i = 0
    
    # Pola dasar untuk mendeteksi baris Waktu (Contoh: 2-3 Reply atau 1h ago Reply)
    pola_waktu = re.compile(r'.*Reply$', re.IGNORECASE)
    # Pola untuk mendeteksi jumlah replies (Contoh: View 21 replies)
    pola_replies = re.compile(r'View (\d+) repl', re.IGNORECASE)

    while i < len(lines):
        line = lines[i]

        # Abaikan baris sistem TikTok yang tidak berguna
        if line.startswith('View'):
            i += 1
            continue

        # Cari "Jangkar" (Baris Waktu) untuk menentukan satu blok komentar
        anchor_idx = -1
        # Scan 10 baris ke depan untuk mencari tulisan yang diakhiri kata 'Reply'
        for j in range(i + 1, min(i + 12, len(lines))):
            if pola_waktu.match(lines[j]):
                anchor_idx = j
                break
        
        if anchor_idx != -1:
            username = lines[i]
            
            # Validasi Username: Jika isinya cuma 'View X replies', maka ini bukan username
            if "View" in username and "repl" in username:
                i += 1
                continue

            # Kumpulkan semua teks di antara Username dan Waktu sebagai Isi Komentar
            isi_komentar_list = []
            for k in range(i + 1, anchor_idx):
                teks_tengah = lines[k]
                # Buang baris yang tidak perlu di dalam komentar
                if teks_tengah not in ['Reply', 'Hide', 'View more'] and not teks_tengah.startswith('View'):
                    isi_komentar_list.append(teks_tengah)
            isi_komentar = " ".join(isi_komentar_list)
            waktu_raw = lines[anchor_idx]
            waktu_final = waktu_raw.replace('Reply', '').replace('reply', '').strip()
            
            likes = "0"
            replies = "0"

            # Periksa baris-baris setelah Waktu untuk Like dan Jumlah Balasan
            check_next = anchor_idx + 1
            if check_next < len(lines):
                # Jika baris setelah waktu adalah angka, itu adalah Like
                if lines[check_next].isdigit():
                    likes = lines[check_next]
                    check_next += 1
                
                # Jika baris berikutnya lagi mengandung 'View X replies'
                if check_next < len(lines):
                    match_rep = pola_replies.search(lines[check_next])
                    if match_rep:
                        replies = match_rep.group(1)
                        check_next += 1

            # Simpan data jika ada username dan komentar
            if username and isi_komentar:
                data.append({
                    "Username": username,
                    "Isi Komentar": isi_komentar,
                    "Waktu": waktu_final,
                    "Likes": likes,
                    "Replies": replies
                })
            
            # Lanjut ke baris setelah blok yang selesai diproses
            i = check_next
        else:
            # Jika tidak ketemu pola waktu, geser 1 baris
            i += 1

    return data

def jalankan_program():
    # Setup UI Tkinter
    root = tk.Tk()
    root.withdraw()
    
    file_path = filedialog.askopenfilename(
        title="Pilih File Comment_tiktok2.txt",
        filetypes=[("Text files", "*.txt")]
    )
    
    if not file_path:
        return

    print("--- SEDANG MEMPROSES DATA ---")
    hasil_ekstraksi = extract_tiktok_blocks(file_path)
    
    if hasil_ekstraksi:
        df = pd.DataFrame(hasil_ekstraksi)
        
        # Bersihkan baris sampah yang mungkin lolos
        df = df[~df['Username'].str.contains('View|replies|Followers', case=False)]
        
        output_file = "HASIL_DATA_SENTINEL_FIX.xlsx"
        try:
            df.to_excel(output_file, index=False)
            print(f"SUKSES: {len(df)} Komentar tersusun.")
            messagebox.showinfo("Berhasil", f"Berhasil Menyusun {len(df)} Komentar!\nFile: {output_file}")
            os.startfile(os.getcwd())
        except Exception as e:
            messagebox.showerror("Error Simpan", f"Gagal menyimpan file Excel: {e}")
    else:
        messagebox.showwarning("Data Kosong", "Tidak ditemukan pola komentar yang sesuai dalam file TXT.")

if __name__ == "__main__":
    # Menjalankan fungsi utama
    jalankan_program()