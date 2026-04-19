import json
import os
from datetime import datetime
from typing import Dict, List, Optional

HISTORY_FILE = "conversations.json"


def load_all_conversations() -> Dict:
    """Load all conversations from file"""
    if not os.path.exists(HISTORY_FILE):
        return {}
    
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_all_conversations(data: Dict) -> None:
    """Save all conversations to file"""
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error saving conversations: {e}")


def get_conversation_title(messages: List) -> str:
    """Generate a title from the first user message"""
    for msg in messages:
        if msg.get("role") == "User":
            content = msg.get("content", "")
            return content[:50] + "..." if len(content) > 50 else content
    return "Nouvelle conversation"


def save_conversation(conv_id: str, messages: List, language: str = "darija") -> None:
    """Save a single conversation"""
    all_convs = load_all_conversations()
    
    title = get_conversation_title(messages)
    
    all_convs[conv_id] = {
        "id": conv_id,
        "title": title,
        "language": language,
        "messages": messages,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "message_count": len(messages)
    }
    
    save_all_conversations(all_convs)


def get_conversation(conv_id: str) -> Optional[Dict]:
    """Get a specific conversation"""
    all_convs = load_all_conversations()
    return all_convs.get(conv_id)


def delete_conversation(conv_id: str) -> bool:
    """Delete a conversation"""
    all_convs = load_all_conversations()
    if conv_id in all_convs:
        del all_convs[conv_id]
        save_all_conversations(all_convs)
        return True
    return False


def list_conversations(limit: int = 50) -> List[Dict]:
    """List all conversations sorted by date (newest first)"""
    all_convs = load_all_conversations()
    conversations = list(all_convs.values())
    
    # Sort by updated_at, newest first
    conversations.sort(
        key=lambda x: x.get("updated_at", ""),
        reverse=True
    )
    
    return conversations[:limit]


def export_conversation_link(conv_id: str) -> Optional[str]:
    """Generate a shareable link for a conversation"""
    import base64
    conv = get_conversation(conv_id)
    
    if not conv:
        return None
    
    messages = conv.get("messages", [])
    chat_data = json.dumps(messages, ensure_ascii=False)
    encoded = base64.b64encode(chat_data.encode()).decode()
    
    # In production, this would be: https://yourdomain.com/?chat={encoded}
    return f"wajdibot://chat/{encoded}"


def clear_all_conversations() -> None:
    """Delete all conversations"""
    save_all_conversations({})


def search_conversations(query: str) -> List[Dict]:
    """Search conversations by title or content"""
    all_convs = load_all_conversations()
    results = []
    query_lower = query.lower()
    
    for conv in all_convs.values():
        # Search in title
        if query_lower in conv.get("title", "").lower():
            results.append(conv)
            continue
        
        # Search in messages
        for msg in conv.get("messages", []):
            if query_lower in msg.get("content", "").lower():
                results.append(conv)
                break
    
    return results
