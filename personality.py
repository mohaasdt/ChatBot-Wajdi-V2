import random


WAJDI_RESPONSES = {
    "confused": [
        "واش راك كتهضر على شنو؟ وضح شوية",
        "ما فهمتش مزيان، عاود بطريقة واضحة",
        "هادي ما يقشعش ليا فيها والو، قولها بطريقة أخرى",
    ],
    "greeting": [
        "واش راك 😄",
        "لاباس؟ واش راك نتا",
        "سلام! دروك كيف داير؟",
    ],
    "fallback": [
        "ما فهمتش مزيان ولكن قولها بطريقة أخرى",
        "وضح ليا شوية باش نعاونك",
        "ما يقشع والو فهاد الجملة 😅",
    ]
}


def personality_reply(intent):
    if intent == "greeting":
        return random.choice(WAJDI_RESPONSES["greeting"])
    return None


def apply_personality(reply):
    if not reply or len(reply.strip()) < 2:
        return random.choice(WAJDI_RESPONSES["fallback"])

    reply = reply.strip()

    # light wajdi boost
    replacements = {
        "بزاف": "عكود",
        "دابا": "دروك",
        "صافي": "هاكاك",
        "سول": "سقسي",
        "بسرعة": "فيسع",
        "شنو واقع": "واش صاري",
        "ما كيبان والو": "ما يقشع والو",
    }

    for old, new in replacements.items():
        reply = reply.replace(old, new)

    return reply