# Задача 2. Основы Matplotlib: Figure, Axes, plot, hist, scatter, subplots
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from common import OUT, setup_cyrillic_font
from task1 import load_dataset

if __name__ == "__main__":
    setup_cyrillic_font()
    df = load_dataset()
    daily = df.groupby("date", as_index=False)["revenue"].sum()

    # 2.1-2.4 Линейный график, гистограмма и scatter на одной фигуре через subplots
    fig, axes = plt.subplots(1, 3, figsize=(17, 5), constrained_layout=True)
    fig.suptitle("Базовые графики Matplotlib (Figure -> Axes -> Artists)", fontsize=14, fontweight="bold")

    # 2.1 Линейный график revenue по времени
    ax_line = axes[0]
    ax_line.plot(daily["date"], daily["revenue"], color="#0072B2", linewidth=1.6)
    ax_line.set_title("2.1 Динамика выручки по дням")
    ax_line.set_xlabel("Дата")
    ax_line.set_ylabel("Выручка, руб.")
    ax_line.xaxis.set_major_locator(mdates.MonthLocator())
    ax_line.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax_line.tick_params(axis="x", rotation=30)
    ax_line.spines[["top", "right"]].set_visible(False)

    # 2.2 Гистограмма conversion
    ax_hist = axes[1]
    ax_hist.hist(df["conversion"], bins=22, color="#56B4E9", edgecolor="white", alpha=0.9)
    ax_hist.set_title("2.2 Распределение конверсии")
    ax_hist.set_xlabel("Конверсия, %")
    ax_hist.set_ylabel("Количество наблюдений")
    ax_hist.spines[["top", "right"]].set_visible(False)

    # 2.3 Scatter users vs revenue
    ax_scat = axes[2]
    ax_scat.scatter(df["users"], df["revenue"], color="#E69F00", alpha=0.55, s=24, edgecolors="none")
    ax_scat.set_title("2.3 Связь пользователей и выручки")
    ax_scat.set_xlabel("Пользователи, чел.")
    ax_scat.set_ylabel("Выручка, руб.")
    ax_scat.spines[["top", "right"]].set_visible(False)

    out_path = OUT / "task2_subplots.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)

    print(f"2.1-2.4 График сохранён в {out_path}")
