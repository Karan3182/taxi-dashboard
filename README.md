# Taxi-Dashboard

Python-Tool für unser Taxi-Familienunternehmen: Es liest die Zahlungsübersichten aus dem **HALE Datencenter** (Taxameter-Daten als CSV oder PDF) ein und erstellt daraus ein interaktives Dashboard mit Umsatz, Fahrten, Wochentagen und Uhrzeiten.

**Warum:** Die Zahlen kamen bisher als lange Tabelle. Jetzt sehe ich auf einen Blick, an welchen Tagen und zu welchen Uhrzeiten sich das Fahren am meisten lohnt, wie hoch der Umsatz pro Fahrminute ist und wie sich Bar- und Kartenzahlungen verteilen. Die Tabellen am Ende helfen bei der Buchhaltung.

![Dashboard mit Demo-Daten](docs/vorschau.png)

*Alle Zahlen im Bild und in `beispiele/` sind erfunden. Echte Geschäftsdaten sind nicht im Repository.*

## Was das Dashboard zeigt

- **Kennzahlen:** Umsatz, Fahrten, Ø Umsatz pro Arbeitstag und pro Fahrt, Umsatz pro Fahrminute, Anteil Kartenzahlung
- **Umsatz pro Tag** im gesamten Zeitraum, Tage ohne Fahrt inklusive
- **Umsatz nach Wochentag**, als Durchschnitt pro Kalendertag (damit ein Monat mit fünf Donnerstagen nicht verzerrt)
- **Umsatz nach Uhrzeit**
- **Heatmap Wochentag × Uhrzeit:** Wann lohnt sich das Fahren?
- **Zahlungsarten** und **Umsatz nach Steuersatz** (7 % / 19 %) als Tabelle für die Buchhaltung

Alle Diagramme sind interaktiv: Beim Überfahren mit der Maus erscheinen die genauen Werte.

## Aufbau

```
taxi_dashboard/
├── einlesen.py     HALE-Export (CSV oder PDF) einlesen, deutsche Zahlen umwandeln, Duplikate entfernen
├── kennzahlen.py   Kennzahlen und Auswertungen mit pandas
├── dashboard.py    Diagramme mit Plotly, Ausgabe als eine HTML-Datei
├── demo_daten.py   erfundene Fahrten im HALE-Format erzeugen
└── main.py         Startpunkt
```

## Technik

Python 3 · pandas · Plotly · pdfplumber (PDF-Tabellen auslesen) · HTML/CSS · unittest

## Installation

```bash
git clone https://github.com/Karan3182/taxi-dashboard.git
cd taxi-dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Benutzung

Mit Demo-Daten:

```bash
python -m taxi_dashboard.main --demo
```

Mit echten HALE-Exporten (eine oder mehrere Dateien, CSV oder PDF; am besten im Ordner `daten/`, der nicht hochgeladen wird):

```bash
python -m taxi_dashboard.main daten/oktober.pdf daten/november.csv --titel "Taxi Q4"
```

Das Dashboard landet im Ordner `ausgabe/` und öffnet sich im Browser.

## Tests

```bash
python -m unittest discover -s tests -t .
```

## Status

In Entwicklung. Geplant: Kilometer aus dem HALE-Fahrtenbericht (Umsatz pro km, Leerfahrten), Vergleich mit dem Vormonat, Kosten (Kraftstoff, Werkstatt) für eine Gewinnübersicht.
