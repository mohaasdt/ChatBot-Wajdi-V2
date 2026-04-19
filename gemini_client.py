import os
import time
import random
import requests
from dotenv import load_dotenv

from mcp_server import handle_mcp_request
from tools import tool_save_memory
from wjdi_utils import get_examples, to_wjdi_rules, detect_script
from cache import get_cached, set_cache
from logger import log_event
from personality import apply_personality, personality_reply

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-2.5-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"


SMART_FALLBACKS_LATIN = [
    "wa9ila ma fhemtkch mzyan, 3awed liya b tari9a okhra 😊",
    "وضح ليا أكثر شنو بغيتي بالضبط",
    "fhemt chwiya, walakin 3awed bjoumla wadh7a kter",
    "golli chno bghiti n3awnk fih bddabt",
]

SMART_FALLBACKS_AR = [
    "ما فهمتكش مزيان، عاود ليا بطريقة أخرى 😊",
    "وضح ليا أكثر شنو بغيتي بالضبط",
    "فهمت شوية، ولكن عاود بجملة أوضح",
    "قول ليا شنو بغيتي نعاونك فيه بالضبط",
]

SMALL_TALK_LATIN = [
    "ana hna, kml hdrtk",
    "wash kayn?",
    "golli chno bghiti bddabt",
    "fhemt, zed wdd7 lya chwiya",
    "ana m3ak, kml",
]

SMALL_TALK_AR = [
    "أنا هنا، كمل هضرتك",
    "واش كاين؟",
    "قول ليا شنو بغيتي بالضبط",
    "فهمت، زيد وضح ليا شوية",
    "أنا معاك، كمل",
]


def _safe_metadata(mcp_result):
    if hasattr(mcp_result, "metadata") and isinstance(mcp_result.metadata, dict):
        return mcp_result.metadata
    return {}


def _safe_handled(mcp_result):
    return bool(getattr(mcp_result, "handled", False))


def _safe_content(mcp_result):
    content = getattr(mcp_result, "content", None)
    if content is None:
        return ""
    return str(content).strip()


def _pick_fallback(script_type: str) -> str:
    if script_type == "arabic":
        return random.choice(SMART_FALLBACKS_AR)
    return random.choice(SMART_FALLBACKS_LATIN)


def _pick_small_talk(script_type: str) -> str:
    if script_type == "arabic":
        return random.choice(SMALL_TALK_AR)
    return random.choice(SMALL_TALK_LATIN)


def _safe_cache_and_memory(user_message: str, reply: str, language: str = "darija") -> None:
    try:
        cache_key = f"{user_message}__lang_{language}"
        set_cache(cache_key, reply)
    except Exception as e:
        log_event("CACHE_SAVE_ERROR", str(e))

    try:
        tool_save_memory(user_message, reply)
    except Exception as e:
        log_event("SAVE_MEMORY_ERROR", str(e))


def _avoid_same_reply(user_message: str, reply: str, history) -> str:
    if not reply:
        return reply

    history = history or []
    last_assistant = None

    for msg in reversed(history):
        if isinstance(msg, dict) and msg.get("role") == "assistant":
            last_assistant = str(msg.get("content", "")).strip().lower()
            break

    current = reply.strip().lower()

    if last_assistant and current == last_assistant:
        script_type = detect_script(user_message)
        if "ma fhemt" in current or "ما فهمت" in current:
            return _pick_small_talk(script_type)
        return _pick_fallback(script_type)

    return reply


