import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config
from modules import ml_models


def _save(fig, name):
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    path = os.path.join(config.OUTPUT_DIR, name)
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)
    print(f"сохранено: {path}")


def _plot_pred_vs_fact(y_test, preds, key, ax):
    ax.scatter(y_test, preds, alpha=0.5, s=20, color="darkblue")
    lo = min(min(y_test), min(preds))
    hi = max(max(y_test), max(preds))
    ax.plot([lo, hi], [lo, hi], color="red", linestyle="--", label="y=x")
    ax.set_xlabel("факт")
    ax.set_ylabel("прогноз")
    ax.set_title(key)
    ax.grid(True, alpha=0.3)
    ax.legend()


def _plot_residuals(y_test, preds, key, ax):
    residuals = [p - a for a, p in zip(y_test, preds)]
    ax.scatter(preds, residuals, alpha=0.5, s=20, color="darkred")
    ax.axhline(0, color="black", linestyle="--")
    ax.set_xlabel("прогноз")
    ax.set_ylabel("остаток (прогноз - факт)")
    ax.set_title(f"остатки: {key}")
    ax.grid(True, alpha=0.3)


def show_ml_plots(df):
    results = ml_models.RESULTS
    if not results or not results.get("models"):
        print("сначала запустите п.9 (прогноз) — нет обученных моделей")
        return

    target = results["target"]
    y_test = results["y_test"]
    models = results["models"]
    keys = list(models.keys())

    n = len(keys)
    fig_pred, axes_pred = plt.subplots(n, 1, figsize=(8, 4 * n), squeeze=False)
    for i, key in enumerate(keys):
        _plot_pred_vs_fact(y_test, models[key]["predict"], key, axes_pred[i][0])
    fig_pred.suptitle(f"Прогноз vs факт  |  целевой: {target}", y=1.0)
    _save(fig_pred, f"ml_pred_vs_fact_{target}.png")

    fig_res, axes_res = plt.subplots(n, 1, figsize=(8, 4 * n), squeeze=False)
    for i, key in enumerate(keys):
        _plot_residuals(y_test, models[key]["predict"], key, axes_res[i][0])
    fig_res.suptitle(f"Остатки  |  целевой: {target}", y=1.0)
    _save(fig_res, f"ml_residuals_{target}.png")

    print(f"\nсохранено {2} графика для {n} моделей")
