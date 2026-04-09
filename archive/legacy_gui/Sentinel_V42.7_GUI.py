import pandas as pd
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from bs4 import BeautifulSoup
import os

class SentinelV42_5:
    def __init__(self, root):
        self.root = root
        self.root.title("SENTINEL V42.7 - INTELLIGENCE COMMAND CENTER")
        self.root.geometry("950x850")
        self.root.configure(bg="#101820")

        style = ttk.Style()
        style.theme_use('clam')
        
        # UI Styling (Command Center Theme)
        style.configure("TFrame", background="#101820")
        style.configure("Header.TLabel", background="#101820", foreground="#4ade80", font=("Orbitron", 22, "bold"))
        style.configure("TLabel", background="#101820", foreground="#9ca3af", font=("Segoe UI", 10))
        style.configure("Action.TButton", font=("Segoe UI", 11, "bold"), background="#059669", foreground="white")

        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(expand=True, fill="both")

        # --- HEADER ---
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=(0, 15))
        ttk.Label(header_frame, text="SENTINEL V42.7", style="Header.TLabel").pack()
        ttk.Label(header_frame, text="IN-HOUSE DEVELOPED OSINT ANALYTICS SYSTEM", font=("Segoe UI", 9, "italic")).pack()

        # --- 1. TARGET INVESTIGATION URL (NEW) ---
        url_frame = tk.LabelFrame(main_frame, text=" 🎯 TARGET INVESTIGATION URL ", bg="#101820", fg="#4ade80", padx=15, pady=10)
        url_frame.pack(fill="x", pady=(0, 10))
        
        self.ent_url_target = tk.Entry(url_frame, bg="#1f2937", fg="#4ade80", font=("Consolas", 11), bd=5, relief="flat")
        self.ent_url_target.insert(0, "https://www.tiktok.com/@sumselfiveminutes/photo/7602328798327098644")
        self.ent_url_target.pack(fill="x")

        # --- 2. CHANNEL & STATS ---
        top_grid = ttk.Frame(main_frame)
        top_grid.pack(fill="x", pady=5)

        sel_frame = tk.LabelFrame(top_grid, text=" 🌐 CHANNEL ", bg="#101820", fg="#4ade80", padx=10, pady=10)
        sel_frame.pack(side="left", fill="y", padx=(0, 10))
        self.source_var = tk.StringVar(value="TikTok")
        for chan in ["TikTok", "Instagram", "X", "FB"]:
            tk.Radiobutton(sel_frame, text=chan, variable=self.source_var, value=chan, bg="#101820", fg="white", selectcolor="#1f2937").pack(anchor="w")

        stat_frame = tk.LabelFrame(top_grid, text=" 📊 OBJECTIVE SENTIMENT ", bg="#101820", fg="#4ade80", padx=10, pady=10)
        stat_frame.pack(side="left", expand=True, fill="both")
        self.box_atk = self.create_stat_box(stat_frame, "ATTACKER", "#ef4444", 0)
        self.box_def = self.create_stat_box(stat_frame, "DEFENDER", "#22c55e", 1)
        self.box_neu = self.create_stat_box(stat_frame, "NEUTRAL", "#6b7280", 2)

        # --- 3. DYNAMIC KEYWORDS ---
        kw_frame = tk.LabelFrame(main_frame, text=" 🔑 DYNAMIC KEYWORD ANALYSIS ", bg="#101820", fg="#4ade80", padx=15, pady=10)
        kw_frame.pack(fill="x", pady=10)

        ttk.Label(kw_frame, text="Keywords Penyerang:").pack(anchor="w")
        self.ent_penyerang = tk.Entry(kw_frame, bg="#1f2937", fg="#ef4444", font=("Consolas", 10), bd=5, relief="flat")
        self.ent_penyerang.insert(0, "gatot, ponto, sunarko, beking, ijo, mafia, ilegal, oknum, bobrok, suci, salahin, uang haram, audit")
        self.ent_penyerang.pack(fill="x", pady=(5, 10))

        ttk.Label(kw_frame, text="Keywords Pembela:").pack(anchor="w")
        self.ent_pembela = tk.Entry(kw_frame, bg="#1f2937", fg="#22c55e", font=("Consolas", 10), bd=5, relief="flat")
        self.ent_pembela.insert(0, "profesional, bersih, disiplin, prosedur, hoax, fitnah, percaya tni, croscek, berimbang, tindak tegas, fakta, garda terdepan")
        self.ent_pembela.pack(fill="x", pady=5)

        # --- 4. VALIDATION BRIDGE ---
        bridge_frame = tk.LabelFrame(main_frame, text=" 🛡️ VALIDATION BRIDGE ", bg="#101820", fg="#4ade80", padx=15, pady=10)
        bridge_frame.pack(fill="x", pady=10)
        
        tk.Label(bridge_frame, text="ACC. CREATED:", bg="#101820", fg="#9ca3af").grid(row=0, column=0, sticky="w")
        self.ent_sb = tk.Entry(bridge_frame, bg="#1f2937", fg="white", font=("Consolas", 10), bd=5, relief="flat", width=30)
        self.ent_sb.insert(0, "February 1, 2026")
        self.ent_sb.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(bridge_frame, text="POST TIME:", bg="#101820", fg="#9ca3af").grid(row=0, column=2, sticky="w")
        self.ent_ub = tk.Entry(bridge_frame, bg="#1f2937", fg="white", font=("Consolas", 10), bd=5, relief="flat", width=30)
        self.ent_ub.insert(0, "Posted 2 weeks ago")
        self.ent_ub.grid(row=0, column=3, padx=10, pady=5)

        # --- ACTION ---
        self.btn_run = ttk.Button(main_frame, text="⚡ EXECUTE ANALYTICS & GENERATE REPORT", style="Action.TButton", command=self.proses_data)
        self.btn_run.pack(pady=20, fill="x", ipady=15)

    def create_stat_box(self, parent, label, color, col):
        frame = tk.Frame(parent, bg="#1f2937", padx=10, pady=5, highlightbackground=color, highlightthickness=1)
        frame.grid(row=0, column=col, padx=5, sticky="nsew")
        parent.columnconfigure(col, weight=1)
        tk.Label(frame, text=label, bg="#1f2937", fg=color, font=("Segoe UI", 8, "bold")).pack()
        var = tk.StringVar(value="0")
        tk.Label(frame, textvariable=var, bg="#1f2937", fg="white", font=("Orbitron", 16, "bold")).pack()
        return var

    def analisis_sentimen(self, teks):
        t = teks.lower()
        p_ws = [x.strip() for x in self.ent_penyerang.get().split(',')]
        b_ws = [x.strip() for x in self.ent_pembela.get().split(',')]
        cluster = "Skeptis / Netral"
        if any(w in t for w in p_ws if w): cluster = "Penyerang"
        elif any(w in t for w in b_ws if w): cluster = "Pembela / Buzzer"
        return cluster

    def proses_data(self):
        file_html = filedialog.askopenfilename(title="Pilih Sumber HTML", filetypes=[("HTML files", "*.html *.htm")])
        if not file_html: return
        
        self.root.update()
        try:
            with open(file_html, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f, 'html.parser')

            wrappers = soup.find_all('div', class_=re.compile(r'DivCommentItemWrapper'))
            atk, defe, neu = 0, 0, 0
            
            for wrap in wrappers:
                comment_tag = wrap.find('span', class_=re.compile(r'TUXText'))
                if comment_tag:
                    res = self.analisis_sentimen(comment_tag.get_text())
                    if res == "Penyerang": atk += 1
                    elif res == "Pembela / Buzzer": defe += 1
                    else: neu += 1

            self.box_atk.set(str(atk))
            self.box_def.set(str(defe))
            self.box_neu.set(str(neu))
            
            messagebox.showinfo("SENTINEL", f"Analisis Target {self.source_var.get()} Berhasil!")
            # Logic Save HTML Report menggunakan self.ent_url_target.get() sebagai link canonical

        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SentinelV42_5(root)
    root.mainloop()