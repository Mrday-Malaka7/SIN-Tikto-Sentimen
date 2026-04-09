import requests
from bs4 import BeautifulSoup

def validate_profile(username, platform_url):
    print(f"[*] Validating @{username} on {platform_url}...")
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(platform_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            title = soup.title.string if soup.title else ""
            
            # Cek apakah judul mengandung keyword target
            keywords = ["sumsel", "news", "berita", "redaksi", "aprilia"]
            if any(key in title.lower() for key in keywords):
                print(f"[✅] MATCH FOUND: Content correlates with target keywords.")
            else:
                print(f"[⚠️] PROFILE EXISTS BUT NO CORRELATION: Might be a different person.")
        else:
            print(f"[❌] INACTIVE: Status Code {response.status_code}")
    except:
        print(f"[!] CONNECTION TIMEOUT")

# Contoh testing pada satu target
validate_profile("sumselfiveminutes", "https://www.facebook.com/sumselfiveminutes")