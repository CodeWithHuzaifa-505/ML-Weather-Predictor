"""Look and animations for the web app."""
from html import escape

CSS = """
<style>
.stApp {background: linear-gradient(-45deg,#0b1220,#10294a,#1b1f4b,#0b1220);
        background-size: 400% 400%; animation: sky 18s ease infinite;}
@keyframes sky {0%,100% {background-position: 0% 50%} 50% {background-position: 100% 50%}}
header[data-testid="stHeader"] {background: transparent;}
.title {font-size: 2.4rem !important; line-height: 1.3 !important; font-weight: 800; text-align: center; margin: 0;
        background: linear-gradient(90deg,#38bdf8,#a78bfa,#38bdf8); background-size: 200%;
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; animation: shine 5s linear infinite;}
@keyframes shine {to {background-position: 200%}}
.subtitle {text-align: center; color: #94a3b8; margin-bottom: 1rem;}
.hero {position: relative; overflow: hidden; border-radius: 24px; padding: 28px; text-align: center;
       border: 1px solid rgba(255,255,255,.14); box-shadow: 0 20px 50px rgba(0,0,0,.35); animation: rise .7s ease-out;}
.hero.dry {background: linear-gradient(135deg,#1d4ed8,#0ea5e9 60%,#f59e0b);}
.hero.wet {background: linear-gradient(135deg,#1e293b,#334155 55%,#3730a3);}
.icon {font-size: 5.5rem; line-height: 1.15; display: inline-block; animation: float 3s ease-in-out infinite;}
.temp {font-size: 4.5rem; font-weight: 800; line-height: 1.1; color: #fff;}
.place,.note {color: #e2e8f0;}
.drop {position: absolute; top: -20px; width: 2px; height: 16px; border-radius: 2px;
       background: rgba(186,230,253,.55); animation: fall 1.1s linear infinite;}
.cards {display: grid; grid-template-columns: repeat(auto-fit,minmax(130px,1fr)); gap: 12px; margin: 16px 0;}
.card {background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.1); border-radius: 16px;
       padding: 14px; text-align: center; animation: rise .8s ease-out both; transition: transform .25s, border-color .25s;}
.card:hover {transform: translateY(-5px); border-color: #38bdf8;}
.card small {color: #94a3b8; display: block;}
.card b {font-size: 1.45rem;}
@keyframes float {50% {transform: translateY(-12px)}}
@keyframes fall {to {transform: translateY(420px)}}
@keyframes rise {from {opacity: 0; transform: translateY(18px)} to {opacity: 1}}
@media (prefers-reduced-motion: reduce) {* {animation: none !important;} .drop {display: none;}}
</style>
"""


def header():
    return (CSS + '<p class="title">ML Weather Predictor</p>'
            '<p class="subtitle">Tomorrow\'s weather, predicted by machine learning</p>')


def hero(place, day, temp, rain, chance):
    drops = "".join(
        f'<span class="drop" style="left:{(i * 37) % 100}%;animation-delay:{(i * 13) % 11 / 10}s"></span>'
        for i in range(40)) if rain else ""
    where = escape(", ".join(x for x in (place["name"], place.get("country")) if x))
    return (f'<div class="hero {"wet" if rain else "dry"}">{drops}'
            f'<div class="place">📍 {where} · {day:%A, %d %B %Y}</div>'
            f'<div class="icon">{"🌧️" if rain else "🌤️"}</div>'
            f'<div class="temp">{temp:.1f}°C</div>'
            f'<div class="note">{"Rain likely" if rain else "Rain unlikely"} · rain score {chance:.0%}</div></div>')


def cards(items):
    return '<div class="cards">' + "".join(
        f'<div class="card" style="animation-delay:{i / 10}s"><small>{label}</small><b>{value}</b></div>'
        for i, (label, value) in enumerate(items)) + "</div>"
