from datetime import datetime

from csv_loader import is_na
from utils.parsing import parse_number, parse_date


def looks_like_date(s):
    import re
    s = s.strip()
    if re.match(r"^\d{4}[-./]\d{1,2}[-./]\d{1,2}$", s):
        return True
    if re.match(r"^\d{1,2}[-./]\d{1,2}[-./]\d{4}$", s):
        return True
    if re.match(r"^\d{1,2}\s+\d{1,2}\s+\d{4}$", s):
        return True
    if re.match(r"^[A-Za-z]{3,9}\s+\d{1,2},\s*\d{4}$", s):
        return True
    return False


def detect_type(values):
    n_total = len(values)
    non_na = [v for v in values if not is_na(v)]
    if not non_na:
        return "empty"

    sample = non_na[: min(200, len(non_na))]
    sample_size = len(sample)

    bool_count = 0
    int_count = 0
    float_count = 0
    date_count = 0

    for v in sample:
        if isinstance(v, datetime):
            date_count += 1
            continue
        if v is None:
            continue
        s = str(v).strip()

        if s.lower() in ("true", "false"):
            bool_count += 1
            continue

        n = parse_number(s)
        if n is not None:
            if isinstance(n, int):
                int_count += 1
            else:
                float_count += 1
            continue

        if looks_like_date(s) and parse_date(s) is not None:
            date_count += 1
            continue

    numeric_count = int_count + float_count

    if int_count == sample_size:
        return "int"
    if numeric_count == sample_size:
        return "float"
    if bool_count == sample_size and sample_size > 0:
        return "bool"
    if date_count == sample_size:
        return "date"
    return "str"


def value_range(values, dtype):
    non_na = [v for v in values if not is_na(v)]
    if not non_na:
        return "—"

    if dtype == "int":
        nums = []
        for v in non_na:
            if isinstance(v, (int, float)):
                nums.append(int(v))
                continue
            p = parse_number(v)
            if isinstance(p, int):
                nums.append(p)
            elif p is not None:
                nums.append(int(p))
        if not nums:
            return "—"
        return f"{min(nums)} .. {max(nums)}"

    if dtype == "float":
        nums = []
        for v in non_na:
            if isinstance(v, (int, float)):
                nums.append(float(v))
                continue
            p = parse_number(v)
            if p is not None:
                nums.append(float(p))
        if not nums:
            return "—"
        return f"{min(nums):.4g} .. {max(nums):.4g}"

    if dtype == "bool":
        return ", ".join(sorted(set(str(v).strip() for v in non_na)))

    if dtype == "date":
        dts = [v for v in non_na if isinstance(v, datetime)]
        if not dts:
            return f"{len(set(non_na))} разных дат"
        return f"{min(dts).date()} .. {max(dts).date()}"

    uniq = sorted(set(str(v).strip() for v in non_na))
    if len(uniq) <= 8:
        return ", ".join(uniq)
    return f"{len(uniq)} уникальных строк"


def build_report(df):
    n_rows, n_cols = df.shape
    print()
    print("=" * 80)
    print(f"ОТЧЁТ ПО ФАЙЛУ  |  строк: {n_rows}  |  столбцов: {n_cols}")
    print("=" * 80)
    print(f"{'N':>3}  {'Столбец':30}  {'Тип':8}  {'Пустых':>7}  {'Уник.':>7}  Диапазон")
    print("-" * 80)

    for i, col in enumerate(df.columns, 1):
        values = df.data[col]
        n_na = sum(1 for v in values if is_na(v))
        n_unique = len(set(str(v).strip() for v in values if not is_na(v)))
        dtype = detect_type(values)
        rng = value_range(values, dtype)

        name_show = col if len(col) <= 30 else col[:27] + "..."
        print(f"{i:>3}  {name_show:30}  {dtype:8}  {n_na:>7}  {n_unique:>7}  {rng}")

    print("=" * 80)
    import logging
    logging.getLogger("practicum").info(f"report: построен для {n_cols} столбцов, {n_rows} строк")
