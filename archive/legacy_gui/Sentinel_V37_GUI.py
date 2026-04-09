import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV37:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V37 - Intelligence Publisher Edition")
        self.root.geometry("600x450")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V37", font=("Helvetica", 22, "bold"), foreground="#b71c1c").pack(pady=5)
        ttk.Label(main_frame, text="Publisher Profiling & 3-Column Visual Report", font=("Helvetica", 10)).pack(pady=5)

        self.btn_run = ttk.Button(main_frame, text="📊 GENERATE FULL INTELLIGENCE REPORT", command=self.proses_data)
        self.btn_run.pack(pady=30, fill="x", ipady=15)

        self.status_var = tk.StringVar(value="Status: Siap memproses target")
        ttk.Label(main_frame, textvariable=self.status_var, font=("Helvetica", 9, "italic")).pack(pady=10)

    def analisis_sentimen(self, teks):
        t = teks.lower()
        penyerang_ws = ['gatot', 'ponto', 'sunarko', 'beking', 'ijo', 'mafia', 'ilegal', 'oknum', 'bobrok', 'suci', 'salahin', 'uang haram', 'audit']
        pembela_ws = ['profesional', 'bersih', 'disiplin', 'prosedur', 'hoax', 'fitnah', 'percaya tni', 'croscek', 'berimbang', 'tindak tegas', 'fakta', 'garda terdepan']
        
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
        self.status_var.set("Status: Mengidentifikasi Publisher & Aktor...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            # --- IDENTIFIKASI PUBLISHER ---
            publisher_name = "@sumselfiveminutes"
            publisher_photo = "https://via.placeholder.com/80?text=Sumsel"
            target_url = "https://www.tiktok.com/@sumselfiveminutes/photo/7602328798327098644"
            
            # Cari foto publisher di dalam file HTML (mencari img yang src-nya mengandung ID publisher jika ada)
            all_imgs = soup.find_all('img')
            for img in all_imgs:
                if img.has_attr('src') and "_files" in img['src']:
                    # Logika: Biasanya img pertama atau img dengan class tertentu adalah publisher
                    if "ImgAvatar" in str(img.get('class', [])):
                        p_name = os.path.basename(img['src']).split('?')[0]
                        p_path = os.path.join(folder_files, p_name)
                        if os.path.exists(p_path):
                            publisher_photo = "file:///" + p_path.replace("\\", "/")
                            break

            # --- SCRAPING KOMENTAR ---
            data_list = []
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    u_link = link_tag['href']
                    u_name = "@" + u_link.split('@')[-1].split('?')[0]
                    
                    # Abaikan jika itu akun publisher sendiri di kolom komentar (opsional)
                    # if u_name == publisher_name: continue 

                    img_tag = wrap.find('img')
                    photo_path = "https://via.placeholder.com/50"
                    if img_tag and img_tag.has_attr('src'):
                        img_name = os.path.basename(img_tag['src']).split('?')[0]
                        check_path = os.path.join(folder_files, img_name)
                        if os.path.exists(check_path):
                            photo_path = "file:///" + check_path.replace("\\", "/")

                    comment_tag = wrap.find('span', class_=re.compile(r'TUXText'))
                    isi = comment_tag.get_text(strip=True) if comment_tag else ""

                    if isi:
                        cluster, indicator = self.analisis_sentimen(isi)
                        data_list.append({"photo": photo_path, "user": u_name, "comment": isi, "cluster": cluster, "indicator": indicator, "url": u_link})
                except: continue

            df = pd.DataFrame(data_list)
            counts = df['cluster'].value_counts().to_dict()

            # --- HTML GENERATION ---
            html_final = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Sentinel Intelligence V37</title>
                <style>
                    body {{ font-family: 'Segoe UI', sans-serif; background: #f4f4f9; padding: 25px; }}
                    .publisher-header {{ background: #1a237e; color: white; padding: 20px; border-radius: 15px; display: flex; align-items: center; margin-bottom: 25px; box-shadow: 0 4px 10px rgba(0,0,0,0.2); }}
                    .pub-avatar {{ width: 80px; height: 80px; border-radius: 50%; border: 3px solid white; margin-right: 20px; object-fit: cover; }}
                    .summary-grid {{ display: flex; gap: 15px; margin-top: 15px; width: 100%; }}
                    .sum-card {{ flex: 1; background: rgba(255,255,255,0.1); padding: 10px; border-radius: 8px; text-align: center; border: 1px solid rgba(255,255,255,0.2); }}
                    
                    .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
                    .col {{ background: #e9ecef; padding: 15px; border-radius: 12px; min-height: 600px; }}
                    .col-h {{ padding: 12px; border-radius: 8px; color: white; text-align: center; font-weight: bold; margin-bottom: 15px; font-size: 1.1em; }}
                    .card {{ background: white; border-radius: 8px; padding: 12px; margin-bottom: 12px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }}
                    .avatar {{ width: 45px; height: 45px; border-radius: 50%; margin-right: 12px; vertical-align: middle; border: 1px solid #ddd; }}
                    .username {{ font-weight: bold; color: #1e88e5; text-decoration: none; }}
                    .comment-box {{ font-size: 0.9em; margin-top: 8px; color: #333; font-style: italic; line-height: 1.4; }}
                    .key {{ font-size: 0.7em; background: #f1f1f1; padding: 2px 6px; border-radius: 4px; margin-top: 8px; display: inline-block; }}
                </style>
            </head>
            <body>
                <div class="publisher-header">
                    <img src="{publisher_photo}" class="pub-avatar" onerror="this.src='https://via.placeholder.com/80?text=Publisher'">
                    <div style="flex-grow: 1;">
                        <h2 style="margin:0;">TARGET: {publisher_name}</h2>
                        <p style="margin:5px 0; font-size: 0.9em; opacity: 0.9;">Source: <a href="{target_url}" target="_blank" style="color: #ffeb3b;">{target_url}</a></p>
                        <div class="summary-grid">
                            <div class="sum-card"><b>{counts.get('Penyerang', 0)}</b><br><small>Penyerang</small></div>
                            <div class="sum-card"><b>{counts.get('Pembela / Buzzer', 0)}</b><br><small>Pembela</small></div>
                            <div class="sum-card"><b>{counts.get('Skeptis / Netral', 0)}</b><br><small>Netral</small></div>
                        </div>
                    </div>
                </div>

                <div class="grid-3">
                    <div class="col">
                        <div class="col-h" style="background:#c62828;">🚨 DAFTAR PENYERANG</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="avatar"><a href="{d["url"]}" target="_blank" class="username">{d["user"]}</a><div class="comment-box">"{d["comment"]}"</div><div class="key">🔑 {d["indicator"]}</div></div>' for d in data_list if d['cluster'] == 'Penyerang'])}
                    </div>
                    <div class="col">
                        <div class="col-h" style="background:#2e7d32;">🛡️ DAFTAR PEMBELA</div>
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

            save_path = filedialog.asksaveasfilename(title="Simpan Laporan Akhir", defaultextension=".html", initialfile="SENTINEL_EXECUTIVE_FINAL_V37.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_final)
                messagebox.showinfo("Sukses", "Laporan Intelijen Final Berhasil Dibuat!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV37(root)
    root.mainloop()