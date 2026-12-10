import math

from modules import ml_models


def _mae(y_true, y_pred):
    n = len(y_true)
    if n == 0:
        return None
    return sum(abs(a - b) for a, b in zip(y_true, y_pred)) / n


def _rmse(y_true, y_pred):
    n = len(y_true)
    if n == 0:
        return None
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(y_true, y_pred)) / n)


def _mape(y_true, y_pred):
    n = len(y_true)
    if n == 0:
        return None
    s = 0.0
    cnt = 0
    for a, b in zip(y_true, y_pred):
        if a == 0:
            continue
        s += abs((a - b) / a)
        cnt += 1
    if cnt == 0:
        return None
    return s / cnt


def _smape(y_true, y_pred):
    n = len(y_true)
    if n == 0:
        return None
    s = 0.0
    cnt = 0
    for a, b in zip(y_true, y_pred):
        denom = abs(a) + abs(b)
        if denom == 0:
            continue
        s += abs(a - b) / denom
        cnt += 1
    if cnt == 0:
        return None
    return s / cnt


def _r2(y_true, y_pred):
    n = len(y_true)
    if n < 2:
        return None
    mean_y = sum(y_true) / n
    ss_res = sum((a - b) ** 2 for a, b in zip(y_true, y_pred))
    ss_tot = sum((a - mean_y) ** 2 for a in y_true)
    if ss_tot == 0:
        return None
    return 1 - ss_res / ss_tot


def _fmt_params(params):
    if not params:
        return "-"
    items = []
    for k, v in params.items():
        sv = repr(v)
        if len(sv) > 25:
            sv = sv[:22] + "..."
        items.append(f"{k}={sv}")
    s = ", ".join(items)
    if len(s) > 60:
        s = s[:57] + "..."
    return s


def show_compare(df):
    results = ml_models.RESULTS
    if not results or not results.get("models"):
        print("сначала запустите п.9 (прогноз) — нет обученных моделей")
        return

    target = results["target"]
    y_test = results["y_test"]

    print()
    print("=" * 110)
    print(f"СРАВНЕНИЕ МОДЕЛЕЙ  |  целевой: {target}  |  test={len(y_test)}")
    print("=" * 110)
    print(f"{'Модель':18} {'Время, с':>9}  {'MAE':>10} {'RMSE':>10} {'MAPE':>10} {'sMAPE':>10} {'R2':>8}  Параметры")
    print("-" * 110)

    for key, info in results["models"].items():
        preds = info["predict"]
        mae = _mae(y_test, preds)
        rmse = _rmse(y_test, preds)
        mape = _mape(y_test, preds)
        smape = _smape(y_test, preds)
        r2 = _r2(y_test, preds)
        params = _fmt_params(info["params"])

        def fmt(v, p=4):
            if v is None:
                return "—"
            return f"{v:.{p}f}"

        print(f"{key:18} {info['train_time']:>9.3f}  {fmt(mae):>10} {fmt(rmse):>10} "
              f"{fmt(mape):>10} {fmt(smape):>10} {fmt(r2):>8}  {params}")

    print("=" * 110)
