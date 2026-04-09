import re
from collections import Counter

def analyze_tiktok_intel_v2(file_path):
    print(f"\n[*] MENGAKTIFKAN RADAR LOKASI & SENTIMEN (VERSI 2.0)")
    print("="*60)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read().lower()

        # Kamus Penetrasi Lokasi & Istilah Lokal (Sintel Spesifik)
        targets = {
            "WILAYAH UTAMA (SUMSEL)": {
                "ogan ilir": [r"ogan ilir", r" oi ", r"muba", r"musi", r"palembang", r"plg"],
                "titik rawan": [r"sungai", r"gudang", r"spbu", r"tambang", r"sumur"]
            },
            "WILAYAH PENGEMBANGAN": {
                "kalimantan": [r"kalsel", r"kaltim", r"samarinda", r"jambi", r"lampung", r"lpg"],
            },
            "NARASI KRITIS": {
                "beking/mafia": [r"beking", r"back up", r"mafia", r"setoran", r"jatah", r"upeti", r"cuan"],
                "personel": [r"oknum", r"aparat", r"ijo", r"loreng", r"jendral", r"gatot", r"ponto"]
            }
        }

        print("[+] HASIL PEMETAAAN RADAR:")
        total_hits = 0
        for category, sub_targets in targets.items():
            print(f"\n    >> {category}:")
            for sub_cat, patterns in sub_targets.items():
                found = []
                for p in patterns:
                    matches = re.findall(p, text)
                    if matches:
                        found.append(f"{p.strip()} ({len(matches)}x)")
                        total_hits += len(matches)
                print(f"       - {sub_cat}: {', '.join(found) if found else 'Tidak Terdeteksi'}")

        # Analisis Mendalam tentang Tokoh
        figures = [r"gatot", r"ponto"]
        found_figures = [f for f in figures if re.search(f, text)]
        
        print("-" * 60)
        print(f"[*] ANALISIS TOKOH STRATEGIS: {', '.join(found_figures) if found_figures else 'Nihil'}")
        
        # Kesimpulan Intelligence Risk
        print("-" * 60)
        print(f"[*] KESIMPULAN REKOMENDASI:")
        if total_hits > 20:
            print("    🔥 STATUS: ESKALASI TINGGI. Isu menyebar ke singkatan wilayah spesifik.")
            print("    👉 ACTION: Validasi koordinat di Ogan Ilir (OI) melalui Database AIS.")
        else:
            print("    ⚪ STATUS: TERKENDALI.")

    except FileNotFoundError:
        print(f"[!] File tidak ditemukan.")

if __name__ == "__main__":
    analyze_tiktok_intel_v2("comments.txt")