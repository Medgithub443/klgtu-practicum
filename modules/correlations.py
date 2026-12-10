import math
from collections import Counter

from csv_loader import is_na
from modules.report import detect_type
from modules.statistics import _to_numbers, _mean
from ui.input_utils import read_two_columns


def _pearson(x, y):
    if len(x) != len(y) or len(x) < 2:
        return None
    mx = _mean(x)
    my = _mean(y)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    if sx == 0 or sy == 0:
        return None
    cov = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return cov / (sx * sy)


def _rankdata(values):
    n = len(values)
    idx = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[idx[j + 1]] == values[idx[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[idx[k]] = avg
        i = j + 1
    return ranks


def _spearman(x, y):
    if len(x) != len(y) or len(x) < 2:
        return None
    rx = _rankdata(x)
    ry = _rankdata(y)
    return _pearson(rx, ry)


def _kendall(x, y):
    if len(x) != len(y) or len(x) < 2:
        return None
    n = len(x)
    conc = 0
    disc = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = x[i] - x[j]
            dy = y[i] - y[j]
            s = dx * dy
            if s > 0:
                conc += 1
            elif s < 0:
                disc += 1

    def ties_count(vals):
        cnt = Counter(vals)
        return sum(v * (v - 1) / 2 for v in cnt.values() if v > 1)

    n1 = ties_count(x)
    n2 = ties_count(y)
    n0 = n * (n - 1) / 2
    denom_sq = (n0 - n1) * (n0 - n2)
    if denom_sq <= 0:
        return 0.0
    return (conc - disc) / math.sqrt(denom_sq)


def show_correlations(df):
    numeric = [c for c in df.columns if detect_type(df.data[c]) in ("int", "float")]
    if len(numeric) < 2:
        print("нужно минимум 2 числовых столбца")
        return

    print("числовые столбцы:")
    for i, c in enumerate(numeric, 1):
        print(f"  {i}. {c}")
    a, b = read_two_columns(df)
    if a not in numeric or b not in numeric:
        print("оба столбца должны быть числовыми")
        return

    xa = _to_numbers(df.data[a])
    xb = _to_numbers(df.data[b])
    n = min(len(xa), len(xb))
    x = xa[:n]
    y = xb[:n]

    print()
    print("=" * 50)
    print(f"КОРРЕЛЯЦИИ  |  {a}  <->  {b}  |  n={n}")
    print("=" * 50)
    print(f"  Пирсон:   {_pearson(x, y):+.4f}")
    print(f"  Спирмен:  {_spearman(x, y):+.4f}")
    print(f"  Кендалл:  {_kendall(x, y):+.4f}")
    print("=" * 50)
