"""AtmosAI presentation layer. Forecast data and calculations are supplied by app.py."""
from html import escape

ICONS = {"Clear": "☀️", "Cloudy": "☁️", "Rainy": "🌧️"}

CSS = """
<style>
.stApp {
  --at-bg:#07111F; --at-panel:#10243A; --at-surface:#0B1B2D; --at-text:#F8FAFC;
  --at-muted:#A7BED4; --at-line:#29445C; --at-blue:#38BDF8; --at-teal:#2DD4BF;
  --at-violet:#A78BFA; --at-gold:#FBBF24; --at-shadow:0 18px 52px #02081755;
  background:radial-gradient(ellipse at 85% 0%,#1C315B 0%,transparent 42%),
    radial-gradient(ellipse at 8% 45%,#0B313A 0%,transparent 40%),var(--at-bg);
  color:var(--at-text);
}
.stApp:has(.at-light) {
  --at-bg:#EEF5FA; --at-panel:#FFFFFF; --at-surface:#F5F9FD; --at-text:#10243A;
  --at-muted:#415E76; --at-line:#CADCE9; --at-blue:#096EA1; --at-teal:#067B72;
  --at-violet:#6744BB; --at-gold:#A25D00; --at-shadow:0 15px 35px #244E7412;
  background:radial-gradient(ellipse at 85% 0%,#D6ECFA 0%,transparent 50%),var(--at-bg);
}
.stApp .block-container {max-width:1240px; padding:4.5rem 2rem 3rem;}
.stApp header[data-testid="stHeader"] {background:color-mix(in srgb,var(--at-bg) 88%,transparent); backdrop-filter:blur(16px);}
.stApp [data-testid="stMarkdownContainer"] p,.stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stMarkdownContainer"] h1,.stApp [data-testid="stMarkdownContainer"] h2,
.stApp [data-testid="stMarkdownContainer"] h3,.stApp [data-testid="stWidgetLabel"] p {color:var(--at-text);}
.stApp [data-testid="stCaptionContainer"] p {color:var(--at-muted);}
.stApp [data-testid="stMarkdownContainer"] a {color:var(--at-blue);}
.stApp [data-baseweb="input"],.stApp [data-baseweb="select"]>div,.stApp [data-baseweb="base-input"] {background:var(--at-panel);border-color:var(--at-line);color:var(--at-text);}
.stApp input,.stApp [role="radiogroup"] label,.stApp [data-baseweb="select"] input {color:var(--at-text);}
.stApp [data-testid="stTabs"] [role="tablist"] {gap:.4rem;border-bottom:1px solid var(--at-line);overflow-x:auto;}
.stApp [data-testid="stTabs"] [role="tab"] {padding:0.8rem 1rem;border-radius:10px 10px 0 0;color:var(--at-muted);white-space:nowrap;}
.stApp [data-testid="stTabs"] [role="tab"][aria-selected="true"] {color:var(--at-blue);background:color-mix(in srgb,var(--at-blue) 9%,transparent);}
.stApp [data-testid="stMetric"] {background:var(--at-panel);border:1px solid var(--at-line);border-radius:14px;padding:16px;box-shadow:var(--at-shadow);}
.stApp [data-testid="stMetricValue"],.stApp [data-testid="stMetricLabel"] {color:var(--at-text);}
.stApp [data-testid="stMetricValue"] {font-variant-numeric:tabular-nums;font-size:clamp(1.15rem,2.6vw,2rem);}
.stApp [data-testid="stPlotlyChart"] {background:var(--at-panel);border:1px solid var(--at-line);border-radius:18px;padding:8px;overflow:hidden;}
.stApp [data-testid="stDataFrame"] {border:1px solid var(--at-line);border-radius:12px;}
.stApp :focus-visible {outline:2px solid var(--at-blue);outline-offset:3px;}
.at-header {display:flex;align-items:center;gap:16px;padding:0 0 20px;border-bottom:1px solid var(--at-line);margin-bottom:12px;}
.at-logo {display:grid;place-items:center;width:54px;height:54px;border-radius:15px;flex:none;background:linear-gradient(145deg,#38BDF8,#2DD4BF);color:#07111F;font-size:27px;box-shadow:0 0 30px #38BDF82A;}
.at-title {font-size:clamp(1.65rem,3.5vw,2.4rem);line-height:1.1;font-weight:800;letter-spacing:-.055em;color:var(--at-text);}
.at-title span {color:var(--at-blue);}
.at-subtitle {color:var(--at-muted);font-size:.85rem;margin-top:5px;}
.at-hero, .at-card {box-sizing:border-box;}
.at-hero {display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:14px;margin:12px 0 16px;}
.at-now,.at-next {position:relative;overflow:hidden;border:1px solid var(--at-line);border-radius:20px;min-width:0;min-height:285px;padding:24px;box-shadow:var(--at-shadow);isolation:isolate;animation:at-rise .65s ease-out both;}
.at-now {background:color-mix(in srgb,var(--at-panel) 88%,transparent);}
.at-next {background:linear-gradient(150deg,#0B2542,#19476A 65%,#335783);color:#F8FAFC;animation-delay:.08s;}
.at-next.at-clear {background:linear-gradient(150deg,#10243A 0%,#205B83 60%,#94723D 155%);}
.at-next.at-cloudy {background:linear-gradient(150deg,#14263F,#344F70 62%,#5C6E94);}
.at-next.at-rainy {background:linear-gradient(150deg,#07111F,#183350 65%,#284F6B);}
.at-content {position:relative;z-index:1;}
.at-next .at-content {background:linear-gradient(90deg,#07111F99,transparent 100%);border-radius:12px;padding:10px;}
.at-kicker {font-size:.68rem;text-transform:uppercase;letter-spacing:.145em;font-weight:750;color:var(--at-blue);}
.at-next .at-kicker {color:#B4E5FF;}
.at-location {font-size:clamp(1.05rem,2vw,1.45rem);font-weight:750;margin:5px 0 14px;overflow-wrap:anywhere;}
.at-temp {font-size:clamp(2.7rem,5vw,4.75rem);font-weight:800;letter-spacing:-.075em;line-height:1.05;font-variant-numeric:tabular-nums;color:var(--at-text);animation:at-value .7s ease both;}
.at-next .at-temp {font-size:clamp(2.1rem,4.8vw,3.8rem);color:#F8FAFC;margin-top:8px;}
.at-next .at-temp span {font-size:.7em;color:#C7E5FA;}
.at-detail {font-size:.87rem;color:var(--at-muted);margin:7px 0 16px;}
.at-next .at-detail {color:#D5E7F6;}
.at-conditions {display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:9px;}
.at-chip {display:inline-flex;gap:5px;align-items:center;background:color-mix(in srgb,var(--at-blue) 8%,var(--at-panel));border:1px solid var(--at-line);border-radius:10px;padding:7px 10px;color:var(--at-text);font-size:.78rem;}
.at-next .at-chip {background:#07111F70;border-color:#CDE9FA3D;color:#F8FAFC;}
.at-source {font-size:.7rem;color:var(--at-muted);margin-top:14px;}
.at-next .at-source {color:#D5E7F6;}
.at-range {font-size:.8rem;color:#D5E7F6;margin-top:9px;line-height:1.5;}
.at-sky {position:absolute;inset:0;pointer-events:none;z-index:0;overflow:hidden;}
.at-sun {position:absolute;right:12%;top:11%;width:100px;height:100px;border-radius:50%;
  background:radial-gradient(circle at 40% 40%,#FFF7CE,#FDE68A 48%,#FBBF24 75%);
  box-shadow:0 0 48px #FBBF2499,0 0 120px #FBBF2455;animation:at-sun 9s ease-in-out infinite;}
.at-cloud {position:absolute;width:270px;height:88px;border-radius:50px;background:linear-gradient(180deg,#D4E4F3A0,#87A4C44A);filter:blur(9px);animation:at-cloud 32s linear infinite;}
.at-cloud:before,.at-cloud:after {content:"";position:absolute;background:inherit;border-radius:50%;}
.at-cloud:before {width:130px;height:130px;bottom:9px;left:32px;}
.at-cloud:after {width:155px;height:130px;bottom:1px;right:18px;}
.at-cloud.c1{right:-95px;top:24%;animation-delay:-8s;}
.at-cloud.c2{right:-140px;bottom:10%;transform:scale(.7);opacity:.5;animation-delay:-20s;animation-duration:40s;}
.at-rainy .at-cloud{background:linear-gradient(180deg,#A7B6C588,#50677B55);}
.at-drop {position:absolute;top:-30px;width:1px;height:18px;border-radius:4px;background:linear-gradient(transparent,#B5E6FFAA);animation:at-rain 1.35s linear infinite;}
.at-cards {display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:9px;margin:14px 0 18px;}
.at-card {min-width:0;border:1px solid var(--at-line);background:var(--at-panel);border-radius:14px;padding:13px 9px;text-align:center;animation:at-rise .55s ease-out both;transition:transform .2s,border-color .2s;}
.at-card small {color:var(--at-muted);font-size:.72rem;display:block;}
.at-card b {color:var(--at-text);font-size:clamp(.95rem,1.65vw,1.25rem);display:block;white-space:nowrap;}
.at-icon {font-size:1.85rem;display:block;line-height:1.4;margin:6px 0;}
.at-card .at-rain {color:var(--at-blue);font-weight:650;margin-top:7px;}
.at-tips {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:12px;margin:12px 0;}
.at-tip {padding:17px;text-align:left;}
.at-tip b {color:var(--at-blue);font-size:1rem;white-space:normal;}
.at-tip ul {margin:8px 0 0;padding-left:1.2rem;color:var(--at-text);}
.at-tip li {margin:5px 0;font-size:.86rem;}
@keyframes at-rise {from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
@keyframes at-value {from{opacity:.3;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}
@keyframes at-sun {50%{transform:translateY(-7px) scale(1.04)}}
@keyframes at-cloud {0%{translate:100px 0}100%{translate:-360px 0}}
@keyframes at-rain {to{transform:translate(-75px,420px)}}
@media(hover:hover) and (pointer:fine){.at-card:hover{transform:translateY(-3px);border-color:var(--at-blue);}}
@media(max-width:950px){.at-cards{grid-template-columns:repeat(4,minmax(0,1fr));}}
@media(max-width:700px){.stApp .block-container{padding:4.25rem 1rem 2rem}.at-hero{grid-template-columns:1fr}.at-now,.at-next{min-height:0;padding:19px}.at-cards{grid-template-columns:repeat(2,minmax(0,1fr))}.at-header{gap:11px}.at-logo{width:44px;height:44px}.at-sun{width:76px;height:76px}.at-next .at-content{padding:6px}.at-card b{font-size:1.1rem}}
@media(prefers-reduced-motion:reduce){.at-hero *,.at-card,.at-sky *{animation:none!important;transition:none!important}.at-drop{display:none}}
</style>
"""


