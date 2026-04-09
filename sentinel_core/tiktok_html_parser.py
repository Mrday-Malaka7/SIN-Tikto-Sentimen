import os
import re
from urllib.parse import urlparse

from bs4 import BeautifulSoup


def _meta_content(soup: BeautifulSoup, name: str | None = None, prop: str | None = None) -> str:
    tag = soup.find("meta", attrs={"name": name}) if name else soup.find("meta", attrs={"property": prop})
    return tag.get("content", "-") if tag else "-"


def parse_canonical_info(canonical_url: str) -> tuple[str, str]:
    username = "sumselfiveminutes"
    video_id = "7602328798327098644"

    if not canonical_url:
        return username, video_id

    try:
        path_segments = [segment for segment in urlparse(canonical_url).path.split("/") if segment]
        for segment in path_segments:
            if segment.startswith("@"):
                username = segment[1:]

        if path_segments:
            # Usually last token is video/photo id.
            candidate = path_segments[-1]
            if candidate.isdigit():
                video_id = candidate
    except Exception:
        pass

    return username, video_id


def extract_tiktok_meta(soup: BeautifulSoup) -> dict:
    canonical_tag = soup.find("link", rel="canonical")
    canonical = canonical_tag["href"] if canonical_tag and canonical_tag.get("href") else ""

    return {
        "canonical": canonical,
        "keywords": _meta_content(soup, name="keywords"),
        "desc_long": _meta_content(soup, prop="og:description"),
        "title": _meta_content(soup, prop="og:title"),
    }


def _comment_containers(soup: BeautifulSoup):
    wrappers = soup.find_all("div", class_=re.compile(r"DivCommentItemWrapper"))
    if wrappers:
        return wrappers

    return soup.find_all(
        ["div", "article"],
        attrs={"data-e2e": re.compile(r"comment-item|comment-level-1", re.IGNORECASE)},
    )


def _resolve_avatar_path(img_src: str, folder_files: str) -> str:
    if not img_src:
        return "https://via.placeholder.com/50"

    image_name = os.path.basename(img_src).split("?")[0]
    if not image_name:
        return "https://via.placeholder.com/50"

    local_path = os.path.join(folder_files, image_name)
    if os.path.exists(local_path):
        return "file:///" + local_path.replace("\\", "/")

    return img_src


def extract_tiktok_comments_from_soup(soup: BeautifulSoup, folder_files: str) -> list[dict]:
    comments: list[dict] = []
    seen: set[tuple[str, str, str]] = set()

    for container in _comment_containers(soup):
        try:
            link_tag = container.find("a", href=re.compile(r"tiktok\.com/@"))
            user = ""
            user_url = ""
            if link_tag and link_tag.get("href"):
                user_url = link_tag["href"]
                user = "@" + user_url.split("@")[-1].split("?")[0]
            else:
                alt_user = container.find(["a", "span"], attrs={"data-e2e": re.compile(r"author-name|username", re.IGNORECASE)})
                if alt_user:
                    user = alt_user.get_text(strip=True)

            comment_tag = container.find("span", class_=re.compile(r"TUXText"))
            if not comment_tag:
                comment_tag = container.find(["p", "span"], attrs={"data-e2e": re.compile(r"comment-text|level-1-text", re.IGNORECASE)})
            comment = comment_tag.get_text(strip=True) if comment_tag else ""

            if not comment:
                continue

            time_tag = container.find("span", style=re.compile(r"color:\s*var\(--ui-text-placeholder\)", re.IGNORECASE))
            if not time_tag:
                time_tag = container.find("span", class_=re.compile(r"TUXText--color-tertiary|SpanTime", re.IGNORECASE))
            if not time_tag:
                time_tag = container.find(["span", "time"], attrs={"data-e2e": re.compile(r"comment-time|created-time", re.IGNORECASE)})
            comment_time = time_tag.get_text(strip=True) if time_tag else "N/A"

            img_tag = container.find("img")
            avatar = _resolve_avatar_path(img_tag.get("src", "") if img_tag else "", folder_files)

            key = (user or "unknown", comment, comment_time)
            if key in seen:
                continue
            seen.add(key)

            comments.append(
                {
                    "photo": avatar,
                    "user": user or "@unknown",
                    "comment": comment,
                    "url": user_url,
                    "time": comment_time,
                }
            )
        except Exception:
            continue

    return comments
