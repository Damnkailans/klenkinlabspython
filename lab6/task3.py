# Задача 3. Продвинутые возможности Matplotlib: двойные оси, аннотации, стили, кириллица
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from common import OUT, setup_cyrillic_font
from task1 import load_dataset

if __name__ == "__main__":
    # 3.3 Стиль seaborn-v0_8-whitegrid
    plt.style.use("seaborn-v0_8-whitegrid")
    # 3.4 Шрифт с поддержкой кириллицы (применяем после style.use, чтобы стиль не сбросил шрифт)
    setup_cyrillic_font()

    df = load_dataset()
    daily = df.groupby("date", as_index=False).agg({"revenue": "sum", "users": "sum"})

    # 3.1 Линейный график с двумя осями Y (revenue и users разного масштаба)
    fig, ax_rev = plt.subplots(figsize=(12, 5.5), constrained_layout=True)
    ax_usr = ax_rev.twinx()

    line_rev = ax_rev.plot(
        daily["date"], daily["revenue"],
        color="#0072B2", linewidth=2.0, label="Выручка (руб.)",
    )
    line_usr = ax_usr.plot(
        daily["date"], daily["users"],
        color="#D55E00", linewidth=1.6, linestyle="--", alpha=0.85, label="Пользователи (чел.)",
    )

    ax_rev.set_title("Динамика выручки и числа пользователей по дням", fontsize=13, fontweight="bold")
    ax_rev.set_xlabel("Дата")
    ax_rev.set_ylabel("Выручка, руб.", color="#0072B2")
    ax_usr.set_ylabel("Пользователи, чел.", color="#D55E00")

    ax_rev.tick_params(axis="y", colors="#0072B2")
    ax_usr.tick_params(axis="y", colors="#D55E00")
    ax_usr.grid(False)

    ax_rev.xaxis.set_major_locator(mdates.MonthLocator())
    ax_rev.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m.%Y"))

    # 3.2 Аннотация максимального значения выручки (стрелка + текст)
    max_idx = daily["revenue"].idxmax()
    max_date = daily.loc[max_idx, "date"]
    max_rev = daily.loc[max_idx, "revenue"]

    ax_rev.scatter([max_date], [max_rev], color="#0072B2", zorder=5, s=45)
    ax_rev.annotate(
        f"Максимум: {max_rev:,.0f} руб.\n({max_date.strftime('%d.%m.%Y')})",
        xy=(max_date, max_rev),
        xytext=(-130, -35),
        textcoords="offset points",
        fontsize=9.5,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#0072B2", alpha=0.95),
        arrowprops=dict(arrowstyle="->", color="#0072B2", lw=1.4),
    )

    lines = line_rev + line_usr
    labels = [l.get_label() for l in lines]
    ax_rev.legend(lines, labels, loc="upper left", frameon=True)

    # 3.3 Сохранение в PNG и SVG с dpi=150
    png_path = OUT / "task3_dual_axis.png"
    svg_path = OUT / "task3_dual_axis.svg"
    fig.savefig(png_path, dpi=150)
    fig.savefig(svg_path, dpi=150)
    plt.close(fig)

    print(f"3.1-3.4 График сохранён:\n  PNG: {png_path}\n  SVG: {svg_path}")
