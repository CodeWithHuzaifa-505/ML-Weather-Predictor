"""Plotly charts."""
import pandas as pd
import plotly.graph_objects as go

BLUE, ORANGE, YELLOW, WHITE = "#5BC8F5", "#FF8C1A", "#FFD23F", "#F8F7F2"


def _style(figure, title, height=340):
    figure.update_layout(title=title, height=height, margin=dict(l=10, r=10, t=50, b=10),
                         paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         font=dict(color=WHITE), legend=dict(orientation="h", y=-0.2))
    figure.update_xaxes(gridcolor="rgba(255,255,255,.07)")
    figure.update_yaxes(gridcolor="rgba(255,255,255,.07)")
    return figure


def _band(x, centre, margin, colour):
    return go.Scatter(x=list(x) + list(x)[::-1],
                      y=list(centre + margin) + list(centre - margin)[::-1],
                      mode="lines", fill="toself", fillcolor=colour, line=dict(width=0), hoverinfo="skip", showlegend=False)


def outlook(days, convert, scale, unit):
    x = [d["date"] for d in days]
    figure = go.Figure()
    for key, label, colour, shade in [("tmax", "Max", YELLOW, "rgba(255,210,63,.18)"),
                                      ("tmin", "Min", BLUE, "rgba(91,200,245,.18)")]:
        values = pd.Series([convert(d[key]) for d in days])
        margin = pd.Series([d[f"{key}_margin"] * scale for d in days])
        figure.add_trace(_band(x, values, margin, shade))
        figure.add_trace(go.Scatter(x=x, y=values, name=label, mode="lines+markers",
                                    line=dict(color=colour, width=3, shape="spline")))
    return _style(figure, f"ML forecast with 80% range ({unit})")


def actual_vs_predicted(dates, real, predicted, margin, title):
    figure = go.Figure([
        _band(dates, predicted, margin, "rgba(255,140,26,.18)"),
        go.Scatter(x=dates, y=real, name="Actual", line=dict(color=BLUE, width=2)),
        go.Scatter(x=dates, y=predicted, name="Predicted", line=dict(color=ORANGE, width=2)),
    ])
    return _style(figure, title, 380)


def hourly(frame, column, now, title, colour):
    past, future = frame[frame.index <= now], frame[frame.index >= now]
    figure = go.Figure([
        go.Scatter(x=past.index, y=past[column], name="Past", line=dict(color=colour, width=3),
                   fill="tozeroy" if column != "temperature_2m" else None),
        go.Scatter(x=future.index, y=future[column], name="Open-Meteo forecast",
                   line=dict(color=colour, width=3, dash="dot")),
    ])
    return _style(figure, title, 300)


def bars(series, title):
    figure = go.Figure(go.Bar(x=series.values, y=series.index, orientation="h", marker_color=YELLOW))
    return _style(figure, title, 360)
