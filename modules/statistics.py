import math
from collections import Counter

from csv_loader import is_na
from modules.report import detect_type
from ui.input_utils import read_column_choice


def _to_numbers(values):
    out = []
    for v in values:
        if is_na(v):
            continue
        if isinstance(v, (int, float)):
            out.append(float(v))
        else:
            try:
                out.append(float(str(v).strip()))
            except ValueError:
                pass
    return out


def _percentile(sorted_vals, p):
    if not sorted_vals:
        return None
    n = len(sorted_vals)
    k = (n - 1) * p
    lo = int(math.floor(k))
    hi = int(math.ceil(k))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def _median(values):
    if not values:
        return None
    return _percentile(sorted(values), 0.5)


def _mode(values):
    if not values:
        return None
    cnt = Counter(values)
    max_c = max(cnt.values())
    if max_c == 1:
        return None
    modes = [v for v, c in cnt.items() if c == max_c]
    if len(modes) == 1:
        return modes[0]
    return modes


def _mean(values):
    return sum(values) / len(values) if values else None


def _variance(values):
    if len(values) < 2:
        return None
    m = _mean(values)
    return sum((x - m) ** 2 for x in values) / (len(values) - 1)


def _stdev(values):
    v = _variance(values)
    return math.sqrt(v) if v is not None else None


def _mean_abs_dev(values):
    if not values:
        return None
    m = _mean(values)
    return sum(abs(x - m) for x in values) / len(values)


def _median_abs_dev(values):
    if not values:
        return None
    med = _median(values)
    return _median([abs(x - med) for x in values])


def _skewness(values):
    if len(values) < 3:
        return None
    m = _mean(values)
    s = _stdev(values)
    if s == 0:
        return 0.0
    n = len(values)
    return (n / ((n - 1) * (n - 2))) * sum(((x - m) / s) ** 3 for x in values)


def _kurtosis(values):
    if len(values) < 4:
        return None
    m = _mean(values)
    s = _stdev(values)
    if s == 0:
        return 0.0
    n = len(values)
    m4 = sum((x - m) ** 4 for x in values) / n
    m2 = sum((x - m) ** 2 for x in values) / n
    return (m4 / (m2 ** 2)) - 3


def show_statistics(df):
    numeric = [c for c in df.columns if detect_type(df.data[c]) in ("int", "float")]
    if not numeric:
        print("нет числовых столбцов")
        return

    print("числовые столбцы:")
    for i, c in enumerate(numeric, 1):
        print(f"  {i}. {c}")
    col = read_column_choice(df)
    if col not in numeric:
        print(f"{col!r} — не числовой")
        return

    vals = _to_numbers(df.data[col])
    print()
    print("=" * 60)
    print(f"СТАТИСТИКИ: {col}  (n={len(vals)})")
    print("=" * 60)

    s = sorted(vals)
    q1 = _percentile(s, 0.25)
    q2 = _percentile(s, 0.50)
    q3 = _percentile(s, 0.75)
    iqr = q3 - q1 if q1 is not None and q3 is not None else None

    rows = [
        ("Количество элементов", len(vals)),
        ("Мода", _mode(vals)),
        ("Медиана (Q2)", _median(vals)),
        ("Среднее", _mean(vals)),
        ("Минимум", min(vals) if vals else None),
        ("Q1 (0.25)", q1),
        ("Q3 (0.75)", q3),
        ("IQR (Q3-Q1)", iqr),
        ("Максимум", max(vals) if vals else None),
        ("Среднее абс. отклонение (MAD mean)", _mean_abs_dev(vals)),
        ("Медианное абс. отклонение (MAD median)", _median_abs_dev(vals)),
        ("Дисперсия", _variance(vals)),
        ("СКО", _stdev(vals)),
        ("Асимметрия", _skewness(vals)),
        ("Эксцесс (excess)", _kurtosis(vals)),
    ]

    for name, val in rows:
        if val is None:
            print(f"  {name:42} = (нет)")
        elif isinstance(val, float):
            print(f"  {name:42} = {val:.4f}")
        else:
            print(f"  {name:42} = {val}")

    print("=" * 60)
