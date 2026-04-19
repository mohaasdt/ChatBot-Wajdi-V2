from router import detect_intent
from mcp_protocol import MCPRequest, MCPResponse
from mcp_executor import execute_tool


def _extract_name(user_message: str) -> str:
    text = user_message.strip()
    lowered = text.lower()

    if "my name is" in lowered:
        return text[lowered.find("my name is") + len("my name is"):].strip()

    if "ana smiti" in lowered:
        return text[lowered.find("ana smiti") + len("ana smiti"):].strip()

    if "smiti" in lowered:
        return text[lowered.find("smiti") + len("smiti"):].strip()

    return ""


def _extract_dialect(user_message: str) -> str:
    text = user_message.lower()

    if "wajdi" in text or "wejdia" in text or "وجدية" in text:
        return "wajdi"
    if "darija" in text or "دارجة" in text:
        return "darija"

    return "wajdi"


def _extract_filename(user_message: str) -> str:
    words = user_message.strip().split()
    for w in words:
        if "." in w:
            return w.strip()
    return ""


def _safe_ok(data) -> bool:
    if isinstance(data, dict):
        return bool(data.get("ok", False) or data.get("status") == "success")
    return False


def _safe_result(data, default=None):
    if default is None:
        default = ""

    if not isinstance(data, dict):
        return data if data is not None else default

    if "result" in data:
        return data["result"]

    if "text" in data:
        return data["text"]

    if "memory" in data:
        return data["memory"]

    if "response" in data:
        return data["response"]

    return default


def handle_mcp_request(user_message: str, history: list):
    intent = detect_intent(user_message)

    request = MCPRequest(
        user_message=user_message,
        intent=intent,
        history=history,
        metadata={}
    )

    # memory clear
    if request.intent == "clear_memory":
        r = execute_tool("memory_clear")
        return MCPResponse(
            handled=True,
            source="memory_clear",
            content=str(_safe_result(r, "memory cleared"))
        )

    # profile summary
    if request.intent == "profile":
        r = execute_tool("profile_summary")
        return MCPResponse(
            handled=True,
            source="profile",
            content=str(_safe_result(r, "no profile data"))
        )

    # set name
    if request.intent == "set_name":
        name = _extract_name(request.user_message)
        if name:
            r = execute_tool("profile_set_name", name=name)
            return MCPResponse(
                handled=True,
                source="profile_set_name",
                content=str(_safe_result(r, f"name saved: {name}"))
            )

    # set dialect
    if request.intent == "set_dialect":
        dialect = _extract_dialect(request.user_message)
        r = execute_tool("profile_set_dialect", dialect=dialect)
        return MCPResponse(
            handled=True,
            source="profile_set_dialect",
            content=str(_safe_result(r, f"dialect set to {dialect}"))
        )

    # memory recall
    if request.intent == "memory":
        r = execute_tool("memory_recall", user_message=request.user_message)
        content = _safe_result(r, "")
        if content:
            return MCPResponse(
                handled=True,
                source="memory",
                content=str(content)
            )

    # explicit style request
    if request.intent == "style_request":
        return MCPResponse(
            handled=True,
            source="style",
            content="ana hna, golli wash rak?"
        )

    # direct translation
    r = execute_tool("translate", user_message=request.user_message)
    translate_result = _safe_result(r, "")
    if _safe_ok(r) and translate_result:
        return MCPResponse(
            handled=True,
            source="translate",
            content=str(translate_result)
        )

    # IMPORTANT:
    # ila kan translation w ma l9inach jawb f data,
    # ma نخليوش Gemini يخترع tarjamat
    if request.intent == "translate":
        return MCPResponse(
            handled=True,
            source="translate_guard",
            content="ma 3endich had lklma f data dyali daba"
        )

    # detailed CSV search
    if request.intent == "dataset_search_detailed":
        r = execute_tool("csv_search_rows", query=request.user_message)
        result_data = _safe_result(r, {})

        if _safe_ok(r) and isinstance(result_data, dict) and result_data.get("ok"):
            results = result_data.get("results", [])
            if results:
                text = " | ".join(
                    [
                        f"{x.get('input', '')} -> {x.get('output', '')} [{x.get('category', '')}]"
                        for x in results[:5]
                    ]
                )
                return MCPResponse(
                    handled=True,
                    source="dataset_detailed",
                    content=text
                )

    # quick dataset lookup
    r = execute_tool("dataset_search", user_message=request.user_message)
    dataset_result = _safe_result(r, "")
    if _safe_ok(r) and dataset_result:
        return MCPResponse(
            handled=True,
            source="dataset",
            content=str(dataset_result)
        )

    # file read
    lowered = request.user_message.lower()
    if "read file" in lowered or "قرا ليا file" in lowered or "open file" in lowered:
        filename = _extract_filename(request.user_message)
        if filename:
            r = execute_tool("read_file", filename=filename)
            result_data = _safe_result(r, {})

            if _safe_ok(r) and isinstance(result_data, dict) and result_data.get("ok"):
                return MCPResponse(
                    handled=True,
                    source="file_read",
                    content=result_data.get("content", "")
                )

    # safe memory context for fallback metadata
    memory_context_raw = execute_tool("memory_context")
    memory_context_value = _safe_result(memory_context_raw, "")

    return MCPResponse(
        handled=False,
        source="none",
        content=None,
        metadata={
            "memory_context": memory_context_value,
            "intent": request.intent,
        }
    )