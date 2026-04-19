from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class MCPRequest:
    user_message: str
    intent: str
    history: list
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MCPResponse:
    handled: bool
    source: str
    content: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)