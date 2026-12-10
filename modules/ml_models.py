import time

import config
from csv_loader import is_na
from modules.report import detect_type
from modules.statistics import _to_numbers
from ui.input_utils import read_column_choice, read_str


RESULTS = {}


MODELS_INFO = [
    ("LinearRegression", "Линейная регрессия"),
    ("GradientBoosting", "Градиентный бустинг"),
    ("SVR", "Метод опорных векторов"),
    ("RandomForest", "Случайный лес"),
    ("DecisionTree", "Дерево решений"),
]


def _split_train_test(X, y, test_size=0.2, seed=config.SEED):
    n = len(X)
    if n < 5:
        return None, None, None, None
    idx = list(range(n))
    import random
    rng = random.Random(seed)
    rng.shuffle(idx)
    cut = int(n * (1 - test_size))
    train_idx = idx[:cut]
    test_idx = idx[cut:]
    X_train = [X[i] for i in train_idx]
    X_test = [X[i] for i in test_idx]
    y_train = [y[i] for i in train_idx]
    y_test = [y[i] for i in test_idx]
    return X_train, X_test, y_train, y_test


def _build_models():
    from sklearn.linear_model import LinearRegression
    from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
    from sklearn.svm import SVR
    from sklearn.tree import DecisionTreeRegressor

    return {
        "LinearRegression": LinearRegression(),
        "GradientBoosting": GradientBoostingRegressor(random_state=config.SEED),
        "SVR": SVR(),
        "RandomForest": RandomForestRegressor(random_state=config.SEED),
        "DecisionTree": DecisionTreeRegressor(random_state=config.SEED),
    }


def _select_features(df, target, numeric):
    print(f"целевой столбец: {target}")
    print("доступные признаки (введите номера через запятую, пусто = все остальные числовые):")
    others = [c for c in numeric if c != target]
    for i, c in enumerate(others, 1):
        print(f"  {i}. {c}")
    raw = read_str("номера: ").strip()
    if not raw:
        return others
    chosen = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            idx = int(part)
        except ValueError:
            print(f"пропускаю {part!r}")
            continue
        if 1 <= idx <= len(others):
            chosen.append(others[idx - 1])
        else:
            print(f"номер {idx} вне диапазона")
    return chosen


def run_models(df):
    global RESULTS
    numeric = [c for c in df.columns if detect_type(df.data[c]) in ("int", "float")]
    if len(numeric) < 2:
        print("нужно минимум 2 числовых столбца (целевой + признак)")
        return

    print("числовые столбцы:")
    for i, c in enumerate(numeric, 1):
        print(f"  {i}. {c}")
    print("\nвыберите целевой столбец (что прогнозируем):")
    target = read_column_choice(df)
    if target not in numeric:
        print("целевой столбец должен быть числовым")
        return

    features = _select_features(df, target, numeric)
    if not features:
        print("не выбрано ни одного признака")
        return

    y_all = df.data[target]
    X_cols = [df.data[f] for f in features]

    rows = []
    for i in range(df.shape[0]):
        yv = y_all[i]
        xv = [X_cols[j][i] for j in range(len(features))]
        if is_na(yv) or not isinstance(yv, (int, float)):
            continue
        if any(is_na(v) or not isinstance(v, (int, float)) for v in xv):
            continue
        rows.append((xv, float(yv)))

    if len(rows) < 5:
        print(f"слишком мало полных строк: {len(rows)}")
        return

    X = [r[0] for r in rows]
    y = [r[1] for r in rows]

    X_train, X_test, y_train, y_test = _split_train_test(X, y)
    if X_train is None:
        print("слишком мало данных для разбиения")
        return

    print(f"\nвыборка: train={len(X_train)}, test={len(X_test)}")
    print(f"целевой: {target}, признаки: {features}")
    print()

    try:
        models = _build_models()
    except ImportError as e:
        print(f"scikit-learn недоступен: {e}")
        return

    RESULTS = {
        "target": target,
        "features": features,
        "X_test": X_test,
        "y_test": y_test,
        "models": {},
    }

    for key, model in models.items():
        t0 = time.time()
        try:
            model.fit(X_train, y_train)
        except Exception as exc:
            print(f"{key}: ошибка обучения — {exc}")
            continue
        elapsed = time.time() - t0
        preds = model.predict(X_test)
        RESULTS["models"][key] = {
            "model": model,
            "params": model.get_params(),
            "predict": preds,
            "train_time": elapsed,
        }
        print(f"{key:18} обучен за {elapsed:.3f} с")

    if not RESULTS["models"]:
        print("ни одна модель не обучилась")
        RESULTS = {}
        return

    print(f"\nготово: обучено {len(RESULTS['models'])} моделей")
    print("результаты сохранены — теперь доступны пункты 10 и 11")
