"""Erzeugt erfundene Fahrten im Format der HALE-Zahlungsübersicht.

So lässt sich das Dashboard zeigen und auf GitHub veröffentlichen, ohne echte Geschäftsdaten.
"""

import random
from datetime import date, datetime, timedelta
from pathlib import Path

# Nachfrage je Stunde (0-23) und Wochentag (Mo-So), grob am Taxialltag orientiert
STUNDEN_GEWICHT = [1, 1, 0, 0, 0, 1, 2, 4, 6, 6, 5, 4, 3, 3, 4, 6, 6, 5, 7, 8, 7, 6, 4, 2]
WOCHENTAG_FAHRTEN = [3.5, 3.5, 4.0, 5.5, 4.5, 4.5, 3.0]
ZAHLUNGSARTEN = [("Kreditkarte", 0.62), ("Bar", 0.35), ("Gutschein", 0.02), ("Stammkunde", 0.01)]


def fahrten_erzeugen(start: date, tage: int, seed: int = 42) -> list[dict]:
    rnd = random.Random(seed)
    fahrten = []
    for i in range(tage):
        tag = start + timedelta(days=i)
        if rnd.random() < 0.15:  # freie Tage
            continue
        anzahl = max(0, round(rnd.gauss(WOCHENTAG_FAHRTEN[tag.weekday()], 1.5)))
        stunden = sorted(rnd.choices(range(24), weights=STUNDEN_GEWICHT, k=anzahl))
        for stunde in stunden:
            beginn = datetime(tag.year, tag.month, tag.day, stunde, rnd.randrange(60))
            betrag = round(min(max(rnd.lognormvariate(3.7, 0.5), 8.4), 260), 1)
            dauer = max(4, round(betrag / rnd.uniform(2.1, 2.8)))
            zahlung = rnd.choices([z for z, _ in ZAHLUNGSARTEN], weights=[g for _, g in ZAHLUNGSARTEN])[0]
            fahrten.append({
                "Beginn": beginn.strftime("%d.%m.%Y %H:%M"),
                "Ende": (beginn + timedelta(minutes=dauer)).strftime("%d.%m.%Y %H:%M"),
                "Typ": "EinsteigerTour",
                "Fahrzeug": "101",
                "Fahrer": "Fahrer A",
                "Zahlungsart": zahlung,
                "Betrag": f"{betrag:.2f}".replace(".", ",") + " €",
                "USt.-Satz": "19,00 %" if betrag > 150 else "7,00 %",  # Fernfahrt über 50 km
                "Kommentar": "",
            })
    return fahrten


def csv_schreiben(pfad: Path, fahrten: list[dict]) -> None:
    import csv

    with open(pfad, "w", newline="", encoding="utf-8") as datei:
        schreiber = csv.DictWriter(datei, fieldnames=list(fahrten[0]), delimiter=";")
        schreiber.writeheader()
        schreiber.writerows(fahrten)


if __name__ == "__main__":
    ziel = Path(__file__).resolve().parent.parent / "beispiele" / "demo_fahrten.csv"
    ziel.parent.mkdir(exist_ok=True)
    daten = fahrten_erzeugen(date(2026, 9, 1), 61)
    csv_schreiben(ziel, daten)
    print(f"{len(daten)} Fahrten -> {ziel}")
