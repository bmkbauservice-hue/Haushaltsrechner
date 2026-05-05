import re

def categorize(text):
    text = text.lower()

    categories = {
        "Lebensmittel": [
            "aldi", "lidl", "rewe", "edeka", "netto", "penny",
            "milch", "brot", "käse", "fleisch"
        ],
        "Versicherung": [
            "versicherung", "allianz", "axa", "huk", "beitrag"
        ],
        "Tabak": [
            "zigaretten", "tabak", "marlboro", "camel"
        ],
        "Miete": [
            "miete", "warmmiete", "kaltmiete", "vermieter"
        ],
        "Strom": [
            "strom", "energie", "vattenfall", "eon", "e.on"
        ],
        "Internet": [
            "internet", "dsl", "vodafone", "telekom", "1&1"
        ],
        "Einnahmen": [
            "vinted", "ebay", "verkauf", "gutschrift"
        ],
        "Urlaub": [
            "hotel", "flug", "reise", "booking", "airbnb"
        ]
    }

    scores = {}

    for category, keywords in categories.items():
        score = 0
        for word in keywords:
            if word in text:
                score += 1
        scores[category] = score

    best_category = max(scores, key=scores.get)

    if scores[best_category] == 0:
        return "Sonstiges"

    return best_category


def extract_amount(text):
    text = text.lower()

    # 🔥 Versuch: gezielt SUMME / TOTAL finden
    keywords = ["summe", "total", "gesamt"]

    for line in text.split("\n"):
        for k in keywords:
            if k in line:
                match = re.search(r"\d+[.,]\d{2}", line)
                if match:
                    return float(match.group().replace(",", "."))

    # fallback: größte Zahl
    matches = re.findall(r"\d+[.,]\d{2}", text)

    if not matches:
        return 0.0

    amounts = [float(m.replace(",", ".")) for m in matches]
    return max(amounts)