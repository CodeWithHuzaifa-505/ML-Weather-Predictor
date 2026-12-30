"""Plotly charts."""
import pandas as pd
import plotly.graph_objects as go

BLUE, ORANGE, YELLOW, WHITE = "#38BDF8", "#A78BFA", "#2DD4BF", "#F8FAFC"


def _style(figure, title, height=340):
    figure.update_layout(title=title, height=height, margin=dict(l=10, r=10, t=50, b=10),
                         paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         font=dict(color=WHITE, family="Arial, sans-serif"), legend=dict(orientation="h", y=-0.22),
                         hovermode="x unified", hoverlabel=dict(bgcolor="#10243A", font_color=WHITE),
                         title_font=dict(size=16))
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
    for key, label, colour, shade in [("tmax", "Max", YELLOW, "rgba(45,212,191,.16)"),
                                      ("tmin", "Min", BLUE, "rgba(56,189,248,.16)")]:
        values = pd.Series([convert(d[key]) for d in days])
        margin = pd.Series([d[f"{key}_margin"] * scale for d in days])
        figure.add_trace(_band(x, values, margin, shade))
        figure.add_trace(go.Scatter(x=x, y=values, name=label, mode="lines+markers",
                                    line=dict(color=colour, width=3, shape="linear")))
    return _style(figure, f"ML forecast with 80% range ({unit})")


def actual_vs_predicted(dates, real, predicted, margin, title):
    figure = go.Figure([
        _band(dates, predicted, margin, "rgba(167,139,250,.17)"),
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

def apply_appearance(figure, appearance):
    """Adapt the existing chart to the selected theme without touching data."""
    if appearance == "Light":
        figure.update_layout(font_color="#10243A", hoverlabel=dict(bgcolor="#FFFFFF", font_color="#10243A"))
        figure.update_xaxes(gridcolor="#DCE8F2", tickfont_color="#415E76")
        figure.update_yaxes(gridcolor="#DCE8F2", tickfont_color="#415E76")
        colour_map = {BLUE: "#096EA1", ORANGE: "#6744BB", YELLOW: "#067B72"}
        for trace in figure.data:
            if getattr(trace, "line", None) is not None and trace.line.color in colour_map:
                trace.line.color = colour_map[trace.line.color]
            if getattr(trace, "marker", None) is not None and isinstance(trace.marker.color, str) and trace.marker.color in colour_map:
                trace.marker.color = colour_map[trace.marker.color]
    return figure
