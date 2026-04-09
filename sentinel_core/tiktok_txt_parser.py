import re
from typing import Iterable

_SYSTEM_TOKENS = {
    "reply",
    "hide",
    "like",
    "translate",
    "see translation",
}

_TIME_PATTERN = re.compile(
    r"^(?:\d+-\d+|\d+[smhdw]|\d+[smhdw]\s*ago|\d+\s*weeks?\s*ago|\d+\s*days?\s*ago)$",
    re.IGNORECASE,
)

_DIGITS_PATTERN = re.compile(r"^\d+$")
_REPLIES_PATTERN = re.compile(r"view\s+(\d+)\s+(?:repl(?:y|ies)?|more)", re.IGNORECASE)


def _is_system_line(text: str) -> bool:
    normalized = text.strip().lower()
    return normalized in _SYSTEM_TOKENS or normalized.startswith("view ")


def time_to_sort_order(time_text: str) -> int:
    normalized = (time_text or "").strip().lower()

    if not normalized:
        return 999

    if "-" in normalized:
        return 100

    seconds_or_minutes_or_hours = re.search(r"(\d+)\s*([smh])\b", normalized)
    if seconds_or_minutes_or_hours:
        return 0

    days = re.search(r"(\d+)\s*d(?:ay|ays)?\b", normalized)
    if days:
        return int(days.group(1))

    weeks = re.search(r"(\d+)\s*w(?:eek|eeks)?\b", normalized)
    if weeks:
        return int(weeks.group(1)) * 7

    return 999


def parse_tiktok_txt_lines(lines: Iterable[str]) -> list[dict]:
    cleaned_lines = [line.strip() for line in lines if line and line.strip()]

    results: list[dict] = []
    i = 0
    total = len(cleaned_lines)

    while i < total:
        username = cleaned_lines[i]

        if _is_system_line(username) or _DIGITS_PATTERN.match(username):
            i += 1
            continue

        anchor_index = -1
        comment_parts: list[str] = []

        for j in range(i + 1, min(i + 14, total)):
            probe = cleaned_lines[j]
            if _TIME_PATTERN.match(probe):
                anchor_index = j
                break

            if _is_system_line(probe) or _DIGITS_PATTERN.match(probe):
                continue

            comment_parts.append(probe)

        if anchor_index == -1:
            i += 1
            continue

        comment_text = " ".join(comment_parts).strip()
        if not comment_text:
            i = anchor_index + 1
            continue

        likes = 0
        replies = 0

        for k in range(anchor_index + 1, min(anchor_index + 6, total)):
            row = cleaned_lines[k]

            if _DIGITS_PATTERN.match(row) and likes == 0:
                likes = int(row)
                continue

            match_replies = _REPLIES_PATTERN.search(row)
            if match_replies:
                replies = int(match_replies.group(1))

        time_text = cleaned_lines[anchor_index]
        results.append(
            {
                "Username": username,
                "Isi Komentar": comment_text,
                "Waktu": time_text,
                "Urutan_Sort": time_to_sort_order(time_text),
                "Likes": likes,
                "Replies": replies,
            }
        )

        i = anchor_index + 1

    return results
