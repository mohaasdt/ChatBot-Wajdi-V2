import json
import os
from typing import Any, Dict, Optional

MEMORY_FILE = "memory_store.json"


def _default_memory() -> Dict[str, Any]:
    return {
        "user_name": None,
        "last_intent": None,
        "last_user_message": None,
        "last_bot_response": None,
        "context_text": "",
        "profile": {},
        "memory": {}
    }


def load_memory() -> Dict[str, Any]:
    if not os.path.exists(MEMORY_FILE):
        return _default_memory()

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            return _default_memory()

        base = _default_memory()
        base.update(data)

        if not isinstance(base.get("profile"), dict):
            base["profile"] = {}

        if not isinstance(base.get("memory"), dict):
            base["memory"] = {}

        if not isinstance(base.get("context_text"), str):
            base["context_text"] = ""

        return base

    except Exception:
        return _default_memory()


def save_memory(memory: Dict[str, Any]) -> None:
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)


def update_memory(key: str, value: Any) -> str:
    memory = load_memory()

    clean_key = str(key).strip().lower()
    clean_value = str(value).strip() if value is not None else ""

    if clean_key in ["name", "user_name", "username"]:
        memory["user_name"] = clean_value
        memory["profile"]["name"] = clean_value
    else:
        memory["memory"][clean_key] = clean_value

    save_memory(memory)
    return f"{clean_key} saved: {clean_value}"


def recall_memory(key: str) -> Optional[Any]:
    memory = load_memory()
    clean_key = str(key).strip().lower()

    if clean_key in ["name", "user_name", "username"]:
        return memory.get("user_name") or memory.get("profile", {}).get("name")

    if clean_key in memory.get("memory", {}):
        return memory["memory"][clean_key]

    if clean_key in memory.get("profile", {}):
        return memory["profile"][clean_key]

    return None


def answer_from_memory(question: str) -> Optional[str]:
    q = (question or "").strip().lower()
    memory = load_memory()
    user_name = memory.get("user_name") or memory.get("profile", {}).get("name")

    if any(x in q for x in [
        "3a9el 3la smiti",
        "wach 3a9el 3la smiti",
        "kat3ref smiti",
        "do you remember my name",
        "remember my name"
    ]):
        if user_name:
            return f"eeh, smitk {user_name}"
        return "la, mazal ma 9elti lya smitk"

    if any(x in q for x in ["ach smiti", "what is my name"]):
        if user_name:
            return f"smitk {user_name}"
        return "la, ma 3reftch smitk mazal"

    for key, value in memory.get("memory", {}).items():
        if key in q:
            return f"{key}: {value}"

    return None


def remember_context_text(text: str) -> str:
    memory = load_memory()
    clean_text = (text or "").strip()
    memory["context_text"] = clean_text
    save_memory(memory)
    return f"context saved: {clean_text}"


def get_context_text() -> str:
    memory = load_memory()
    return memory.get("context_text", "")


def clear_context_text() -> str:
    memory = load_memory()
    memory["context_text"] = ""
    save_memory(memory)
    return "context cleared"


def clear_memory() -> None:
    save_memory(_default_memory())


def set_user_name(name: str) -> None:
    memory = load_memory()
    clean_name = name.strip()
    memory["user_name"] = clean_name
    memory["profile"]["name"] = clean_name
    save_memory(memory)


def get_user_name() -> Optional[str]:
    memory = load_memory()
    return memory.get("user_name") or memory.get("profile", {}).get("name")


def set_last_interaction(user_message: str, bot_response: str, intent: str) -> None:
    memory = load_memory()
    memory["last_user_message"] = user_message
    memory["last_bot_response"] = bot_response
    memory["last_intent"] = intent
    save_memory(memory)


def get_last_bot_response() -> Optional[str]:
    memory = load_memory()
    return memory.get("last_bot_response")


def get_last_user_message() -> Optional[str]:
    memory = load_memory()
    return memory.get("last_user_message")


def get_last_intent() -> Optional[str]:
    memory = load_memory()
    return memory.get("last_intent")