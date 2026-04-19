import csv
import random
import re

WORD_TRANSLATIONS = {}


# =========================
# LOAD DATASET (CSV ONLY)
# =========================
def load_seed_dataset(path="dataset_generated.csv"):
    pairs = []

    # 1) try generated
    try:
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                darija = row.get("input", "").strip()
                wjdi = row.get("wjdi_ar", "").strip()

                if darija and wjdi:
                    pairs.append({"input": darija, "output": wjdi})

        if pairs:
            return pairs
    except FileNotFoundError:
        pass

    # 2) fallback clean
    try:
        with open("dataset_clean.csv", "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                darija = row.get("input", "").strip()
                wjdi = row.get("wjdi_ar", "").strip()

                if darija and wjdi:
                    pairs.append({"input": darija, "output": wjdi})

        if pairs:
            return pairs
    except FileNotFoundError:
        pass

    # 3) fallback old seed txt
    try:
        with open("seed_dataset.txt", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()

                if not line or "->" not in line:
                    continue

                parts = line.split("->", 1)
                if len(parts) != 2:
                    continue

                darija = parts[0].strip()
                wjdi = parts[1].strip()

                if darija and wjdi:
                    pairs.append({"input": darija, "output": wjdi})
    except FileNotFoundError:
        pass

    return pairs


# =========================
# EXAMPLES
# =========================
def get_examples(n=12):
    pairs = load_seed_dataset()

    if not pairs:
        return ""

    sample = random.sample(pairs, min(n, len(pairs)))
    examples = []

    for row in sample:
        examples.append(f"darija: {row['input']}\nwjdi: {row['output']}")

    return "\n\n".join(examples)

# =========================
# SCRIPT DETECTION
# =========================
def detect_script(text):
    arabic_count = sum("\u0600" <= ch <= "\u06FF" for ch in text)
    latin_count = sum(("a" <= ch.lower() <= "z") for ch in text)

    return "arabic" if arabic_count >= latin_count else "latin"


# =========================
# NORMALIZATION (IMPORTANT)
# =========================
def normalize_text(text):
    text = text.lower().strip()

    # remove noise
    text = re.sub(r"[؟?\"']", "", text)

    # remove useless words
    noise_words = [
        "klma", "mot", "word",
        "anglais", "langlais",
        "b anglais", "en anglais",
        "traduction", "meaning"
    ]

    for w in noise_words:
        text = text.replace(w, "")

    return text.strip()


# =========================
# RULE-BASED WJDI STYLE
# =========================
def to_wjdi_rules(text):
    replacements = [
        (r"\bبزاف\b", "عكود"),
        (r"\bدابا\b", "دروك"),
        (r"\bسول\b", "سقسي"),
        (r"\bبسرعة\b", "فيسع"),
        (r"\bصافي\b", "هاكاك"),
        (r"\bكيف داير\b", "واش راك"),
        (r"\bشنو واقع\b", "واش صاري"),
        (r"\bما كيبان والو\b", "ما يقشع والو"),
        (r"\bمشى\b", "راح"),
    ]

    out = text

    for pattern, repl in replacements:
        out = re.sub(pattern, repl, out, flags=re.IGNORECASE)

    return out


# =========================
# DICTIONARY
# =========================
WORD_TRANSLATIONS.update({
    "a lot": {"ar": "عكود", "lat": "3kud"},
    "too much": {"ar": "عكود", "lat": "3kud"},
    "many": {"ar": "عكود", "lat": "3kud"},
    "little": {"ar": "شوية", "lat": "chwia"},
    "now": {"ar": "دروك", "lat": "drwk"},
    "go": {"ar": "راح", "lat": "ra7"},
    "eat": {"ar": "كل", "lat": "kel"},
    "drink": {"ar": "شرب", "lat": "shreb"},
    "sleep": {"ar": "رقد", "lat": "rgd"},
    "hello": {"ar": "سلام", "lat": "salam"},
    "bye": {"ar": "بسلامة", "lat": "bslama"},
    "what": {"ar": "اش", "lat": "ach"},
    "why": {"ar": "علاش", "lat": "3lash"},
})


# =========================
# TRANSLATION QUERY
# =========================
def extract_translation_query(text):
    t = text.strip().lower()

    patterns = [
        r'c quoi\s+(.+)',
        r'what is\s+(.+)',
        r'chno hiya\s+(.+)',
        r'chno howa\s+(.+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, t)
        if match:
            return match.group(1).strip()

    return None


# =========================
# MAIN TRANSLATION FUNCTION (FIXED 🔥)
# =========================
def direct_translate_word(user_message):
    text = normalize_text(user_message)

    # 🔥 1. direct lookup (MOST IMPORTANT)
    for key in WORD_TRANSLATIONS:
        if key in text:
            script = detect_script(user_message)
            if script == "latin":
                return WORD_TRANSLATIONS[key]["lat"]
            return WORD_TRANSLATIONS[key]["ar"]

    # 🔹 2. pattern extraction
    term = extract_translation_query(user_message)

    if term:
        term = normalize_text(term)

        for key in WORD_TRANSLATIONS:
            if key in term:
                script = detect_script(user_message)
                if script == "latin":
                    return WORD_TRANSLATIONS[key]["lat"]
                return WORD_TRANSLATIONS[key]["ar"]

    return None
def search_in_dataset(user_input, path="dataset_generated.csv"):
    pairs = load_seed_dataset(path)

    if not pairs:
        return None

    user = normalize_text(user_input)
    best_match = None
    best_score = 0

    for row in pairs:
        candidate = normalize_text(row["input"])

        if user == candidate:
            return to_wjdi_rules(row["output"])

        common = len(set(user.split()) & set(candidate.split()))
        if common > best_score:
            best_score = common
            best_match = row["output"]

    if best_match and best_score > 0:
        return to_wjdi_rules(best_match)

    return None