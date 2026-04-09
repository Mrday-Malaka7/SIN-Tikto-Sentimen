import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import pandas as pd
from bs4 import BeautifulSoup

from sentinel_core import (
    build_forensic_report_html,
    classify_sentiment,
    extract_tiktok_comments_from_soup,
    extract_tiktok_meta,
    fetch_external_bridge_data,
    parse_canonical_info,
    parse_tiktok_txt_lines,
)


class SentinelMainApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Sentinel Main - Unified Toolkit")
        self.root.geometry("760x500")

        style = ttk.Style()
        style.configure("Header.TLabel", font=("Helvetica", 18, "bold"))
        style.configure("Action.TButton", font=("Helvetica", 10, "bold"))

        outer = ttk.Frame(root, padding="20")
        outer.pack(expand=True, fill="both")

        ttk.Label(outer, text="SENTINEL MAIN", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            outer,
            text="Unified flow: TXT comment extraction + V44 forensic HTML reporting",
        ).pack(anchor="w", pady=(4, 12))

        tabs = ttk.Notebook(outer)
        tabs.pack(expand=True, fill="both")

        self.tab_txt = ttk.Frame(tabs, padding="16")
        self.tab_forensic = ttk.Frame(tabs, padding="16")
        tabs.add(self.tab_txt, text="TXT -> Excel")
        tabs.add(self.tab_forensic, text="HTML Forensic")

        self._build_txt_tab()
        self._build_forensic_tab()

        self.status_var = tk.StringVar(value="Status: Ready")
        ttk.Label(outer, textvariable=self.status_var).pack(anchor="w", pady=(10, 0))

    def _build_txt_tab(self):
        ttk.Label(
            self.tab_txt,
            text="Ekstraksi komentar TikTok dari file TXT hasil copy/paste.",
        ).pack(anchor="w", pady=(0, 12))

        ttk.Button(
            self.tab_txt,
            text="Upload TXT & Convert ke Excel",
            style="Action.TButton",
            command=self.run_txt_pipeline,
        ).pack(anchor="w", ipady=8)

    def _build_forensic_tab(self):
        ttk.Label(
            self.tab_forensic,
            text="Generate forensic report dari HTML save page TikTok (basis V44).",
        ).pack(anchor="w", pady=(0, 12))

        ttk.Button(
            self.tab_forensic,
            text="Load HTML & Generate Forensic Report",
            style="Action.TButton",
            command=self.run_forensic_pipeline,
        ).pack(anchor="w", ipady=8)

    def run_txt_pipeline(self):
        file_txt = filedialog.askopenfilename(
            title="Pilih File TXT Komen TikTok",
            filetypes=[("Text files", "*.txt")],
        )
        if not file_txt:
            return

        self.status_var.set("Status: Parsing TXT...")
        self.root.update()

        try:
            with open(file_txt, "r", encoding="utf-8", errors="ignore") as f:
                rows = parse_tiktok_txt_lines(f.readlines())

            if not rows:
                messagebox.showwarning("Data Kosong", "Tiada data komen yang sah ditemui.")
                self.status_var.set("Status: Gagal")
                return

            save_xlsx = filedialog.asksaveasfilename(
                title="Simpan Fail Excel Sebagai...",
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                initialfile="Data_Komen_TikTok.xlsx",
            )
            if not save_xlsx:
                self.status_var.set("Status: Simpanan dibatalkan")
                return

            df = pd.DataFrame(rows).sort_values(by=["Urutan_Sort", "Likes"], ascending=[True, False])
            df.to_excel(save_xlsx, index=False)
            self.status_var.set(f"Status: Selesai ({len(df)} baris)")
            messagebox.showinfo("Berjaya", f"Data berjaya diekstrak! Total: {len(df)} komen.")
            os.startfile(os.path.dirname(save_xlsx))
        except Exception as exc:
            messagebox.showerror("Error", f"Ralat berlaku: {exc}")
            self.status_var.set("Status: Ralat")

    def run_forensic_pipeline(self):
        file_html = filedialog.askopenfilename(
            title="Pilih File HTML TikTok",
            filetypes=[("HTML files", "*.html *.htm")],
        )
        if not file_html:
            return

        self.status_var.set("Status: Parsing HTML + bridge eksternal...")
        self.root.update()

        folder_files = os.path.splitext(file_html)[0] + "_files"

        try:
            with open(file_html, "r", encoding="utf-8", errors="ignore") as f:
                soup = BeautifulSoup(f, "html.parser")

            meta_info = extract_tiktok_meta(soup)
            username, video_id = parse_canonical_info(meta_info.get("canonical", ""))
            ext_created, ext_posted = fetch_external_bridge_data(username, video_id)

            comments = extract_tiktok_comments_from_soup(soup, folder_files)
            for item in comments:
                item["cluster"], _ = classify_sentiment(item.get("comment", ""))

            pub_photo_name = "7625fd9231dd0e5872b1d645659a8f97~tplv-tiktokx-cropcenter_100_100.jpeg"
            pub_photo_path = os.path.join(folder_files, pub_photo_name)
            publisher_photo = (
                "file:///" + pub_photo_path.replace("\\", "/")
                if os.path.exists(pub_photo_path)
                else "https://via.placeholder.com/100"
            )

            html_final = build_forensic_report_html(
                meta_info=meta_info,
                publisher_photo=publisher_photo,
                bridge_created_on=ext_created,
                bridge_posted_at=ext_posted,
                comments=comments,
            )

            save_html = filedialog.asksaveasfilename(
                title="Simpan Laporan",
                defaultextension=".html",
                initialfile="SENTINEL_V44_REPORT.html",
            )
            if not save_html:
                self.status_var.set("Status: Simpanan dibatalkan")
                return

            with open(save_html, "w", encoding="utf-8") as f:
                f.write(html_final)

            self.status_var.set(f"Status: Selesai ({len(comments)} komentar)")
            messagebox.showinfo("Sukses", "Laporan forensik berhasil dibuat.")
            os.startfile(save_html)
        except Exception as exc:
            messagebox.showerror("Error", str(exc))
            self.status_var.set("Status: Ralat")


if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelMainApp(root)
    root.mainloop()
