# Задача 1. Seaborn: связи и корреляции (pairplot, heatmap, jointplot, lmplot)
import matplotlib.pyplot as plt
import seaborn as sns

from common import OUT, load_marketing_dataset, setup_cyrillic_font

if __name__ == "__main__":
    sns.set_theme(style="whitegrid", palette="colorblind")
    setup_cyrillic_font()
    df = load_marketing_dataset()

    # 1.1 pairplot по числовым столбцам с раскраской по region
    g_pair = sns.pairplot(
        df,
        vars=["revenue", "users", "conversion"],
        hue="region",
        diag_kind="kde",
        plot_kws={"alpha": 0.55, "s": 25},
    )
    g_pair.figure.suptitle("1.1 Pairplot числовых признаков по регионам", y=1.02, fontsize=13)
    p1 = OUT / "task1_1_pairplot.png"
    g_pair.savefig(p1, dpi=150, bbox_inches="tight")
    plt.close(g_pair.figure)

    # 1.2 heatmap корреляций (метод Спирмена) с аннотациями
    corr = df[["revenue", "users", "conversion"]].corr(method="spearman")
    fig, ax = plt.subplots(figsize=(6.5, 5), constrained_layout=True)
    sns.heatmap(
        corr,
        annot=True,
        fmt=".3f",
        cmap="coolwarm",
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        linewidths=0.5,
        ax=ax,
    )
    ax.set_title("1.2 Матрица корреляций Спирмена")
    p2 = OUT / "task1_2_heatmap_spearman.png"
    fig.savefig(p2, dpi=150)
    plt.close(fig)

    # 1.3 jointplot между users и revenue с регрессией
    g_joint = sns.jointplot(
        data=df,
        x="users",
        y="revenue",
        kind="reg",
        height=6.5,
        scatter_kws={"alpha": 0.45, "s": 25},
        line_kws={"color": "#D55E00", "linewidth": 2},
    )
    g_joint.set_axis_labels("Пользователи, чел.", "Выручка, руб.")
    g_joint.figure.suptitle("1.3 Jointplot: users vs revenue с линейной регрессией", y=1.02, fontsize=12)
    p3 = OUT / "task1_3_jointplot.png"
    g_joint.savefig(p3, dpi=150, bbox_inches="tight")
    plt.close(g_joint.figure)

    # 1.4 lmplot: регрессия users vs revenue в разрезе регионов
    g_lm = sns.lmplot(
        data=df,
        x="users",
        y="revenue",
        hue="region",
        height=5.5,
        aspect=1.35,
        scatter_kws={"alpha": 0.45, "s": 25},
    )
    g_lm.set_axis_labels("Пользователи, чел.", "Выручка, руб.")
    g_lm.figure.suptitle("1.4 Lmplot: users vs revenue по регионам", y=1.02, fontsize=12)
    p4 = OUT / "task1_4_lmplot.png"
    g_lm.savefig(p4, dpi=150, bbox_inches="tight")
    plt.close(g_lm.figure)

    print("Графики Seaborn сохранены:")
    print(f"  {p1}\n  {p2}\n  {p3}\n  {p4}")
