import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV34:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V34 - TUXText Precision Mapper")
        self.root.geometry("600x450")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V34", font=("Helvetica", 20, "bold"), foreground="#2980b9").pack(pady=5)
        ttk.Label(main_frame, text="Mapping Account + Photo + TUXText Comment", font=("Helvetica", 10)).pack(pady=5)

        self.btn_run = ttk.Button(main_frame, text="🚀 GENERATE VISUAL REPORT (TUX VERSION)", command=self.proses_data)
        self.btn_run.pack(pady=30, fill="x", ipady=15)

        self.status_var = tk.StringVar(value="Status: Siap. Gunakan file HTML hasil Save As Complete.")
        ttk.Label(main_frame, textvariable=self.status_var, font=("Helvetica", 9, "italic"), wraplength=450).pack(pady=10)

    def analisis_sentimen(self, teks):
        t = teks.lower()
        penyerang_ws = ['gatot', 'ponto', 'sunarko', 'beking', 'ijo', 'mafia', 'ilegal', 'oknum', 'bobrok', 'suci', 'salahin', 'uang haram', 'audit', 'ribet']
        pembela_ws = ['profesional', 'bersih', 'disiplin', 'prosedur', 'hoax', 'fitnah', 'percaya tni', 'croscek', 'berimbang', 'tindak tegas', 'fakta', 'memberantas', 'garda terdepan']
        
        found = []
        cluster = "Skeptis / Netral"
        for w in penyerang_ws:
            if w in t:
                found.append(w)
                cluster = "Penyerang"
        for w in pembela_ws:
            if w in t:
                found.append(w)
                cluster = "Pembela / Buzzer"
        return cluster, ", ".join(found) if found else "-"

    def proses_data(self):
        file_html = filedialog.askopenfilename(title="Pilih File HTML TikTok", filetypes=[("HTML files", "*.html *.htm")])
        if not file_html: return

        folder_files = os.path.splitext(file_html)[0] + "_files"
        self.status_var.set("Status: Sedang melakukan sinkronisasi TUXText...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            data_list = []
            # Mencari Wrapper Item Komentar (Induk dari Avatar dan Teks)
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    # 1. Ambil Username dari link <a>
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    full_url = link_tag['href']
                    username = "@" + full_url.split('@')[-1].split('?')[0]

                    # 2. Ambil Foto Avatar
                    img_tag = wrap.find('img')
                    photo_path = "https://via.placeholder.com/70?text=No+Photo"
                    if img_tag and img_tag.has_attr('src'):
                        photo_name = os.path.basename(img_tag['src']).split('?')[0]
                        check_path = os.path.join(folder_files, photo_name)
                        if os.path.exists(check_path):
                            photo_path = "file:///" + check_path.replace("\\", "/")

                    # 3. Ambil Komentar (TUXText logic)
                    # Mencari span dengan class TUXText di dalam wrapper yang sama
                    comment_tag = wrap.find('span', class_=re.compile(r'TUXText'))
                    isi = comment_tag.get_text(strip=True) if comment_tag else ""

                    if isi and len(isi) > 1:
                        cluster, indicator = self.analisis_sentimen(isi)
                        data_list.append({
                            "photo": photo_path,
                            "user": username,
                            "comment": isi,
                            "cluster": cluster,
                            "indicator": indicator,
                            "link": full_url
                        })
                except: continue

            if not data_list:
                messagebox.showwarning("Peringatan", "Data TUXText tidak ditemukan. Pastikan file HTML benar.")
                return

            # --- GENERATE HTML DASHBOARD ---
            html_template = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Sentinel TUX Intelligence Report</title>
                <style>
                    body {{ font-family: 'Segoe UI', Arial; background: #eceff1; padding: 25px; }}
                    .card {{ background: white; border-radius: 10px; padding: 15px; margin-bottom: 12px; 
                             display: flex; align-items: flex-start; box-shadow: 0 2px 5px rgba(0,0,0,0.1); border-left: 6px solid #90a4ae; }}
                    .Penyerang {{ border-left-color: #f44336; }}
                    .Pembela {{ border-left-color: #4caf50; }}
                    .avatar {{ width: 60px; height: 60px; border-radius: 50%; margin-right: 15px; border: 1px solid #ddd; flex-shrink: 0; }}
                    .username {{ font-weight: bold; color: #007bff; text-decoration: none; }}
                    .badge {{ float: right; font-size: 0.7em; padding: 2px 8px; border-radius: 10px; color: white; }}
                    .badge-Penyerang {{ background: #f44336; }}
                    .badge-Pembela {{ background: #4caf50; }}
                    .comment-box {{ margin-top: 5px; color: #333; font-size: 0.95em; line-height: 1.4; }}
                    .key-indicator {{ margin-top: 8px; font-size: 0.75em; color: #78909c; background: #f1f8e9; padding: 3px; display: inline-block; }}
                </style>
            </head>
            <body>
                <h2 style="text-align:center;">SENTINEL REPORT: TUXTEXT MAPPING</h2>
                <div style="max-width: 800px; margin: auto;">
            """

            for d in data_list:
                cls_short = d['cluster'].split(" ")[0]
                html_template += f"""
                    <div class="card {cls_short}">
                        <img src="{d['photo']}" class="avatar" onerror="this.src='https://via.placeholder.com/60?text=Error'">
                        <div style="flex-grow: 1;">
                            <span class="badge badge-{cls_short}">{d['cluster']}</span>
                            <a href="{d['link']}" target="_blank" class="username">{d['user']}</a>
                            <div class="comment-box">"{d['comment']}"</div>
                            <div class="key-indicator">🔑 Keyword: {d['indicator']}</div>
                        </div>
                    </div>
                """

            html_template += "</div></body></html>"

            save_path = filedialog.asksaveasfilename(title="Simpan Laporan TUXText", defaultextension=".html", initialfile="SENTINEL_TUX_REPORT.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_template)
                messagebox.showinfo("Berhasil", f"Mapping Selesai!\nBerhasil memproses {len(data_list)} komentar TUXText.")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", f"Fatal: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV34(root)
    root.mainloop()