def header(appearance="Dark"):
    mode = "at-light" if appearance == "Light" else "at-dark"
    return (CSS + f'<div class="{mode} at-header"><div class="at-logo" aria-hidden="true">◈</div>'
            '<div><div class="at-title">Atmos<span>AI</span></div>'
            '<div class="at-subtitle">ML Weather Predictor · Live conditions and research forecasts</div></div></div>')


def hero(place, current, tomorrow, convert, scale, unit):
    condition = tomorrow["sky"]
    kind = {"Clear": "clear", "Cloudy": "cloudy", "Rainy": "rainy"}.get(condition, "cloudy")
    visual = '<div class="at-sun"></div>' if kind == "clear" else ""
    visual += '<div class="at-cloud c1"></div><div class="at-cloud c2"></div>' if kind != "clear" else '<div class="at-cloud c2"></div>'
    if kind == "rainy":
        visual += "".join(f'<i class="at-drop" style="left:{(i*37)%100}%;animation-delay:-{(i*13)%17/10}s"></i>' for i in range(24))
    return (
        '<div class="at-hero"><section class="at-now"><div class="at-kicker">Current conditions · Open-Meteo</div>'
        f'<div class="at-location">📍 {escape(place)}</div>'
        f'<div class="at-temp">{convert(current["temperature_2m"]):.1f}{unit}</div>'
        f'<div class="at-detail">Feels like {convert(current["apparent_temperature"]):.1f}{unit}</div>'
        f'<div class="at-conditions"><span class="at-chip">💧 Humidity {current["relative_humidity_2m"]:.0f}%</span>'
        f'<span class="at-chip">💨 Wind {current["wind_speed_10m"]:.0f} km/h</span></div>'
        f'<div class="at-source">Updated: {escape(str(current["time"]).replace("T", " "))} · local time</div></section>'
        f'<section class="at-next at-{kind}"><div class="at-sky" aria-hidden="true">{visual}</div>'
        '<div class="at-content"><div class="at-kicker">Tomorrow · ML forecast</div>'
        f'<div class="at-location">{tomorrow["date"]:%A, %d %b}</div>'
        f'<div class="at-temp">{convert(tomorrow["tmax"]):.0f}° <span>/ {convert(tomorrow["tmin"]):.0f}°</span> {unit[-1:]}</div>'
        f'<div class="at-range">Max ±{tomorrow["tmax_margin"]*scale:.1f} · Min ±{tomorrow["tmin_margin"]*scale:.1f} (80% range)</div>'
        f'<div class="at-conditions"><span class="at-chip">{ICONS.get(condition,"☁️")} {escape(condition)}</span>'
        f'<span class="at-chip">☔ Rain probability {tomorrow["rain"]:.0%}</span></div>'
        '<div class="at-source">Animation reflects the predicted condition, not live radar.</div></div></section></div>'
    )


