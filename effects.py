"""Atmospheric dashboard effects and accessible survival cards (CSS only)."""

PHRASES = ["Predicting tomorrow's weather", "What to wear and eat today", "Stay safe in any weather"]

FLIP_CARDS = [
    ("🥵", "Heatstroke", "Confusion, fainting or very hot skin: call for help, move to shade and cool with water."),
    ("🥶", "Hypothermia", "Shivering, confusion or slurred speech: warm the person, remove wet clothes, get help."),
    ("⚡", "Lightning", "Go indoors. Never shelter under a tree. Stay out of open ground and water."),
    ("🌊", "Floods", "Do not walk or drive through flood water. Keep away from fallen wires."),
    ("🔥", "Gas heaters", "Never sleep with one burning in a closed room. Carbon monoxide can kill."),
    ("💧", "Hydration", "Drink water through the day. After heavy sweating, use ORS as the packet says."),
    ("🌫️", "Smog", "Stay indoors when air is bad. Outside, wear a well fitted N95. Trouble breathing: see a doctor."),
    ("🌪️", "Dust storm", "Get indoors and shut windows. If driving, pull off the road, park and switch off lights."),
    ("☀️", "Strong sun", "Seek shade around midday. Cover your head and skin, and use sunscreen."),
    ("🚗", "Fog driving", "Slow down, use low beam and fog lights, and keep a long gap. Delay the trip if you can."),
]

CSS = """
<style>
.flips {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,225px),1fr));gap:12px;margin:12px 0 18px;}
.flip {perspective:900px;min-height:180px;outline:none;cursor:pointer;}
.inner {position:relative;width:100%;height:100%;min-height:180px;transform-style:preserve-3d;transition:transform .5s ease;}
.flip:hover .inner,.flip:focus .inner {transform:rotateY(180deg);}
.front,.back {position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:16px;text-align:center;border-radius:14px;backface-visibility:hidden;-webkit-backface-visibility:hidden;}
.front {background:var(--at-panel);color:var(--at-text);border:1px solid var(--at-line);font-size:1rem;font-weight:700;}
.front em {font-size:2.3rem;font-style:normal;margin-bottom:8px;}
.back {background:linear-gradient(145deg,#10243A,#16576C);color:#F8FAFC;transform:rotateY(180deg);font-size:.86rem;font-weight:550;border:1px solid #38BDF866;}
.flip:focus-visible {outline:2px solid var(--at-blue);outline-offset:3px;border-radius:14px;}
@media(prefers-reduced-motion:reduce){.inner{transition:none;}}
@media(hover:none),(max-width:500px){.flip,.inner{height:auto;min-height:0;transform:none!important}.front,.back{position:static;backface-visibility:visible;transform:none;border-radius:0;padding:12px}.front{border-radius:14px 14px 0 0}.back{border-radius:0 0 14px 14px;min-height:75px}}
</style>
"""


def particles():
    return ""


def typing():
    return ""


def flip_cards():
    return '<div class="flips">' + "".join(
        f'<div class="flip" tabindex="0"><div class="inner">'
        f'<div class="front"><em>{icon}</em>{title}</div><div class="back">{text}</div></div></div>'
        for icon, title, text in FLIP_CARDS) + "</div>"
