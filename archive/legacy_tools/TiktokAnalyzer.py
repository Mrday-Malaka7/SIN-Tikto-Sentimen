import re
from collections import Counter

def analyze_tiktok_intel(file_path):
    print(f"\n[*] MEMULAI ANALISIS KOMENTAR TIKTOK (PENETRASI SOSMED)")
    print("="*60)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()

        # 1. Deteksi Kata Kunci Sensitif
        targets = {
            "INSTANSI": [r"tni", r"al", r"mabes", r"polri", r"aparat"],
            "ISU": [r"beking", r"minyak", r"solar", r"mafia", r"duit", r"setoran"],
            "LOKASI": [r"ogan ilir", r"sumsel", r"musi", r"palembang"]
        }

        print("[+] PEMETAAN NARASI KOMENTAR:")
        for category, patterns in targets.items():
            found = []
            for p in patterns:
                matches = re.findall(p, text.lower())
                if matches:
                    found.append(f"{p} ({len(matches)}x)")
            print(f"    - {category}: {', '.join(found) if found else 'Bersih'}")

        # 2. Deteksi Pola Bot/Buzzer (Kalimat yang berulang)
        # Mencari kalimat yang panjangnya > 10 karakter dan muncul lebih dari 2 kali
        lines = [line.strip() for line in text.split('\n') if len(line.strip()) > 10]
        line_counts = Counter(lines)
        duplicates = {k: v for k, v in line_counts.items() if v > 1}

        print("-" * 60)
        print("[*] DETEKSI POLA BUZZER/BOT:")
        if duplicates:
            for msg, count in duplicates.items():
                print(f"    ⚠️ REPETISI TERDETEKSI ({count}x): '{msg[:50]}...'")
        else:
            print("    ✅ Tidak ditemukan pola repetisi masif (Komentar Organik).")

        # 3. Rekomendasi Sintel
        print("-" * 60)
        print("[*] KESIMPULAN OPERASIONAL:")
        total_mentions = text.lower().count("beking") + text.lower().count("mafia")
        if total_mentions > 5:
            print("    🔥 STATUS: HIGH RISK. Isu 'Bekingan' sudah menjadi sentimen utama publik.")
            print("    👉 SARAN: Segera buat narasi tandingan (Counter-OP) yang fokus pada kegiatan sosial atau operasi resmi.")
        else:
            print("    ⚪ STATUS: LOW RISK. Sentimen masih tersebar dan tidak fokus.")

    except FileNotFoundError:
        print(f"[!] File {file_path} tidak ditemukan. Sila buat file tersebut dan isi dengan copy-paste komentar TikTok.")

if __name__ == "__main__":
    analyze_tiktok_intel("comments.txt")