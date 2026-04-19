import json
import os

PROFILE_FILE = "user_profile.json"


def default_profile():
    return {
        "name": "",
        "preferred_dialect": "wajdi",
        "preferred_script": "auto",
        "notes": []
    }


def load_profile():
    if not os.path.exists(PROFILE_FILE):
        return default_profile()

    try:
        with open(PROFILE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            return default_profile()

        base = default_profile()
        base.update(data)
        return base
    except Exception:
        return default_profile()


def save_profile(profile):
    with open(PROFILE_FILE, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)


def set_preferred_dialect(dialect: str):
    profile = load_profile()
    profile["preferred_dialect"] = dialect
    save_profile(profile)
    return profile


def set_name(name: str):
    profile = load_profile()
    profile["name"] = name
    save_profile(profile)
    return profile


def read_profile_summary():
    profile = load_profile()
    name = profile.get("name", "")
    dialect = profile.get("preferred_dialect", "wajdi")
    script = profile.get("preferred_script", "auto")

    return f"name: {name or 'unknown'} | preferred_dialect: {dialect} | preferred_script: {script}"