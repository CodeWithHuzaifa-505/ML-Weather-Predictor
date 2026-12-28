"""Theme, animations and HTML cards."""
from html import escape

ICONS = {"Clear": "☀️", "Cloudy": "⛅", "Rainy": "🌧️"}

CSS = """
<style>
.stApp {background: linear-gradient(-45deg,#08173A,#0D2560,#12408A,#08173A); color: #F8F7F2;
        background-size: 400% 400%; animation: sky 18s ease infinite;}
@keyframes sky {0%,100% {background-position: 0% 50%} 50% {background-position: 100% 50%}}
header[data-testid="stHeader"] {background: transparent;}
.title {font-size: 2.4rem !important; line-height: 1.3 !important; font-weight: 800; text-align: center; margin: 0;
        background: linear-gradient(90deg,#FFD23F,#FF8C1A,#5BC8F5,#FFD23F); background-size: 200%;
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; animation: shine 6s linear infinite;}
@keyframes shine {to {background-position: 200%}}
.subtitle {text-align: center; color: #5BC8F5; margin-bottom: 1rem;}
.hero {position: relative; overflow: hidden; border-radius: 24px; padding: 22px; margin-bottom: 14px;
       border: 2px solid #FFD23F; box-shadow: 0 20px 50px rgba(0,0,0,.35); animation: rise .7s ease-out;
       display: grid; grid-template-columns: repeat(auto-fit,minmax(230px,1fr)); gap: 16px; text-align: center;}
.hero.dry {background: linear-gradient(135deg,#0D2560,#1580C4 45%,#E8740C 80%,#E6A800);}
.hero.wet {background: linear-gradient(135deg,#08173A,#17407F 55%,#2A86B8);}
.place {grid-column: 1/-1;}
.now,.next {position: relative; background: rgba(8,23,58,.55); border-radius: 18px; padding: 16px;}
.icon {font-size: 4rem; line-height: 1.2; display: inline-block; animation: float 3s ease-in-out infinite;}
.big {font-size: 3.2rem; font-weight: 800; line-height: 1.15; color: #FFD23F;}
.drop {position: absolute; top: -20px; width: 2px; height: 16px; border-radius: 2px;
       background: rgba(186,230,253,.5); animation: fall 1.1s linear infinite;}
.cards {display: grid; grid-template-columns: repeat(auto-fit,minmax(125px,1fr)); gap: 10px; margin: 8px 0 16px;}
.card {background: rgba(255,255,255,.06); border: 1px solid rgba(91,200,245,.45); border-radius: 16px;
       padding: 12px; text-align: center; animation: rise .8s ease-out both; transition: transform .25s, border-color .25s;}
.card:hover {transform: translateY(-5px); border-color: #FF8C1A;}
.card small {color: #a9b8d0; display: block;}
.card b {font-size: 1.15rem; display: block; color: #FFD23F;}
.tips {display: grid; grid-template-columns: repeat(auto-fit,minmax(260px,1fr)); gap: 12px; margin: 8px 0 16px;}
.card.tip {text-align: left;}
.card.tip ul {margin: 6px 0 0; padding-left: 18px;}
@keyframes float {50% {transform: translateY(-10px)}}
@keyframes fall {to {transform: translateY(520px)}}
@keyframes rise {from {opacity: 0; transform: translateY(18px)} to {opacity: 1}}
@media (prefers-reduced-motion: reduce) {* {animation: none !important;} .drop {display: none;}}
</style>
"""


def header():
    return (CSS + '<p class="title">ML Weather Predictor</p>'
            '<p class="subtitle">Live weather and machine learning forecasts</p>')


def hero(place, current, tomorrow, convert, scale, unit):
    wet = tomorrow["rain"] >= 0.5
    drops = "".join(
        f'<span class="drop" style="left:{(i * 37) % 100}%;animation-delay:{(i * 13) % 11 / 10}s"></span>'
        for i in range(40)) if wet else ""
    return (
        f'<div class="hero {"wet" if wet else "dry"}">{drops}'
        f'<div class="place">📍 {escape(place)}</div>'
        f'<div class="now"><div>Right now</div><div class="big">{convert(current["temperature_2m"]):.1f}{unit}</div>'
        f'<div>Feels like {convert(current["apparent_temperature"]):.1f}{unit}</div>'
        f'<div>💧 {current["relative_humidity_2m"]:.0f}% · 💨 {current["wind_speed_10m"]:.0f} km/h</div></div>'
        f'<div class="next"><div>ML forecast · {tomorrow["date"]:%A, %d %b}</div>'
        f'<div class="icon">{ICONS[tomorrow["sky"]]}</div>'
        f'<div class="big">{convert(tomorrow["tmax"]):.0f}° / {convert(tomorrow["tmin"]):.0f}{unit}</div>'
        f'<div>Max ±{tomorrow["tmax_margin"] * scale:.1f} · Min ±{tomorrow["tmin_margin"] * scale:.1f} (80% range)</div>'
        f'<div>{tomorrow["sky"]} · ☔ {tomorrow["rain"]:.0%}</div></div></div>')


def advice_cards(tips):
    return '<div class="tips">' + "".join(
        f'<div class="card tip" style="animation-delay:{i / 10}s"><b>{title}</b><ul>'
        + "".join(f"<li>{escape(line)}</li>" for line in lines) + "</ul></div>"
        for i, (title, lines) in enumerate((t, v) for t, v in tips.items() if v)) + "</div>"


def cards(days, convert, scale, unit):
    return '<div class="cards">' + "".join(
        f'<div class="card" style="animation-delay:{i / 12}s"><small>{d["date"]:%a %d %b}</small>'
        f'<div class="icon" style="font-size:2rem">{ICONS[d["sky"]]}</div>'
        f'<b>{convert(d["tmax"]):.0f}° / {convert(d["tmin"]):.0f}{unit}</b>'
        f'<small>±{d["tmax_margin"] * scale:.1f} · ☔ {d["rain"]:.0%}</small></div>'
        for i, d in enumerate(days)) + "</div>"
