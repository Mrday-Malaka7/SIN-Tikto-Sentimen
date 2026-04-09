import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

from sentinel_core import (
    build_forensic_report_html,
    classify_sentiment,
    extract_tiktok_comments_from_soup,
    extract_tiktok_meta,
    fetch_external_bridge_data,
    parse_canonical_info,
)

class SentinelV44:
    def __init__(self, root):
        self.root = root
        self.root.title("Sentinel V44 - Automated Forensic Bridge")
        self.root.geometry("600x450")
        
        main_frame = ttk.Frame(root, padding="30")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="SENTINEL V44", font=("Helvetica", 22, "bold"), foreground="#0d47a1").pack(pady=5)
        ttk.Label(main_frame, text="Auto-Bridge Validation: SB & Urlebird", font=("Helvetica", 10)).pack(pady=5)

        self.btn_run = ttk.Button(main_frame, text="📊 GENERATE FULL FORENSIC REPORT", command=self.proses_data)
        self.btn_run.pack(pady=30, fill="x", ipady=15)

        self.status_var = tk.StringVar(value="Status: Siap memproses data...")
        ttk.Label(main_frame, textvariable=self.status_var, font=("Helvetica", 9, "italic")).pack(pady=10)

    def proses_data(self):
        file_html = filedialog.askopenfilename(title="Pilih File HTML TikTok", filetypes=[("HTML files", "*.html *.htm")])
        if not file_html: return

        folder_files = os.path.splitext(file_html)[0] + "_files"
        self.status_var.set("Status: Menghubungkan Bridge & Scraping...")
        self.root.update()

        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            meta_info = extract_tiktok_meta(soup)
            username, video_id = parse_canonical_info(meta_info.get("canonical", ""))

            # Bridge eksternal tetap dipakai, tapi logic dipindahkan ke modul reusable.
            ext_created, ext_posted = fetch_external_bridge_data(username, video_id)

            # Foto publisher fallback tetap dipertahankan.
            pub_photo_name = "7625fd9231dd0e5872b1d645659a8f97~tplv-tiktokx-cropcenter_100_100.jpeg"
            p_img_path = os.path.join(folder_files, pub_photo_name)
            publisher_photo = "file:///" + p_img_path.replace("\\", "/") if os.path.exists(p_img_path) else "https://via.placeholder.com/100"

            data_list = extract_tiktok_comments_from_soup(soup, folder_files)
            for item in data_list:
                item["cluster"], _ = classify_sentiment(item.get("comment", ""))

            html_final = build_forensic_report_html(
                meta_info=meta_info,
                publisher_photo=publisher_photo,
                bridge_created_on=ext_created,
                bridge_posted_at=ext_posted,
                comments=data_list,
            )
            
            save_path = filedialog.asksaveasfilename(title="Simpan Laporan", defaultextension=".html", initialfile="SENTINEL_V44_REPORT.html")
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(html_final)
                messagebox.showinfo("Sukses", "Laporan V44 Berhasil Dibuat!")
                os.startfile(save_path)

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV44(root)
    root.mainloop()