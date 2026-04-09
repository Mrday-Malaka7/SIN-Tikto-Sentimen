import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV31:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V31 - Account & Photo Validator")
        self.root.geometry("600x400")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V31", font=("Helvetica", 20, "bold")).pack(pady=5)
        ttk.Label(main_frame, text="Fokus: UserAccount & Foto Validation", font=("Helvetica", 10)).pack(pady=5)

        self.btn_upload = ttk.Button(main_frame, text="🔍 SCAN HTML & VALIDASI FOTO", command=self.proses_data)
        self.btn_upload.pack(pady=30, fill="x", ipady=10)

        self.status_var = tk.StringVar(value="Status: Siap. Pastikan folder .files tersedia.")
        ttk.Label(main_frame, textvariable=self.status_var, font=("Helvetica", 9, "italic"), wraplength=450).pack(pady=10)

    def proses_data(self):
        file_html = filedialog.askopenfilename(title="Pilih File HTML TikTok", filetypes=[("HTML files", "*.html *.htm")])
        if not file_html: return

        # Tentukan folder pendukung
        folder_files = os.path.splitext(file_html)[0] + "_files"
        
        self.status_var.set(f"Status: Mencari akun di {os.path.basename(file_html)}...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            results = []
            # Mencari semua tag <a> yang menuju ke profil TikTok
            links = soup.find_all('a', href=re.compile(r'tiktok\.com/@'))

            for link in links:
                href = link['href']
                username = href.split('@')[-1].split('?')[0] # Ambil username murni
                
                # Cari tag <img> terdekat (di dalam link atau di kontainer yang sama)
                # Kita cari di dalam parent kontainer link tersebut
                parent = link.find_parent('div')
                img_tag = parent.find('img') if parent else None
                
                photo_name = "-"
                photo_status = "Not Found"
                full_photo_path = "-"

                if img_tag and img_tag.has_attr('src'):
                    src = img_tag['src']
                    # Ambil nama file saja dari path src
                    photo_name = os.path.basename(src).split('?')[0]
                    
                    # Cek keberadaan file di folder _files
                    check_path = os.path.join(folder_files, photo_name)
                    if os.path.exists(check_path):
                        photo_status = "VALID"
                        full_photo_path = check_path
                    else:
                        # Kadang browser me-rename file, cek apakah ada file yang mengandung ID yang sama
                        photo_status = "FILE MISSING"

                # Masukkan ke list jika username belum ada (unique account list)
                if not any(d['Username'] == "@"+username for d in results):
                    results.append({
                        "Username": "@" + username,
                        "Profile Link": href,
                        "Photo Filename": photo_name,
                        "Validation": photo_status,
                        "Local Path": full_photo_path
                    })

            if not results:
                messagebox.showwarning("Gagal", "Tidak ada UserAccount yang terdeteksi.")
                return

            df = pd.DataFrame(results)
            
            # Save ke Excel
            file_excel = filedialog.asksaveasfilename(title="Simpan Hasil Validasi", defaultextension=".xlsx", 
                                                     filetypes=[("Excel files", "*.xlsx")], 
                                                     initialfile="ACCOUNT_PHOTO_MAPPING.xlsx")
            if file_excel:
                df.to_excel(file_excel, index=False)
                self.status_var.set(f"Selesai! {len(results)} akun tervalidasi.")
                messagebox.showinfo("Sukses", f"Berhasil memetakan {len(results)} akun unik.")
                os.startfile(os.path.dirname(file_excel))

        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV31(root)
    root.mainloop()