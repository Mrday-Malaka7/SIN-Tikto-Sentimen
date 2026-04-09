import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV36:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V36 - Final Executive Dashboard")
        self.root.geometry("600x450")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V36", font=("Helvetica", 22, "bold"), foreground="#1a237e").pack(pady=5)
        ttk.Label(main_frame, text="Summary Link & Clickable 3-Column Dashboard", font=("Helvetica", 10)).pack(pady=5)

        self.btn_run = ttk.Button(main_frame, text="📊 GENERATE FINAL REPORT", command=self.proses_data)
        self.btn_run.pack(pady=30, fill="x", ipady=15)

        self.status_var = tk.StringVar(value="Status: Siap memproses data intelijen")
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
        self.status_var.set("Status: Sinkronisasi Data & Link...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            data_list = []
            target_url = "https://www.tiktok.com/@sumselfiveminutes/photo/7602328798327098644"
            
            # Mencari Item Komentar
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    # Ambil Link & Username
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    full_link = link_tag['href']
                    username = "@" + full_link.split('@')[-1].split('?')[0]
                    
                    # Ambil Foto
                    img_tag = wrap.find('img')
                    photo_path = "https://via.placeholder.com/50"
                    if img_tag and img_tag.has_attr('src'):
                        photo_name = os.path.basename(img_tag['src']).split('?')[0]
                        check_path = os.path.join(folder_files, photo_name)
                        if os.path.exists(check_path):
                            photo_path = "file:///" + check_path.replace("\\", "/")

                    # Ambil Komentar (TUXText)
                    comment_tag = wrap.find('span', class_=re.compile(r'TUXText'))
                    isi = comment_tag.get_text(strip=True) if comment_tag else ""

                    if isi:
                        cluster, indicator = self.analisis_sentimen(isi)
                        data_list.append({
                            "photo": photo_path, "user": username, 
                            "comment": isi, "cluster": cluster, 
                            "indicator": indicator, "url": full_link
                        })
                except: continue

            df = pd.DataFrame(data_list)
            counts = df['cluster'].value_counts().to_dict()

            # --- GENERATE HTML ---
            html_final = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Sentinel Executive V36</title>
                <style>
                    body {{ font-family: 'Segoe UI', Arial; background: #f0f2f5; padding: 25px; color: #333; }}
                    .summary-box {{ background: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); margin-bottom: 30px; border-left: 10px solid #1a237e; }}
                    .stats-container {{ display: flex; gap: 15px; margin-top: 15px; }}
                    .stat-card {{ flex: 1; padding: 15px; border-radius: 8px; text-align: center; color: white; font-weight: bold; }}
                    .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
                    .col {{ background: #e2e8f0; padding: 15px; border-radius: 10px; min-height: 600px; }}
                    .col-h {{ padding: 10px; border-radius: 6px; color: white; text-align: center; font-weight: bold; margin-bottom: 15px; }}
                    .card {{ background: white; border-radius: 8px; padding: 12px; margin-bottom: 12px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); transition: 0.2s; }}
                    .card:hover {{ transform: scale(1.02); }}
                    .avatar {{ width: 45px; height: 45px; border-radius: 50%; margin-right: 12px; vertical-align: middle; border: 1px solid #ddd; }}
                    .username {{ font-weight: bold; color: #1e88e5; text-decoration: none; }}
                    .username:hover {{ text-decoration: underline; }}
                    .comment-box {{ font-size: 0.9em; margin-top: 8px; line-height: 1.4; color: #444; font-style: italic; }}
                    .key {{ font-size: 0.75em; color: #666; background: #f1f1f1; padding: 2px 6px; border-radius: 4px; margin-top: 8px; display: inline-block; }}
                </style>
            </head>
            <body>
                <div class="summary-box">
                    <h2 style="margin:0;">SENTINEL INTELLIGENCE REPORT</h2>
                    <p style="margin:5px 0;">Target Investigasi: <a href="{target_url}" target="_blank" style="color:#d32f2f;">{target_url}</a></p>
                    <div class="stats-container">
                        <div class="stat-card" style="background:#ef5350;">{counts.get('Penyerang', 0)}<br>Penyerang</div>
                        <div class="stat-card" style="background:#66bb6a;">{counts.get('Pembela / Buzzer', 0)}<br>Pembela</div>
                        <div class="stat-card" style="background:#ffca28; color:#333;">{counts.get('Skeptis / Netral', 0)}<br>Skeptis</div>
                    </div>
                </div>

                <div class="grid-3">
                    <div class="col">
                        <div class="col-h" style="background:#d32f2f;">🚨 PENYERANG (OPOSISI)</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="avatar"><a href="{d["url"]}" target="_blank" class="username">{d["user"]}</a><div class="comment-box">"{d["comment"]}"</div><div class="key">🔑 {d["indicator"]}</div></div>' for d in data_list if d['cluster'] == 'Penyerang'])}
                    </div>
                    <div class="col">
                        <div class="col-h" style="background:#2e7d32;">🛡️ PEMBELA (BUZZER)</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="avatar"><a href="{d["url"]}" target="_blank" class="username">{d["user"]}</a><div class="comment-box">"{d["comment"]}"</div><div class="key">🔑 {d["indicator"]}</div></div>' for d in data_list if d['cluster'] == 'Pembela / Buzzer'])}
                    </div>
                    <div class="col">
                        <div class="col-h" style="background:#f9a825; color:#333;">⚖️ NETRAL / SKEPTIS</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="avatar"><a href="{d["url"]}" target="_blank" class="username">{d["user"]}</a><div class="comment-box">"{d["comment"]}"</div><div class="key">🔑 {d["indicator"]}</div></div>' for d in data_list if d['cluster'] == 'Skeptis / Netral'])}
                    </div>
                </div>
            </body>
            </html>
            """

            save_path = filedialog.asksaveasfilename(title="Simpan Final Dashboard", defaultextension=".html", initialfile="SENTINEL_FINAL_REPORT_V36.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_final)
                messagebox.showinfo("Berhasil", "Laporan Final 3 Kolom telah siap!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV36(root)
    root.mainloop()