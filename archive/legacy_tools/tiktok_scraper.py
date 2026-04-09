import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

def scrape_tiktok_strong():
    url = "https://www.tiktok.com/@sumselfiveminutes/photo/7602328798327098644"
    chrome_options = Options()
    
    # Teknik Penyamaran Sintel
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    driver.maximize_window()

    print(f"[*] Target Locked: {url}")
    driver.get(url)
    
    print("[!] ACTION: Selesaikan CAPTCHA sekarang jika muncul!")
    time.sleep(15) # Waktu untuk Bapak bereskan Captcha

    # Scrolling Manual Trigger
    print("[*] Scrolling... Pastikan daftar komentar terbuka di layar.")
    for _ in range(20): 
        driver.execute_script("window.scrollBy(0, 800);")
        time.sleep(2)

    print("[*] Mengekstrak dengan metode Deep Scanning...")
    
    # Mencari semua elemen yang mengandung teks "Balas" atau "Reply" sebagai titik acuan komentar
    # Ini metode paling bandel karena teks tombol reply jarang berubah kelasnya
    comments_list = []
    
    # Mencari kontainer komentar menggunakan struktur hirarki (Ancestor)
    containers = driver.find_elements(By.XPATH, "//div[contains(@style, 'flex') and .//p]")

    for item in containers:
        try:
            # Mengambil text dari elemen P (Isi komentar) dan elemen User
            isi = item.find_element(By.TAG_NAME, "p").text
            user = item.find_element(By.TAG_NAME, "span").text # Biasanya span pertama adalah username
            
            if len(isi) > 1 and len(user) > 1: # Validasi data bukan sampah
                comments_list.append({
                    "Username": user,
                    "Isi Komentar": isi
                })
        except:
            continue

    # Pembersihan Data Ganda
    df = pd.DataFrame(comments_list).drop_duplicates()

    if not df.empty:
        df.to_excel("DATA_INTEL_TIKTOK_FINAL.xlsx", index=False)
        print(f"[✅] BERHASIL! {len(df)} Komentar diamankan.")
    else:
        print("[❌] Masih Gagal. TikTok memproteksi elemen teks.")
        print("[Saran Terakhir] Pak, biarkan browser tetap terbuka, lalu Bapak tekan CTRL+A (Select All) di halaman komentar itu, COPY, dan PASTE ke Notepad. Nanti biar saya yang buatkan skrip Python untuk 'Cleaning' dari Notepad itu jadi Excel. Itu cara paling anti-gagal.")

    driver.quit()

if __name__ == "__main__":
    scrape_tiktok_strong()