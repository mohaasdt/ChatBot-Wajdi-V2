CACHE = {}


def get_cached(user_input):
    return CACHE.get(user_input.lower().strip())


def set_cache(user_input, response):
    CACHE[user_input.lower().strip()] = response