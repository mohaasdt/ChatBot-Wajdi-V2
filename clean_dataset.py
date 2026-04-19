import csv
import re
from pathlib import Path


SEED_FILE = "seed_dataset.txt"
OUTPUT_FILE = "dataset_clean.csv"


def normalize_text(text: str) -> str:
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


def infer_category(text: str) -> str:
    t = text.strip()

    if any(x in t for x in ["سلام", "صباح", "مساء", "مرحبا", "بسلامة"]):
        return "greetings"
    if any(x in t for x in ["فين", "منين", "شكون", "سميتك", "ساكن"]):
        return "identity"
    if any(x in t for x in ["دروك", "غدا", "البارح", "من بعد", "فيسع", "اليوم"]):
        return "time"
    if any(x in t for x in ["سير", "جي", "وقف", "نوض", "خليني", "اسكت", "خدم"]):
        return "commands"
    if any(x in t for x in ["عكود", "شوية", "شحال"]):
        return "quantities"
    if any(x in t for x in ["نكل", "ناكل", "نشرب", "الجوع", "العطش", "الماكلة", "الما"]):
        return "food"
    if any(x in t for x in ["السوق", "الثمن", "نشري", "الصرف", "غالي", "رخيص"]):
        return "shopping"
    if any(x in t for x in ["رحت", "راح", "خرج", "دخل", "نروح", "نرجع"]):
        return "movement"
    if any(x in t for x in ["مقلق", "فرحان", "خايف", "مخلوع", "عيان", "مريض", "سخون"]):
        return "emotions"
    if any(x in t for x in ["قشع", "هاكاك", "الصح", "تخلويض", "خربق", "داخل سخون"]):
        return "expressions"

    return "general"


def parse_csv_line(line: str):
    parts = [normalize_text(x) for x in line.split(",")]
    if len(parts) < 4:
        return None

    inp, wjdi_ar, wjdi_lat, category = parts[:4]

    if not inp or not wjdi_ar:
        return None

    if inp == "input" and wjdi_ar == "wjdi_ar":
        return None

    return {
        "input": inp,
        "wjdi_ar": wjdi_ar,
        "wjdi_lat": wjdi_lat,
        "category": category or infer_category(wjdi_ar),
    }


def transliterate_ar_to_lat_fallback(text: str) -> str:
    # fallback بسيط غير إلا ماكانش wjdi_lat
    mapping = {
        "ع": "3", "ح": "7", "خ": "kh", "غ": "gh", "ق": "9",
        "ش": "sh", "ج": "j", "ي": "y", "و": "w", "ا": "a",
        "ب": "b", "ت": "t", "ث": "th", "د": "d", "ذ": "dh",
        "ر": "r", "ز": "z", "س": "s", "ص": "s", "ض": "d",
        "ط": "t", "ظ": "z", "ف": "f", "ك": "k", "ل": "l",
        "م": "m", "ن": "n", "ه": "h", "ء": "", "ى": "a",
        "ة": "a",
    }
    out = []
    for ch in text:
        out.append(mapping.get(ch, ch))
    return re.sub(r"\s+", " ", "".join(out)).strip()


def parse_arrow_line(line: str):
    if "->" not in line:
        return None

    left, right = line.split("->", 1)
    inp = normalize_text(left)
    wjdi_ar = normalize_text(right)

    if not inp or not wjdi_ar:
        return None

    return {
        "input": inp,
        "wjdi_ar": wjdi_ar,
        "wjdi_lat": transliterate_ar_to_lat_fallback(wjdi_ar),
        "category": infer_category(wjdi_ar),
    }


def clean_dataset(seed_file: str, output_file: str):
    seed_path = Path(seed_file)
    if not seed_path.exists():
        print(f"[ERROR] File not found: {seed_file}")
        return

    rows = []
    seen = set()

    with seed_path.open("r", encoding="utf-8") as f:
        for raw_line in f:
            line = normalize_text(raw_line)

            if not line:
                continue

            if line == "input,wjdi_ar,wjdi_lat,category":
                continue

            parsed = None

            if "->" in line:
                parsed = parse_arrow_line(line)
            elif line.count(",") >= 3:
                parsed = parse_csv_line(line)

            if not parsed:
                continue

            key = (
                parsed["input"].strip().lower(),
                parsed["wjdi_ar"].strip().lower(),
            )

            if key in seen:
                continue

            seen.add(key)
            rows.append(parsed)

    rows.sort(key=lambda r: (r["category"], r["input"]))

    with open(output_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["input", "wjdi_ar", "wjdi_lat", "category"]
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"[OK] Clean rows: {len(rows)}")
    print(f"[OK] Saved to: {output_file}")


if __name__ == "__main__":
    clean_dataset(SEED_FILE, OUTPUT_FILE)