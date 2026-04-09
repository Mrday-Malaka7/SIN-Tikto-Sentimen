import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os

from sentinel_core import parse_tiktok_txt_lines

class SentinelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel Sentiment Crawler - TikTok Edition")
        self.root.geometry("500x300")
        self.root.resizable(False, False)

        # Gaya UI
        style = ttk.Style()
        style.configure("TButton", font=("Helvetica", 10))
        style.configure("TLabel", font=("Helvetica", 10))

        # Main Frame
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        # Label Judul
        self.label_judul = ttk.Label(main_frame, text="SENTINEL DATA EXTRACTOR", font=("Helvetica", 14, "bold"))
        self.label_judul.pack(pady=(0, 10))

        # Label Instruksi
        self.label_desc = ttk.Label(main_frame, text="Klik butang di bawah untuk memproses fail .txt\nhasil salinan (copas) komen TikTok.", justify="center")
        self.label_desc.pack(pady=10)

        # Tombol Upload
        self.btn_upload = ttk.Button(main_frame, text="📁 UPLOAD FILE TXT", command=self.proses_data)
        self.btn_upload.pack(pady=20, ipadx=10, ipady=5)

        # Status Bar
        self.status_var = tk.StringVar(value="Status: Sedia")
        self.status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))

    def proses_data(self):
        # 1. Pilih Fail Sumber
        file_txt = filedialog.askopenfilename(
            title="Pilih Fail TXT Komen TikTok", 
            filetypes=[("Text files", "*.txt")]
        )
        if not file_txt: return

        self.status_var.set("Status: Sedang memproses data...")
        self.root.update()

        try:
            with open(file_txt, 'r', encoding='utf-8', errors='ignore') as f:
                data = parse_tiktok_txt_lines(f.readlines())

            if not data:
                messagebox.showwarning("Data Kosong", "Tiada data komen yang sah ditemui.")
                self.status_var.set("Status: Gagal")
                return

            # 2. Dialog Save As (Simpan Fail)
            file_excel = filedialog.asksaveasfilename(
                title="Simpan Fail Excel Sebagai...",
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                initialfile="Data_Komen_TikTok.xlsx"
            )

            if file_excel:
                df = pd.DataFrame(data)
                # Sort: Terbaru di atas, Like terbanyak di atas
                df = df.sort_values(by=['Urutan_Sort', 'Likes'], ascending=[True, False])
                
                # Simpan ke Excel
                df.to_excel(file_excel, index=False)
                
                self.status_var.set(f"Status: Selesai ({len(data)} baris)")
                messagebox.showinfo("Berjaya", f"Data berjaya diekstrak dan disimpan!\nTotal: {len(data)} Komen.")
                os.startfile(os.path.dirname(file_excel))
            else:
                self.status_var.set("Status: Simpanan dibatalkan")

        except Exception as e:
            messagebox.showerror("Error", f"Ralat berlaku: {e}")
            self.status_var.set("Status: Ralat")

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelApp(root)
    root.mainloop()