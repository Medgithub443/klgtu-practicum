import os
import sys

from utils import logger


def read_str(prompt):
    try:
        return input(prompt)
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(0)


def read_int(prompt, lo=None, hi=None):
    while True:
        raw = read_str(prompt).strip()
        if raw == "":
            continue
        try:
            val = int(raw)
        except ValueError:
            print(f"нужно целое число, получено: {raw!r}")
            continue
        if lo is not None and val < lo:
            print(f"минимум {lo}")
            continue
        if hi is not None and val > hi:
            print(f"максимум {hi}")
            continue
        return val


def read_float(prompt):
    while True:
        raw = read_str(prompt).strip()
        if raw == "":
            continue
        try:
            return float(raw)
        except ValueError:
            print(f"нужно число, получено: {raw!r}")


def read_yes_no(prompt):
    while True:
        raw = read_str(prompt + " [y/n]: ").strip().lower()
        if raw in ("y", "yes", "д", "да"):
            return True
        if raw in ("n", "no", "н", "нет"):
            return False
        print("ответьте y или n")


def read_path(prompt, allow_empty=False):
    while True:
        raw = read_str(prompt).strip().strip('"').strip("'")
        if raw == "":
            if allow_empty:
                return ""
            print("путь не может быть пустым")
            continue
        if not os.path.exists(raw):
            print(f"файл не найден: {raw}")
            logger.warn(f"попытка открыть отсутствующий файл: {raw}")
            continue
        if not os.path.isfile(raw):
            print(f"это не файл: {raw}")
            continue
        return raw


def pause():
    read_str("\n[Enter] чтобы продолжить...")


def read_column_choice(df):
    cols = list(df.columns)
    for i, c in enumerate(cols, 1):
        print(f"  {i}. {c}")
    idx = read_int("номер столбца: ", 1, len(cols))
    return cols[idx - 1]


def read_two_columns(df):
    print("первый столбец:")
    a = read_column_choice(df)
    print("второй столбец:")
    b = read_column_choice(df)
    return a, b
