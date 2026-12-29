"""Animations: moving particles, typing text and flip cards (CSS only)."""

PHRASES = ["Predicting tomorrow's weather", "What to wear and eat today", "Stay safe in any weather"]

FLIP_CARDS = [
    ("🥵", "Heatstroke", "Confusion, fainting or very hot skin: call for help, move to shade and cool with water."),
    ("🥶", "Hypothermia", "Shivering, confusion or slurred speech: warm the person, remove wet clothes, get help."),
    ("⚡", "Lightning", "Go indoors. Never shelter under a tree. Stay out of open ground and water."),
    ("🌊", "Floods", "Do not walk or drive through flood water. Keep away from fallen wires."),
    ("🔥", "Gas heaters", "Never sleep with one burning in a closed room. Carbon monoxide can kill."),
    ("💧", "Hydration", "Drink water through the day. After heavy sweating, use ORS as the packet says."),
]

CSS = """
<style>
.particles {position: fixed; inset: 0; pointer-events: none; overflow: hidden; z-index: 0;}
.particles i {position: absolute; bottom: -12px; border-radius: 50%; opacity: .45; animation: drift linear infinite;}
@keyframes drift {to {transform: translate(60px,-110vh)}}
.typing {position: relative; height: 1.8rem; margin-bottom: 1rem; font-family: monospace; font-size: .95rem;}
.typing span {position: absolute; left: 50%; transform: translateX(-50%); width: 0; overflow: hidden;
              white-space: nowrap; color: #5BC8F5; border-right: 2px solid #FFD23F; opacity: 0;
              animation: type 12s infinite;}
.card:hover {transform: perspective(700px) rotateX(8deg) rotateY(-8deg) translateY(-6px) scale(1.03) !important;
             box-shadow: 0 18px 35px rgba(0,0,0,.4);}
.hero {transition: transform .35s;}
.hero:hover {transform: perspective(1200px) rotateX(3deg) scale(1.01);}
.flips {display: grid; grid-template-columns: repeat(auto-fit,minmax(200px,1fr)); gap: 14px; margin: 8px 0 18px;}
.flip {perspective: 900px; height: 170px; outline: none; cursor: pointer;}
.inner {position: relative; width: 100%; height: 100%; transform-style: preserve-3d; transition: transform .7s;}
.flip:hover .inner,.flip:focus .inner {transform: rotateY(180deg);}
.front,.back {position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: center;
              align-items: center; padding: 14px; text-align: center; border-radius: 18px;
              backface-visibility: hidden; -webkit-backface-visibility: hidden;}
.front {background: linear-gradient(135deg,#12408A,#1580C4); border: 2px solid #5BC8F5;
        font-size: 1.15rem; font-weight: 700;}
.front em {font-size: 2.8rem; font-style: normal;}
.back {background: linear-gradient(135deg,#FF8C1A,#FFD23F); color: #08173A; transform: rotateY(180deg);
       font-size: .9rem; font-weight: 600;}
@media (prefers-reduced-motion: reduce) {
  .particles {display: none;} .typing span:first-child {opacity: 1; width: auto; border: 0;}
  .inner {transition: none;}
}
</style>
"""


def particles():
    colours = ["#FFD23F", "#FF8C1A", "#5BC8F5"]
    dots = "".join(
        f'<i style="left:{(i * 29) % 100}%;width:{3 + i % 5}px;height:{3 + i % 5}px;background:{colours[i % 3]};'
        f'animation-duration:{12 + i % 11}s;animation-delay:-{(i * 7) % 20}s"></i>'
        for i in range(45))
    return f'<div class="particles">{dots}</div>'


def typing():
    # one keyframe set per phrase, so each types exactly its own length
    frames, spans = "", ""
    for i, text in enumerate(PHRASES):
        n = len(text)
        start = i * 100 / len(PHRASES)
        frames += (f"@keyframes type{i} {{0%,{start:.1f}% {{width:0;opacity:0;animation-timing-function:steps({n})}}"
                   f"{start + .1:.1f}% {{width:0;opacity:1;animation-timing-function:steps({n})}}"
                   f"{start + 15:.1f}%,{start + 30:.1f}% {{width:{n}ch;opacity:1}}"
                   f"{start + 33:.1f}%,100% {{width:0;opacity:0}}}}")
        spans += f'<span style="animation-name:type{i}">{text}</span>'
    return f'<style>{frames}</style><div class="typing">{spans}</div>'


def flip_cards():
    return '<div class="flips">' + "".join(
        f'<div class="flip" tabindex="0"><div class="inner">'
        f'<div class="front"><em>{icon}</em>{title}</div><div class="back">{text}</div></div></div>'
        for icon, title, text in FLIP_CARDS) + "</div>"
