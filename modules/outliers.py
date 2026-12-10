import math

import config
from csv_loader import is_na
from modules.report import detect_type
from ui.input_utils import read_column_choice, read_yes_no


def _mean(values):
    return sum(values) / len(values) if values else None


def _stdev(values):
    if len(values) < 2:
        return 0.0
    m = _mean(values)
    var = sum((x - m) ** 2 for x in values) / (len(values) - 1)
    return math.sqrt(var)


def _zscore_column(values):
    idx = [i for i, v in enumerate(values)
           if not is_na(v) and isinstance(v, (int, float))]
    if len(idx) < 2:
        return {}, []
    nums = [values[i] for i in idx]
    m = _mean(nums)
    s = _stdev(nums)
    if s == 0:
        return {i: 0.0 for i in idx}, []
    z = {i: (values[i] - m) / s for i in idx}
    outliers = [i for i, v in z.items() if abs(v) > config.Z_SCORE_THRESHOLD]
    return z, outliers


def detect_and_clean(df):
    numeric = [c for c in df.columns if detect_type(df.data[c]) in ("int", "float")]
    if not numeric:
        print("нет числовых столбцов")
        return df

    print("числовые столбцы:")
    for i, c in enumerate(numeric, 1):
        print(f"  {i}. {c}")
    col = read_column_choice(df)
    if col not in numeric:
        print(f"столбец {col!r} не числовой")
        return df

    z, outliers = _zscore_column(df.data[col])
    print()
    print(f"столбец: {col}")
    print(f"порог |z| > {config.Z_SCORE_THRESHOLD}")
    print(f"найдено выбросов: {len(outliers)}")
    if outliers:
        print("индекс | значение | z:")
        for i in outliers[:10]:
            print(f"  {i:>5} | {df.data[col][i]!r:15} | z={z[i]:+.3f}")
        if len(outliers) > 10:
            print(f"  ... ещё {len(outliers) - 10}")

    if not outliers:
        return df

    if read_yes_no("удалить выбросы?"):
        new = df.drop(outliers)
        print(f"удалено {len(outliers)} строк, осталось {new.shape[0]}")
        return new

    return df
