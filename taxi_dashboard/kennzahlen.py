"""Kennzahlen und Auswertungen. Reine Rechenlogik mit pandas, ohne Darstellung."""

from dataclasses import dataclass

import pandas as pd

WOCHENTAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


@dataclass
class Kennzahlen:
    umsatz: float
    fahrten: int
    arbeitstage: int
    umsatz_pro_fahrt: float
    umsatz_pro_tag: float
    dauer_pro_fahrt: float  # Minuten
    euro_pro_fahrminute: float
    anteil_karte: float  # Prozent


def kennzahlen(df: pd.DataFrame) -> Kennzahlen:
    umsatz = df["betrag"].sum()
    fahrten = len(df)
    tage = df["datum"].nunique()
    minuten = df["dauer_min"].sum()
    karte = df.loc[df["zahlungsart"].str.lower().str.contains("karte"), "betrag"].sum()
    return Kennzahlen(
        umsatz=round(umsatz, 2),
        fahrten=fahrten,
        arbeitstage=tage,
        umsatz_pro_fahrt=round(umsatz / fahrten, 2) if fahrten else 0.0,
        umsatz_pro_tag=round(umsatz / tage, 2) if tage else 0.0,
        dauer_pro_fahrt=round(minuten / fahrten, 1) if fahrten else 0.0,
        euro_pro_fahrminute=round(umsatz / minuten, 2) if minuten else 0.0,
        anteil_karte=round(karte / umsatz * 100, 1) if umsatz else 0.0,
    )


def umsatz_pro_tag(df: pd.DataFrame) -> pd.DataFrame:
    """Jeder Kalendertag im Zeitraum, auch Tage ohne Fahrt (Umsatz 0)."""
    tage = pd.date_range(df["datum"].min(), df["datum"].max(), freq="D")
    s = df.groupby("datum")["betrag"].agg(["sum", "count"]).reindex(tage, fill_value=0)
    return s.rename(columns={"sum": "umsatz", "count": "fahrten"}).rename_axis("datum").reset_index()


def nach_wochentag(df: pd.DataFrame) -> pd.DataFrame:
    """Durchschnittlicher Umsatz je Wochentag, bezogen auf die Anzahl dieser Wochentage im Zeitraum."""
    kalender = pd.Series(pd.date_range(df["datum"].min(), df["datum"].max(), freq="D"))
    anzahl_tage = kalender.dt.dayofweek.value_counts().reindex(range(7), fill_value=0)
    summe = df.groupby("wochentag")["betrag"].sum().reindex(range(7), fill_value=0)
    fahrten = df.groupby("wochentag").size().reindex(range(7), fill_value=0)
    return pd.DataFrame(
        {
            "wochentag": WOCHENTAGE,
            "umsatz": summe.values.round(2),
            "fahrten": fahrten.values,
            "umsatz_je_tag": (summe / anzahl_tage.where(anzahl_tage > 0)).fillna(0).values.round(2),
        }
    )


def nach_stunde(df: pd.DataFrame) -> pd.DataFrame:
    s = df.groupby("stunde")["betrag"].agg(["sum", "count"]).reindex(range(24), fill_value=0)
    return s.rename(columns={"sum": "umsatz", "count": "fahrten"}).rename_axis("stunde").reset_index()


def heatmap(df: pd.DataFrame) -> pd.DataFrame:
    """Umsatz je Wochentag (Zeilen) und Stunde (Spalten)."""
    tabelle = df.pivot_table(index="wochentag", columns="stunde", values="betrag", aggfunc="sum", fill_value=0)
    tabelle = tabelle.reindex(index=range(7), columns=range(24), fill_value=0)
    tabelle.index = WOCHENTAGE
    return tabelle


def nach_zahlungsart(df: pd.DataFrame) -> pd.DataFrame:
    s = df.groupby("zahlungsart")["betrag"].agg(["sum", "count"]).sort_values("sum", ascending=False)
    s = s.rename(columns={"sum": "umsatz", "count": "fahrten"}).reset_index()
    s["anteil"] = (s["umsatz"] / s["umsatz"].sum() * 100).round(1)
    return s


def nach_steuersatz(df: pd.DataFrame) -> pd.DataFrame:
    """Umsatz je Steuersatz (Taxi: 7 % im Nahverkehr bis 50 km, sonst 19 %)."""
    s = df.groupby("ust_satz")["betrag"].sum().round(2)
    return s.rename("umsatz").reset_index()
