"""Full-page animated sky that follows the current weather (CSS only)."""


def scene(code, is_day=True):
    """Map an Open-Meteo (WMO) weather code to a scene name."""
    if code is None:
        return None
    code = int(code)
    if code >= 95:
        return "storm"
    if 71 <= code <= 77 or code in (85, 86):
        return "snow"
    if 51 <= code <= 67 or 80 <= code <= 82:
        return "rain"
    if code in (45, 48):
        return "fog"
    if code in (2, 3):
        return "cloudy"
    return "sunny" if is_day else "night"


CSS = """<style>
.sky{position:fixed;inset:0;overflow:hidden;pointer-events:none;z-index:0}
.sky i{position:absolute;display:block}
.sky-sunny{background:linear-gradient(200deg,#FDB81340,#FF8A0014 35%,transparent 65%)}
.sky-night{background:linear-gradient(180deg,#1E1B4B40,transparent 70%)}
.sky-cloudy{background:linear-gradient(180deg,#94A3B833,transparent 75%)}
.sky-rain{background:linear-gradient(180deg,#33415555,#0EA5E914)}
.sky-storm{background:linear-gradient(180deg,#1E1B4B66,#33415522)}
.sky-fog,.sky-snow{background:linear-gradient(180deg,#CBD5E126,transparent)}
.sky .sun{top:-70px;right:-60px;width:250px;height:250px;border-radius:50%;background:radial-gradient(circle,#FFF4B8cc 0 30%,#FBBF2477 45%,transparent 70%);animation:sky-pulse 6s ease-in-out infinite}
.sky .rays{top:-245px;right:-235px;width:600px;height:600px;border-radius:50%;background:repeating-conic-gradient(#FBBF2430 0 7deg,transparent 7deg 24deg);mask-image:radial-gradient(circle,#000 25%,transparent 70%);animation:sky-spin 60s linear infinite}
.sky .moon{top:80px;right:7%;width:70px;height:70px;border-radius:50%;box-shadow:-18px 12px 0 0 #E2E8F0aa;transform:translate(18px,-12px)}
.sky .star{width:3px;height:3px;border-radius:50%;background:#E0F2FE;box-shadow:0 0 6px #7DD3FC;animation:sky-pulse 3s ease-in-out infinite}
.sky .cloud{width:300px;height:80px;border-radius:80px;background:#A8BBD038;filter:blur(16px);animation:sky-drift linear infinite}
.sky .cloud::before{content:"";position:absolute;left:60px;bottom:15px;width:150px;height:130px;border-radius:50%;background:inherit}
.sky .drop{top:-40px;width:2px;height:28px;background:linear-gradient(transparent,#38BDF8aa);animation:sky-fall linear infinite}
.sky .flake{top:-20px;width:7px;height:7px;border-radius:50%;background:#F1F5F9cc;box-shadow:0 0 6px #94A3B8;animation:sky-fall linear infinite}
.sky .mist{left:-50%;width:200%;height:130px;background:linear-gradient(transparent,#CBD5E14d,transparent);filter:blur(18px);animation:sky-sway 14s ease-in-out infinite alternate}
.sky .bolt{top:0;width:90px;height:45vh;background:#E0E7FF;filter:drop-shadow(0 0 12px #818CF8);clip-path:polygon(55% 0,70% 0,48% 42%,66% 42%,22% 100%,40% 55%,24% 55%);opacity:0;animation:sky-strike 9s linear infinite}
.sky .flash{inset:0;background:#C7D2FE;opacity:0;animation:sky-flash 9s linear infinite}
@keyframes sky-pulse{50%{opacity:.55;transform:scale(1.08)}}
@keyframes sky-spin{to{transform:rotate(360deg)}}
@keyframes sky-drift{from{translate:-420px 0}to{translate:calc(100vw + 120px) 0}}
@keyframes sky-fall{to{translate:-40px 110vh}}
@keyframes sky-sway{to{translate:22% 0}}
@keyframes sky-strike{0%,88%,96%,100%{opacity:0}90%,94%{opacity:.75}}
@keyframes sky-flash{0%,89%,95%,100%{opacity:0}91%{opacity:.12}}
@media(prefers-reduced-motion:reduce){.sky i{animation:none!important}.sky .drop,.sky .flake{display:none}}
</style>"""


def _clouds(count):
    return "".join(f'<i class="cloud" style="top:{6 + i * 17}%;animation-duration:{45 + i * 11}s;animation-delay:-{i * 17 + 9}s"></i>'
                   for i in range(count))


def _falling(kind, count, seconds):
    return "".join(f'<i class="{kind}" style="left:{(i * 37) % 103}%;animation-duration:{seconds + (i % 7) * seconds / 12:.2f}s;animation-delay:-{(i * 13 % 29) * seconds / 29:.2f}s"></i>'
                   for i in range(count))


def background(code, is_day=True):
    name = scene(code, is_day)
    if name is None:
        return ""
    parts = {
        "sunny": '<i class="rays"></i><i class="sun"></i>',
        "night": '<i class="moon"></i>' + "".join(f'<i class="star" style="left:{(i * 61) % 100}%;top:{(i * 29) % 65}%;animation-delay:-{i % 9 * .4}s"></i>' for i in range(35)),
        "cloudy": _clouds(5),
        "rain": _clouds(3) + _falling("drop", 70, 1.1),
        "storm": _clouds(4) + _falling("drop", 80, .9) + '<i class="flash"></i><i class="bolt" style="left:18%"></i><i class="bolt" style="left:72%;animation-delay:-4.5s"></i>',
        "fog": "".join(f'<i class="mist" style="top:{10 + i * 20}%;animation-delay:-{i * 3}s"></i>' for i in range(5)),
        "snow": _clouds(2) + _falling("flake", 55, 7),
    }
    return CSS + f'<div class="sky sky-{name}" aria-hidden="true">{parts[name]}</div>'
