from mcp_tools import (
    mcp_translate_tool,
    mcp_dataset_tool,
    mcp_dataset_detailed_tool,
    mcp_memory_recall_tool,
    mcp_memory_context_tool,
    mcp_memory_save_tool,
    mcp_load_state_tool,
    mcp_clear_memory_tool,
    mcp_profile_tool,
    mcp_set_dialect_tool,
    mcp_set_name_tool,
    mcp_csv_count_tool,
    mcp_csv_categories_tool,
    mcp_csv_search_tool,
    mcp_list_files_tool,
    mcp_read_file_tool,
)


TOOL_REGISTRY = {
    "translate": {
        "description": "Direct word/phrase translation to wajdi",
        "handler": mcp_translate_tool,
        "args": ["user_message"],
    },
    "dataset_search": {
        "description": "Quick dataset lookup",
        "handler": mcp_dataset_tool,
        "args": ["user_message"],
    },
    "dataset_search_detailed": {
        "description": "Detailed dataset retrieval",
        "handler": mcp_dataset_detailed_tool,
        "args": ["user_message"],
    },
    "memory_recall": {
        "description": "Recall recent context from memory",
        "handler": mcp_memory_recall_tool,
        "args": ["user_message"],
    },
    "memory_context": {
        "description": "Get memory summary/context",
        "handler": mcp_memory_context_tool,
        "args": [],
    },
    "memory_save": {
        "description": "Save turn into memory",
        "handler": mcp_memory_save_tool,
        "args": ["user_message", "bot_reply"],
    },
    "memory_load": {
        "description": "Load current memory state",
        "handler": mcp_load_state_tool,
        "args": [],
    },
    "memory_clear": {
        "description": "Clear memory state",
        "handler": mcp_clear_memory_tool,
        "args": [],
    },
    "profile_summary": {
        "description": "Read user profile summary",
        "handler": mcp_profile_tool,
        "args": [],
    },
    "profile_set_dialect": {
        "description": "Set preferred dialect",
        "handler": mcp_set_dialect_tool,
        "args": ["dialect"],
    },
    "profile_set_name": {
        "description": "Set user name",
        "handler": mcp_set_name_tool,
        "args": ["name"],
    },
    "csv_count_rows": {
        "description": "Count rows in CSV dataset",
        "handler": mcp_csv_count_tool,
        "args": [],
    },
    "csv_list_categories": {
        "description": "List categories in CSV dataset",
        "handler": mcp_csv_categories_tool,
        "args": [],
    },
    "csv_search_rows": {
        "description": "Search rows in CSV dataset",
        "handler": mcp_csv_search_tool,
        "args": ["query"],
    },
    "list_files": {
        "description": "List project files",
        "handler": mcp_list_files_tool,
        "args": [],
    },
    "read_file": {
        "description": "Read text file content",
        "handler": mcp_read_file_tool,
        "args": ["filename"],
    },
}