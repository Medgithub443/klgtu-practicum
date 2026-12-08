import re
from datetime import datetime

import config


WORD_TO_NUM = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30,
    "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80,
    "ninety": 90, "hundred": 100, "thousand": 1000, "million": 1_000_000,
}

NUM_WORDS_MULTI = {"hundred": 100, "thousand": 1000, "million": 1_000_000}

GENDER_NORMALIZE = {
    "m": "Male", "male": "Male", "f": "Female", "female": "Female",
    "Male": "Male", "Female": "Female",
    "M": "Male", "F": "Female", "other": "Other",
}


def word_to_number(text):
    text = text.strip().lower()
    if not text:
        return None
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        pass

    tokens = re.split(r"[\s-]+", text)
    if not all(t in WORD_TO_NUM for t in tokens):
        return None

    total = 0
    current = 0
    for t in tokens:
        v = WORD_TO_NUM[t]
        if t in NUM_WORDS_MULTI:
            current = (current if current else 1) * v
            if t == "thousand" or t == "million":
                total += current
                current = 0
        else:
            current += v
    return total + current


def parse_number(value):
    from csv_loader import is_na
    if is_na(value):
        return None
    s = str(value).strip()
    if not s:
        return None

    n = word_to_number(s)
    if n is not None:
        return n

    s2 = s.replace("$", "").replace("€", "").replace("₽", "").replace("£", "")
    s2 = s2.replace(" ", "")

    if s2.count(".") > 1 and s2.count(",") == 0:
        parts = s2.split(".")
        if all(len(p) == 3 for p in parts[1:]):
            s2 = "".join(parts)

    if "," in s2 and "." in s2:
        if s2.rfind(",") > s2.rfind("."):
            s2 = s2.replace(".", "").replace(",", ".")
        else:
            s2 = s2.replace(",", "")
    elif "," in s2:
        if s2.count(",") > 1 or (s2.split(",")[-1].isdigit() and len(s2.split(",")[-1]) == 3):
            s2 = s2.replace(",", "")
        else:
            s2 = s2.replace(",", ".")

    try:
        if "." in s2:
            return float(s2)
        return int(s2)
    except ValueError:
        return None


def parse_date(value):
    from csv_loader import is_na
    if is_na(value):
        return None
    s = str(value).strip()
    if not s:
        return None
    s = re.sub(r"\s+", " ", s)
    s = s.replace("-", " ").replace("/", " ").replace(".", " ")
    s = s.strip()
    for pat in config.DATE_PATTERNS:
        try:
            return datetime.strptime(s, pat)
        except ValueError:
            continue
    return None


def normalize_str(value):
    from csv_loader import is_na
    if is_na(value):
        return None
    s = str(value).strip()
    if not s:
        return None
    return s


def normalize_gender(value):
    s = normalize_str(value)
    if s is None:
        return None
    return GENDER_NORMALIZE.get(s, s)