def advice_cards(tips):
    return '<div class="at-tips">' + "".join(
        f'<div class="at-card at-tip" style="animation-delay:{i/12}s"><b>{escape(title)}</b><ul>'
        + "".join(f"<li>{escape(line)}</li>" for line in lines) + "</ul></div>"
        for i, (title, lines) in enumerate((t, v) for t, v in tips.items() if v)) + "</div>"


def cards(days, convert, scale, unit):
    return '<div class="at-cards">' + "".join(
        f'<div class="at-card" style="animation-delay:{i/15}s"><small>{d["date"]:%a %d %b}</small>'
        f'<span class="at-icon" aria-label="{escape(d["sky"])}">{ICONS.get(d["sky"],"☁️")}</span>'
        f'<b>{convert(d["tmax"]):.0f}° / {convert(d["tmin"]):.0f}°{unit[-1:]}</b>'
        f'<small>Max ±{d["tmax_margin"]*scale:.1f}</small><small class="at-rain">☔ {d["rain"]:.0%}</small></div>'
        for i,d in enumerate(days)) + "</div>"


# The app's base theme is dark, so Streamlit's own widgets need light colours in Light mode.
LIGHT_WIDGETS = """<style>
.stApp [data-testid="stAlertContainer"] {background:#FFFFFF!important;border:1px solid #9BB8CF;}
.stApp [data-testid="stAlertContainer"] *:not(a) {color:#10243A!important;}
.stApp [data-baseweb="input"],.stApp [data-baseweb="base-input"],.stApp [data-baseweb="select"]>div,.stApp input {background:#FFFFFF!important;color:#10243A!important;-webkit-text-fill-color:#10243A;}
.stApp [data-baseweb="select"] div {background:#FFFFFF!important;}
.stApp [data-baseweb="select"] * {color:#10243A!important;}
.stApp [data-testid="stCaptionContainer"] * {color:#415E76!important;opacity:1;}
[data-baseweb="popover"] ul,[data-baseweb="popover"] li {background:#FFFFFF!important;color:#10243A!important;}
</style>"""


