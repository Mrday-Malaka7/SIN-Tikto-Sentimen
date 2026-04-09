import trafilatura
import json
import re

def deep_penetration_analysis(url):
    print(f"\n[!] MEMULAI PENETRASI DIGITAL PADA TARGET: {url}")
    print("="*70)
    
    # 1. Download & Extract Content secara Mendalam
    downloaded = trafilatura.fetch_url(url)
    content = trafilatura.extract(downloaded, include_comments=True, include_tables=True)
    metadata = trafilatura.metadata.extract_metadata(downloaded)

    if not content:
        print("[!] Gagal menembus proteksi situs.")
        return

    # 2. Intelijen Metadata (Mencari Jejak Penulis/Waktu)
    print(f"[*] DATA PENERBIT:")
    print(f"    - Media   : {metadata.sitename if metadata.sitename else 'Tidak Terdaftar/Anonim'}")
    print(f"    - Penulis : {metadata.author if metadata.author else 'Anonim (Indikasi Black Campaign)'}")
    print(f"    - Tanggal : {metadata.date}")
    print("-" * 70)

    # 3. Entity Mapping (Mencari Hubungan Nama & Instansi)
    # Kita cari pola nama dan instansi dalam teks
    print(f"[*] MENCARI KETERKAITAN ENTITAS (ENTITY MAPPING):")
    
    # Pola untuk mencari nama oknum atau pangkat yang mungkin disebutkan
    entities_to_trace = {
        "INSTANSI": [r"mabes tni", r"tni al", r"polda", r"ditkrimsus"],
        "PERSONEL/OKNUM": [r"kolonel", r"letkol", r"mayor", r"akp", r"kombes"],
        "OPERASIONAL": [r"solar", r"illegal drilling", r"gudang", r"kapal", r"sungai musi"]
    }

    found_entities = {}
    content_lower = content.lower()
    
    for category, patterns in entities_to_trace.items():
        found = [p for p in patterns if re.search(p, content_lower)]
        found_entities[category] = found
        print(f"    - {category}: {', '.join(found) if found else 'Tidak Terdeteksi'}")

    # 4. Analisis "Tiket Sakti" (Narrative Weight)
    # Menghitung berapa kali narasi penyuapan/beking muncul
    critical_keywords = ['tiket sakti', 'beking', 'keamanan', 'koordinasi', 'upeti']
    weight = sum(content_lower.count(word) for word in critical_keywords)
    
    print("-" * 70)
    print(f"[*] HASIL ANALISIS PENETRASI:")
    if weight > 2:
        print(f"    🔥 STATUS: SERANGAN NARASI TINGKAT TINGGI ({weight} Poin)")
        print(f"    🔍 KESIMPULAN: Berita memiliki intensitas tinggi untuk menyudutkan institusi.")
    else:
        print(f"    ⚪ STATUS: NARASI RENDAH")
    
    # 5. Rekomendasi Sintel
    print("\n[*] REKOMENDASI OPERASIONAL:")
    print("    1. Trace IP/Hosting situs RedaksiBaru via Whois untuk melihat lokasi server.")
    print("    2. Bandingkan tanggal kejadian dengan Log AIS 'Movement History' di Sungai Musi.")

if __name__ == "__main__":
    target = "https://www.redaksibaru.id/news/1701422202/lolos-dari-jerat-hukum-aabranda-diduga-punya-tiket-sakti-dari-mabes-tni"
    deep_penetration_analysis(target)