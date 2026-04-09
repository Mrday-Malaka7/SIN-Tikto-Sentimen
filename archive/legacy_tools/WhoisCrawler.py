import whois
from datetime import datetime

def domain_forensic(url):
    # Ekstrak domain dari URL
    domain = url.split("//")[-1].split("/")[0]
    
    print(f"\n[*] MEMULAI PELACAKAN DIGITAL (WHOIS LOOKUP): {domain}")
    print("="*70)
    
    try:
        w = whois.whois(domain)
        
        # 1. Analisis Umur Situs (Credibility Check)
        creation_date = w.creation_date
        if isinstance(creation_date, list):
            creation_date = creation_date[0]
            
        print(f"[*] INFORMASI REGISTRASI:")
        print(f"    - Registrar    : {w.registrar}")
        print(f"    - Server Lokasi: {w.whois_server}")
        print(f"    - Tanggal Dibuat: {creation_date}")
        
        # 2. Analisis Anonimitas
        print(f"\n[*] IDENTITAS PENDAFTAR:")
        print(f"    - Nama Org     : {w.org if w.org else 'DISEMBUNYIKAN (Privacy Protected)'}")
        print(f"    - Negara       : {w.country if w.country else 'Tidak Terdeteksi'}")
        print(f"    - Email        : {w.emails if w.emails else 'Tidak Ditemukan'}")
        
        # 3. Penilaian Sintel
        print("-" * 70)
        print(f"[*] HASIL ANALISIS FORENSIK:")
        
        # Jika pendaftar menggunakan Privacy Protection
        if not w.org or "Privacy" in str(w.org):
            print("    ⚠️ STATUS: ANONIM TERPROTEKSI.")
            print("    🔍 ANALISIS: Situs ini sengaja menyembunyikan identitas pemiliknya.")
            print("                Pola ini umum digunakan oleh media propaganda/adhoc.")
        else:
            print("    ✅ STATUS: TERIDENTIFIKASI.")
            
        # Cek apakah domain baru dibuat (indikasi situs musiman)
        days_old = (datetime.now() - creation_date).days
        print(f"    ⏳ UMUR DOMAIN: {days_old} hari")
        
        if days_old < 365:
            print("    ⚠️ PERINGATAN: Situs ini masih baru (kurang dari 1 tahun).")
            print("                   Sangat rawan digunakan sebagai alat serangan informasi sesaat.")

    except Exception as e:
        print(f"[!] Gagal menarik data Whois: {e}")

if __name__ == "__main__":
    target_url = "https://www.redaksibaru.id/news/1701422202/lolos-dari-jerat-hukum-aabranda-diduga-punya-tiket-sakti-dari-mabes-tni"
    domain_forensic(target_url)