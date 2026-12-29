"""Medical emergency numbers by country.

Source: https://en.wikipedia.org/wiki/List_of_emergency_telephone_numbers
"""
import pytz

NUMBERS = {
    "PK": "1122 (or 115)", "IN": "108 (or 112)", "AF": "112", "IR": "115", "NP": "102", "LK": "110",
    "CN": "120", "JP": "119", "KR": "119", "MY": "999", "ID": "119", "RU": "103 (or 112)",
    "SA": "997", "AE": "998", "QA": "112", "OM": "112", "KW": "112", "TR": "112", "EG": "123",
    "US": "911", "CA": "911", "GB": "999 (or 112)", "AU": "000", "NZ": "111", "BR": "192", "ZA": "10177",
}
for code in "AT BE BG CY CZ DE DK EE ES FI FR GR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split():
    NUMBERS[code] = "112"


def country_from_timezone(timezone):
    """Used for 'My location', where only coordinates are known."""
    for code, zones in pytz.country_timezones.items():
        if timezone in zones:
            return code
    return None


def message(country_code):
    number = NUMBERS.get((country_code or "").upper())
    if number:
        return f"Medical emergency: call **{number}**."
    return "Medical emergency: call your local emergency number. From many mobile phones, **112** also works."
