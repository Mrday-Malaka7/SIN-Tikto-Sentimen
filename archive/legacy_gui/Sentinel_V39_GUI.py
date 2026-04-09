import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV39:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V39 - Deep OSINT Intelligence")
        self.root.geometry("600x450")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V39", font=("Helvetica", 22, "bold"), foreground="#1b5e20").pack(pady=5)
        ttk.Label(main_frame, text="Deep Meta Scraping & Publisher Identification", font=("Helvetica", 10)).pack(pady=5)

        self.btn_run = ttk.Button(main_frame, text="📊 GENERATE OSINT REPORT", command=self.proses_data)
        self.btn_run.pack(pady=30, fill="x", ipady=15)

        self.status_var = tk.StringVar(value="Status: Siap membedah Meta Data & Komentar")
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
        self.status_var.set("Status: Scraping Meta Data & Publisher...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            # --- 1. SCRAPING META DATA (OSINT SECTION) ---
            meta_desc = soup.find("meta", property="og:description")
            description_text = meta_desc["content"] if meta_desc else "Deskripsi tidak ditemukan."
            
            meta_title = soup.find("meta", property="og:title")
            title_text = meta_title["content"] if meta_title else "sumselfiveminutes on TikTok"

            target_url = "https://www.tiktok.com/@sumselfiveminutes/photo/7602328798327098644"
            
            # --- 2. IDENTIFIKASI PUBLISHER AVATAR ---
            # Menggunakan nama file spesifik yang Anda berikan
            pub_photo_name = "7625fd9231dd0e5872b1d645659a8f97~tplv-tiktokx-cropcenter_100_100.jpeg"
            p_img_path = os.path.join(folder_files, pub_photo_name)
            
            if os.path.exists(p_img_path):
                publisher_photo = "file:///" + p_img_path.replace("\\", "/")
            else:
                publisher_photo = "https://via.placeholder.com/100?text=Sumsel"

            # --- 3. SCRAPING KOMENTAR ---
            data_list = []
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    u_link = link_tag['href']
                    u_name = "@" + u_link.split('@')[-1].split('?')[0]
                    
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

            # --- 4. GENERATE ENHANCED HTML ---
            html_final = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Sentinel Intelligence V39</title>
                <style>
                    body {{ font-family: 'Segoe UI', sans-serif; background: #f4f7f6; padding: 30px; color: #2c3e50; }}
                    .publisher-header {{ background: white; padding: 30px; border-radius: 20px; display: flex; align-items: flex-start; margin-bottom: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.08); border-top: 8px solid #1b5e20; }}
                    .pub-avatar {{ width: 110px; height: 110px; border-radius: 50%; border: 4px solid #e8f5e9; margin-right: 30px; object-fit: cover; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }}
                    .pub-details {{ flex: 1; }}
                    .pub-details h1 {{ margin: 0; color: #1b5e20; font-size: 1.8em; }}
                    .pub-details p {{ font-size: 0.95em; line-height: 1.6; color: #546e7a; margin-top: 10px; background: #f9fbf9; padding: 15px; border-radius: 10px; border-left: 4px solid #81c784; }}
                    
                    .stats-container {{ display: flex; gap: 15px; margin-top: 20px; }}
                    .stat-box {{ flex: 1; padding: 15px; border-radius: 12px; text-align: center; color: white; font-weight: bold; font-size: 1.1em; }}
                    
                    .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 25px; }}
                    .col {{ background: #eceff1; padding: 20px; border-radius: 15px; min-height: 600px; }}
                    .col-h {{ padding: 12px; border-radius: 10px; color: white; text-align: center; font-weight: bold; margin-bottom: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                    
                    .card {{ background: white; border-radius: 12px; padding: 15px; margin-bottom: 15px; box-shadow: 0 2px 8px rgba(0,0,0,0.04); }}
                    .actor-avatar {{ width: 45px; height: 45px; border-radius: 50%; margin-right: 12px; vertical-align: middle; }}
                    .actor-user {{ font-weight: bold; color: #0288d1; text-decoration: none; }}
                    .actor-comment {{ margin-top: 10px; font-size: 0.9em; line-height: 1.4; color: #37474f; font-style: italic; }}
                </style>
            </head>
            <body>
                <div class="publisher-header">
                    <img src="{publisher_photo}" class="pub-avatar" onerror="this.src='https://via.placeholder.com/110?text=Sumsel'">
                    <div class="pub-details">
                        <h1>{title_text}</h1>
                        <small>Target: <a href="{target_url}" target="_blank">{target_url}</a></small>
                        <p><b>INTEL DESKRIPSI (Meta):</b><br>{description_text}</p>
                        
                        <div class="stats-container">
                            <div class="stat-box" style="background:#e53935;">{counts.get('Penyerang', 0)}<br><small>PENYERANG</small></div>
                            <div class="stat-box" style="background:#43a047;">{counts.get('Pembela / Buzzer', 0)}<br><small>PEMBELA</small></div>
                            <div class="stat-box" style="background:#ffb300;">{counts.get('Skeptis / Netral', 0)}<br><small>NETRAL</small></div>
                        </div>
                    </div>
                </div>

                <div class="grid-3">
                    <div class="col">
                        <div class="col-header col-h" style="background:#e53935;">🚨 DAFTAR PENYERANG</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="actor-avatar"><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a><div class="actor-comment">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Penyerang'])}
                    </div>
                    <div class="col">
                        <div class="col-header col-h" style="background:#43a047;">🛡️ DAFTAR PEMBELA</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="actor-avatar"><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a><div class="actor-comment">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Pembela / Buzzer'])}
                    </div>
                    <div class="col">
                        <div class="col-header col-h" style="background:#ffb300; color:#333;">⚖️ NETRAL / SKEPTIS</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="actor-avatar"><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a><div class="actor-comment">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Skeptis / Netral'])}
                    </div>
                </div>
            </body>
            </html>
            """

            save_path = filedialog.asksaveasfilename(title="Simpan Laporan Deep OSINT", defaultextension=".html", initialfile="SENTINEL_DEEP_OSINT_V39.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_final)
                messagebox.showinfo("Sukses", "Laporan Deep OSINT Berhasil Dibuat!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV39(root)
    root.mainloop()