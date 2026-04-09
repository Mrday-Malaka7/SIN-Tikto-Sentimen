import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV42:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V42 - Intelligence Command Center")
        self.root.geometry("600x500")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V42", font=("Helvetica", 24, "bold"), foreground="#1b5e20").pack(pady=5)
        ttk.Label(main_frame, text="Full Meta-Data Scraping & Chrono-OSINT", font=("Helvetica", 10)).pack(pady=5)

        self.btn_run = ttk.Button(main_frame, text="📊 GENERATE COMMAND REPORT", command=self.proses_data)
        self.btn_run.pack(pady=30, fill="x", ipady=20)

        self.status_var = tk.StringVar(value="Status: Standby - Siap mengekstrak Meta Data")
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
        self.status_var.set("Status: Deep Scraping Meta Data...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            # --- 1. DEEP META SCRAPING (SUMMARY SECTION) ---
            def get_meta(name=None, prop=None):
                tag = None
                if name: tag = soup.find("meta", attrs={"name": name})
                if prop: tag = soup.find("meta", attrs={"property": prop})
                return tag["content"] if tag else "-"

            meta_data = {
                "keywords": get_meta(name="keywords"),
                "description_short": get_meta(name="description"), # 1804 Likes, 449 Comments...
                "description_long": get_meta(prop="og:description"), # Investigasi AAB...
                "title": get_meta(prop="og:title"),
                "canonical": soup.find("link", rel="canonical")["href"] if soup.find("link", rel="canonical") else "-",
                "image_target": get_meta(prop="og:image")
            }

            # Publisher TimeStamp (Sesuai Saran: 2-3)
            pub_time_val = "N/A"
            pub_info_div = soup.find('div', class_=re.compile(r'DivCreatorInfoContainer'))
            if pub_info_div:
                time_span = pub_info_div.find('span', string=re.compile(r'·'))
                if time_span:
                    pub_time_val = time_span.get_text(strip=True).replace('·', '').strip()

            # Publisher Avatar (Spesifik)
            pub_photo_name = "7625fd9231dd0e5872b1d645659a8f97~tplv-tiktokx-cropcenter_100_100.jpeg"
            p_img_path = os.path.join(folder_files, pub_photo_name)
            publisher_photo = "file:///" + p_img_path.replace("\\", "/") if os.path.exists(p_img_path) else meta_data["image_target"]

            # --- 2. KOMENTATOR SCRAPING ---
            data_list = []
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    u_name = "@" + link_tag['href'].split('@')[-1].split('?')[0]
                    
                    # Avatar Komentator
                    img_tag = wrap.find('img')
                    photo_path = "https://via.placeholder.com/50"
                    if img_tag and img_tag.has_attr('src'):
                        img_name = os.path.basename(img_tag['src']).split('?')[0]
                        if os.path.exists(os.path.join(folder_files, img_name)):
                            photo_path = "file:///" + os.path.join(folder_files, img_name).replace("\\", "/")

                    # TimeStamp Komentator (Sesuai Saran: 2-5)
                    time_tag = wrap.find('span', style=re.compile(r'color:\s*var\(--ui-text-placeholder\)'))
                    c_time = time_tag.get_text(strip=True) if time_tag else "N/A"

                    # Isi Komentar
                    comment_tag = wrap.find('span', class_=re.compile(r'TUXText'))
                    isi = comment_tag.get_text(strip=True) if comment_tag else ""

                    if isi:
                        cluster, indicator = self.analisis_sentimen(isi)
                        data_list.append({"photo": photo_path, "user": u_name, "comment": isi, "cluster": cluster, "indicator": indicator, "url": link_tag['href'], "time": c_time})
                except: continue

            df = pd.DataFrame(data_list)
            counts = df['cluster'].value_counts().to_dict()

            # --- 3. GENERATE COMMAND CENTER HTML ---
            html_final = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Sentinel Intelligence V42</title>
                <style>
                    body {{ font-family: 'Segoe UI', Arial; background: #f4f7f6; padding: 25px; color: #333; }}
                    .summary-box {{ background: white; border-radius: 15px; padding: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); border-top: 10px solid #1b5e20; margin-bottom: 30px; }}
                    .header-flex {{ display: flex; align-items: flex-start; gap: 25px; }}
                    .pub-avatar {{ width: 120px; height: 120px; border-radius: 50%; border: 5px solid #e8f5e9; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }}
                    .meta-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px; font-size: 0.85em; }}
                    .meta-item {{ background: #f9fbf9; padding: 12px; border-radius: 8px; border: 1px solid #e0e0e0; }}
                    .keywords-box {{ background: #fffde7; padding: 10px; border-radius: 8px; margin-top: 15px; font-size: 0.85em; border: 1px dashed #fbc02d; }}
                    
                    .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
                    .col {{ background: #eceff1; padding: 15px; border-radius: 15px; min-height: 800px; }}
                    .col-h {{ padding: 12px; border-radius: 8px; color: white; text-align: center; font-weight: bold; margin-bottom: 15px; }}
                    .card {{ background: white; border-radius: 12px; padding: 15px; margin-bottom: 12px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); }}
                    .actor-meta {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
                    .actor-avatar {{ width: 45px; height: 45px; border-radius: 50%; }}
                    .actor-time {{ font-size: 0.75em; color: #757575; font-weight: bold; }}
                    .comment-text {{ font-size: 0.9em; line-height: 1.5; color: #263238; font-style: italic; border-left: 3px solid #eee; padding-left: 10px; }}
                </style>
            </head>
            <body>
                <div class="summary-box">
                    <div class="header-flex">
                        <img src="{publisher_photo}" class="pub-avatar" onerror="this.src='https://via.placeholder.com/120'">
                        <div style="flex:1;">
                            <h1 style="margin:0; color:#1b5e20;">{meta_data['title']}</h1>
                            <p style="margin:5px 0; font-size:0.9em;">🔗 <b>URL:</b> <a href="{meta_data['canonical']}" target="_blank">{meta_data['canonical']}</a></p>
                            <span style="background:#1b5e20; color:white; padding:4px 12px; border-radius:20px; font-size:0.8em;">📅 Post Date: {pub_time_val}</span>
                            
                            <div class="meta-grid">
                                <div class="meta-item"><b>Engagement:</b><br>{meta_data['description_short']}</div>
                                <div class="meta-item"><b>Investigation Context:</b><br>{meta_data['description_long']}</div>
                            </div>
                        </div>
                    </div>
                    <div class="keywords-box">
                        <b>🔍 OSINT Keywords:</b> {meta_data['keywords']}
                    </div>
                </div>

                <div class="grid-3">
                    <div class="col" style="border-top: 5px solid #d32f2f;">
                        <div class="col-h" style="background:#d32f2f;">🚨 PENYERANG ({counts.get('Penyerang', 0)})</div>
                        {''.join([f'<div class="card"><div class="actor-meta"><div><img src="{d["photo"]}" class="actor-avatar"> <a href="{d["url"]}" target="_blank" style="text-decoration:none; color:#0277bd; font-weight:bold;">{d["user"]}</a></div><span class="actor-time">🕒 {d["time"]}</span></div><div class="comment-text">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Penyerang'])}
                    </div>
                    <div class="col" style="border-top: 5px solid #2e7d32;">
                        <div class="col-h" style="background:#2e7d32;">🛡️ PEMBELA ({counts.get('Pembela / Buzzer', 0)})</div>
                        {''.join([f'<div class="card"><div class="actor-meta"><div><img src="{d["photo"]}" class="actor-avatar"> <a href="{d["url"]}" target="_blank" style="text-decoration:none; color:#2e7d32; font-weight:bold;">{d["user"]}</a></div><span class="actor-time">🕒 {d["time"]}</span></div><div class="comment-text">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Pembela / Buzzer'])}
                    </div>
                    <div class="col" style="border-top: 5px solid #fbc02d;">
                        <div class="col-h" style="background:#fbc02d; color:#333;">⚖️ NETRAL ({counts.get('Skeptis / Netral', 0)})</div>
                        {''.join([f'<div class="card"><div class="actor-meta"><div><img src="{d["photo"]}" class="actor-avatar"> <a href="{d["url"]}" target="_blank" style="text-decoration:none; color:#455a64; font-weight:bold;">{d["user"]}</a></div><span class="actor-time">🕒 {d["time"]}</span></div><div class="comment-text">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Skeptis / Netral'])}
                    </div>
                </div>
            </body>
            </html>
            """

            save_path = filedialog.asksaveasfilename(title="Simpan Intelligence Report V42", defaultextension=".html", initialfile="SENTINEL_COMMAND_V42.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_final)
                messagebox.showinfo("Sukses", "Laporan Intelijen Komplit V42 Telah Dibuat!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", f"Gagal memproses: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV42(root)
    root.mainloop()