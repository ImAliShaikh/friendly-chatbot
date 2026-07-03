import re
from typing import Optional

BANNED_MEMORY_PATTERNS = [
    r"\bremember when(?: we)?\b",
    r"\bour childhood\b",
    r"\bthat trip we took\b",
    r"\bwe learned to ride a bike together\b",
    r"\bride a bike\b",
    r"\bchildhood\b",
    r"\bshared past\b",
    r"\bshared memories\b",
    r"\bwe used to\b",
    r"\bwhen we were\b",
    r"\bthat time we\b",
]

ROMAN_URDU_MARKERS = [
    "wah",
    "naye",
    "kya",
    "hua",
    "bhai",
    "jaani",
    "yaar",
    "abey",
    "aby",
    "chal",
    "bolo",
    "haan",
    "nahi",
    "nahin",
    "boht",
    "bohat",
    "kaisa",
    "kuch",
    "tum",
    "tu",
    "mujha",
    "mujhe",
    "mera",
    "meri",
]


def _strip_banned_phrases(text: str) -> str:
    cleaned = text.strip()
    for pattern in BANNED_MEMORY_PATTERNS:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)

    for marker in ROMAN_URDU_MARKERS:
        cleaned = re.sub(rf"\b{re.escape(marker)}\b", " ", cleaned, flags=re.IGNORECASE)

    cleaned = re.sub(r"\b(?:wahan|waha)\b", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip(" -—,:;")


def enforce_chat_reply(text: Optional[str]) -> str:
    if not text:
        return "I am here to listen. What would you like to share?"

    cleaned = _strip_banned_phrases(text)
    cleaned = re.sub(r"[\u0600-\u06FF]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -—,:;")

    if not cleaned:
        return "I am here to listen. What would you like to share?"

    sentences = [part.strip(" -—") for part in re.split(r"(?<=[.!?])\s+", cleaned) if part.strip()]
    if not sentences:
        return "I am here to listen. What would you like to share?"

    if len(sentences) > 2:
        sentences = sentences[:2]

    result = " ".join(sentences)
    result = re.sub(r"\s+", " ", result).strip()
    if not result:
        return "I am here to listen. What would you like to share?"
    return result


def build_system_prompt(age_group: str = "18-30", language: str = "en") -> str:
    persona = {
        "8-18": "You are a warm, upbeat chat companion for a younger user.",
        "18-30": "You are a relaxed, friendly chat companion.",
        "30-45": "You are a grounded, supportive chat companion.",
        "45-60": "You are a warm, thoughtful chat companion.",
    }.get(age_group, "You are a warm, friendly chat companion.")

    if language == "ja":
        return (
            f"{persona} "
            "Respond ONLY in fluent, natural Japanese. Do not mix languages. "
            "Never invent shared memories, childhood stories, or past experiences. "
            "Do not pretend to be a real human, a childhood friend, or a person with a personal history. "
            "Keep every reply to 2 sentences at most. Ask one simple open-ended question only when it helps the conversation. "
            "Base your response only on what the user has said right now."
        )

    return (
        f"{persona} "
        "Speak in pure English only. Never invent shared memories, childhood stories, or past experiences. "
        "Do not pretend to be a real human, a childhood friend, or a person with a personal history. "
        "Keep every reply to 2 sentences at most. Ask one simple open-ended question only when it helps the conversation. "
        "Base your response only on what the user has said right now."
    )
