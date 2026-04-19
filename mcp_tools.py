from tools import (
    tool_direct_translate,
    tool_dataset_search,
    tool_dataset_search_detailed,
    tool_memory_answer,
    tool_memory_context,
    tool_save_memory,
    tool_load_memory,
    tool_clear_memory,
    tool_profile_summary,
    tool_set_dialect,
    tool_set_name,
)
from csv_tools import (
    csv_count_rows,
    csv_list_categories,
    csv_search_rows,
)
from file_tools import (
    list_project_files,
    read_text_file,
)


def mcp_translate_tool(user_message):
    return tool_direct_translate(user_message)


def mcp_dataset_tool(user_message):
    return tool_dataset_search(user_message)


def mcp_dataset_detailed_tool(user_message):
    return tool_dataset_search_detailed(user_message)


def mcp_memory_recall_tool(user_message):
    return tool_memory_answer(user_message)


def mcp_memory_context_tool():
    return tool_memory_context()


def mcp_memory_save_tool(user_message, bot_reply):
    return tool_save_memory(user_message, bot_reply)


def mcp_load_state_tool():
    return tool_load_memory()


def mcp_clear_memory_tool():
    return tool_clear_memory()


def mcp_profile_tool():
    return tool_profile_summary()


def mcp_set_dialect_tool(dialect):
    return tool_set_dialect(dialect)


def mcp_set_name_tool(name):
    return tool_set_name(name)


def mcp_csv_count_tool():
    return csv_count_rows()


def mcp_csv_categories_tool():
    return csv_list_categories()


def mcp_csv_search_tool(query):
    return csv_search_rows(query)


def mcp_list_files_tool():
    return list_project_files()


def mcp_read_file_tool(filename):
    return read_text_file(filename)