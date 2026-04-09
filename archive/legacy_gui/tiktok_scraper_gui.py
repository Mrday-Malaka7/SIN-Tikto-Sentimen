import pandas as pd
from bs4 import BeautifulSoup
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import re

class SentinelFolderScraper:
    def __init__(self, root):
        self.root = root
        self.root.title("SENTINEL - Universal Comment Extractor")
        self.root.geometry("600x400")
        self.root.configure(bg="#121212")

        tk.Label(root, text="SENTINEL UNIVERSAL SCANNER", 
                 fg="#00ff00", bg="#121212", font=("Courier", 16, "bold")).pack(pady=20)

        self.upload_btn = tk.Button(root, text="SCAN FILE & FOLDER", 
                                   command=self.process_all,
                                   bg="#b71c1c", fg="white", font=("Arial", 12, "bold"),
                                   padx=30, pady=15)
        self.upload_btn.pack(pady=30)

        self.status = tk.Label(root, text="Status: Ready", fg="cyan", bg="#121212")
        self.status.pack(side="bottom", fill="x", pady=10)

    def extract_robust(self, html_content):
        """Metode ekstraksi berlapis: Data-e2e -> Class Pattern -> Text Heuristics"""
        soup = BeautifulSoup(html_content, 'html.parser')
        extracted = []

        # Strategi 1: Mencari container komentar level 1
        comment_items = soup.find_all(['div', 'article'], attrs={"data-e2e": re.compile(r'comment-item|comment-level-1')})
        
        # Strategi 2: Jika Strategi 1 gagal, cari semua paragraph yang punya struktur komentar
        if not comment_items:
            comment_items = soup.find_all(['div', 'p'], class_=re.compile(r'Comment|Text|Content', re.I))

        for item in comment_items:
            try:
                # Ambil Username
                user = item.find(['a', 'span'], attrs={"data-e2e": re.compile(r'author-name|username')})
                if not user:
                    user = item.find(['span', 'h4'], class_=re.compile(r'User|Name|Nick', re.I))
                
                # Ambil Teks Komentar
                comment = item.find(['p', 'span'], attrs={"data-e2e": re.compile(r'comment-text|level-1-text')})
                if not comment:
                    comment = item.find('p', class_=re.compile(r'CommentText|Text', re.I))

                # Ambil Timestamp
                timestamp = item.find(['span', 'time'], attrs={"data-e2e": re.compile(r'comment-time|created-time')})
                if not timestamp:
                    timestamp = item.find('span', class_=re.compile(r'Time|Date', re.I))

                if user and comment:
                    extracted.append({
                        "Username": user.get_text(strip=True),
                        "Isi Komentar": comment.get_text(strip=True),
                        "Timestamp": timestamp.get_text(strip=True) if timestamp else "-"
                    })
            except:
                continue
        
        return extracted

    def process_all(self):
        file_path = filedialog.askopenfilename(filetypes=[("HTML files", "*.html")])
        if not file_path: return

        self.status.config(text="Status: Scanning...", fg="yellow")
        self.root.update()
        
        all_results = []
        
        # List file yang akan di-scan (file utama + semua file di folder _files)
        files_to_scan = [file_path]
        folder_path = file_path.replace(".html", "_files")
        
        if os.path.exists(folder_path):
            for f_name in os.listdir(folder_path):
                if f_name.endswith((".html", ".htm", ".txt", ".js")): # Scan JS juga jika ada data tersembunyi
                    files_to_scan.append(os.path.join(folder_path, f_name))

        for p in files_to_scan:
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                    all_results.extend(self.extract_robust(content))
            except: continue

        if all_results:
            df = pd.DataFrame(all_results).drop_duplicates()
            # Filter buang username yang merupakan pemilik akun (jika perlu)
            df = df[df['Username'] != 'sumselfiveminutes'] 
            
            output_name = "DATA_HASIL_SCAN_SENTINEL.xlsx"
            df.to_excel(output_name, index=False)
            messagebox.showinfo("Berhasil", f"Ditemukan {len(df)} Komentar!\nData disimpan di: {output_name}")
            os.startfile(os.getcwd())
        else:
            messagebox.showwarning("Peringatan", "Komentar masih tidak ditemukan.\n\nTips: Saat di browser, SCROLL sampai komentar paling bawah muncul SEMUA, baru tekan Ctrl+S.")

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelFolderScraper(root)
    root.mainloop()