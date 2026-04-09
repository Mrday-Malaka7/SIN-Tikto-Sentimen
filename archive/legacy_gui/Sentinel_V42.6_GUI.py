import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV42_5:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V42.5 - Manual Bridge Edition")
        self.root.geometry("600x600")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V42.5", font=("Helvetica", 24, "bold"), foreground="#1b5e20").pack(pady=5)
        ttk.Label(main_frame, text="Manual OSINT Validation Bridge", font=("Helvetica", 10)).pack(pady=5)

        # --- MANUAL BRIDGE ENTRY ---
        bridge_frame = ttk.LabelFrame(main_frame, text=" 🛡️ Manual Validation Bridge ", padding="15")
        bridge_frame.pack(fill="x", pady=20)

        ttk.Label(bridge_frame, text="Akun (Dibuat Pada):").pack(anchor="w")
        self.ent_sb = ttk.Entry(bridge_frame, width=50)
        self.ent_sb.insert(0, "February 1, 2026")
        self.ent_sb.pack(pady=5, fill="x")

        ttk.Label(bridge_frame, text="Kontent (Posted):").pack(anchor="w", pady=(10,0))
        self.ent_ub = ttk.Entry(bridge_frame, width=50)
        self.ent_ub.insert(0, "Posted 2 weeks ago")
        self.ent_ub.pack(pady=5, fill="x")

        # --- RUN BUTTON ---
        self.btn_run = ttk.Button(main_frame, text="📊 GENERATE VALIDATED REPORT", command=self.proses_data)
        self.btn_run.pack(pady=20, fill="x", ipady=15)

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
        if not file_html:
            return

        val_sb = self.ent_sb.get()
        val_ub = self.ent_ub.get()

        folder_files = os.path.splitext(file_html)[0] + "_files"
        self.status_var.set("Status: Menghitung Meta Data & Bridge...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            def get_meta(name=None, prop=None):
                if name:
                    tag = soup.find("meta", attrs={"name": name})
                else:
                    tag = soup.find("meta", attrs={"property": prop})
                return tag["content"] if tag else "-"

            meta_data = {
                "keywords": get_meta(name="keywords"),
                "description": get_meta(name="description"),
                "og_desc": get_meta(prop="og:description"),
                "og_title": get_meta(prop="og:title"),
                "canonical": soup.find("link", rel="canonical")["href"] if soup.find("link", rel="canonical") else "https://www.tiktok.com/@sumselfiveminutes/photo/7602328798327098644"
            }

            # Ekstrak username untuk link profil
            match_user = re.search(r'(@[a-zA-Z0-9._-]+)', meta_data['canonical'])
            acc_handle = match_user.group(1) if match_user else "@account"
            profile_url = f"https://www.tiktok.com/{acc_handle}"

            pub_photo_name = "7625fd9231dd0e5872b1d645659a8f97~tplv-tiktokx-cropcenter_100_100.jpeg"
            p_img_path = os.path.join(folder_files, pub_photo_name)
            publisher_photo = "file:///" + p_img_path.replace("\\", "/") if os.path.exists(p_img_path) else "https://via.placeholder.com/150"

            data_list = []
            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))

            for wrap in wrappers:
                try:
                    link_tag = wrap.find('a', href=re.compile(r'tiktok\.com/@'))
                    if not link_tag: continue
                    u_name = "@" + link_tag['href'].split('@')[-1].split('?')[0]
                    
                    img_tag = wrap.find('img')
                    photo_path = "https://via.placeholder.com/50"
                    if img_tag and img_tag.has_attr('src'):
                        img_name = os.path.basename(img_tag['src']).split('?')[0]
                        local_img = os.path.join(folder_files, img_name)
                        if os.path.exists(local_img):
                            photo_path = "file:///" + local_img.replace("\\", "/")

                    time_tag = wrap.find('span', style=re.compile(r'color:\s*var\(--ui-text-placeholder\)'))
                    c_time = time_tag.get_text(strip=True) if time_tag else "N/A"

                    comment_tag = wrap.find('span', class_=re.compile(r'TUXText'))
                    isi = comment_tag.get_text(strip=True) if comment_tag else ""

                    if isi:
                        cluster, indicator = self.analisis_sentimen(isi)
                        data_list.append({
                            "photo": photo_path, "user": u_name, "comment": isi, 
                            "cluster": cluster, "url": link_tag['href'], "time": c_time
                        })
                except: continue

            df = pd.DataFrame(data_list)
            counts = df['cluster'].value_counts().to_dict()

            html_final = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <style>
                    body {{ font-family: 'Segoe UI', Arial; background: #f0f2f5; padding: 25px; }}
                    .summary-box {{ background: white; border-radius: 15px; padding: 30px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); border-top: 10px solid #1b5e20; margin-bottom: 25px; }}
                    .bridge-table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                    .bridge-table td {{ padding: 12px; border: 1px solid #edf2f7; font-size: 0.95em; }}
                    .lbl {{ background: #f8fafc; font-weight: bold; width: 30%; color: #4a5568; }}
                    .val {{ color: #c53030; font-weight: bold; }}
                    .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
                    .col {{ background: #e2e8f0; padding: 15px; border-radius: 15px; }}
                    .card {{ background: white; border-radius: 10px; padding: 12px; margin-bottom: 10px; }}
                </style>
            </head>
            <body>
                <div class="summary-box">
                    <div style="display: flex; gap: 25px; align-items: flex-start;">
                        <a href="{publisher_photo}" target="_blank">
                            <img src="{publisher_photo}" style="width:130px; height:130px; border-radius:15px; border:4px solid #e2e8f0; object-fit:cover; cursor:pointer;" title="Klik untuk lihat foto detail">
                        </a>
                        <div style="flex:1;">
                            <h1 style="margin:0; color:#1b5e20;">{meta_data['og_title']}</h1>
                            
                            <div style="margin-bottom: 15px; font-size: 0.9em;">
                                <strong>URL:</strong> <a href="{meta_data['canonical']}" target="_blank" style="color: #1565c0; text-decoration: underline;">{meta_data['canonical']}</a>
                            </div>

                            <table class="bridge-table">
                                <tr>
                                    <td class="lbl">Nama Akun</td>
                                    <td><a href="{profile_url}" target="_blank" style="color:#1565c0; font-weight:bold; text-decoration:none;">{acc_handle} 🔗</a></td>
                                </tr>
                                <tr><td class="lbl">Akun (Dibuat pada)</td><td class="val">{val_sb}</td></tr>
                                <tr><td class="lbl">Psoting (Tanggal/Waktu unggahan)</td><td class="val">{val_ub}</td></tr>
                                <tr><td class="lbl">Rincian Aktivitas Audiens</td><td>{meta_data['description']}</td></tr>
                                <tr><td class="lbl">Kata Kunci</td><td style="font-size: 0.85em;">{meta_data['keywords']}</td></tr>
                                <tr><td class="lbl">Narasi Lengkap Unggahan</td><td style="line-height:1.4;">{meta_data['og_desc']}</td></tr>
                            </table>
                        </div>
                    </div>
                </div>

                <div class="grid-3">
                    <div class="col">
                        <h3 style="text-align:center; color:#c53030;">🚨 PENYERANG ({counts.get('Penyerang', 0)})</h3>
                        {''.join([f'<div class="card"><div style="display:flex; justify-content:space-between;"><img src="{d["photo"]}" style="width:35px; height:35px; border-radius:50%;"> <span style="font-size:0.75em; color:#a0aec0;">🕒 {d["time"]}</span></div><a href="{d["url"]}" target="_blank" style="text-decoration:none; color:#2b6cb0; font-weight:bold; font-size:0.9em;">{d["user"]}</a><div style="font-size:0.85em; margin-top:5px;">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Penyerang'])}
                    </div>
                    <div class="col">
                        <h3 style="text-align:center; color:#2f855a;">🛡️ PEMBELA ({counts.get('Pembela / Buzzer', 0)})</h3>
                        {''.join([f'<div class="card"><div style="display:flex; justify-content:space-between;"><img src="{d["photo"]}" style="width:35px; height:35px; border-radius:50%;"> <span style="font-size:0.75em; color:#a0aec0;">🕒 {d["time"]}</span></div><a href="{d["url"]}" target="_blank" style="text-decoration:none; color:#2f855a; font-weight:bold; font-size:0.9em;">{d["user"]}</a><div style="font-size:0.85em; margin-top:5px;">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Pembela / Buzzer'])}
                    </div>
                    <div class="col">
                        <h3 style="text-align:center; color:#718096;">⚖️ NETRAL ({counts.get('Skeptis / Netral', 0)})</h3>
                        {''.join([f'<div class="card"><div style="display:flex; justify-content:space-between;"><img src="{d["photo"]}" style="width:35px; height:35px; border-radius:50%;"> <span style="font-size:0.75em; color:#a0aec0;">🕒 {d["time"]}</span></div><a href="{d["url"]}" target="_blank" style="text-decoration:none; color:#4a5568; font-weight:bold; font-size:0.9em;">{d["user"]}</a><div style="font-size:0.85em; margin-top:5px;">"{d["comment"]}"</div></div>' for d in data_list if d['cluster'] == 'Skeptis / Netral'])}
                    </div>
                </div>
            </body>
            </html>
            """
            
            save_path = filedialog.asksaveasfilename(title="Simpan Intelligence Report", defaultextension=".html", initialfile="SENTINEL_VALIDATED_V42.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f: f.write(html_final)
                messagebox.showinfo("Sukses", "Laporan Validasi Berhasil Dibuat!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV42_5(root)
    root.mainloop()