"""Startpunkt.

Aufruf:
    python -m taxi_dashboard.main daten/oktober.csv daten/november.pdf   # echte HALE-Exporte
    python -m taxi_dashboard.main --demo                                  # erfundene Beispieldaten
"""

import argparse
import webbrowser
from pathlib import Path

from .dashboard import euro, html_erzeugen
from .einlesen import dateien_lesen
from .kennzahlen import kennzahlen

PROJEKT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Taxi-Dashboard aus HALE-Zahlungsübersichten erzeugen")
    parser.add_argument("dateien", nargs="*", type=Path, help="CSV- oder PDF-Dateien aus dem HALE Datencenter")
    parser.add_argument("--demo", action="store_true", help="erfundene Beispieldaten verwenden")
    parser.add_argument("--titel", default="Taxi-Dashboard")
    parser.add_argument("--nicht-oeffnen", action="store_true")
    args = parser.parse_args()

    if args.demo:
        dateien = [PROJEKT / "beispiele" / "demo_fahrten.csv"]
        titel = f"{args.titel} (Demo-Daten)"
    elif args.dateien:
        dateien, titel = args.dateien, args.titel
    else:
        parser.error("Bitte Dateien angeben oder --demo verwenden.")

    df = dateien_lesen(dateien)
    k = kennzahlen(df)

    ordner = PROJEKT / "ausgabe"
    ordner.mkdir(exist_ok=True)
    name = f"dashboard_{df['datum'].min():%Y-%m-%d}_bis_{df['datum'].max():%Y-%m-%d}{'_demo' if args.demo else ''}.html"
    ziel = ordner / name
    ziel.write_text(html_erzeugen(df, titel), encoding="utf-8")

    print(f"{k.fahrten} Fahrten · Umsatz {euro(k.umsatz)} · Ø {euro(k.umsatz_pro_fahrt)} pro Fahrt")
    print(f"Dashboard gespeichert: {ziel.relative_to(PROJEKT)}")
    if not args.nicht_oeffnen:
        webbrowser.open(ziel.as_uri())


if __name__ == "__main__":
    main()
