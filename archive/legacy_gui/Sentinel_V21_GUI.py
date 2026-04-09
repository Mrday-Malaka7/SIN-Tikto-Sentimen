import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os

class SentinelV22:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V22 - Report Generator")
        self.root.geometry("500x350")
        self.root.resizable(False, False)

        style = ttk.Style()
        style.configure("TButton", font=("Helvetica", 10, "bold"))
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V22", font=("Helvetica", 18, "bold")).pack(pady=5)
        ttk.Label(main_frame, text="Mapping & Auto-Resume Dashboard", font=("Helvetica", 10)).pack(pady=5)

        self.btn_upload = ttk.Button(main_frame, text="📊 PROSES & BUAT RESUME", command=self.proses_data)
        self.btn_upload.pack(pady=30, ipadx=20, ipady=10)

        self.status_var = tk.StringVar(value="Status: Siap")
        ttk.Label(main_frame, textvariable=self.status_var, font=("Helvetica", 9, "italic")).pack(pady=5)

    def klasifikasi_komentar(self, teks):
        t = teks.lower()
        penyerang_ws = ['gatot', 'ponto', 'sunarko', 'beking', 'ijo', 'mafia', 'ilegal', 'oknum', 'bobrok', 'suci', 'salahin', 'uang haram', 'ribet']
        pembela_ws = ['profesional', 'bersih', 'disiplin', 'prosedur', 'hoax', 'fitnah', 'percaya tni', 'croscek', 'berimbang', 'tindak tegas', 'fakta']
        
        if any(w in t for w in penyerang_ws): return "Penyerang"
        elif any(w in t for w in pembela_ws): return "Pembela / Buzzer"
        else: return "Skeptis / Netral"

    def konversi_waktu(self, waktu_str):
        w = waktu_str.lower().strip()
        if "-" in w: return 100
        if any(x in w for x in ['h', 'm', 's']): return 0
        res = re.search(r'(\d+)d', w)
        if res: return int(res.group(1))
        res_w = re.search(r'(\d+)w', w)
        if res_w: return int(res_w.group(1)) * 7
        return 999

    def proses_data(self):
        file_txt = filedialog.askopenfilename(title="Pilih File TXT", filetypes=[("Text files", "*.txt")])
        if not file_txt: return

        self.status_var.set("Status: Menganalisis & Menyusun Resume...")
        self.root.update()

        try:
            with open(file_txt, 'r', encoding='utf-8', errors='ignore') as f:
                lines = [l.strip() for l in f.readlines() if l.strip()]

            data = []
            i = 0
            p_waktu = re.compile(r'^(\d+-\d+|\d+[dahsw] ago|\d+[dahsw])$')
            p_angka = re.compile(r'^\d+$')
            p_replies = re.compile(r'View (\d+) (repl|more)', re.IGNORECASE)

            while i < len(lines):
                username = lines[i]
                if (username in ['Reply', 'Hide'] or username.startswith('View') or p_angka.match(username)):
                    i += 1
                    continue

                waktu, idx_waktu, k_parts = "-", -1, []
                for j in range(i + 1, min(i + 10, len(lines))):
                    if p_waktu.match(lines[j]):
                        waktu, idx_waktu = lines[j], j
                        break
                    else:
                        if lines[j] not in ['Reply', 'Hide'] and not lines[j].startswith('View'):
                            k_parts.append(lines[j])
                
                if idx_waktu != -1:
                    isi = " ".join(k_parts)
                    likes = 0
                    if idx_waktu + 2 < len(lines) and p_angka.match(lines[idx_waktu + 2]):
                        likes = int(lines[idx_waktu + 2])
                    
                    replies = 0
                    for k in range(idx_waktu + 1, min(idx_waktu + 12, len(lines))):
                        m = p_replies.search(lines[k])
                        if m:
                            replies = int(m.group(1))
                            break 

                    if isi:
                        kluster = self.klasifikasi_komentar(isi)
                        data.append({
                            "Username": username,
                            "Isi Komentar": isi,
                            "Kluster": kluster,
                            "Waktu": waktu,
                            "Urutan_Sort": self.konversi_waktu(waktu),
                            "Likes": likes,
                            "Replies": replies
                        })
                    i = idx_waktu + 2 
                else: i += 1

            if not data:
                messagebox.showwarning("Gagal", "Data tidak ditemukan.")
                return

            df = pd.DataFrame(data)
            df = df.sort_values(by=['Urutan_Sort', 'Likes'], ascending=[True, False])

            # --- MEMBUAT RESUME ---
            resume_df = df['Kluster'].value_counts().reset_index()
            resume_df.columns = ['Kluster', 'Jumlah Komentar']
            
            # Tambahkan persentase
            total = resume_df['Jumlah Komentar'].sum()
            resume_df['Persentase'] = (resume_df['Jumlah Komentar'] / total * 100).round(2).astype(str) + '%'

            # Save As
            file_excel = filedialog.asksaveasfilename(
                title="Simpan Hasil Report",
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                initialfile="Sentinel_Final_Report.xlsx"
            )

            if file_excel:
                # Gunakan ExcelWriter untuk menyimpan banyak sheet
                with pd.ExcelWriter(file_excel, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='Data Komentar', index=False)
                    resume_df.to_excel(writer, sheet_name='Resume Analisis', index=False)
                
                self.status_var.set("Status: Report Selesai!")
                messagebox.showinfo("Berhasil", f"Report Berhasil Dibuat!\nSheet 1: Data Komentar\nSheet 2: Resume Analisis")
                os.startfile(os.path.dirname(file_excel))

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV22(root)
    root.mainloop()