import config
from csv_loader import is_na
from modules.report import detect_type
from utils import logger
from utils.parsing import (
    parse_number, parse_date, normalize_str, normalize_gender,
)


def fix_types(df):
    new = df.copy()
    n_fixed = 0
    for col in new.columns:
        dtype = detect_type(new.data[col])

        if dtype in ("int", "float"):
            converted = []
            for v in new.data[col]:
                if is_na(v):
                    converted.append(None)
                    continue
                p = parse_number(v)
                if p is None:
                    logger.warn(f"col={col!r}: не удалось привести {v!r} к числу")
                converted.append(p)
            n_fixed += sum(1 for o, n in zip(new.data[col], converted) if o != n)
            new.data[col] = converted

        elif dtype == "date":
            converted = []
            for v in new.data[col]:
                if is_na(v):
                    converted.append(None)
                    continue
                p = parse_date(v)
                if p is None:
                    logger.warn(f"col={col!r}: не удалось привести {v!r} к дате")
                converted.append(p)
            n_fixed += sum(1 for o, n in zip(new.data[col], converted) if o != n)
            new.data[col] = converted

        elif dtype == "bool":
            mapping = {"1": True, "0": False, "true": True, "false": False,
                       "yes": True, "no": False}
            converted = []
            for v in new.data[col]:
                if is_na(v):
                    converted.append(None)
                    continue
                s = str(v).strip().lower()
                converted.append(mapping.get(s))
                n_fixed += 1
            new.data[col] = converted

        elif col.lower() == "gender":
            converted = [normalize_gender(v) for v in new.data[col]]
            n_fixed += sum(1 for o, n in zip(new.data[col], converted) if o != n)
            new.data[col] = converted

        else:
            converted = [normalize_str(v) for v in new.data[col]]
            n_fixed += sum(1 for o, n in zip(new.data[col], converted) if o != n)
            new.data[col] = converted

    logger.info(f"types_fix: преобразовано значений: {n_fixed}")
    return new
