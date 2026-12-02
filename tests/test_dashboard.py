import unittest

import pandas as pd

from taxi_dashboard import kennzahlen as kz
from taxi_dashboard.dashboard import euro, html_erzeugen
from taxi_dashboard.einlesen import bereinigen, euro_zu_zahl


def roh(*fahrten):
    """Baut eine Tabelle im HALE-Format: (beginn, ende, zahlungsart, betrag)."""
    return pd.DataFrame(
        [{"Beginn": b, "Ende": e, "Typ": "EinsteigerTour", "Fahrzeug": "101", "Fahrer": "A",
          "Zahlungsart": z, "Betrag": betrag, "USt.-Satz": "7,00 %", "Kommentar": ""}
         for b, e, z, betrag in fahrten]
    )


BEISPIEL = roh(
    ("05.10.2026 08:00", "05.10.2026 08:20", "Kreditkarte", "40,00 €"),  # Montag
    ("05.10.2026 19:10", "05.10.2026 19:30", "Bar", "20,00 €"),
    ("08.10.2026 19:45", "08.10.2026 20:25", "Kreditkarte", "1 040,00 €"),  # Donnerstag
)


class EinlesenTests(unittest.TestCase):
    def test_euro_zu_zahl(self):
        self.assertEqual(euro_zu_zahl("3 067,70 €"), 3067.7)
        self.assertEqual(euro_zu_zahl("8,40 €"), 8.4)
        self.assertEqual(euro_zu_zahl("7,00 %"), 7.0)
        self.assertEqual(euro_zu_zahl("1.234,50"), 1234.5)

    def test_bereinigen_berechnet_hilfsspalten(self):
        df = bereinigen(BEISPIEL)
        self.assertEqual(list(df["dauer_min"]), [20, 20, 40])
        self.assertEqual(list(df["wochentag"]), [0, 0, 3])
        self.assertEqual(list(df["stunde"]), [8, 19, 19])

    def test_doppelte_fahrten_werden_entfernt(self):
        doppelt = pd.concat([BEISPIEL, BEISPIEL.iloc[[0]]], ignore_index=True)
        self.assertEqual(len(bereinigen(doppelt)), 3)

    def test_fehlende_spalte(self):
        with self.assertRaises(ValueError):
            bereinigen(BEISPIEL.drop(columns=["Betrag"]))


class KennzahlenTests(unittest.TestCase):
    def setUp(self):
        self.df = bereinigen(BEISPIEL)

    def test_kennzahlen(self):
        k = kz.kennzahlen(self.df)
        self.assertEqual(k.umsatz, 1100.0)
        self.assertEqual(k.fahrten, 3)
        self.assertEqual(k.arbeitstage, 2)
        self.assertEqual(k.umsatz_pro_tag, 550.0)
        self.assertEqual(k.euro_pro_fahrminute, 13.75)  # 1100 € / 80 min
        self.assertEqual(k.anteil_karte, 98.2)  # 1080 / 1100

    def test_tage_ohne_fahrt_sind_enthalten(self):
        tage = kz.umsatz_pro_tag(self.df)
        self.assertEqual(len(tage), 4)  # 5.10. bis 8.10.
        self.assertEqual(list(tage["umsatz"]), [60, 0, 0, 1040])

    def test_wochentag_durchschnitt(self):
        wt = kz.nach_wochentag(self.df).set_index("wochentag")
        self.assertEqual(wt.loc["Mo", "umsatz_je_tag"], 60)
        self.assertEqual(wt.loc["Di", "umsatz_je_tag"], 0)

    def test_heatmap_form(self):
        hm = kz.heatmap(self.df)
        self.assertEqual(hm.shape, (7, 24))
        self.assertEqual(hm.loc["Do", 19], 1040)


class DashboardTests(unittest.TestCase):
    def test_euro_format(self):
        self.assertEqual(euro(4668.9), "4.668,90 €")

    def test_html_enthaelt_kennzahlen(self):
        html = html_erzeugen(bereinigen(BEISPIEL), "Test")
        self.assertIn("1.100,00 €", html)
        self.assertIn("Wann lohnt sich das Fahren?", html)


if __name__ == "__main__":
    unittest.main()
