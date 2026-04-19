from memory import (
    load_memory,
    update_memory,
    answer_from_memory,
    remember_context_text,
    clear_memory,
)
from wjdi_utils import direct_translate_word, search_in_dataset
from profile import (
    load_profile,
    set_preferred_dialect,
    set_name,
    read_profile_summary,
)
from local_search import search_dataset_detailed


def tool_direct_translate(user_message):
    return direct_translate_word(user_message)


def tool_dataset_search(user_message):
    return search_in_dataset(user_message)


def tool_dataset_search_detailed(user_message):
    return search_dataset_detailed(user_message)


def tool_memory_answer(user_message):
    return answer_from_memory(user_message)


def tool_memory_context():
    return remember_context_text()


def tool_save_memory(user_message, bot_reply):
    return update_memory(user_message, bot_reply)


def tool_load_memory():
    return load_memory()


def tool_clear_memory():
    clear_memory()
    return "memory cleared"


def tool_load_profile():
    return load_profile()


def tool_profile_summary():
    return read_profile_summary()


def tool_set_dialect(dialect):
    profile = set_preferred_dialect(dialect)
    return f"preferred dialect updated to {profile['preferred_dialect']}"


def tool_set_name(name):
    profile = set_name(name)
    return f"name saved: {profile['name']}"