import csv
import random
from collections import defaultdict

INPUT_FILE = "dataset_clean.csv"
OUTPUT_FILE = "dataset_10000.csv"
TARGET_SIZE = 10000

# particles / intensifiers
PREFIXES = ["", "راه ", "واش ", "غير ", "بلا ما "]
SUFFIXES = ["", " دابا", " شوية", " بزاف", " مزيان", " برك"]
INTENSIFIERS = {
    "بزاف": ["عكود", "بزاف", "عكود بزاف"],
    "دابا": ["دروك", "دابا", "حالاً"],
    "شوية": ["شوية", "قليلة", "غير شوية"],
}

# simple lexical variants
LEX_MAP = {
    "الآن": ["دابا", "دروك"],
    "دابا": ["دروك", "دابا"],
    "بزاف": ["عكود", "بزاف"],
    "شوية": ["شوية", "قليلة"],
    "مشى": ["راح", "مشى"],
    "سول": ["سقسي", "سول"],
    "ما كيبان والو": ["ما يقشع والو", "ما باين والو"],
    "فين": ["فين", "فين راه"],
    "شنو": ["شنو", "اش"],
    "واش": ["واش", "واش راه"],
    "بغيت": ["بغيت", "راني باغي"],
    "نمشي": ["نروح", "نمشي"],
    "نرتاح": ["نريح", "نرتاح"],
    "ننعس": ["نرقد", "ننعس"],
    "الطريق": ["الطريق", "الثنية"],
    "التليفون": ["التليفون", "الهاتف"],
    "المال": ["الفلوس", "المال"],
    "الثمن": ["السومة", "الثمن"],
}

def normalize(text: str) -> str:
    return " ".join(text.strip().split())

def substitute_words(text: str):
    """replace one token/phrase at a time"""
    variants = {text}
    for src, reps in LEX_MAP.items():
        if src in text:
            for rep in reps:
                variants.add(normalize(text.replace(src, rep)))
    return variants

def add_prefix_suffix(text: str):
    results = set()
    for p in PREFIXES:
        for s in SUFFIXES:
            results.add(normalize(f"{p}{text}{s}"))
    return results

def reorder_small(text: str):
    words = text.split()
    results = {text}
    if 2 <= len(words) <= 5:
        results.add(normalize(" ".join(words[::-1])))
        if len(words) >= 3:
            rotated = words[1:] + words[:1]
            results.add(normalize(" ".join(rotated)))
    return results

def intensify(text: str):
    results = {text}
    for src, reps in INTENSIFIERS.items():
        if src in text:
            for rep in reps:
                results.add(normalize(text.replace(src, rep)))
    return results

def generate_variants(text: str):
    pool = {normalize(text)}
    stage1 = set()
    for t in pool:
        stage1 |= substitute_words(t)
        stage1 |= add_prefix_suffix(t)
        stage1 |= reorder_small(t)
        stage1 |= intensify(t)

    stage2 = set()
    for t in stage1:
        stage2.add(normalize(t))
        stage2 |= substitute_words(t)

    cleaned = {
        x for x in stage2
        if x and len(x) <= 80 and x != "->"
    }
    return cleaned

pairs = []
seen_pairs = set()

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    base_rows = list(reader)

# keep originals first
for row in base_rows:
    inp = normalize(row["input"])
    out = normalize(row["wjdi_ar"])
    cat = normalize(row.get("category", "generated") or "generated")
    key = (inp, out)
    if inp and out and key not in seen_pairs and inp != out:
        pairs.append([inp, out, row.get("wjdi_lat", ""), cat])
        seen_pairs.add(key)

# generate new pairs
random.shuffle(base_rows)

while len(pairs) < TARGET_SIZE:
    progress_before = len(pairs)

    for row in base_rows:
        inp = normalize(row["input"])
        out = normalize(row["wjdi_ar"])
        cat = normalize(row.get("category", "generated") or "generated")

        in_vars = list(generate_variants(inp))
        out_vars = list(generate_variants(out))

        random.shuffle(in_vars)
        random.shuffle(out_vars)

        # combine only a few each round to avoid nonsense explosion
        for i in in_vars[:12]:
            for o in out_vars[:12]:
                if i == o:
                    continue
                if len(i.split()) > 8 or len(o.split()) > 8:
                    continue
                key = (i, o)
                if key not in seen_pairs:
                    pairs.append([i, o, "", cat or "generated"])
                    seen_pairs.add(key)
                    if len(pairs) >= TARGET_SIZE:
                        break
            if len(pairs) >= TARGET_SIZE:
                break
        if len(pairs) >= TARGET_SIZE:
            break

    # stop if no new data was added
    if len(pairs) == progress_before:
        break

# shuffle and write
random.shuffle(pairs)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["input", "wjdi_ar", "wjdi_lat", "category"])
    writer.writerows(pairs[:TARGET_SIZE])

print(f"Generated {min(len(pairs), TARGET_SIZE)} rows into {OUTPUT_FILE}")