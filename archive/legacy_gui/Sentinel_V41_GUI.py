import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV41:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V41 - Precision Temporal OSINT")
        self.root.geometry("600x450")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V41", font=("Helvetica", 22, "bold"), foreground="#1b5e20").pack(pady=5)
        ttk.Label(main_frame, text="Publisher & Commentator TimeStamp Mapping", font=("Helvetica", 10)).pack(pady=5)

        self.btn_run = ttk.Button(main_frame, text="📊 GENERATE CHRONO-OSINT REPORT", command=self.proses_data)
        self.btn_run.pack(pady=30, fill="x", ipady=15)

        self.status_var = tk.StringVar(value="Status: Siap memproses waktu & identitas")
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
        self.status_var.set("Status: Sinkronisasi Identitas & Timestamp...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            # --- 1. PUBLISHER INFO & TIMESTAMP ---
            # Mencari span waktu di dalam DivCreatorInfoContainer
            pub_time_val = "Unknown Time"
            pub_info_div = soup.find('div', class_=re.compile(r'DivCreatorInfoContainer'))
            if pub_info_div:
                # Mencari span yang berisi ' · ' (karakter pemisah waktu tiktok)
                time_span = pub_info_div.find('span', string=re.compile(r'·'))
                if time_span:
                    pub_time_val = time_span.get_text(strip=True).replace('·', '').strip()

            publisher_name = "@sumselfiveminutes"
            target_url = "https://www.tiktok.com/@sumselfiveminutes/photo/7602328798327098644"
            
            # Foto Publisher Spesifik
            pub_photo_name = "7625fd9231dd0e5872b1d645659a8f97~tplv-tiktokx-cropcenter_100_100.jpeg"
            p_img_path = os.path.join(folder_files, pub_photo_name)
            publisher_photo = "file:///" + p_img_path.replace("\\", "/") if os.path.exists(p_img_path) else "https://via.placeholder.com/110"

            # Narasi Deskripsi (OSINT)
            meta_desc = soup.find("meta", property="og:description")
            description_text = meta_desc["content"] if meta_desc else "Deskripsi Investigasi..."

            # --- 2. KOMENTATOR INFO & TIMESTAMP ---
            data_list = []
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    # User Link
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    u_link = link_tag['href']
                    u_name = "@" + u_link.split('@')[-1].split('?')[0]
                    
                    # Avatar Komentator (TIDAK DIHILANGKAN)
                    img_tag = wrap.find('img')
                    photo_path = "https://via.placeholder.com/50"
                    if img_tag and img_tag.has_attr('src'):
                        img_name = os.path.basename(img_tag['src']).split('?')[0]
                        check_path = os.path.join(folder_files, img_name)
                        if os.path.exists(check_path):
                            photo_path = "file:///" + check_path.replace("\\", "/")

                    # Comment TimeStamp (Warna tertiary/placeholder)
                    time_tag = wrap.find('span', style=re.compile(r'color:\s*var\(--ui-text-placeholder\)'))
                    c_time = time_tag.get_text(strip=True) if time_tag else "N/A"

                    # Comment Text (TUXText)
                    comment_tag = wrap.find('span', class_=re.compile(r'TUXText'), style=re.compile(r'font-size:\s*15px'))
                    isi = comment_tag.get_text(strip=True) if comment_tag else ""

                    if isi:
                        cluster, indicator = self.analisis_sentimen(isi)
                        data_list.append({
                            "photo": photo_path, "user": u_name, 
                            "comment": isi, "cluster": cluster, 
                            "indicator": indicator, "url": u_link,
                            "time": c_time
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
                <title>Sentinel Temporal OSINT V41</title>
                <style>
                    body {{ font-family: 'Segoe UI', sans-serif; background: #f0f4f8; padding: 25px; color: #1a237e; }}
                    .pub-header {{ background: white; padding: 30px; border-radius: 20px; display: flex; align-items: flex-start; margin-bottom: 25px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); border-left: 10px solid #1b5e20; }}
                    .pub-avatar {{ width: 100px; height: 100px; border-radius: 50%; border: 4px solid #e8f5e9; margin-right: 25px; }}
                    .pub-time {{ background: #1b5e20; color: white; padding: 3px 12px; border-radius: 15px; font-size: 0.8em; margin-top: 8px; display: inline-block; }}
                    
                    .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
                    .col {{ background: #e8ecef; padding: 20px; border-radius: 15px; min-height: 700px; }}
                    .col-h {{ padding: 12px; border-radius: 8px; color: white; text-align: center; font-weight: bold; margin-bottom: 20px; }}
                    
                    .card {{ background: white; border-radius: 12px; padding: 15px; margin-bottom: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.02); }}
                    .actor-meta {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }}
                    .actor-avatar {{ width: 40px; height: 40px; border-radius: 50%; margin-right: 10px; }}
                    .actor-time {{ font-size: 0.75em; color: #999; font-weight: bold; }}
                    .actor-user {{ font-weight: bold; color: #0277bd; text-decoration: none; font-size: 0.95em; }}
                    .actor-comment {{ font-size: 0.9em; margin-top: 10px; color: #333; line-height: 1.4; border-top: 1px solid #f0f0f0; padding-top: 8px; }}
                </style>
            </head>
            <body>
                <div class="pub-header">
                    <img src="{publisher_photo}" class="pub-avatar" onerror="this.src='https://via.placeholder.com/100'">
                    <div style="flex:1;">
                        <h1 style="margin:0;">{publisher_name}</h1>
                        <span class="pub-time">📅 Posted at: {pub_time_val}</span><br>
                        <p style="font-size:0.9em; color:#555; background:#f9f9f9; padding:10px; border-radius:8px; margin-top:10px;">{description_text}</p>
                    </div>
                </div>

                <div class="grid-3">
                    <div class="col">
                        <div class="col-h" style="background:#c62828;">🚨 PENYERANG ({counts.get('Penyerang', 0)})</div>
                        {''.join([f'<div class="card"><div class="actor-meta"><div><img src="{d["photo"]}" class="actor-avatar"><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a></div><span class="actor-time">🕒 {d["time"]}</span></div><div class="actor-comment">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Penyerang'])}
                    </div>
                    <div class="col">
                        <div class="col-h" style="background:#2e7d32;">🛡️ PEMBELA ({counts.get('Pembela / Buzzer', 0)})</div>
                        {''.join([f'<div class="card"><div class="actor-meta"><div><img src="{d["photo"]}" class="actor-avatar"><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a></div><span class="actor-time">🕒 {d["time"]}</span></div><div class="actor-comment">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Pembela / Buzzer'])}
                    </div>
                    <div class="col">
                        <div class="col-h" style="background:#f9a825; color:#333;">⚖️ NETRAL ({counts.get('Skeptis / Netral', 0)})</div>
                        {''.join([f'<div class="card"><div class="actor-meta"><div><img src="{d["photo"]}" class="actor-avatar"><a href="{d["url"]}" target="_blank" class="actor-user">{d["user"]}</a></div><span class="actor-time">🕒 {d["time"]}</span></div><div class="actor-comment">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Skeptis / Netral'])}
                    </div>
                </div>
            </body>
            </html>
            """

            save_path = filedialog.asksaveasfilename(title="Simpan Laporan Chrono V41", defaultextension=".html", initialfile="SENTINEL_CHRONO_OSINT_V41.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_final)
                messagebox.showinfo("Sukses", "Laporan Chrono-OSINT V41 Berhasil Dibuat!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV41(root)
    root.mainloop()