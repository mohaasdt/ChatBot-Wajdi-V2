import random
from memory import (
    get_last_bot_response,
    get_user_name,
    set_last_interaction,
    set_user_name,
)
from router import detect_intent, extract_name


BOT_NAME = "WjdiBot"

FALLBACKS = [
    "ما فهمتش مزيان، عاود شرح ليا شوية 😊",
    "وضح ليا أكثر باش نجاوبك مزيان.",
    "ما وصلاتنيش الفكرة مزيان، واش تقدر تعاودها بطريقة أخرى؟",
    "شرح ليا شنو بالضبط بغيتي، وأنا نعاونك.",
]

GREETINGS = [
    "سلام! لاباس؟",
    "هلا! واش راك؟",
    "مرحبا! شنو بغيتي؟",
]

SMALL_TALK = [
    "واخا، كمل هضرتك.",
    "آه فهمتك شوية، زيد وضح ليا.",
    "مزيان، وباش نعاونك أكثر قول ليا شنو بغيتي بالضبط.",
]

KNOWN_WJDI_INFO = {
    "wjda": [
        "وجدة مدينة معروفة فشرق المغرب.",
        "وجدة معروفة براسها فالموسيقى والراي والثقافة ديال الشرق.",
        "وجدة من المدن المشهورة فالمغرب الشرقي."
    ],
    "rai": [
        "الراي معروف بزاف فجهة وجدة.",
        "وجدة عندها علاقة قوية بموسيقى الراي فالشرق."
    ],
    "medina": [
        "المدينة القديمة فوجدة من البلايص المعروفة تما.",
        "كاينين بزاف ديال المعالم المعروفة فوجدة القديمة."
    ]
}


def fallback() -> str:
    return random.choice(FALLBACKS)


def safe_response(response: str) -> str:
    last_response = get_last_bot_response()
    if last_response and response.strip().lower() == last_response.strip().lower():
        alternatives = [x for x in FALLBACKS if x.strip().lower() != response.strip().lower()]
        if alternatives:
            return random.choice(alternatives)
    return response


def handle_greeting() -> str:
    return random.choice(GREETINGS)


def handle_save_user_name(user_message: str) -> str:
    name = extract_name(user_message)
    if not name:
        return "ما فهمتش سميتك مزيان، كتبها ليا بحال: smiti Chaim"

    set_user_name(name)
    return f"سميتك {name}، تشرفت بيك!."


def handle_recall_user_name() -> str:
    name = get_user_name()
    if name:
        return f"إيه، سميتك {name}."
    return "لا، مزال ما قلتيليش سميتك."


def handle_ask_bot_name() -> str:
    return f"أنا سميتي {BOT_NAME}."


def handle_info_request(user_message: str) -> str:
    msg = user_message.lower()

    if "wjda" in msg or "oujda" in msg:
        return random.choice(KNOWN_WJDI_INFO["wjda"])

    if "rai" in msg or "raï" in msg:
        return random.choice(KNOWN_WJDI_INFO["rai"])

    if "medina" in msg or "9dima" in msg or "ancienne" in msg:
        return random.choice(KNOWN_WJDI_INFO["medina"])

    return "شنو المعلومة اللي بغيتي بالضبط؟ مثلاً على وجدة، الودجية، ولا شي تعبير."


def handle_wjdi_request(user_message: str) -> str:
    msg = user_message.lower()

    if "kbar" in msg:
        return "فـ الوجدية يمكن تقول: كبار بزاف ولا عكود."
    if "salam" in msg:
        return "فـ الوجدية السلام كتبقى سلام، وممكن كذلك: واش راك؟"
    if "bzaf" in msg:
        return "فـ الوجدية: بزاف = عكود."

    return "قول ليا الكلمة ولا الجملة اللي بغيتي نحولها ليك للوجدية."


def handle_chat() -> str:
    return random.choice(SMALL_TALK)


def get_response(user_message: str) -> str:
    user_message = user_message.strip()

    if not user_message:
        response = "كتب ليا شي حاجة باش نجاوبك."
        response = safe_response(response)
        set_last_interaction(user_message, response, "empty")
        return response

    intent = detect_intent(user_message)

    if intent == "greeting":
        response = handle_greeting()

    elif intent == "save_user_name":
        response = handle_save_user_name(user_message)

    elif intent == "recall_user_name":
        response = handle_recall_user_name()

    elif intent == "ask_bot_name":
        response = handle_ask_bot_name()

    elif intent == "ask_info":
        response = handle_info_request(user_message)

    elif intent == "wjdi_request":
        response = handle_wjdi_request(user_message)

    else:
        response = handle_chat()

    if not response or len(response.strip()) == 0:
        response = fallback()

    response = safe_response(response)
    set_last_interaction(user_message, response, intent)
    return response