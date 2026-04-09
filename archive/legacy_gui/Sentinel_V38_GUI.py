import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV38:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V38 - Ultimate Publisher & Actor Intelligence")
        self.root.geometry("600x450")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V38", font=("Helvetica", 22, "bold"), foreground="#0d47a1").pack(pady=5)
        ttk.Label(main_frame, text="Publisher Profiling + Clickable 3-Column Report", font=("Helvetica", 10)).pack(pady=5)

        self.btn_run = ttk.Button(main_frame, text="🚀 GENERATE FULL INTELLIGENCE REPORT", command=self.proses_data)
        self.btn_run.pack(pady=30, fill="x", ipady=15)

        self.status_var = tk.StringVar(value="Status: Siap memproses laporan final")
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

            # --- 1. IDENTIFIKASI PUBLISHER (TARGET) ---
            publisher_name = "@sumselfiveminutes"
            target_url = "https://www.tiktok.com/@sumselfiveminutes/photo/7602328798327098644"
            publisher_photo = "https://via.placeholder.com/80?text=Publisher"
            
            # Cari foto profil publisher (biasanya di bagian atas/header video)
            # Kita cari link profil publisher lalu ambil gambar di dalamnya
            pub_link_tag = soup.find('a', href=re.compile(rf'tiktok\.com/{publisher_name}'))
            if pub_link_tag:
                img_pub = pub_link_tag.find('img')
                if img_pub and img_pub.has_attr('src'):
                    p_img_name = os.path.basename(img_pub['src']).split('?')[0]
                    p_img_path = os.path.join(folder_files, p_img_name)
                    if os.path.exists(p_img_path):
                        publisher_photo = "file:///" + p_img_path.replace("\\", "/")

            # --- 2. SCRAPING KOMENTATOR ---
            data_list = []
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    # Ambil Link & Username
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    u_link = link_tag['href']
                    u_name = "@" + u_link.split('@')[-1].split('?')[0]
                    
                    # Ambil Foto Komentator
                    img_tag = wrap.find('img')
                    photo_path = "https://via.placeholder.com/50"
                    if img_tag and img_tag.has_attr('src'):
                        img_name = os.path.basename(img_tag['src']).split('?')[0]
                        check_path = os.path.join(folder_files, img_name)
                        if os.path.exists(check_path):
                            photo_path = "file:///" + check_path.replace("\\", "/")

                    # Ambil Komentar (TUXText)
                    comment_tag = wrap.find('span', class_=re.compile(r'TUXText'))
                    isi = comment_tag.get_text(strip=True) if comment_tag else ""

                    if isi:
                        cluster, indicator = self.analisis_sentimen(isi)
                        data_list.append({
                            "photo": photo_path, "user": u_name, 
                            "comment": isi, "cluster": cluster, 
                            "indicator": indicator, "url": u_link
                        })
                except: continue

            df = pd.DataFrame(data_list)
            counts = df['cluster'].value_counts().to_dict()

            # --- 3. GENERATE HTML EXECUTIVE REPORT ---
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Sentinel Intelligence Dashboard V38</title>
                <style>
                    body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f0f2f5; padding: 20px; }}
                    .publisher-section {{ background: #0d47a1; color: white; padding: 25px; border-radius: 15px; display: flex; align-items: center; margin-bottom: 25px; box-shadow: 0 4px 12px rgba(0,0,0,0.2); }}
                    .pub-avatar {{ width: 90px; height: 90px; border-radius: 50%; border: 4px solid #fff; margin-right: 25px; object-fit: cover; }}
                    .pub-info h2 {{ margin: 0; font-size: 1.8em; }}
                    .pub-info a {{ color: #ffeb3b; text-decoration: none; font-size: 0.9em; }}
                    
                    .stats-bar {{ display: flex; gap: 15px; margin-top: 15px; }}
                    .stat-item {{ background: rgba(255,255,255,0.15); padding: 8px 15px; border-radius: 8px; text-align: center; border: 1px solid rgba(255,255,255,0.2); flex: 1; }}
                    
                    .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
                    .col {{ background: #e2e8f0; padding: 15px; border-radius: 12px; min-height: 700px; }}
                    .col-header {{ padding: 12px; border-radius: 8px; color: white; text-align: center; font-weight: bold; margin-bottom: 15px; font-size: 1.1em; }}
                    
                    .card {{ background: white; border-radius: 10px; padding: 15px; margin-bottom: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); border-bottom: 3px solid #ddd; }}
                    .card:hover {{ transform: translateY(-3px); transition: 0.2s; box-shadow: 0 5px 10px rgba(0,0,0,0.1); }}
                    .actor-avatar {{ width: 50px; height: 50px; border-radius: 50%; margin-right: 12px; vertical-align: middle; border: 1px solid #eee; }}
                    .actor-user {{ font-weight: bold; color: #1565c0; text-decoration: none; font-size: 1.05em; }}
                    .actor-comment {{ margin-top: 10px; color: #333; font-style: italic; line-height: 1.5; border-left: 3px solid #eee; padding-left: 10px; }}
                    .actor-tag {{ display: inline-block; margin-top: 10px; font-size: 0.75em; background: #f1f3f4; padding: 3px 8px; border-radius: 5px; color: #5f6368; }}
                </style>
            </head>
            <body>
                <div class="publisher-section">
                    <img src="{publisher_photo}" class="pub-avatar" onerror="this.src='https://via.placeholder.com/90?text=Target'">
                    <div class="pub-info">
                        <h2>PUBLISHER: {publisher_name}</h2>
                        <a href="{target_url}" target="_blank">🔗 View Original Content on TikTok</a>
                        <div class="stats-bar">
                            <div class="stat-item"><b>{counts.get('Penyerang', 0)}</b><br><small>PENYERANG</small></div>
                            <div class="stat-item"><b>{counts.get('Pembela / Buzzer', 0)}</b><br><small>PEMBELA</small></div>
                            <div class="stat-item"><b>{counts.get('Skeptis / Netral', 0)}</b><br><small>SKEPTIS</small></div>
                        </div>
                    </div>
                </div>

                <div class="grid-3">
                    <div class="col">
                        <div class="col-header" style="background:#d32f2f;">🚨 DAFTAR PENYERANG</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="actor-avatar"><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a><div class="actor-comment">"{d["comment"]}"</div><div class="actor-tag">🔑 Keyword: {d["indicator"]}</div></div>' for d in data_list if d['cluster'] == 'Penyerang'])}
                    </div>
                    <div class="col">
                        <div class="col-header" style="background:#2e7d32;">🛡️ DAFTAR PEMBELA</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="actor-avatar"><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a><div class="actor-comment">"{d["comment"]}"</div><div class="actor-tag">🔑 Keyword: {d["indicator"]}</div></div>' for d in data_list if d['cluster'] == 'Pembela / Buzzer'])}
                    </div>
                    <div class="col">
                        <div class="col-header" style="background:#f9a825; color: #333;">⚖️ NETRAL / SKEPTIS</div>
                        {''.join([f'<div class="card"><img src="{d["photo"]}" class="actor-avatar"><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a><div class="actor-comment">"{d["comment"]}"</div><div class="actor-tag">🔑 Keyword: {d["indicator"]}</div></div>' for d in data_list if d['cluster'] == 'Skeptis / Netral'])}
                    </div>
                </div>
            </body>
            </html>
            """

            save_path = filedialog.asksaveasfilename(title="Simpan Laporan Akhir V38", defaultextension=".html", initialfile="SENTINEL_INTELLIGENCE_REPORT_V38.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_content)
                messagebox.showinfo("Sukses", "Laporan Intelijen Executive V38 Berhasil Dibuat!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV38(root)
    root.mainloop()