def ask_gemini(user_message, history, language="darija"):
    user_message = (user_message or "").strip()
    history = history or []
    language = language or "darija"

    if not user_message:
        script_type = "latin"
        reply = _pick_fallback(script_type)
        reply = apply_personality(reply)
        return reply

    # 0) Cache - include language in cache key
    try:
        cache_key = f"{user_message}__lang_{language}"
        cached = get_cached(cache_key)
        if cached:
            log_event("CACHE_HIT", f"[SOURCE: CACHE] {user_message} [LANG: {language}]")
            return cached
    except Exception as e:
        log_event("CACHE_READ_ERROR", str(e))

    # 1) MCP
    try:
        mcp_result = handle_mcp_request(user_message, history)
    except Exception as e:
        log_event("MCP_ERROR", str(e))
        mcp_result = None

    metadata = _safe_metadata(mcp_result) if mcp_result else {}
    detected_intent = metadata.get("intent", "chat")
    memory_context = metadata.get("memory_context", "")

    # 1.1) personality quick reply
    try:
        p_reply = personality_reply(detected_intent)
    except Exception as e:
        log_event("PERSONALITY_ERROR", str(e))
        p_reply = None

    if p_reply:
        p_reply = apply_personality(p_reply)
        p_reply = _avoid_same_reply(user_message, p_reply, history)
        _safe_cache_and_memory(user_message, p_reply, language)
        log_event("PERSONALITY", f"[SOURCE: PERSONALITY] {p_reply}")
        return p_reply

    # 1.2) if MCP already handled
    if mcp_result and _safe_handled(mcp_result):
        content = _safe_content(mcp_result)
        if content:
            reply = apply_personality(content)
            reply = _avoid_same_reply(user_message, reply, history)
            _safe_cache_and_memory(user_message, reply, language)
            log_event("MCP_REPLY", f"[SOURCE: MCP] {reply}")
            return reply

    # 1.3) smart local fallback for simple chat
    script_type = detect_script(user_message)
    if detected_intent in ["chat", "greeting", "small_talk"]:
        reply = _pick_small_talk(script_type)
        reply = apply_personality(reply)
        reply = _avoid_same_reply(user_message, reply, history)
        _safe_cache_and_memory(user_message, reply, language)
        log_event("SMART_CHAT_FALLBACK", f"[SOURCE: LOCAL_CHAT] {reply}")
        return reply

    # 2) Offline fallback if no API key
    if not API_KEY:
        fallback = _offline_fallback(user_message, detected_intent)
        fallback = apply_personality(fallback)
        fallback = _avoid_same_reply(user_message, fallback, history)
        _safe_cache_and_memory(user_message, fallback, language)
        log_event("OFFLINE_NO_API", f"[SOURCE: OFFLINE] {fallback}")
        return fallback

    # 3) Gemini fallback
    examples = get_examples(12)

    if script_type == "arabic":
        writing_rule = """
- إذا كتب المستخدم بالعربية، جاوب بالعربية.
- استعمل الحروف العربية فقط إلا إذا طلب منك العكس.
"""
    else:
        writing_rule = """
- Ila kteb user b latin, jawb b latin.
- St3mel latin horof b style darija maghribiya.
"""

    # Create language-specific system prompt - All in English for clarity to AI model
    if language.lower() == "french":
        system_prompt = f"""CRITICAL INSTRUCTION: You are a chatbot that MUST respond ONLY in FRENCH.

Requirements:
- Respond ONLY and ALWAYS in FRENCH language
- Never use English, Darija, or Arabic
- Be friendly and conversational
- Keep responses brief and direct
- Only respond in French, no exceptions

Context: {detected_intent}
""".strip()

    elif language.lower() == "english":
        system_prompt = f"""CRITICAL INSTRUCTION: You are a chatbot that MUST respond ONLY in ENGLISH.

Requirements:
- Respond ONLY and ALWAYS in ENGLISH language
- Never use French, Darija, or Arabic
- Be friendly and conversational
- Keep responses brief and direct
- Only respond in English, no exceptions

Context: {detected_intent}
""".strip()

    else:  # Darija (default)
        system_prompt = f"""CRITICAL INSTRUCTION: You are a chatbot that MUST respond ONLY in DARIJA (Moroccan dialect).

Requirements:
- Respond ONLY and ALWAYS in DARIJA language (Moroccan Arabic dialect)
- Never use English, French, or Modern Standard Arabic
- Be friendly and conversational in Darija style
- Keep responses brief and direct
- Only respond in Darija, no exceptions
- Use Moroccan colloquial speech (wajdi style)

Context: {detected_intent}
""".strip()

    history_text = "\n".join(
        [f"{m.get('role', 'user')}: {m.get('content', '')}" for m in history[-8:] if isinstance(m, dict)]
    )

    prompt = f"""
{system_prompt}

Conversation:
{history_text}

User:
{user_message}

Assistant:
""".strip()

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    for _ in range(3):
        try:
            res = requests.post(URL, json=payload, timeout=30)
            res.raise_for_status()
            data = res.json()

            reply = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            reply = to_wjdi_rules(reply)
            reply = apply_personality(reply)
            reply = _avoid_same_reply(user_message, reply, history)

            _safe_cache_and_memory(user_message, reply, language)
            log_event("GEMINI_REPLY", f"[SOURCE: GEMINI] {reply}")
            return reply

        except requests.exceptions.RequestException as e:
            log_event("GEMINI_REQUEST_ERROR", str(e))
            time.sleep(2)
        except (KeyError, IndexError, TypeError) as e:
            log_event("GEMINI_PARSE_ERROR", str(e))
            break
        except Exception as e:
            log_event("GEMINI_UNKNOWN_ERROR", str(e))
            break

    fallback = _offline_fallback(user_message, detected_intent)
    fallback = apply_personality(fallback)
    fallback = _avoid_same_reply(user_message, fallback, history)
    _safe_cache_and_memory(user_message, fallback, language)
    log_event("OFFLINE_FALLBACK", f"[SOURCE: OFFLINE_FALLBACK] {fallback}")
    return fallback


def _offline_fallback(user_message: str, detected_intent: str = "chat") -> str:
    script = detect_script(user_message)
    text = user_message.lower().strip()

    if any(x in text for x in ["salam", "slm", "سلام"]):
        return "salam! wash rak?" if script != "arabic" else "سلام! واش راك؟"

    if any(x in text for x in ["كيف", "kif", "wash rak"]):
        return "labas, nta wash rak?" if script != "arabic" else "لاباس، نتا واش راك؟"

    if any(x in text for x in ["شنو سميتك", "smitk", "smitk?", "ach smitk"]):
        return "ana chatbot, smiti Darija Chatbot" if script != "arabic" else "أنا chatbot، سميتي Darija Chatbot"

    if any(x in text for x in ["شكرا", "chokran", "thanks"]):
        return "mar7ba bik" if script != "arabic" else "مرحبا بيك"

    if any(x in text for x in ["bye", "bslama", "بسلامة"]):
        return "bslama, thla frask" if script != "arabic" else "بسلامة، تهلا فراسك"

    if detected_intent in ["chat", "greeting", "small_talk"]:
        return _pick_small_talk(script)

    return _pick_fallback(script)