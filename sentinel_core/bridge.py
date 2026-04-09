import re

import requests
from bs4 import BeautifulSoup

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    )
}


def fetch_external_bridge_data(username: str, video_id: str) -> tuple[str, str]:
    created_on = "Not Found (Protected)"
    posted_at = "Not Found"

    if username:
        try:
            sb_url = f"https://socialblade.com/tiktok/user/{username.replace('@', '')}"
            response = requests.get(sb_url, headers=DEFAULT_HEADERS, timeout=10)
            if response.status_code == 200:
                match = re.search(r"Created On.*?font-extralight\">(.*?)<", response.text, re.DOTALL)
                if match:
                    created_on = match.group(1).strip()
        except requests.RequestException:
            pass

    if video_id:
        try:
            ub_url = f"https://urlebird.com/video/{video_id}/"
            response = requests.get(ub_url, headers=DEFAULT_HEADERS, timeout=10)
            if response.status_code == 200:
                soup_ub = BeautifulSoup(response.text, "html.parser")
                h6_tag = soup_ub.find("h6", string=re.compile(r"Posted", re.IGNORECASE))
                if h6_tag:
                    posted_at = h6_tag.get_text(strip=True)
        except requests.RequestException:
            pass

    return created_on, posted_at
