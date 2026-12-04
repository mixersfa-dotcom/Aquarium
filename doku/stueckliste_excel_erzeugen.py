"""Erzeugt die Excel-Stücklisten aus doku/stueckliste.md.

Quelle bleibt die Markdown-Stückliste. Nach jeder Änderung dort dieses Skript
laufen lassen:

    python doku/stueckliste_excel_erzeugen.py

Ergebnis:
    doku/stueckliste-dosierpumpe.xlsx      (Abschnitte „Dosierpumpe: …“ + „Für beide Geräte“)
    doku/stueckliste-lichtsteuerung.xlsx   (Abschnitt „Lichtsteuerung“ + „Für beide Geräte“)

Die Spalte „Preis/Stk. (€)“ ist leer und zum Ausfüllen gedacht; Gesamtpreise
und Summen rechnen sich dann von selbst. Achtung: Beim Neuerzeugen werden
eingetragene Preise überschrieben.
"""

import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

DOKU = Path(__file__).resolve().parent
QUELLE = DOKU / "stueckliste.md"

SCHRIFT = "Arial"
LINIE = Side(style="thin", color="BFBFBF")
RAHMEN = Border(left=LINIE, right=LINIE, top=LINIE, bottom=LINIE)
KOPF_FUELLUNG = PatternFill("solid", fgColor="1F4E78")
GRUPPE_FUELLUNG = PatternFill("solid", fgColor="DDEBF7")
EINGABE = Font(name=SCHRIFT, size=10, color="0000FF")
NORMAL = Font(name=SCHRIFT, size=10)

# Statusfarben (wie in der Markdown-Legende)
STATUS_FARBEN = {
    "vorhanden": "C6EFCE",
    "bestellt": "DDEBF7",
    "kaufen": "FFEB9C",
    "bestellen": "FFEB9C",
    "drucken": "FFEB9C",
    "prüfen": "FCE4D6",
    "offen": "F8CBAD",
}
STATUS_LISTE = "vorhanden,bestellt,kaufen,bestellen,drucken,prüfen,offen,optional,entfällt"

SPALTEN = ["Pos.", "Baugruppe", "Menge", "Bauteil", "Spezifikation", "Zweck",
           "Status", "Preis/Stk. (€)", "Gesamt (€)", "Erledigt"]
BREITEN = [6, 22, 8, 30, 60, 34, 18, 12, 12, 9]


def bereinigen(text: str) -> str:
    """Markdown-Auszeichnung entfernen."""
    text = re.sub(r"~~(.*?)~~", r"\1 (entfällt)", text)
    text = text.replace("**", "").replace("`", "")
    return text.strip()


def lese_abschnitte():
    """Liefert {Überschrift: {"zeilen": [...], "hinweise": [...]}} für alle ##-Abschnitte."""
    abschnitte = {}
    aktuell = None
    spalten = None
    for zeile in QUELLE.read_text(encoding="utf-8").splitlines():
        if zeile.startswith("## "):
            aktuell = zeile[3:].strip()
            abschnitte[aktuell] = {"zeilen": [], "hinweise": []}
            spalten = None
            continue
        if aktuell is None or zeile.startswith("### "):
            if zeile.startswith("### "):
                aktuell = None  # Unterabschnitte (Druckteile Display) nicht übernehmen
            continue
        if zeile.startswith("|"):
            zellen = [z.strip() for z in zeile.strip().strip("|").split("|")]
            if set("".join(zellen)) <= set("-: "):
                continue
            if spalten is None:
                spalten = zellen
                continue
            eintrag = dict(zip(spalten, zellen))
            abschnitte[aktuell]["zeilen"].append(eintrag)
        elif zeile.strip():
            spalten = None if not zeile.startswith("|") else spalten
            abschnitte[aktuell]["hinweise"].append(bereinigen(zeile))
    # Fortgesetzte Hinweiszeilen zu Absätzen zusammenfassen
    for daten in abschnitte.values():
        absaetze, puffer = [], []
        for h in daten["hinweise"]:
            puffer.append(h)
            if h.endswith((".", ":", ")")):
                absaetze.append(" ".join(puffer))
                puffer = []
        if puffer:
            absaetze.append(" ".join(puffer))
        daten["hinweise"] = absaetze
    return abschnitte


