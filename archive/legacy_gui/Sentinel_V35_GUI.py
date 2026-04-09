import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV35:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V35 - Executive Intelligence Dashboard")
        self.root.geometry("600x450")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V35", font=("Helvetica", 20, "bold"), foreground="#2c3e50").pack(pady=5)
        ttk.Label(main_frame, text="Summary & 3-Column Cluster Dashboard", font=("Helvetica", 10)).pack(pady=5)

        self.btn_run = ttk.Button(main_frame, text="🚀 GENERATE EXECUTIVE REPORT", command=self.proses_data)
        self.btn_run.pack(pady=30, fill="x", ipady=15)

        self.status_var = tk.StringVar(value="Status: Siap membuat laporan 3 kolom")
        ttk.Label(main_frame, textvariable=self.status_var, font=("Helvetica", 9, "italic")).pack(pady=10)

    def analisis_sentimen(self, teks):
        t = teks.lower()
        penyerang_ws = ['gatot', 'ponto', 'sunarko', 'beking', 'ijo', 'mafia', 'ilegal', 'oknum', 'bobrok', 'suci', 'salahin', 'uang haram', 'audit']
        pembela_ws = ['profesional', 'bersih', 'disiplin', 'prosedur', 'hoax', 'fitnah', 'percaya tni', 'croscek', 'berimbang', 'tindak tegas', 'fakta']
        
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
        self.status_var.set("Status: Memproses Summary & Grid 3 Kolom...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            data_list = []
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    username = "@" + link_tag['href'].split('@')[-1].split('?')[0]
                    
                    img_tag = wrap.find('img')
                    photo_path = "https://via.placeholder.com/50"
                    if img_tag and img_tag.has_attr('src'):
                        photo_name = os.path.basename(img_tag['src']).split('?')[0]
                        check_path = os.path.join(folder_files, photo_name)
                        if os.path.exists(check_path):
                            photo_path = "file:///" + check_path.replace("\\", "/")

                    comment_tag = wrap.find('span', class_=re.compile(r'TUXText'))
                    isi = comment_tag.get_text(strip=True) if comment_tag else ""

                    if isi:
                        cluster, indicator = self.analisis_sentimen(isi)
                        data_list.append({"photo": photo_path, "user": username, "comment": isi, "cluster": cluster, "indicator": indicator})
                except: continue

            df = pd.DataFrame(data_list)
            summary = df['cluster'].value_counts().to_dict()

            # --- HTML GENERATION ---
            html_res = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Sentinel Executive Report V35</title>
                <style>
                    body {{ font-family: 'Segoe UI', Tahoma; background: #f8f9fa; padding: 20px; }}
                    .summary-sec {{ display: flex; gap: 20px; margin-bottom: 30px; justify-content: center; }}
                    .sum-card {{ background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); text-align: center; min-width: 150px; border-top: 5px solid #ccc; }}
                    .grid-container {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; align-items: start; }}
                    .column {{ background: #ebedef; padding: 15px; border-radius: 8px; min-height: 500px; }}
                    .col-title {{ text-align: center; font-weight: bold; margin-bottom: 15px; padding: 10px; border-radius: 5px; color: white; }}
                    .card {{ background: white; border-radius: 8px; padding: 12px; margin-bottom: 10px; font-size: 0.85em; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
                    .avatar {{ width: 40px; height: 40px; border-radius: 50%; object-fit: cover; margin-right: 10px; vertical-align: middle; }}
                    .username {{ font-weight: bold; color: #007bff; }}
                    .comment {{ margin-top: 8px; color: #333; font-style: italic; }}
                    .tag {{ font-size: 0.7em; background: #eee; padding: 2px 5px; border-radius: 4px; display: inline-block; margin-top: 5px; }}
                </style>
            </head>
            <body>
                <h2 style="text-align:center;">SENTINEL EXECUTIVE SUMMARY</h2>
                
                <div class="summary-sec">
                    <div class="sum-card" style="border-top-color: #f44336;"><h3>{summary.get('Penyerang', 0)}</h3><p>Penyerang</p></div>
                    <div class="sum-card" style="border-top-color: #4caf50;"><h3>{summary.get('Pembela / Buzzer', 0)}</h3><p>Pembela</p></div>
                    <div class="sum-card" style="border-top-color: #ffc107;"><h3>{summary.get('Skeptis / Netral', 0)}</h3><p>Netral</p></div>
                </div>

                <div class="grid-container">
                    <div class="column">
                        <div class="col-title" style="background:#f44336;">🚨 DAFTAR PENYERANG</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="avatar"><span class="username">{d["user"]}</span><div class="comment">"{d["comment"]}"</div><div class="tag">🔑 {d["indicator"]}</div></div>' for d in data_list if d['cluster'] == 'Penyerang'])}
                    </div>
                    <div class="column">
                        <div class="col-title" style="background:#4caf50;">🛡️ DAFTAR PEMBELA</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="avatar"><span class="username">{d["user"]}</span><div class="comment">"{d["comment"]}"</div><div class="tag">🔑 {d["indicator"]}</div></div>' for d in data_list if d['cluster'] == 'Pembela / Buzzer'])}
                    </div>
                    <div class="column">
                        <div class="col-title" style="background:#ffc107; color:#333;">⚖️ SKEPTIS / NETRAL</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="avatar"><span class="username">{d["user"]}</span><div class="comment">"{d["comment"]}"</div><div class="tag">🔑 {d["indicator"]}</div></div>' for d in data_list if d['cluster'] == 'Skeptis / Netral'])}
                    </div>
                </div>
            </body>
            </html>
            """

            save_path = filedialog.asksaveasfilename(title="Simpan Laporan Executive", defaultextension=".html", initialfile="SENTINEL_EXECUTIVE_V35.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_res)
                messagebox.showinfo("Berhasil", "Laporan Executive 3 Kolom Selesai!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV35(root)
    root.mainloop()