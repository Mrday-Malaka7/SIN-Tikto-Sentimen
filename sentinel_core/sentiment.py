from typing import Iterable, Tuple

DEFAULT_ATTACKER_KEYWORDS = [
    "gatot",
    "ponto",
    "sunarko",
    "beking",
    "ijo",
    "mafia",
    "ilegal",
    "oknum",
    "bobrok",
    "suci",
    "salahin",
    "uang haram",
    "audit",
]

DEFAULT_DEFENDER_KEYWORDS = [
    "profesional",
    "bersih",
    "disiplin",
    "prosedur",
    "hoax",
    "fitnah",
    "percaya tni",
    "croscek",
    "berimbang",
    "tindak tegas",
    "fakta",
    "garda terdepan",
]


def classify_sentiment(
    text: str,
    attacker_keywords: Iterable[str] | None = None,
    defender_keywords: Iterable[str] | None = None,
) -> Tuple[str, list[str]]:
    normalized = (text or "").lower()
    attacker = list(attacker_keywords or DEFAULT_ATTACKER_KEYWORDS)
    defender = list(defender_keywords or DEFAULT_DEFENDER_KEYWORDS)

    matched: list[str] = []
    cluster = "Skeptis / Netral"

    for keyword in attacker:
        if keyword and keyword in normalized:
            matched.append(keyword)
            cluster = "Penyerang"

    for keyword in defender:
        if keyword and keyword in normalized:
            matched.append(keyword)
            cluster = "Pembela / Buzzer"

    return cluster, matched