def menge_lesen(text: str):
    """'4' -> 4, '4 × 2' -> 8, '–' -> None."""
    text = bereinigen(text)
    if re.fullmatch(r"\d+", text):
        return int(text)
    m = re.fullmatch(r"(\d+)\s*[×x]\s*(\d+)", text)
    if m:
        return int(m.group(1)) * int(m.group(2))
    return None


def status_lesen(text: str) -> str:
    text = bereinigen(text)
    return text if text else "optional"


def baue(datei: Path, titel: str, untertitel: str, gruppen, stand: str):
    wb = Workbook()
    ws = wb.active
    ws.title = "Stückliste"

    ws["A1"] = titel
    ws["A1"].font = Font(name=SCHRIFT, size=16, bold=True, color="1F4E78")
    ws["A2"] = untertitel
    ws["A2"].font = Font(name=SCHRIFT, size=10, italic=True, color="595959")
    ws["A3"] = ("Erzeugt aus doku/stueckliste.md (" + stand + ") mit "
                "doku/stueckliste_excel_erzeugen.py. Blaue Spalten (Status, Preis, Erledigt) "
                "sind Eingaben; Gesamt und Summen sind Formeln. Preise bitte selbst eintragen.")
    ws["A3"].font = Font(name=SCHRIFT, size=9, color="595959")
    ws["A3"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A3:J3")
    ws.row_dimensions[3].height = 26

    kopf = 5
    for i, (name, breite) in enumerate(zip(SPALTEN, BREITEN), start=1):
        z = ws.cell(row=kopf, column=i, value=name)
        z.font = Font(name=SCHRIFT, size=10, bold=True, color="FFFFFF")
        z.fill = KOPF_FUELLUNG
        z.border = RAHMEN
        z.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[z.column_letter].width = breite
    ws.row_dimensions[kopf].height = 30
    ws.cell(row=kopf, column=8).comment = Comment(
        "Leer gelassen: hier den tatsächlichen Einzelpreis eintragen.", "Stückliste")

    r = kopf + 1
    erste = r
    pos = 1
    alle_hinweise = []
    for gruppe, daten in gruppen:
        ws.cell(row=r, column=1, value=gruppe).font = Font(
            name=SCHRIFT, size=10, bold=True, color="1F4E78")
        for c in range(1, len(SPALTEN) + 1):
            ws.cell(row=r, column=c).fill = GRUPPE_FUELLUNG
            ws.cell(row=r, column=c).border = RAHMEN
        r += 1
        for e in daten["zeilen"]:
            menge_text = bereinigen(e.get("Menge", ""))
            menge = menge_lesen(menge_text)
            werte = [
                pos, gruppe, menge if menge is not None else menge_text,
                bereinigen(e.get("Bauteil", "")), bereinigen(e.get("Spezifikation", "")),
                bereinigen(e.get("Zweck", "")), status_lesen(e.get("Status", "")),
                None, f'=IF(AND(ISNUMBER(C{r}),ISNUMBER(H{r})),C{r}*H{r},"")',
                "Ja" if e.get("✓", "") in ("☑", "✓", "x") else "Nein",
            ]
            for c, w in enumerate(werte, start=1):
                z = ws.cell(row=r, column=c, value=w)
                z.font = EINGABE if c in (7, 8, 10) else NORMAL
                z.border = RAHMEN
                z.alignment = Alignment(vertical="top", wrap_text=c in (4, 5, 6, 7))
            ws.cell(row=r, column=3).alignment = Alignment(horizontal="center", vertical="top")
            ws.cell(row=r, column=10).alignment = Alignment(horizontal="center", vertical="top")
            ws.cell(row=r, column=8).number_format = '#,##0.00 €'
            ws.cell(row=r, column=9).number_format = '#,##0.00 €'
            if menge_text and menge is not None and not re.fullmatch(r"\d+", menge_text):
                ws.cell(row=r, column=3).comment = Comment(f"Laut Stückliste: {menge_text}", "Stückliste")
            pos += 1
            r += 1
        alle_hinweise += [(gruppe, h) for h in daten["hinweise"]]
    letzte = r - 1

    # Auswahllisten
    dv_status = DataValidation(type="list", formula1=f'"{STATUS_LISTE}"', allow_blank=True)
    dv_ja = DataValidation(type="list", formula1='"Ja,Nein"', allow_blank=True)
    ws.add_data_validation(dv_status)
    ws.add_data_validation(dv_ja)
    dv_status.add(f"G{erste}:G{letzte}")
    dv_ja.add(f"J{erste}:J{letzte}")

    # Statusfarben (bedingte Formatierung, folgt Änderungen am Status)
    for status, farbe in STATUS_FARBEN.items():
        ws.conditional_formatting.add(
            f"G{erste}:G{letzte}",
            FormulaRule(formula=[f'LEFT(G{erste},{len(status)})="{status}"'],
                        fill=PatternFill("solid", fgColor=farbe)))

    # Zusammenfassung
    r += 1
    ws.cell(row=r, column=4, value="Übersicht").font = Font(name=SCHRIFT, size=11, bold=True, color="1F4E78")
    r += 1
    zeilen = [
        ("Positionen gesamt", f'=COUNTA(D{erste}:D{letzte})', None),
        ("davon vorhanden", f'=COUNTIF(G{erste}:G{letzte},"vorhanden*")', None),
        ("davon bestellt", f'=COUNTIF(G{erste}:G{letzte},"bestellt*")', None),
        ("davon noch kaufen / bestellen / drucken",
         f'=COUNTIF(G{erste}:G{letzte},"kaufen*")+COUNTIF(G{erste}:G{letzte},"bestellen*")'
         f'+COUNTIF(G{erste}:G{letzte},"drucken*")', None),
        ("davon prüfen / offen",
         f'=COUNTIF(G{erste}:G{letzte},"prüfen*")+COUNTIF(G{erste}:G{letzte},"offen*")', None),
        ("Summe eingetragener Preise", f"=SUM(I{erste}:I{letzte})", '#,##0.00 €'),
        ("davon noch zu kaufen / bestellen",
         f'=SUMIF(G{erste}:G{letzte},"kaufen*",I{erste}:I{letzte})'
         f'+SUMIF(G{erste}:G{letzte},"bestellen*",I{erste}:I{letzte})', '#,##0.00 €'),
    ]
    for text, formel, fmt in zeilen:
        ws.cell(row=r, column=4, value=text).font = NORMAL
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=6)
        z = ws.cell(row=r, column=7, value=formel)
        z.font = Font(name=SCHRIFT, size=10, bold=True)
        z.border = RAHMEN
        if fmt:
            z.number_format = fmt
        r += 1

    if alle_hinweise:
        r += 1
        ws.cell(row=r, column=1, value="Hinweise aus der Stückliste").font = Font(
            name=SCHRIFT, size=11, bold=True, color="1F4E78")
        r += 1
        for gruppe, h in alle_hinweise:
            ws.cell(row=r, column=1, value="•").font = NORMAL
            ws.cell(row=r, column=2, value=gruppe).font = Font(name=SCHRIFT, size=10, italic=True)
            z = ws.cell(row=r, column=3, value=h)
            z.font = NORMAL
            z.alignment = Alignment(wrap_text=True, vertical="top")
            ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=10)
            ws.row_dimensions[r].height = max(15, 15 * (len(h) // 150 + 1))
            r += 1

    ws.freeze_panes = f"A{kopf + 1}"
    ws.auto_filter.ref = f"A{kopf}:J{letzte}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f"{kopf}:{kopf}"
    wb.save(datei)
    print(f"{datei.name}: {pos - 1} Positionen")


def main():
    text = QUELLE.read_text(encoding="utf-8")
    m = re.search(r"Stand:\s*([0-9-]+)", text)
    stand = f"Stand {m.group(1)}" if m else "ohne Stand"
    abschnitte = lese_abschnitte()
    beide = [(k, v) for k, v in abschnitte.items() if k.startswith("Für beide")]

    pumpe = [(k.split(":", 1)[1].strip(), v) for k, v in abschnitte.items()
             if k.startswith("Dosierpumpe:")] + beide
    licht = [(k, v) for k, v in abschnitte.items() if k == "Lichtsteuerung"] + beide

    baue(DOKU / "stueckliste-dosierpumpe.xlsx",
         "Stückliste – Dosierpumpe",
         "4 Kanäle · ESP32-WROOM-32U DevKitC V4 · NEMA 17 flach + TMC2209 · ESPHome",
         pumpe, stand)
    baue(DOKU / "stueckliste-lichtsteuerung.xlsx",
         "Stückliste – Lichtsteuerung",
         "11 Kanäle · 12-V-LED-Streifen · IRLB8721 · ESP32-WROOM-32U DevKitC V4 · ESPHome",
         licht, stand)


if __name__ == "__main__":
    main()
