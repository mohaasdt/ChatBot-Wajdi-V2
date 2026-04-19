import csv
import random

INPUT = "dataset_clean.csv"
OUTPUT = "dataset_generated.csv"


def to_latin(text):
    mapping = {
        "ع": "3", "ح": "7", "ق": "9",
        "ش": "sh", "خ": "kh", "غ": "gh",
        "ا": "a", "ب": "b", "ت": "t",
        "ج": "j", "د": "d", "ر": "r",
        "ز": "z", "س": "s", "ف": "f",
        "ك": "k", "ل": "l", "م": "m",
        "ن": "n", "و": "w", "ي": "y",
    }
    return "".join(mapping.get(c, c) for c in text)


def load():
    with open(INPUT, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def variations(inp, out):
    return [
        (inp, out),
        (f"واش {inp}", out),
        (inp + "؟", out),
        (inp + " دابا", out),
        (to_latin(inp), to_latin(out)),
        (inp + " نتا", out),
        ("شكون قال " + inp, out),
    ]


def run():
    data = load()
    rows = []
    seen = set()

    for row in data:
        for i, o in variations(row["input"], row["wjdi_ar"]):
            key = (i, o)
            if key not in seen:
                seen.add(key)
                rows.append({
                    "input": i,
                    "wjdi_ar": o,
                    "wjdi_lat": to_latin(o),
                    "category": row["category"]
                })

    print("Generated:", len(rows))

    with open(OUTPUT, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["input","wjdi_ar","wjdi_lat","category"])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    run()