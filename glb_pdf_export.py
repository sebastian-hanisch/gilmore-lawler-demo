"""PDF-Export des aktuellen Ergebnisses (fpdf2). Kernschriften sind latin-1: Umlaute gehen, Sonderzeichen werden ersetzt."""

from __future__ import annotations

from fpdf import FPDF

import glb_constants as C
from glb_evaluation import Settings, de, num

_REPLACE = {"→": "->", "–": "-", "—": "-", "−": "-", "≤": "<=", "≥": ">=", "·": "*", "×": "x", "Δ": "Delta", "↔": "<->", "„": '"', "“": '"', "²": "2", "³": "3", "⁻": "-", "¹": "1"}


def _s(text) -> str:
    out = str(text).replace("**", "").replace("`", "")
    for old, new in _REPLACE.items():
        out = out.replace(old, new)
    return out.encode("latin-1", "replace").decode("latin-1")


def build_pdf(s: Settings, v: dict) -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 9, _s("Die Gilmore-Lawler-Schranke"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    inst, b = v["inst"], v["bound"]
    how = f"alle {v['perms']} Anordnungen aufgezählt" if v["exact"] else f"nicht aufzählbar ({v['perms']} Anordnungen), beste von {C.STARTS} Abstiegen als Vergleich"
    pdf.multi_cell(0, 5, _s(f"Familie {C.FAMILY_NAMES[s.family]}, {s.n} Bauteile, {inst.rows}x{inst.cols}-Raster, Seed {s.seed}; {how}. Eine Instanz, kein Befund über die Familie. Alles simuliert."), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    names = inst.names
    ref_name = "Optimum (aufgezählt)" if v["exact"] else "Beste gefundene Lösung (obere Schranke)"
    rows = [("Gilmore-Lawler-Schranke", num(b.glb)), ("Schranke ohne Zuordnung (Zeilenminimum)", num(b.rowmin)), (ref_name, v["ref"]),
            ("Lücke (bei gefundener Lösung: höchstens)", de(100 * v["gap"], 1) + " %"), ("Lücke ohne Zuordnung", de(100 * v["gap_row"], 1) + " %"),
            ("Kosten der Anordnung aus der Zuordnung", f"{b.rounded_cost} ({de(100 * v['round_gap'], 1)} % über dem Vergleichswert)"),
            ("Platz je Bauteil (Zuordnung)", ", ".join(f"{names[i]}: {int(b.assign[i]) + 1}" for i in range(inst.n)))]
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(100, 6, "Kennzahl", border=1)
    pdf.cell(85, 6, "Wert", border=1)
    pdf.ln()
    pdf.set_font("Helvetica", "", 9)
    for k, val in rows:
        pdf.cell(100, 5.5, _s(k), border=1)
        pdf.cell(85, 5.5, _s(val)[:60], border=1)
        pdf.ln()
    pdf.ln(3)
    pdf.set_font("Helvetica", "I", 8)
    pdf.multi_cell(0, 4, _s("Quelle: gilmore-lawler-demo, Sebastian Hanisch."), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
