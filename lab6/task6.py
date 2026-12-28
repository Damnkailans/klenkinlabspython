# Задача 6. Plotly: интерактивные графики и экспорт в standalone HTML
import webbrowser

import plotly.express as px
import plotly.graph_objects as go

from common import OUT
from task1 import load_dataset

if __name__ == "__main__":
    df = load_dataset()

    # 6.1 Интерактивный line plot с несколькими каналами и hover-информацией
    fig_line = px.line(
        df,
        x="date",
        y="revenue",
        color="channel",
        title="6.1 Динамика выручки по каналам",
        labels={"date": "Дата", "revenue": "Выручка, руб.", "channel": "Канал"},
        hover_data={"users": True, "conversion": ":.2f", "region": True},
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    fig_line.update_layout(hovermode="x unified", template="plotly_white")

    # 6.2 Scatter с размером точек по users, цветом по region и hover-данными
    fig_scatter = px.scatter(
        df,
        x="users",
        y="revenue",
        size="users",
        color="region",
        title="6.2 Зависимость выручки от числа пользователей по регионам",
        labels={"users": "Пользователи, чел.", "revenue": "Выручка, руб.", "region": "Регион"},
        hover_data={"date": "|%d.%m.%Y", "channel": True, "conversion": ":.2f"},
        size_max=18,
        opacity=0.7,
        color_discrete_sequence=px.colors.qualitative.Safe,
        template="plotly_white",
    )

    # 6.3 Анимированный scatter, где кадры — недели
    df_anim = df.copy()
    df_anim["week"] = df_anim["date"].dt.to_period("W").apply(lambda p: p.start_time.strftime("%Y-%m-%d"))
    weekly = df_anim.groupby(["week", "region", "channel"], as_index=False).agg(
        users=("users", "sum"),
        revenue=("revenue", "sum"),
        conversion=("conversion", "mean"),
    )

    fig_anim = px.scatter(
        weekly,
        x="users",
        y="revenue",
        animation_frame="week",
        animation_group="channel",
        size="users",
        color="region",
        hover_name="channel",
        hover_data={"conversion": ":.2f", "week": True},
        range_x=[weekly["users"].min() * 0.85, weekly["users"].max() * 1.1],
        range_y=[weekly["revenue"].min() * 0.85, weekly["revenue"].max() * 1.1],
        size_max=28,
        title="6.3 Еженедельная динамика каналов по регионам (анимация по неделям)",
        labels={"users": "Пользователи, чел.", "revenue": "Выручка, руб.", "region": "Регион"},
        color_discrete_sequence=px.colors.qualitative.Safe,
        template="plotly_white",
    )
    # Добавляем горизонтальную линию среднего уровня через Graph Objects
    mean_rev = weekly["revenue"].mean()
    fig_anim.add_trace(
        go.Scatter(
            x=[weekly["users"].min() * 0.85, weekly["users"].max() * 1.1],
            y=[mean_rev, mean_rev],
            mode="lines",
            line=dict(color="gray", dash="dot", width=1.5),
            name=f"Средняя выручка ({mean_rev:,.0f} руб.)",
        )
    )

    # 6.4 Сохранение графиков (standalone HTML с встроенным Plotly.js)
    p_line = OUT / "task6_1_line.html"
    p_scatter = OUT / "task6_2_scatter.html"
    p_anim = OUT / "task6_3_animated_standalone.html"

    fig_line.write_html(p_line, include_plotlyjs="cdn")
    fig_scatter.write_html(p_scatter, include_plotlyjs="cdn")
    fig_anim.write_html(p_anim, include_plotlyjs=True)

    print("6.1-6.4 Графики Plotly сохранены:")
    print(f"  Line plot:       {p_line}")
    print(f"  Scatter plot:    {p_scatter}")
    print(f"  Standalone HTML: {p_anim} ({p_anim.stat().st_size / 1024**2:.2f} МБ)")

    for html_path in (p_line, p_scatter, p_anim):
        webbrowser.open(html_path.resolve().as_uri())
