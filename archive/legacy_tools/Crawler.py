import requests
from bs4 import BeautifulSoup

def direct_target_analysis():
    # Target utama yang Bapak berikan
    target_urls = [
        "https://www.redaksibaru.id/news/1701422202/lolos-dari-jerat-hukum-aabranda-diduga-punya-tiket-sakti-dari-mabes-tni"
    ]
    
    print(f"\n[*] MENGAKTIFKAN PENETRASI LANGSUNG KE TARGET URL")
    print("="*60)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    }

    for url in target_urls:
        try:
            print(f"[+] Menghubungi Sumber: {url}")
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Mengambil Judul
                title = soup.find('h1').text.strip() if soup.find('h1') else "Judul tidak ditemukan"
                
                # Mengambil isi konten (mencari paragraf)
                paragraphs = soup.find_all('p')
                full_text = " ".join([p.text for p in paragraphs])
                
                print(f"\n[!] JUDUL DETEKSI: {title}")
                
                # Deteksi Kata Kunci Sensitif (Intelligence Keyword)
                intel_keywords = ['mabes tni', 'tni al', 'beking', 'tiket sakti', 'ilegal', 'solar', 'ogan ilir']
                found_keywords = [word for word in intel_keywords if word in full_text.lower()]
                
                if found_keywords:
                    print(f"    ⚠️ SENTIMEN: KRITIS/NEGATIF (Ditemukan Keyword: {', '.join(found_keywords)})")
                    print(f"    🔍 ANALISIS: Narasi ini menyerang marwah institusi dengan isu bekingan.")
                else:
                    print("    ⚪ SENTIMEN: NETRAL")
                
                print("-" * 60)
            else:
                print(f"[!] Gagal akses URL. Code: {response.status_code}")
                
        except Exception as e:
            print(f"[!] Error: {e}")

if __name__ == "__main__":
    direct_target_analysis()