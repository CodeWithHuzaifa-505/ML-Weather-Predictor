"""Simple rule-based suggestions for the weather. General guidance, not medical advice.

Heat and cold safety points follow public advice from WHO and CDC (links shown in the app).
"""

GROUPS = ["Child", "Older adult", "Heart, BP or kidney condition", "Asthma or breathing problem", "Diabetes"]


def suggestions(high, low, rain, humidity, wind, groups=()):
    """high/low in °C, rain as probability 0-1, humidity %, wind km/h."""
    tips = {name: [] for name in ("👕 Wear", "🍲 Eat", "🥤 Drink", "❤️ Health", "🛟 Stay safe")}
    wear, eat, drink, health, safe = tips.values()
    warnings = []

    if high >= 35:
        wear += ["Light, loose, light-coloured cotton clothes.", "A cap or scarf, sunglasses and sunscreen outdoors."]
        eat += ["Light meals with water-rich foods such as cucumber, watermelon and yogurt.",
                "Avoid food that has been left out in the heat."]
        drink += ["Drink water regularly, before you feel very thirsty.",
                  "Lassi (not too salty or sweet) or lemon water are good choices. ORS helps after heavy sweating: "
                  "follow the packet instructions."]
        health += ["Rest in the shade or a cool room. Take a cool shower or use a wet cloth."]
        safe += ["Avoid hard work outdoors in the hottest hours (about 11 am to 4 pm).",
                 "Never leave children or animals in a parked car."]
        warnings.append("Heatstroke signs: confusion, fainting, very hot skin or fits. This is an emergency. "
                        "Call for help, move the person to shade and cool them with water. "
                        "Do not give aspirin or paracetamol.")
    elif high >= 27:
        wear += ["Light cotton clothes."]
        eat += ["Fresh fruit, vegetables and normal light meals."]
        drink += ["Keep a water bottle with you."]
        safe += ["Use shade and sunscreen if you are out for long."]
    elif high >= 18:
        wear += ["Comfortable clothes. Carry a light layer for the evening."]
        eat += ["A normal balanced diet with seasonal fruit and vegetables."]
        drink += ["Water through the day."]

    if low <= 12 or high < 18:
        wear += ["Warm layers. Cover your head, hands and feet when it is coldest."]
        eat += ["Warm, filling food such as soup, daal, eggs and seasonal vegetables.",
                "A handful of nuts or dried fruit if you have no allergy."]
        drink += ["Warm drinks such as soup, milk or tea. Keep drinking water too."]
        health += ["Change out of wet clothes quickly. Keep moving, but avoid getting sweaty in the cold."]
        safe += ["Never sleep with a gas heater or coal fire burning in a closed room: carbon monoxide can kill."]
        if low <= 5:
            warnings.append("Hypothermia signs: strong shivering, confusion, slurred speech, clumsy hands or "
                            "unusual sleepiness. Warm the person, remove wet clothes and get medical help.")

    if rain >= 0.35:
        wear += ["Take an umbrella or raincoat and shoes that do not slip."]
        eat += ["Prefer freshly cooked food and wash fruit and vegetables well."]
        drink += ["Use boiled or filtered water, especially after heavy rain."]
        health += ["Do not let water stand around the house: mosquitoes breed in it."]
        safe += ["Stay away from flooded roads, fallen wires and electric poles.",
                 "During lightning, go indoors. Do not shelter under a tree."]

    if humidity >= 75 and high >= 27:
        health += ["High humidity makes heat feel stronger, so take more breaks."]
    if wind >= 30:
        safe += ["Strong wind: stay away from weak walls, signboards and large trees. Protect your eyes from dust."]

    extreme = high >= 35 or low <= 8
    if "Child" in groups:
        health += ["Child: check often, offer drinks often and dress them for the temperature."]
    if "Older adult" in groups:
        health += ["Older adult: someone should check on them, as they may not notice heat or cold quickly."]
    if "Heart, BP or kidney condition" in groups:
        health += ["Heart, BP or kidney condition: ask your doctor how much fluid and salt are right for you. "
                   "Do not change medicines on your own."]
    if "Asthma or breathing problem" in groups:
        health += ["Breathing problem: keep your prescribed inhaler with you. On cold, dusty or smoggy days, "
                   "cover your nose and mouth and limit time outside."]
    if "Diabetes" in groups:
        health += ["Diabetes: check sugar as your doctor advised, choose unsweetened drinks and "
                   "look after your feet."]
    if groups and extreme:
        warnings.append("The weather is extreme and you selected a higher-risk group. Take extra care.")

    if not safe:
        safe.append("No special weather danger expected. Enjoy your day.")
    if not health:
        health.append("Good weather for a walk or light exercise.")
    return tips, warnings