# Glass look and light sweep for every clickable control.
GLASS = """<style>
.stApp [data-testid="stRadio"] [role="radiogroup"] {gap:.6rem;flex-wrap:wrap;}
.stApp [data-testid="stRadio"] [role="radiogroup"] label,
.stApp [data-testid="stCheckbox"] label,
.stApp [data-testid="stTabs"] [role="tab"],
.stApp .stButton button {position:relative;overflow:hidden;margin:0;padding:.55rem 1rem!important;border-radius:14px!important;
 border:1px solid color-mix(in srgb,var(--at-blue) 35%,transparent)!important;
 background:linear-gradient(135deg,color-mix(in srgb,var(--at-text) 13%,transparent),color-mix(in srgb,var(--at-blue) 7%,transparent))!important;
 backdrop-filter:blur(14px) saturate(160%);-webkit-backdrop-filter:blur(14px) saturate(160%);
 box-shadow:inset 0 1px 0 #ffffff45,0 8px 22px #02081733;transition:transform .25s,box-shadow .25s,border-color .25s;}
.stApp [data-testid="stRadio"] [role="radiogroup"] label::after,
.stApp [data-testid="stCheckbox"] label::after,
.stApp [data-testid="stTabs"] [role="tab"]::after,
.stApp .stButton button::after {content:"";position:absolute;inset:0;pointer-events:none;
 background:linear-gradient(110deg,transparent 35%,#ffffff50 50%,transparent 65%);transform:translateX(-130%);animation:at-shine 5s ease-in-out infinite;}
.stApp [data-testid="stRadio"] [role="radiogroup"] label:hover,
.stApp [data-testid="stCheckbox"] label:hover,
.stApp [data-testid="stTabs"] [role="tab"]:hover,
.stApp .stButton button:hover {transform:translateY(-3px);border-color:var(--at-blue)!important;box-shadow:inset 0 1px 0 #ffffff70,0 0 22px color-mix(in srgb,var(--at-blue) 45%,transparent);}
.stApp [data-testid="stRadio"] [role="radiogroup"] label:active,.stApp [data-testid="stCheckbox"] label:active {transform:scale(.96);}
.stApp [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked),
.stApp [data-testid="stTabs"] [role="tab"][aria-selected="true"] {border-color:var(--at-blue)!important;
 box-shadow:inset 0 1px 0 #ffffff70,0 0 18px color-mix(in srgb,var(--at-blue) 40%,transparent);}
.at-search-label {font-size:.875rem;color:var(--at-text);margin-bottom:2px;}
.stApp iframe[title*="searchbox"] {border-radius:16px;color-scheme:normal;}
@keyframes at-shine {0%,60% {transform:translateX(-130%);} 85%,100% {transform:translateX(130%);}}
@media(prefers-reduced-motion:reduce){.stApp label::after,.stApp [role="tab"]::after,.stApp button::after{animation:none!important;}}
</style>"""


def search_style(appearance):
    """Colours for the search box, which lives in its own frame and ignores the page CSS."""
    light = appearance == "Light"
    text, panel, line = ("#10243A", "#FFFFFFCC", "#7DB9DD") if light else ("#F8FAFC", "#16314ECC", "#38BDF866")
    page = "#EEF5FA" if light else "#07111F"
    return {
        "wrapper": {"backgroundColor": page},
        "searchbox": {
            "control": {"backgroundColor": panel, "border": f"1px solid {line}", "borderRadius": "14px",
                        "boxShadow": "inset 0 1px 0 #ffffff55, 0 6px 18px #02081726"},
            "input": {"color": text},
            "singleValue": {"color": text},
            "placeholder": {"color": "#587690" if light else "#A7BED4"},
            "menuList": {"backgroundColor": "#FFFFFF" if light else "#0E2136", "borderRadius": "14px"},
            "option": {"color": text, "backgroundColor": "#FFFFFF" if light else "#0E2136",
                       "highlightColor": "#D5ECFA" if light else "#1D4468"},
        },
    }
