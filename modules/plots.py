import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config
from modules.report import detect_type
from modules.statistics import (
    _to_numbers, _mean, _median, _mode, _percentile, _stdev,
)
from modules.correlations import _pearson, _spearman, _kendall
from ui.input_utils import read_column_choice, read_two_columns, read_float


def _save(fig, name):
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    path = os.path.join(config.OUTPUT_DIR, name)
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)
    print(f"сохранено: {path}")


def _plot_density(values, col, bw):
    fig, ax = plt.subplots(figsize=(8, 5))
    n = len(values)
    if n == 0:
        ax.text(0.5, 0.5, "нет данных", ha="center")
        return fig
    m = min(values)
    M = max(values)
    if M == m:
        M = m + 1
    bins = max(20, int(n / 10))
    counts, edges, _ = ax.hist(values, bins=bins, density=True,
                              alpha=0.3, color="steelblue", edgecolor="black")
    centers = [(edges[i] + edges[i + 1]) / 2 for i in range(len(edges) - 1)]
    h = bw * (max(values) - min(values)) / 10 + 1e-9
    smoothed = []
    for c in centers:
        s = 0.0
        w = 0.0
        for v in values:
            d = (v - c) / h
            g = (1 / math.sqrt(2 * math.pi)) * math.exp(-0.5 * d * d)
            s += g
            w += 1
        smoothed.append(s / w / h if w else 0)
    ax.plot(centers, smoothed, color="navy", label=f"KDE (h={bw:.2f})")
    mn = _mean(values)
    md = _median(values)
    mo = _mode(values)
    for v, label, color in [(mn, "среднее", "red"), (md, "медиана", "green")]:
        ax.axvline(v, color=color, linestyle="--", label=f"{label}={v:.2f}")
    if isinstance(mo, (int, float)):
        ax.axvline(mo, color="orange", linestyle=":", label=f"мода={mo:.2f}")
    ax.set_title(f"Плотность: {col}")
    ax.legend()
    return fig


def _plot_hist(values, col):
    fig, ax = plt.subplots(figsize=(8, 5))
    n = len(values)
    bins = max(20, int(n / 10)) if n > 0 else 20
    ax.hist(values, bins=bins, color="steelblue", edgecolor="black", alpha=0.8)
    ax.set_title(f"Гистограмма: {col}")
    ax.set_xlabel(col)
    ax.set_ylabel("частота")
    return fig


def _plot_box_iqr(values, col):
    fig, ax = plt.subplots(figsize=(8, 5))
    s = sorted(values)
    q1 = _percentile(s, 0.25)
    q2 = _percentile(s, 0.50)
    q3 = _percentile(s, 0.75)
    iqr = q3 - q1
    lo = q1 - 1.5 * iqr
    hi = q3 + 1.5 * iqr
    ax.boxplot(values, vert=False, whis=1.5)
    ax.set_title(f"Boxplot IQR: {col}")
    ax.set_yticks([])
    marks = [
        (lo, f"Q1-1.5IQR\n{lo:.2f}"),
        (q1, f"Q1\n{q1:.2f}"),
        (q2, f"Q2\n{q2:.2f}"),
        (q3, f"Q3\n{q3:.2f}"),
        (hi, f"Q3+1.5IQR\n{hi:.2f}"),
    ]
    for x, lbl in marks:
        ax.axvline(x, color="red", linestyle="--", alpha=0.6)
        ax.annotate(lbl, xy=(x, 1.35), fontsize=8, ha="center")
    return fig


def _plot_box_std(values, col):
    fig, ax = plt.subplots(figsize=(8, 5))
    mn = _mean(values)
    sd = _stdev(values)
    ax.boxplot(values, vert=False, whis=3)
    ax.set_title(f"Boxplot mean+/-std: {col}")
    ax.set_yticks([])
    marks = [
        (mn - 3 * sd, f"mean-3s\n{mn - 3 * sd:.2f}"),
        (mn - sd, f"mean-s\n{mn - sd:.2f}"),
        (mn, f"mean\n{mn:.2f}"),
        (mn + sd, f"mean+s\n{mn + sd:.2f}"),
        (mn + 3 * sd, f"mean+3s\n{mn + 3 * sd:.2f}"),
    ]
    for x, lbl in marks:
        ax.axvline(x, color="blue", linestyle="--", alpha=0.6)
        ax.annotate(lbl, xy=(x, 1.35), fontsize=8, ha="center")
    return fig


def _plot_scatter(x, y, a, b):
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(x, y, alpha=0.5, s=20, color="darkgreen")
    ax.set_xlabel(a)
    ax.set_ylabel(b)
    rp = _pearson(x, y)
    rs = _spearman(x, y)
    rk = _kendall(x, y)
    title = f"Scatter: {a} vs {b}\n"
    title += f"Пирсон={rp:+.3f}  Спирмен={rs:+.3f}  Кендалл={rk:+.3f}"
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    return fig


def show_plots(df):
    numeric = [c for c in df.columns if detect_type(df.data[c]) in ("int", "float")]
    if not numeric:
        print("нет числовых столбцов")
        return

    print("числовые столбцы:")
    for i, c in enumerate(numeric, 1):
        print(f"  {i}. {c}")
    col = read_column_choice(df)
    if col not in numeric:
        print("столбец не числовой")
        return

    vals = _to_numbers(df.data[col])
    if not vals:
        print("нет числовых значений")
        return

    bw = read_float("ширина окна KDE (например 0.5): ")
    if bw <= 0:
        bw = 0.5
        print("ширина <= 0, использую 0.5")

    _save(_plot_density(vals, col, bw), f"density_{col}.png")
    _save(_plot_hist(vals, col), f"hist_{col}.png")
    _save(_plot_box_iqr(vals, col), f"box_iqr_{col}.png")
    _save(_plot_box_std(vals, col), f"box_std_{col}.png")

    if len(numeric) < 2:
        print("нет второго числового столбца для scatter")
        return

    print("\nдля scatter выберите два столбца:")
    a, b = read_two_columns(df)
    if a not in numeric or b not in numeric:
        print("оба столбца должны быть числовыми")
        return

    xa = _to_numbers(df.data[a])
    xb = _to_numbers(df.data[b])
    n = min(len(xa), len(xb))
    if n < 2:
        print("слишком мало числовых значений для scatter")
        return
    _save(_plot_scatter(xa[:n], xb[:n], a, b), f"scatter_{a}_vs_{b}.png")
