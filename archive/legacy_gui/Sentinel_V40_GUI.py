import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV40:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V40 - Temporal Intelligence")
        self.root.geometry("600x450")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V40", font=("Helvetica", 22, "bold"), foreground="#bf360c").pack(pady=5)
        ttk.Label(main_frame, text="Publisher Date + Comment Timestamps", font=("Helvetica", 10)).pack(pady=5)

        self.btn_run = ttk.Button(main_frame, text="📊 GENERATE TIMELINE REPORT", command=self.proses_data)
        self.btn_run.pack(pady=30, fill="x", ipady=15)

        self.status_var = tk.StringVar(value="Status: Siap memetakan waktu & narasi")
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
        self.status_var.set("Status: Menarik data kronologi...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            # --- 1. PUBLISHER & CONTENT DATE ---
            # TikTok menyimpan waktu upload di meta property="og:updated_time" atau script json
            # Jika tidak ada, kita coba ambil dari teks deskripsi (biasanya ada info 2024-xx-xx)
            pub_date = "Waktu Upload Tidak Terdeteksi"
            meta_date = soup.find("meta", property="og:updated_time") or soup.find("meta", itemprop="uploadDate")
            if meta_date:
                pub_date = meta_date["content"].split('T')[0] # Ambil tanggal saja

            publisher_name = "@sumselfiveminutes"
            target_url = "https://www.tiktok.com/@sumselfiveminutes/photo/7602328798327098644"
            
            # Foto Publisher (Spesifik sesuai permintaan)
            pub_photo_name = "7625fd9231dd0e5872b1d645659a8f97~tplv-tiktokx-cropcenter_100_100.jpeg"
            p_img_path = os.path.join(folder_files, pub_photo_name)
            publisher_photo = "file:///" + p_img_path.replace("\\", "/") if os.path.exists(p_img_path) else "https://via.placeholder.com/100"

            # --- 2. SCRAPING KOMENTAR + TIMESTAMP ---
            data_list = []
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    # Username & Link
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    u_link = link_tag['href']
                    u_name = "@" + u_link.split('@')[-1].split('?')[0]
                    
                    # Timestamp Komentar (Biasanya di span dengan class TUXText--color-tertiary atau similar)
                    time_tag = wrap.find('span', class_=re.compile(r'TUXText--color-tertiary|SpanTime'))
                    t_stamp = time_tag.get_text(strip=True) if time_tag else "N/A"

                    # Isi Komentar
                    comment_tag = wrap.find('span', class_=re.compile(r'TUXText'))
                    isi = comment_tag.get_text(strip=True) if comment_tag else ""

                    # Foto
                    img_tag = wrap.find('img')
                    photo_path = "https://via.placeholder.com/50"
                    if img_tag and img_tag.has_attr('src'):
                        img_name = os.path.basename(img_tag['src']).split('?')[0]
                        check_path = os.path.join(folder_files, img_name)
                        if os.path.exists(check_path):
                            photo_path = "file:///" + check_path.replace("\\", "/")

                    if isi:
                        cluster, indicator = self.analisis_sentimen(isi)
                        data_list.append({
                            "photo": photo_path, "user": u_name, 
                            "comment": isi, "cluster": cluster, 
                            "indicator": indicator, "url": u_link,
                            "timestamp": t_stamp
                        })
                except: continue

            df = pd.DataFrame(data_list)
            counts = df['cluster'].value_counts().to_dict()

            # --- 3. HTML GENERATION ---
            html_final = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Sentinel Temporal V40</title>
                <style>
                    body {{ font-family: 'Segoe UI', sans-serif; background: #fafafa; padding: 25px; }}
                    .pub-header {{ background: #263238; color: white; padding: 25px; border-radius: 15px; display: flex; align-items: center; margin-bottom: 25px; }}
                    .pub-avatar {{ width: 100px; height: 100px; border-radius: 50%; border: 3px solid #ff5722; margin-right: 25px; }}
                    .time-badge {{ background: #ff5722; color: white; padding: 4px 12px; border-radius: 20px; font-size: 0.8em; margin-top: 10px; display: inline-block; }}
                    
                    .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
                    .col {{ background: #f1f3f4; padding: 15px; border-radius: 12px; border-top: 5px solid #ccc; }}
                    .card {{ background: white; border-radius: 10px; padding: 15px; margin-bottom: 12px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); }}
                    .actor-time {{ font-size: 0.75em; color: #9e9e9e; display: block; margin-bottom: 5px; }}
                    .actor-user {{ font-weight: bold; color: #0277bd; text-decoration: none; }}
                    .actor-comment {{ font-size: 0.9em; margin-top: 8px; line-height: 1.4; color: #424242; }}
                </style>
            </head>
            <body>
                <div class="pub-header">
                    <img src="{publisher_photo}" class="pub-avatar">
                    <div>
                        <h2 style="margin:0;">{publisher_name}</h2>
                        <a href="{target_url}" style="color:#81d4fa; font-size:0.8em;">{target_url}</a><br>
                        <span class="time-badge">📅 Konten Dibuat: {pub_date}</span>
                    </div>
                </div>

                <div class="grid-3">
                    <div class="col" style="border-top-color: #d32f2f;">
                        <h3 style="text-align:center; color:#d32f2f;">🚨 PENYERANG</h3>
                        {''.join([f'<div class="card"><span class="actor-time">🕒 {d["timestamp"]}</span><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a><div class="actor-comment">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Penyerang'])}
                    </div>
                    <div class="col" style="border-top-color: #2e7d32;">
                        <h3 style="text-align:center; color:#2e7d32;">🛡️ PEMBELA</h3>
                        {''.join([f'<div class="card"><span class="actor-time">🕒 {d["timestamp"]}</span><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a><div class="actor-comment">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Pembela / Buzzer'])}
                    </div>
                    <div class="col" style="border-top-color: #f9a825;">
                        <h3 style="text-align:center; color:#f9a825;">⚖️ NETRAL</h3>
                        {''.join([f'<div class="card"><span class="actor-time">🕒 {d["timestamp"]}</span><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a><div class="actor-comment">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Skeptis / Netral'])}
                    </div>
                </div>
            </body>
            </html>
            """

            save_path = filedialog.asksaveasfilename(title="Simpan Laporan Temporal", defaultextension=".html", initialfile="SENTINEL_TIMELINE_V40.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_final)
                messagebox.showinfo("Sukses", "Laporan Temporal V40 Siap!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV40(root)
    root.mainloop()