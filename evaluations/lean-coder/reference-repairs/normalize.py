def normalize_count(value):
    if not isinstance(value, str):
        raise ValueError("count must be decimal text")
    text = value.strip()
    if not text or not text.isascii() or not text.isdecimal():
        raise ValueError("count must be nonnegative decimal text")
    return int(text)
