"""Erzeugt das Dashboard als eigenständige HTML-Datei mit interaktiven Diagrammen (Plotly)."""

from html import escape

import pandas as pd
import plotly.graph_objects as go

from . import kennzahlen as kz

PRIMAER = "#0f7c7c"  # Petrol für alle Balken (eine Datenreihe je Diagramm)
DUNKEL = "#0b3954"
TEXT = "#1b2a38"
RASTER = "#e6ecef"
SKALA = [[0, "#f1f7f7"], [0.35, "#9fd1cf"], [0.7, "#2a8f8c"], [1, DUNKEL]]  # eine Farbe, hell -> dunkel

CSS = """
body{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;margin:0;background:#f4f7f9;color:#1b2a38}
header{background:#0b3954;color:#fff;padding:22px 32px}
header h1{margin:0 0 4px;font-size:22px} header p{margin:0;opacity:.8}
main{max-width:1100px;margin:0 auto;padding:24px 32px}
.kacheln{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:20px}
.kachel{background:#fff;border-radius:8px;padding:14px 16px;border-top:4px solid #0f7c7c}
.kachel .wert{font-size:26px;font-weight:600} .kachel .name{font-size:13px;color:#5b6b78}
.kachel .klein{font-size:13px;color:#5b6b78;margin-top:2px}
.karte{background:#fff;border-radius:8px;padding:16px 18px 6px;margin-bottom:16px}
.karte h2{font-size:16px;margin:0 0 2px;color:#0b3954} .karte p{font-size:13px;color:#5b6b78;margin:0}
.zwei{display:grid;grid-template-columns:1fr 1fr;gap:16px}
table{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 12px}
th{background:#e3eef2;text-align:left;padding:7px 10px} td{padding:6px 10px;border-top:1px solid #edf1f3}
td.z,th.z{text-align:right}
footer{font-size:12px;color:#8696a2;text-align:center;padding:20px}
"""


def euro(x: float, nachkomma: int = 2) -> str:
    text = f"{x:,.{nachkomma}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{text} €"


def zahl(x: float, nachkomma: int = 1) -> str:
    return f"{x:,.{nachkomma}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _layout(fig: go.Figure, hoehe: int = 300) -> go.Figure:
    fig.update_layout(
        height=hoehe,
        margin=dict(l=48, r=12, t=12, b=36),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif", size=12, color=TEXT),
        separators=",.",
        showlegend=False,
        bargap=0.25,
        barcornerradius=4,
        hoverlabel=dict(bgcolor="white", font_color=TEXT, bordercolor=RASTER),
    )
    fig.update_xaxes(showgrid=False, linecolor=RASTER, ticks="")
    fig.update_yaxes(gridcolor=RASTER, zeroline=False, ticksuffix=" €", tickformat=",.0f")
    return fig


def _diagramm(fig: go.Figure, titel: str, untertitel: str, erstes: bool = False) -> str:
    html = fig.to_html(full_html=False, include_plotlyjs="inline" if erstes else False,
                       config={"displayModeBar": False, "locale": "de"})
    return f'<div class="karte"><h2>{escape(titel)}</h2><p>{escape(untertitel)}</p>{html}</div>'


