import socket

def hunt_subdomains(target_domain):
    # Daftar umum subdomain yang sering lupa diproteksi Cloudflare
    subdomains = ['cpanel', 'ftp', 'mail', 'webmail', 'direct', 'dev', 'db', 'admin', 'portal']
    
    print(f"[*] MEMULAI SUBDOMAIN HUNTING PADA: {target_domain}")
    print("="*60)
    
    for sub in subdomains:
        url = f"{sub}.{target_domain}"
        try:
            ip = socket.gethostbyname(url)
            # Jika IP bukan berawalan 172.x atau 104.x (Cloudflare), berarti IP ASLI bocor!
            status = "⚠️ POTENSI ORIGIN IP!" if not ip.startswith(("172.", "104.", "188.")) else "OK (Proxy)"
            print(f"[+] {url:25} -> {ip:15} | {status}")
        except socket.gaierror:
            pass

if __name__ == "__main__":
    hunt_subdomains("redaksibaru.id")