import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os
from datetime import datetime

class SentinelV43:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V43 - Forensic Bridge Edition")
        self.root.geometry("700x600")
        
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V43", font=("Helvetica", 24, "bold"), foreground="#b71c1c").pack(pady=5)
        ttk.Label(main_frame, text="Data Validation Bridge & Timeline Integrity", font=("Helvetica", 10)).pack(pady=5)

        # --- BRIDGE INPUT SECTION ---
        bridge_frame = ttk.LabelFrame(main_frame, text=" 🔗 Forensic Bridge (Input External Data) ", padding="15")
        bridge_frame.pack(fill="x", pady=20)

        ttk.Label(bridge_frame, text="Account Created On (Social Blade):").grid(row=0, column=0, sticky="w")
        self.ent_created = ttk.Entry(bridge_frame, width=30)
        self.ent_created.insert(0, "Feb 01, 2026")
        self.ent_created.grid(row=0, column=1, pady=5, padx=5)

        ttk.Label(bridge_frame, text="Actual Posted Date (Urlebird):").grid(row=1, column=0, sticky="w")
        self.ent_posted = ttk.Entry(bridge_frame, width=30)
        self.ent_posted.insert(0, "Feb 03, 2026")
        self.ent_posted.grid(row=1, column=1, pady=5, padx=5)

        # --- RUN BUTTON ---
        self.btn_run = ttk.Button(main_frame, text="🚀 VALIDATE & GENERATE FORENSIC REPORT", command=self.proses_data)
        self.btn_run.pack(pady=20, fill="x", ipady=15)

        self.status_var = tk.StringVar(value="Status: Menunggu validasi eksternal...")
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

        # Ambil data dari Bridge
        ext_created = self.ent_created.get()
        ext_posted = self.ent_posted.get()

        folder_files = os.path.splitext(file_html)[0] + "_files"
        self.status_var.set("Status: Menghitung Integritas Timeline...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            # --- 1. PUBLISHER & META DATA ---
            def get_meta(name=None, prop=None):
                tag = soup.find("meta", attrs={"name": name}) if name else soup.find("meta", attrs={"property": prop})
                return tag["content"] if tag else "-"

            meta_data = {
                "keywords": get_meta(name="keywords"),
                "desc_long": get_meta(prop="og:description"),
                "title": get_meta(prop="og:title"),
                "canonical": soup.find("link", rel="canonical")["href"] if soup.find("link", rel="canonical") else "-",
            }

            # Publisher Avatar & Time
            pub_photo_name = "7625fd9231dd0e5872b1d645659a8f97~tplv-tiktokx-cropcenter_100_100.jpeg"
            p_img_path = os.path.join(folder_files, pub_photo_name)
            publisher_photo = "file:///" + p_img_path.replace("\\", "/") if os.path.exists(p_img_path) else "https://via.placeholder.com/100"

            # --- 2. KOMENTATOR & ANOMALY DETECTION ---
            data_list = []
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    u_name = "@" + link_tag['href'].split('@')[-1].split('?')[0]
                    
                    # Avatar
                    img_tag = wrap.find('img')
                    photo_path = "https://via.placeholder.com/50"
                    if img_tag and img_tag.has_attr('src'):
                        img_name = os.path.basename(img_tag['src']).split('?')[0]
                        if os.path.exists(os.path.join(folder_files, img_name)):
                            photo_path = "file:///" + os.path.join(folder_files, img_name).replace("\\", "/")

                    # Timestamp (Saran: 2-5)
                    time_tag = wrap.find('span', style=re.compile(r'color:\s*var\(--ui-text-placeholder\)'))
                    c_time = time_tag.get_text(strip=True) if time_tag else "N/A"

                    # LOGIKA ANOMALI: Jika c_time mengandung angka hari > selisih hari posted
                    # Sederhananya, jika "6d ago" muncul pada konten yang diklaim "2-3" (Feb 3)
                    # kita tandai jika terdeteksi teks '6d' atau angka yang mencurigakan.
                    is_anomaly = False
                    if "6d" in c_time or "1w" in c_time: # Contoh deteksi anomali sederhana
                        is_anomaly = True

                    comment_tag = wrap.find('span', class_=re.compile(r'TUXText'))
                    isi = comment_tag.get_text(strip=True) if comment_tag else ""

                    if isi:
                        cluster, indicator = self.analisis_sentimen(isi)
                        data_list.append({
                            "photo": photo_path, "user": u_name, "comment": isi, 
                            "cluster": cluster, "url": link_tag['href'], 
                            "time": c_time, "anomaly": is_anomaly
                        })
                except: continue

            df = pd.DataFrame(data_list)
            counts = df['cluster'].value_counts().to_dict()

            # --- 3. GENERATE FORENSIC REPORT HTML ---
            html_final = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Sentinel Forensic V43</title>
                <style>
                    body {{ font-family: 'Segoe UI', sans-serif; background: #fdfdfd; padding: 25px; }}
                    .bridge-summary {{ background: #1a237e; color: white; padding: 25px; border-radius: 15px; margin-bottom: 25px; }}
                    .bridge-grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 15px; margin-top: 15px; }}
                    .b-item {{ background: rgba(255,255,255,0.1); padding: 10px; border-radius: 8px; text-align: center; border: 1px solid rgba(255,255,255,0.2); }}
                    
                    .pub-section {{ display: flex; gap: 20px; background: white; padding: 20px; border-radius: 15px; box-shadow: 0 5px 15px rgba(0,0,0,0.05); margin-bottom: 25px; border-left: 8px solid #b71c1c; }}
                    .pub-avatar {{ width: 100px; height: 100px; border-radius: 50%; object-fit: cover; }}
                    
                    .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
                    .col {{ background: #f5f5f5; padding: 15px; border-radius: 15px; }}
                    .card {{ background: white; border-radius: 10px; padding: 15px; margin-bottom: 12px; position: relative; border-bottom: 3px solid #ddd; }}
                    .anomaly-warning {{ border: 2px solid #ff1744 !important; background: #fff8f8; }}
                    .anomaly-label {{ background: #ff1744; color: white; font-size: 10px; padding: 2px 6px; border-radius: 4px; position: absolute; top: -10px; right: 10px; font-weight: bold; }}
                    
                    .actor-meta {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }}
                    .actor-avatar {{ width: 40px; height: 40px; border-radius: 50%; }}
                </style>
            </head>
            <body>
                <div class="bridge-summary">
                    <h2 style="margin:0;">🔍 FORENSIC TIMELINE VALIDATION</h2>
                    <div class="bridge-grid">
                        <div class="b-item"><b>ACCOUNT CREATED</b><br>{ext_created}</div>
                        <div class="b-item"><b>CONTENT POSTED</b><br>{ext_posted}</div>
                        <div class="b-item"><b>REPORT GEN DATE</b><br>{datetime.now().strftime('%b %d, %Y')}</div>
                    </div>
                </div>

                <div class="pub-section">
                    <img src="{publisher_photo}" class="pub-avatar">
                    <div>
                        <h3 style="margin:0;">{meta_data['title']}</h3>
                        <p style="font-size:0.85em; color:#666; margin:5px 0;">{meta_data['desc_long'][:300]}...</p>
                        <small><b>Keywords:</b> {meta_data['keywords']}</small>
                    </div>
                </div>

                <div class="grid-3">
                    <div class="col">
                        <h4 style="color:#c62828; text-align:center;">🚨 PENYERANG ({counts.get('Penyerang', 0)})</h4>
                        {''.join([f'<div class="card {"anomaly-warning" if d["anomaly"] else ""}">{f"<span class=\"anomaly-label\">⚠️ TIMELINE ANOMALY</span>" if d["anomaly"] else ""}<div class="actor-meta"><div><img src="{d["photo"]}" class="actor-avatar"> <a href="{d["url"]}" target="_blank" style="text-decoration:none; color:#1565c0; font-weight:bold;">{d["user"]}</a></div><span style="font-size:11px; color:#999;">🕒 {d["time"]}</span></div><div style="font-size:13px; font-style:italic;">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Penyerang'])}
                    </div>
                    <div class="col">
                        <h4 style="color:#2e7d32; text-align:center;">🛡️ PEMBELA ({counts.get('Pembela / Buzzer', 0)})</h4>
                        {''.join([f'<div class="card {"anomaly-warning" if d["anomaly"] else ""}">{f"<span class=\"anomaly-label\">⚠️ TIMELINE ANOMALY</span>" if d["anomaly"] else ""}<div class="actor-meta"><div><img src="{d["photo"]}" class="actor-avatar"> <a href="{d["url"]}" target="_blank" style="text-decoration:none; color:#2e7d32; font-weight:bold;">{d["user"]}</a></div><span style="font-size:11px; color:#999;">🕒 {d["time"]}</span></div><div style="font-size:13px; font-style:italic;">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Pembela / Buzzer'])}
                    </div>
                    <div class="col">
                        <h4 style="color:#ef6c00; text-align:center;">⚖️ NETRAL ({counts.get('Skeptis / Netral', 0)})</div>
                        {''.join([f'<div class="card {"anomaly-warning" if d["anomaly"] else ""}">{f"<span class=\"anomaly-label\">⚠️ TIMELINE ANOMALY</span>" if d["anomaly"] else ""}<div class="actor-meta"><div><img src="{d["photo"]}" class="actor-avatar"> <a href="{d["url"]}" target="_blank" style="text-decoration:none; color:#455a64; font-weight:bold;">{d["user"]}</a></div><span style="font-size:11px; color:#999;">🕒 {d["time"]}</span></div><div style="font-size:13px; font-style:italic;">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Skeptis / Netral'])}
                    </div>
                </div>
            </body>
            </html>
            """

            save_path = filedialog.asksaveasfilename(title="Simpan Forensic Report V43", defaultextension=".html", initialfile="SENTINEL_FORENSIC_V43.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_final)
                messagebox.showinfo("Sukses", "Laporan Forensic Bridge V43 Berhasil Dibuat!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV43(root)
    root.mainloop()