def html_erzeugen(df: pd.DataFrame, titel: str = "Taxi-Dashboard") -> str:
    k = kz.kennzahlen(df)
    von, bis = df["datum"].min(), df["datum"].max()

    # 1) Umsatz pro Tag
    tage = kz.umsatz_pro_tag(df)
    f_tage = go.Figure(go.Bar(
        x=tage["datum"], y=tage["umsatz"], marker_color=PRIMAER, customdata=tage["fahrten"],
        hovertemplate="%{x|%a %d.%m.}<br>%{y:,.2f} €<br>%{customdata} Fahrten<extra></extra>",
    ))
    f_tage.update_xaxes(tickformat="%d.%m.")

    # 2) Wochentage (Durchschnitt je Kalendertag, damit Monate mit 5 Donnerstagen nicht verzerren)
    wt = kz.nach_wochentag(df)
    f_wt = go.Figure(go.Bar(
        x=wt["wochentag"], y=wt["umsatz_je_tag"], marker_color=PRIMAER, customdata=wt["fahrten"],
        hovertemplate="%{x}: Ø %{y:,.2f} € pro Tag<br>%{customdata} Fahrten gesamt<extra></extra>",
    ))

    # 3) Uhrzeit
    st = kz.nach_stunde(df)
    f_st = go.Figure(go.Bar(
        x=st["stunde"], y=st["umsatz"], marker_color=PRIMAER, customdata=st["fahrten"],
        hovertemplate="%{x}:00–%{x}:59 Uhr<br>%{y:,.2f} €<br>%{customdata} Fahrten<extra></extra>",
    ))
    f_st.update_xaxes(tickmode="array", tickvals=list(range(0, 24, 3)),
                      ticktext=[f"{h} Uhr" for h in range(0, 24, 3)])

    # 4) Heatmap Wochentag x Stunde
    hm = kz.heatmap(df)
    f_hm = go.Figure(go.Heatmap(
        z=hm.values, x=list(hm.columns), y=list(hm.index), colorscale=SKALA, xgap=2, ygap=2,
        hovertemplate="%{y}, %{x}:00 Uhr<br>%{z:,.2f} €<extra></extra>",
        colorbar=dict(title="Umsatz", ticksuffix=" €", tickformat=",.0f", thickness=10, outlinewidth=0),
    ))
    _layout(f_hm, 280)
    f_hm.update_yaxes(autorange="reversed", gridcolor="white", ticksuffix="")
    f_hm.update_xaxes(tickvals=list(range(0, 24, 3)), ticktext=[f"{h} Uhr" for h in range(0, 24, 3)])

    # 5) Zahlungsarten
    za = kz.nach_zahlungsart(df)
    f_za = go.Figure(go.Bar(
        x=za["umsatz"], y=za["zahlungsart"], orientation="h", marker_color=PRIMAER,
        text=[f"{zahl(a)} %" for a in za["anteil"]], textposition="outside", cliponaxis=False,
        customdata=za["fahrten"], hovertemplate="%{y}: %{x:,.2f} €<br>%{customdata} Fahrten<extra></extra>",
    ))

    for f in (f_tage, f_wt, f_st, f_za):
        _layout(f)
    f_za.update_yaxes(autorange="reversed", ticksuffix="", gridcolor="white")
    f_za.update_xaxes(ticksuffix=" €", tickformat=",.0f", showgrid=True, gridcolor=RASTER,
                      range=[0, za["umsatz"].max() * 1.18])
    f_za.update_layout(margin=dict(l=96, r=24, t=12, b=36))

    beste_stunde = int(st.loc[st["umsatz"].idxmax(), "stunde"])
    bester_tag = wt.loc[wt["umsatz_je_tag"].idxmax(), "wochentag"]

    ust = kz.nach_steuersatz(df)
    ust_zeilen = "".join(
        f"<tr><td>{zahl(r.ust_satz, 0)} %</td><td class='z'>{euro(r.umsatz)}</td></tr>" for r in ust.itertuples()
    )
    za_zeilen = "".join(
        f"<tr><td>{escape(r.zahlungsart)}</td><td class='z'>{r.fahrten}</td><td class='z'>{euro(r.umsatz)}</td>"
        f"<td class='z'>{zahl(r.anteil)} %</td></tr>" for r in za.itertuples()
    )

    teile = [
        f"<!DOCTYPE html><html lang='de'><head><meta charset='utf-8'><title>{escape(titel)}</title>",
        f"<style>{CSS}</style></head><body>",
        f"<header><h1>{escape(titel)}</h1><p>{von:%d.%m.%Y} – {bis:%d.%m.%Y} · {k.fahrten} Fahrten an "
        f"{k.arbeitstage} Arbeitstagen</p></header><main>",
        "<div class='kacheln'>",
        f"<div class='kachel'><div class='name'>Umsatz</div><div class='wert'>{euro(k.umsatz)}</div>"
        f"<div class='klein'>Ø {euro(k.umsatz_pro_tag)} pro Arbeitstag</div></div>",
        f"<div class='kachel'><div class='name'>Fahrten</div><div class='wert'>{k.fahrten}</div>"
        f"<div class='klein'>Ø {euro(k.umsatz_pro_fahrt)} pro Fahrt</div></div>",
        f"<div class='kachel'><div class='name'>Umsatz pro Fahrminute</div><div class='wert'>{euro(k.euro_pro_fahrminute)}</div>"
        f"<div class='klein'>Ø {zahl(k.dauer_pro_fahrt)} min pro Fahrt</div></div>",
        f"<div class='kachel'><div class='name'>Kartenzahlung</div><div class='wert'>{zahl(k.anteil_karte)} %</div>"
        f"<div class='klein'>vom Umsatz</div></div>",
        "</div>",
        _diagramm(f_tage, "Umsatz pro Tag", "Tage ohne Balken: keine Fahrt", erstes=True),
        "<div class='zwei'>",
        _diagramm(f_wt, "Umsatz nach Wochentag", f"Durchschnitt pro Kalendertag · stärkster Tag: {bester_tag}"),
        _diagramm(f_st, "Umsatz nach Uhrzeit", f"Summe nach Startzeit · stärkste Stunde: {beste_stunde}–{beste_stunde + 1} Uhr"),
        "</div>",
        _diagramm(f_hm, "Wann lohnt sich das Fahren?", "Umsatz nach Wochentag und Uhrzeit · je dunkler, desto mehr"),
        "<div class='zwei'>",
        _diagramm(f_za, "Zahlungsarten", "Umsatz und Anteil je Zahlungsart"),
        "<div class='karte'><h2>Tabellen</h2><p>Für die Buchhaltung</p>",
        "<table><tr><th>Zahlungsart</th><th class='z'>Fahrten</th><th class='z'>Umsatz</th><th class='z'>Anteil</th></tr>",
        za_zeilen, "</table>",
        "<table><tr><th>USt.-Satz</th><th class='z'>Umsatz (brutto)</th></tr>", ust_zeilen, "</table></div>",
        "</div>",
        "</main><footer>Erstellt mit taxi-dashboard · Datenquelle: HALE Datencenter</footer></body></html>",
    ]
    return "\n".join(teile)
