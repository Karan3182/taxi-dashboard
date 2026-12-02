"""Liest Zahlungsübersichten aus dem HALE Datencenter (CSV oder PDF) in eine Tabelle.

Erwartete Spalten (wie im HALE-Export):
Beginn | Ende | Typ | Fahrzeug | Fahrer | Zahlungsart | Betrag | USt.-Satz | Kommentar
"""

from pathlib import Path

import pandas as pd

SPALTEN = ["Beginn", "Ende", "Typ", "Fahrzeug", "Fahrer", "Zahlungsart", "Betrag", "USt.-Satz", "Kommentar"]


def euro_zu_zahl(wert) -> float:
    """'3 067,70 €' -> 3067.7 (deutsches Zahlenformat, Tausender-Leerzeichen, Eurozeichen)."""
    if pd.isna(wert) or str(wert).strip() == "":
        return float("nan")
    text = str(wert).replace("€", "").replace("%", "").replace(" ", "").replace(" ", "")
    if "," in text:
        text = text.replace(".", "").replace(",", ".")
    return float(text)


def _pdf_lesen(pfad: Path) -> pd.DataFrame:
    import pdfplumber

    zeilen = []
    with pdfplumber.open(pfad) as pdf:
        for seite in pdf.pages:
            for tabelle in seite.extract_tables():
                if not tabelle or tabelle[0][:2] != ["Beginn", "Ende"]:
                    continue  # z. B. die Summentabelle am Ende überspringen
                zeilen.extend(tabelle[1:])
    return pd.DataFrame(zeilen, columns=SPALTEN)


def _csv_lesen(pfad: Path) -> pd.DataFrame:
    # sep=None erkennt Semikolon oder Komma automatisch; HALE-Exporte sind oft Latin-1 kodiert
    for kodierung in ("utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(pfad, sep=None, engine="python", dtype=str, encoding=kodierung)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Kodierung von {pfad.name} nicht erkannt")


def bereinigen(roh: pd.DataFrame) -> pd.DataFrame:
    """Typen setzen und Hilfsspalten für die Auswertung ergänzen."""
    roh = roh.rename(columns=lambda s: s.strip())
    fehlend = {"Beginn", "Ende", "Zahlungsart", "Betrag"} - set(roh.columns)
    if fehlend:
        raise ValueError(f"Spalten fehlen: {', '.join(sorted(fehlend))}")

    df = pd.DataFrame()
    df["beginn"] = pd.to_datetime(roh["Beginn"].str.strip(), format="%d.%m.%Y %H:%M")
    df["ende"] = pd.to_datetime(roh["Ende"].str.strip(), format="%d.%m.%Y %H:%M")
    df["typ"] = roh.get("Typ", "").fillna("").str.strip()
    df["fahrzeug"] = roh.get("Fahrzeug", "").fillna("").astype(str).str.strip()
    df["fahrer"] = roh.get("Fahrer", "").fillna("").str.strip()
    df["zahlungsart"] = roh["Zahlungsart"].fillna("").str.strip()
    df["betrag"] = roh["Betrag"].map(euro_zu_zahl)
    df["ust_satz"] = roh["USt.-Satz"].map(euro_zu_zahl) if "USt.-Satz" in roh else float("nan")

    # abgeleitete Spalten
    df["dauer_min"] = (df["ende"] - df["beginn"]).dt.total_seconds() / 60
    df["datum"] = df["beginn"].dt.normalize()
    df["wochentag"] = df["beginn"].dt.dayofweek  # 0 = Montag
    df["stunde"] = df["beginn"].dt.hour

    df = df.dropna(subset=["betrag"])
    df = df.drop_duplicates(subset=["beginn", "fahrzeug", "betrag"])  # doppelt exportierte Fahrten
    return df.sort_values("beginn").reset_index(drop=True)


def dateien_lesen(pfade: list[Path]) -> pd.DataFrame:
    teile = []
    for pfad in pfade:
        roh = _pdf_lesen(pfad) if pfad.suffix.lower() == ".pdf" else _csv_lesen(pfad)
        teile.append(roh)
    return bereinigen(pd.concat(teile, ignore_index=True))
