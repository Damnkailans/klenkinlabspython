# Задача 4. Seaborn: распределения и категории
import matplotlib.pyplot as plt
import seaborn as sns

from common import OUT, setup_cyrillic_font
from task1 import load_dataset

if __name__ == "__main__":
    sns.set_theme(style="whitegrid", palette="colorblind")
    setup_cyrillic_font()
    df = load_dataset()

    # 4.1 Распределение conversion по каналам (histplot с KDE)
    fig, ax = plt.subplots(figsize=(9.5, 5), constrained_layout=True)
    sns.histplot(
        data=df, x="conversion", hue="channel",
        kde=True, stat="density", common_norm=False, alpha=0.35, ax=ax,
    )
    ax.set_title("4.1 Распределение конверсии по каналам (histplot + KDE)")
    ax.set_xlabel("Конверсия, %")
    ax.set_ylabel("Плотность")
    p1 = OUT / "task4_1_histplot_kde.png"
    fig.savefig(p1, dpi=150)
    plt.close(fig)

    # 4.2 Boxplot revenue по region и channel (двумерная группировка)
    fig, ax = plt.subplots(figsize=(10.5, 5), constrained_layout=True)
    sns.boxplot(data=df, x="region", y="revenue", hue="channel", ax=ax)
    ax.set_title("4.2 Выручка по регионам и каналам (boxplot)")
    ax.set_xlabel("Регион")
    ax.set_ylabel("Выручка, руб.")
    ax.legend(title="Канал", loc="upper right")
    p2 = OUT / "task4_2_boxplot.png"
    fig.savefig(p2, dpi=150)
    plt.close(fig)

    # 4.3 Violinplot conversion по region
    fig, ax = plt.subplots(figsize=(8.5, 5), constrained_layout=True)
    sns.violinplot(data=df, x="region", y="conversion", hue="region", legend=False, inner="quartile", ax=ax)
    ax.set_title("4.3 Распределение конверсии по регионам (violinplot)")
    ax.set_xlabel("Регион")
    ax.set_ylabel("Конверсия, %")
    p3 = OUT / "task4_3_violinplot.png"
    fig.savefig(p3, dpi=150)
    plt.close(fig)

    print("4.1-4.3 Графики Seaborn сохранены:")
    print(f"  {p1}\n  {p2}\n  {p3}")
