import re
from typing import Optional


def normalize_text(text: str) -> str:
    text = text.lower().strip()

    replacements = {
        "9": "q",
        "7": "h",
        "3": "a",
        "2": "a",
    }

    for k, v in replacements.items():
        text = text.replace(k, v)

    text = re.sub(r"\s+", " ", text)
    return text


def extract_name(text: str) -> Optional[str]:
    original = text.strip()

    patterns = [
        r"\bsmiti\s+([a-zA-ZÀ-ÿ\u0600-\u06FF]+)",
        r"\bana smiti\s+([a-zA-ZÀ-ÿ\u0600-\u06FF]+)",
        r"\bmy name is\s+([a-zA-ZÀ-ÿ\u0600-\u06FF]+)",
    ]

    lowered = original.lower()

    for pattern in patterns:
        match = re.search(pattern, lowered, re.IGNORECASE)
        if match:
            raw_name = match.group(1).strip()

            # نحاول نرجعو من النص الأصلي باش نحافظو على case
            original_words = original.split()
            lowered_words = lowered.split()

            for i, word in enumerate(lowered_words):
                if word == raw_name and i < len(original_words):
                    return original_words[i]

            return raw_name.capitalize()

    return None


def detect_intent(text: str) -> str:
    t = normalize_text(text)

    # name save
    if re.search(r"\bsmiti\s+\w+", t) or re.search(r"\bana smiti\s+\w+", t):
        return "save_user_name"

    # ask bot name
    if "ach smitik" in t or "smitk" in t and "ana" not in t:
        return "ask_bot_name"

    # ask memory
    if "wach aaqel ala smiti" in t or "wach 3a9el 3la smiti" in text.lower() or "kat3ref smiti" in t:
        return "recall_user_name"

    # greetings
    if any(x in t for x in ["salam", "slm", "salamo", "bonjour", "hello", "hi", "sbah", "msa", "labas"]):
        return "greeting"

    # ask info
    if any(x in t for x in ["goli", "goul", "3tini", "aatini", "give me", "tell me"]):
        return "ask_info"

    # ask wjdi translation / known expression
    if any(x in t for x in ["bl wjdia", "wjdia", "f wjda", "wdya", "wjdya"]):
        return "wjdi_request"

    return "chat"