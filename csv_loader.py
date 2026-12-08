import csv
import os

import config
from utils import logger


class DataFrame:
    def __init__(self, columns, data):
        self.columns = list(columns)
        self.data = {c: data[c] for c in self.columns}
        self._dtypes = {}

    @property
    def shape(self):
        if not self.columns:
            return (0, 0)
        return (len(self.data[self.columns[0]]), len(self.columns))

    def __getitem__(self, key):
        if isinstance(key, str):
            return self.data[key]
        if isinstance(key, list):
            return DataFrame(key, {c: self.data[c] for c in key})
        raise TypeError(f"недопустимый ключ: {type(key)}")

    def copy(self):
        return DataFrame(self.columns, {c: list(self.data[c]) for c in self.columns})

    def drop(self, indices):
        keep = [i for i in range(self.shape[0]) if i not in set(indices)]
        return DataFrame(
            self.columns,
            {c: [self.data[c][i] for i in keep] for c in self.columns},
        )

    def rows(self):
        for i in range(self.shape[0]):
            yield {c: self.data[c][i] for c in self.columns}


def detect_delimiter(sample):
    candidates = [",", ";", "\t", "|"]
    best = ","
    best_score = -1
    for d in candidates:
        n = sample.count(d)
        if n > best_score:
            best_score = n
            best = d
    return best


def load(path):
    if not os.path.exists(path):
        logger.error(f"файл не найден: {path}")
        print(f"файл не найден: {path}")
        return None
    if os.path.getsize(path) == 0:
        logger.error(f"файл пустой: {path}")
        print(f"файл пустой: {path}")
        return None

    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        sample = fh.read(4096)
        fh.seek(0)
        delim = detect_delimiter(sample)

        reader = csv.reader(fh, delimiter=delim)
        rows = list(reader)

    if not rows:
        logger.error("файл не содержит строк")
        return None

    headers = [h.strip() for h in rows[0]]
    data_rows = rows[1:]

    seen = {}
    clean_headers = []
    for i, h in enumerate(headers):
        if h == "":
            h = f"unnamed_{i}"
        if h in seen:
            seen[h] += 1
            h = f"{h}_{seen[h]}"
        else:
            seen[h] = 0
        clean_headers.append(h)

    data = {h: [] for h in clean_headers}
    for r in data_rows:
        for i, h in enumerate(clean_headers):
            val = r[i] if i < len(r) else ""
            data[h].append(val)

    logger.info(f"delimiter={delim!r}, rows={len(data_rows)}, cols={len(clean_headers)}")
    return DataFrame(clean_headers, data)


def is_na(value):
    if value is None:
        return True
    if isinstance(value, float):
        import math
        return math.isnan(value)
    if isinstance(value, str):
        return value.strip().lower() in config.NA_TOKENS
    return False
