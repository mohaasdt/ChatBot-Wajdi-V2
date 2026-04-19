import csv
import os


def csv_file_exists(path="dataset_generated.csv"):
    return os.path.exists(path) or os.path.exists("dataset_clean.csv")


def _resolve_csv_path(path="dataset_generated.csv"):
    if os.path.exists(path):
        return path
    if os.path.exists("dataset_clean.csv"):
        return "dataset_clean.csv"
    return None


def csv_count_rows(path="dataset_generated.csv"):
    real_path = _resolve_csv_path(path)
    if not real_path:
        return {"ok": False, "error": "csv not found"}

    with open(real_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        count = sum(1 for _ in reader)

    return {"ok": True, "path": real_path, "count": count}


def csv_list_categories(path="dataset_generated.csv"):
    real_path = _resolve_csv_path(path)
    if not real_path:
        return {"ok": False, "error": "csv not found"}

    categories = set()

    with open(real_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cat = row.get("category", "").strip()
            if cat:
                categories.add(cat)

    return {"ok": True, "path": real_path, "categories": sorted(categories)}


def csv_search_rows(query, path="dataset_generated.csv", top_k=10):
    real_path = _resolve_csv_path(path)
    if not real_path:
        return {"ok": False, "error": "csv not found"}

    q = query.lower().strip()
    results = []

    with open(real_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            inp = row.get("input", "").strip()
            out = row.get("wjdi_ar", "").strip()
            cat = row.get("category", "").strip()

            joined = f"{inp} {out} {cat}".lower()
            if q in joined:
                results.append({
                    "input": inp,
                    "output": out,
                    "category": cat
                })

    return {"ok": True, "path": real_path, "results": results[:top_k]}