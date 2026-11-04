"""Verdikte (reine Funktionen in glb_evaluation.py) an handgesetzten Werten: Art, Schwellen und jede Zahl im Text (DEMO-PLAYBOOK §1b)."""

import glb_evaluation as ev


def _row(family, gap, gap_row=None, sharp=False, valid=True, dens=0.5):
    return {"family": family, "gap": gap, "gap_row": gap * 2 if gap_row is None else gap_row, "sharp": sharp, "valid": valid, "dens": dens, "round_gap": 0.3}


def _by(**gaps):
    return {f: [_row(f, g) for g in vals] for f, vals in gaps.items()}


def test_bound_verdict_exact_quotes_the_computed_values(land6):
    s = ev.Settings("netlist", 6, 35)
    v = ev.instance_data(s, land6[1])
    kind, text = ev.verdict_bound(s, v)
    b = v["bound"]
    assert kind == "info" and "Familie **Netzliste**, 6 Bauteile, Raster 2×3, Seed 35" in text and "Jede der 720 Anordnungen kostet mindestens" in text
    assert f"**{ev.num(b.glb)}**" in text and f"aufgezählte Optimum ist **{v['ref']}**" in text and f"die Lücke {ev.pct(v['gap'], 1)}" in text and f"Die Anordnung aus der Zuordnung kostet {b.rounded_cost}" in text


def test_bound_verdict_marks_a_sharp_bound():
    s = ev.Settings("netlist", 6, 35)
    h = ev.hand_data()[0]
    v = {"inst": h["inst"], "bound": h["bound"], "exact": True, "ref": h["opt"], "perms": 6, "gap": 0.0, "gap_row": 0.0, "round_gap": 0.0, "mean": 8.0}
    kind, text = ev.verdict_bound(s, v)
    assert kind == "success" and "die Schranke ist scharf" in text


def test_bound_verdict_large_instance_speaks_of_an_upper_limit():
    s = ev.Settings("uniform", 12, 35)
    v = ev.instance_data(s)
    kind, text = ev.verdict_bound(s, v)
    assert kind == "info" and "479 001 600 Anordnungen: nicht aufzählbar" in text and "die wahre Lücke ist höchstens" in text and f"kostet **{v['ref']}**" in text and "Optimum liegt damit zwischen" in text


def test_gap_verdict_names_best_worst_sharp_and_validity():
    by = _by(netlist=[0.05, 0.10, 0.15], cluster=[0.15, 0.20, 0.25], sparse=[0.0, 0.1, 0.2])
    by["sparse"][0] = _row("sparse", 0.0, sharp=True)
    kind, text = ev.verdict_gap(8, by)
    assert kind == "success" and "bei n = 8" in text and "über 9 Instanzen (3 je Familie)" in text and "Netzliste 10,0 % (5 % bis 15 %)" in text and "Zwei Cluster 20,0 % (15 % bis 25 %)" in text
    assert "Am kleinsten ist sie im Median bei **Netzliste**" in text and "am größten bei **Zwei Cluster**" in text
    assert "Scharf (Lücke 0) war sie nur bei Dünn besetzt (1 von 3)" in text and "(gültig)" in text


def test_gap_verdict_reports_an_invalid_bound_as_an_error():
    by = _by(netlist=[0.05, 0.1])
    by["netlist"][0] = _row("netlist", 0.05, valid=False)
    kind, text = ev.verdict_gap(6, by)
    assert kind == "error" and "ACHTUNG" in text and "in keiner Instanz" in text


def test_assignment_verdict_finds_halved_and_unchanged_families():
    by = {"uniform": [_row("uniform", 0.05, 0.12), _row("uniform", 0.06, 0.14)], "sparse": [_row("sparse", 0.07, 0.07), _row("sparse", 0.08, 0.08)], "star": [_row("star", 0.10, 0.12)]}
    kind, text = ev.verdict_assignment(8, by)
    assert kind == "info" and "Gleichverteilt 5,5 % gegen 13,0 %" in text and "Dünn besetzt 7,5 % gegen 7,5 %" in text and "Stern 10,0 % gegen 12,0 %" in text
    assert "Die Zuordnung verkleinert die Lücke bei Gleichverteilt auf höchstens 60 %" in text and "Bei Dünn besetzt ändert sie im Median nichts." in text


def test_assignment_verdict_when_nothing_is_halved():
    kind, text = ev.verdict_assignment(6, {"star": [_row("star", 0.10, 0.12)]})
    assert "in keiner Familie" in text and "In jeder Familie ändert sie im Median etwas." in text


def test_density_verdict_not_provable():
    corr = {6: [("dens", "Dichte", 0.07)], 8: [("dens", "Dichte", 0.05)]}
    kind, text = ev.verdict_density(corr, {6: 120, 8: 120})
    assert kind == "warning" and "n = 6: +0,07 (120 Instanzen, Unsicherheit grob ±0,19)" in text and "n = 8: +0,05" in text and "nicht nachweisbar" in text


def test_density_verdict_clear_positive_negative_and_mixed():
    pos = ev.verdict_density({6: [("dens", "Dichte", 0.5)]}, {6: 120})
    neg = ev.verdict_density({6: [("dens", "Dichte", -0.5)]}, {6: 120})
    mixed = ev.verdict_density({6: [("dens", "Dichte", 0.5)], 8: [("dens", "Dichte", -0.5)]}, {6: 120, 8: 120})
    assert pos[0] == "info" and "Bei dichterem Fluss ist die Lücke größer" in pos[1] and "Bei dichterem Fluss ist die Lücke kleiner" in neg[1] and "uneinheitlich" in mixed[1] and "nur bei n = 6, n = 8" in mixed[1]
    assert "Unsicherheit grob ±0,40" in ev.verdict_density({9: [("dens", "Dichte", 0.1)]}, {9: 30})[1]


def test_large_verdict_growth_and_no_growth():
    grows = {12: _by(netlist=[0.10, 0.12], star=[0.12, 0.14]), 16: _by(netlist=[0.15, 0.17], star=[0.17, 0.19]), 20: _by(netlist=[0.20, 0.22], star=[0.22, 0.24])}
    kind, text = ev.verdict_large(grows)
    assert kind == "warning" and "n = 12: 12,0 % (Netzliste 11 %, Stern 13 %)" in text and "n = 20: 22,0 %" in text and "wächst mit n" in text and "nicht gleichmäßig" not in text and "obere Grenzen" in text
    flat = {12: _by(netlist=[0.20]), 16: _by(netlist=[0.10])}
    kind2, text2 = ev.verdict_large(flat)
    assert kind2 == "info" and "nicht gleichmäßig" in text2


def test_core_verdict_for_exact_and_large(land6):
    s = ev.Settings("netlist", 6, 35)
    v = ev.instance_data(s, land6[1])
    assert f"{ev.pct(v['gap'], 1)} unter dem Optimum" in ev.verdict_core(s, v)[1] and "Experiment 2 bis 5" in ev.verdict_core(s, v)[1]
    big = ev.instance_data(ev.Settings("uniform", 12, 35))
    assert "unter der besten gefundenen Lösung (höchstens so viel unter dem Optimum)" in ev.verdict_core(ev.Settings("uniform", 12, 35), big)[1]
