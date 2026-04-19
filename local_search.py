from wjdi_utils import load_seed_dataset, normalize_text


def search_dataset_detailed(user_input, path="dataset_generated.csv", top_k=5):
    pairs = load_seed_dataset(path)
    if not pairs:
        return []

    user = normalize_text(user_input)
    scored = []

    for row in pairs:
        candidate = normalize_text(row["input"])

        common = len(set(user.split()) & set(candidate.split()))

        if user == candidate:
            common += 100

        if common > 0:
            scored.append({
                "input": row["input"],
                "output": row["output"],
                "score": common
            })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]