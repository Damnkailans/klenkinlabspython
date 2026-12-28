# Задача 2. Bokeh: интерактивность, tooltips, linked brushing и linked panning
from bokeh.layouts import gridplot
from bokeh.models import ColumnDataSource, HoverTool
from bokeh.plotting import figure, output_file, show

from common import OUT, load_marketing_dataset

PALETTE = {
    "North": "#0072B2",
    "South": "#E69F00",
    "East": "#009E73",
    "West": "#CC79A7",
}

if __name__ == "__main__":
    df = load_marketing_dataset()
    df["date_str"] = df["date"].dt.strftime("%d.%m.%Y")
    df["color"] = df["region"].map(PALETTE)

    source = ColumnDataSource(df)

    # 2.1 Интерактивный scatter с tooltips (users vs revenue)
    tools = "pan,wheel_zoom,box_select,lasso_select,reset"
    p_scatter = figure(
        title="2.1 Users vs Revenue (linked brushing)",
        x_axis_label="Пользователи, чел.",
        y_axis_label="Выручка, руб.",
        width=560,
        height=420,
        tools=tools,
    )
    p_scatter.scatter(
        x="users",
        y="revenue",
        color="color",
        legend_field="region",
        source=source,
        size=7,
        alpha=0.65,
        selection_alpha=1.0,
        nonselection_alpha=0.15,
    )
    p_scatter.add_tools(HoverTool(tooltips=[
        ("Дата", "@date_str"),
        ("Канал", "@channel"),
        ("Регион", "@region"),
        ("Пользователи", "@users"),
        ("Выручка", "@revenue{0.2f} руб."),
        ("Конверсия", "@conversion{0.2f}%"),
    ]))
    p_scatter.legend.click_policy = "hide"

    # 2.2 Связанные графики: общий ColumnDataSource (linked brushing) и общий x_range (linked panning)
    p_conv = figure(
        title="2.2 Date vs Conversion (связан с Users vs Revenue)",
        x_axis_label="Дата",
        y_axis_label="Конверсия, %",
        x_axis_type="datetime",
        width=560,
        height=420,
        tools=tools,
    )
    p_conv.scatter(
        x="date",
        y="conversion",
        color="color",
        source=source,
        size=7,
        alpha=0.65,
        selection_alpha=1.0,
        nonselection_alpha=0.15,
    )
    p_conv.add_tools(HoverTool(tooltips=[
        ("Дата", "@date_str"),
        ("Канал", "@channel"),
        ("Регион", "@region"),
        ("Конверсия", "@conversion{0.2f}%"),
    ]))

    p_rev_time = figure(
        title="Date vs Revenue (linked panning по оси дат с Date vs Conversion)",
        x_axis_label="Дата",
        y_axis_label="Выручка, руб.",
        x_axis_type="datetime",
        x_range=p_conv.x_range,
        width=1120,
        height=320,
        tools=tools,
    )
    p_rev_time.scatter(
        x="date",
        y="revenue",
        color="color",
        source=source,
        size=6,
        alpha=0.6,
        selection_alpha=1.0,
        nonselection_alpha=0.15,
    )

    # 2.3 Сохранение результата в HTML
    out_html = OUT / "task2_bokeh.html"
    output_file(out_html, title="Bokeh: Linked Brushing & Linked Panning")
    layout = gridplot([[p_scatter, p_conv], [p_rev_time, None]])
    show(layout)

    print(f"2.1-2.3 Интерактивный дашборд Bokeh сохранён в {out_html}")
