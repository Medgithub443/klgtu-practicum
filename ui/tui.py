import sys

import config
from utils import logger
from ui.input_utils import (
    read_int,
    read_str,
    read_path,
    read_yes_no,
    pause,
)


MENU = [
    ("1", "Загрузить CSV файл", "load"),
    ("2", "Отчёт по столбцам (п.2)", "report"),
    ("3", "Привести типы (п.3)", "types_fix"),
    ("4", "Удалить дубликаты (п.4)", "duplicates"),
    ("5", "Оценить выбросы z-score (п.5)", "outliers"),
    ("6", "Статистики по столбцу (п.6)", "statistics"),
    ("7", "Корреляции (п.7)", "correlations"),
    ("8", "Диаграммы (п.8)", "plots"),
    ("9", "Прогноз: 5 моделей ML (п.9)", "ml_models"),
    ("10", "Сравнительная таблица моделей (п.10)", "ml_compare"),
    ("11", "Графики pred vs fact + остатки (п.11)", "ml_plots"),
    ("0", "Выход", "exit"),
]


def show_menu(state):
    print()
    print("=" * 50)
    print("  ПРОЕКТНЫЙ ПРАКТИКУМ — анализ CSV")
    print("=" * 50)
    if state.get("df") is None:
        print("  [файл не загружен]")
    else:
        print(f"  загружен: {state.get('path')}")
        print(f"  строк: {state['df'].shape[0]} | столбцов: {state['df'].shape[1]}")
    print("-" * 50)
    for key, label, _ in MENU:
        print(f"  {key}. {label}")
    print("=" * 50)


def run_action(name, state):
    if name == "load":
        path = pick_csv(state)
        if not path:
            return
        from csv_loader import load
        df = load(path)
        if df is not None:
            state["path"] = path
            state["df"] = df
            logger.info(f"загружено: {df.shape[0]} строк, {df.shape[1]} столбцов")
        return

    if state.get("df") is None:
        print("сначала загрузите CSV (пункт 1)")
        pause()
        return

    try:
        if name == "report":
            from modules.report import build_report
            build_report(state["df"])
        elif name == "types_fix":
            from modules.types_fix import fix_types
            state["df"] = fix_types(state["df"])
            logger.info("типы приведены")
        elif name == "duplicates":
            from modules.duplicates import remove_duplicates
            before = state["df"].shape[0]
            state["df"] = remove_duplicates(state["df"])
            after = state["df"].shape[0]
            logger.info(f"удалено дубликатов: {before - after}")
        elif name == "outliers":
            from modules.outliers import detect_and_clean
            state["df"] = detect_and_clean(state["df"])
        elif name == "statistics":
            from modules.statistics import show_statistics
            show_statistics(state["df"])
        elif name == "correlations":
            from modules.correlations import show_correlations
            show_correlations(state["df"])
        elif name == "plots":
            from modules.plots import show_plots
            show_plots(state["df"])
        elif name == "ml_models":
            from modules.ml_models import run_models
            run_models(state["df"])
        elif name == "ml_compare":
            from modules.ml_compare import show_compare
            show_compare(state["df"])
        elif name == "ml_plots":
            from modules.ml_plots import show_ml_plots
            show_ml_plots(state["df"])
        else:
            print(f"неизвестное действие: {name}")
    except Exception as exc:
        logger.error(f"ошибка: {exc}")
        print(f"ОШИБКА: {exc}")
    pause()


def pick_csv(state):
    import os
    files = config.CSV_FILES
    print("выберите файл:")
    for i, f in enumerate(files, 1):
        full = os.path.join(config.DATA_DIR, f)
        mark = "OK" if os.path.exists(full) else "—"
        print(f"  {i}. {f}  [{mark}]")
    print(f"  0. указать путь вручную")
    idx = read_int("номер файла: ", 0, len(files))
    if idx == 0:
        return read_path("путь к CSV: ")
    return os.path.join(config.DATA_DIR, files[idx - 1])


def main_menu():
    state = {"df": None, "path": None, "ml": None}
    logger.info("старт программы")
    while True:
        show_menu(state)
        choice = read_str("команда: ").strip()
        action = None
        for key, _, act in MENU:
            if choice == key:
                action = act
                break
        if action is None:
            print("нет такой команды")
            pause()
            continue
        if action == "exit":
            logger.info("выход")
            print("до свидания")
            break
        run_action(action, state)
