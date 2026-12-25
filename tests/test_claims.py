"""Jede Zahl aus README.md, den Hilfetexten der Presets und den App-Texten wird hier über dieselben Auswertungsfunktionen nachgerechnet (DEMO-PLAYBOOK §4).

Alles ist deterministisch (SplitMix64, ganzzahlige Kosten, eigene Ungarische Methode): die Zahlen unten sind exakt bis auf die Rundung, die README nennt; Zeiten stehen nie in Tests.
Die Vergleiche laufen über je 20 feste Instanzen (n = 6, 8; Seeds 100000 bis 100019) und je 10 (n = 12, 16, 20; Seeds 100000 bis 100009), zusammen rund zwei Minuten."""

import math

import pytest

import glb_constants as C
import glb_evaluation as ev
import glb_landscape as L


@pytest.fixture(scope="module")
def data():
    return {n: {f: ev.sweep(f, n) for f in C.FAMILIES} for n in (6, 8, 12, 16, 20)}


def _p(x, d=1):
    return round(100 * x, d)


def test_the_hand_examples_of_the_readme(hand, hand_grid, hand_gap):
    """README: drei Handbeispiele: Zeile mit drei Bauteilen: Schranke 6 = Optimum 6; Raster 2×2: 10 = 10; Zeile mit vier Bauteilen (A und B gegen C und D): Schranke 5, Optimum 6."""
    h = ev.hand_data()
    assert [(x["bound"].glb, x["opt"]) for x in h] == [(6.0, 6), (10.0, 10), (5.0, 6)]
    assert [x["bound"].L.tolist() for x in h] == [[[5, 5, 5], [7, 6, 7], [1, 1, 1]], [[4] * 4, [5] * 4, [5] * 4, [6] * 4], [[3, 2, 2, 3]] * 4]


def test_the_standard_instance_of_the_readme():
    """README: Netzliste, n = 8, Seed 35 (die Instanz aus Stück 1): Optimum 31; Schranke 27 (Lücke 12,9 %); ohne Zuordnung 26 (16,1 %); die Anordnung aus der Zuordnung kostet 43 (38,7 % über dem Optimum)."""
    s = ev.Settings()
    v = ev.instance_data(s, ev.landscape_of(s))
    b = v["bound"]
    assert (v["ref"], b.glb, b.rowmin, b.rounded_cost) == (31, 27.0, 26.0, 43) and (_p(v["gap"]), _p(v["gap_row"]), _p(v["round_gap"])) == (12.9, 16.1, 38.7)


def test_the_gap_for_six_and_eight_components(data):
    """README: Lücke (Optimum − Schranke) / Optimum, Median [Spanne] in % (Netzliste, gleichverteilt, dünn, Cluster, Stern, schief): n = 6: 7,3 [1,3; 18,8], 5,2 [1,4; 8,0], 10,3 [0,0; 19,4], 17,0 [14,1; 19,7], 7,7 [2,4; 12,5], 3,4 [0,0; 10,8];
    n = 8: 9,2 [4,0; 16,3], 7,9 [5,3; 10,9], 6,9 [0,0; 14,0], 9,7 [8,2; 10,5], 13,3 [8,8; 16,9], 6,1 [2,9; 12,2]; scharf: n = 6 dünn 7 und schief 3, n = 8 dünn 3 von je 20; die Schranke liegt in allen 240 Instanzen höchstens beim Optimum."""
    g6 = {f: ev.gap_summary(data[6][f]) for f in C.FAMILIES}
    g8 = {f: ev.gap_summary(data[8][f]) for f in C.FAMILIES}
    assert [_p(g6[f]["median"]) for f in C.FAMILIES] == [7.3, 5.2, 10.3, 17.0, 7.7, 3.4] and [(_p(g6[f]["min"]), _p(g6[f]["max"])) for f in C.FAMILIES] == [(1.3, 18.8), (1.4, 8.0), (0.0, 19.4), (14.1, 19.7), (2.4, 12.5), (0.0, 10.8)]
    assert [_p(g8[f]["median"]) for f in C.FAMILIES] == [9.2, 7.9, 6.9, 9.7, 13.3, 6.1] and [(_p(g8[f]["min"]), _p(g8[f]["max"])) for f in C.FAMILIES] == [(4.0, 16.3), (5.3, 10.9), (0.0, 14.0), (8.2, 10.5), (8.8, 16.9), (2.9, 12.2)]
    assert [g6[f]["sharp"] for f in C.FAMILIES] == [0, 0, 7, 0, 0, 3] and [g8[f]["sharp"] for f in C.FAMILIES] == [0, 0, 3, 0, 0, 0]
    assert all(g["valid"] and g["count"] == 20 for g in list(g6.values()) + list(g8.values()))
    assert (_p(ev.median_of(ev.pooled(data[6]), "gap")), _p(ev.median_of(ev.pooled(data[8]), "gap"))) == (7.3, 8.9)


def test_the_assignment_halves_the_gap_for_some_families(data):
    """README: Lücke ohne Zuordnung (Zeilenminimum), Median: n = 6: 15,2 / 14,2 / 10,3 / 20,9 / 11,2 / 7,7; n = 8: 13,7 / 16,6 / 6,9 / 20,5 / 15,5 / 7,2 %; bei dünn besetzten Flüssen ändert die Zuordnung nichts (6,9 % gegen 6,9 % bei n = 8)."""
    assert [_p(ev.gap_summary(data[6][f], "gap_row")["median"]) for f in C.FAMILIES] == [15.2, 14.2, 10.3, 20.9, 11.2, 7.7]
    assert [_p(ev.gap_summary(data[8][f], "gap_row")["median"]) for f in C.FAMILIES] == [13.7, 16.6, 6.9, 20.5, 15.5, 7.2]
    kind, text = ev.verdict_assignment(8, data[8])
    assert "Gleichverteilt 7,9 % gegen 16,6 %" in text and "Zwei Cluster 9,7 % gegen 20,5 %" in text and "Bei Dünn besetzt ändert sie im Median nichts." in text and "Gleichverteilt, Zwei Cluster" in text


def test_the_families_where_the_assignment_leaves_at_most_60_percent_of_the_gap(data):
    """README: bei n = 6 Netzliste, gleichverteilt und wenige starke Flüsse, bei n = 8 gleichverteilt und Cluster; dünn besetzt im Median unverändert (n = 6 in 20 von 20 Instanzen, n = 8 in 16 von 20)."""
    for n, expected, unchanged in ((6, ["netlist", "uniform", "skewed"], 20), (8, ["uniform", "cluster"], 16)):
        med = {f: (ev.gap_summary(data[n][f])["median"], ev.gap_summary(data[n][f], "gap_row")["median"]) for f in C.FAMILIES}
        assert [f for f, (g, gr) in med.items() if g <= 0.6 * gr] == expected
        assert med["sparse"][0] == pytest.approx(med["sparse"][1])
        assert sum(abs(r["gap"] - r["gap_row"]) < 1e-12 for r in data[n]["sparse"]) == unchanged
    assert _p(ev.gap_summary(data[6]["sparse"])["median"]) == 10.3


def test_the_rounded_arrangement_is_no_substitute_for_search(data):
    """README: Die Anordnung aus der Zuordnung kostet bei n = 8 im Median 26,2 / 16,6 / 81,1 / 41,2 / 18,8 / 39,0 % mehr als das Optimum; sie trifft das Optimum bei n = 6 in 11 von 120 Instanzen, bei n = 8 in 0 von 120."""
    assert [_p(ev.median_of(data[8][f], "round_gap")) for f in C.FAMILIES] == [26.2, 16.6, 81.1, 41.2, 18.8, 39.0]
    assert sum(1 for r in ev.pooled(data[6]) if r["round_gap"] == 0) == 11 and sum(1 for r in ev.pooled(data[8]) if r["round_gap"] == 0) == 0


def test_the_density_hypothesis_does_not_hold_for_small_instances(data):
    """README: Rangkorrelation (Spearman) der Lücke, 120 Instanzen (Unsicherheit grob ±0,19), n = 6 / n = 8: Dichte +0,07 / +0,05; Flussdominanz −0,11 / −0,16; Kostenlücke einer Zufallsanordnung −0,37 / −0,35."""
    c6, c8 = ev.correlations(ev.pooled(data[6])), ev.correlations(ev.pooled(data[8]))
    assert [round(r, 2) for _, _, r in c6] == [0.07, -0.11, -0.37] and [round(r, 2) for _, _, r in c8] == [0.05, -0.16, -0.35] and round(ev.spearman_band(120), 2) == 0.19
    kind, text = ev.verdict_density({6: c6, 8: c8}, {6: 120, 8: 120})
    assert kind == "warning" and "nicht nachweisbar" in text and "n = 6: +0,07" in text


def test_the_gap_beyond_enumeration(data):
    """README: Lücke gegen die beste gefundene Lösung (obere Grenze), Median (Netzliste, gleichverteilt, dünn, Cluster, Stern, schief): n = 12: 12,1 / 10,2 / 16,4 / 11,6 / 15,3 / 12,8; n = 16: 16,7 / 12,9 / 22,5 / 14,4 / 18,0 / 15,7;
    n = 20: 20,1 / 15,1 / 28,5 / 14,6 / 19,9 / 22,5 %; über alle Familien 12,3 / 16,0 / 19,8 %; die Schranke ist in allen 180 Instanzen gültig."""
    med = {n: [_p(ev.gap_summary(data[n][f])["median"]) for f in C.FAMILIES] for n in (12, 16, 20)}
    assert med[12] == [12.1, 10.2, 16.4, 11.6, 15.3, 12.8] and med[16] == [16.7, 12.9, 22.5, 14.4, 18.0, 15.7] and med[20] == [20.1, 15.1, 28.5, 14.6, 19.9, 22.5]
    assert [_p(ev.median_of(ev.pooled(data[n]), "gap")) for n in (12, 16, 20)] == [12.3, 16.0, 19.8]
    assert all(ev.gap_summary(data[n][f])["valid"] and ev.gap_summary(data[n][f])["count"] == 10 for n in (12, 16, 20) for f in C.FAMILIES) and all(not r["exact"] for n in (12, 16, 20) for r in ev.pooled(data[n]))
    assert [(_p(ev.gap_summary(data[20][f])["min"]), _p(ev.gap_summary(data[20][f])["max"])) for f in C.FAMILIES] == [(16.5, 23.0), (13.4, 15.6), (26.1, 30.4), (14.3, 15.4), (16.5, 21.5), (18.5, 25.8)]


def test_the_density_correlation_reverses_for_large_instances(data):
    """README: bei n = 12, 16, 20 (je 60 Instanzen, Unsicherheit grob ±0,28) ist die Rangkorrelation der Lücke mit der Dichte −0,68 / −0,71 / −0,78 (dichterer Fluss, kleinere Lücke), mit der Flussdominanz +0,57 / +0,57 / +0,74;
    die Anordnung aus der Zuordnung kostet im Median 31,8 / 33,0 / 34,9 % mehr als die beste gefundene Lösung und trifft sie nie."""
    corr = {n: ev.correlations(ev.pooled(data[n])) for n in (12, 16, 20)}
    assert [round(corr[n][0][2], 2) for n in (12, 16, 20)] == [-0.68, -0.71, -0.78] and [round(corr[n][1][2], 2) for n in (12, 16, 20)] == [0.57, 0.57, 0.74] and round(ev.spearman_band(60), 2) == 0.28
    kind, text = ev.verdict_density(corr, {n: 60 for n in (12, 16, 20)})
    assert kind == "info" and "Bei dichterem Fluss ist die Lücke kleiner" in text and "n = 12, n = 16, n = 20" in text
    assert [_p(ev.median_of(ev.pooled(data[n]), "round_gap")) for n in (12, 16, 20)] == [31.8, 33.0, 34.9] and all(r["round_gap"] > 0 for n in (12, 16, 20) for r in ev.pooled(data[n]))


def test_the_verdicts_of_the_readme_hold(data):
    kind, text = ev.verdict_gap(8, data[8])
    assert kind == "success" and "über 120 Instanzen (20 je Familie)" in text and "am größten bei **Stern**" in text and "Scharf (Lücke 0) war sie nur bei Dünn besetzt (3 von 20)" in text
    kind, text = ev.verdict_large({n: data[n] for n in (12, 16, 20)})
    assert kind == "warning" and "n = 12: 12,3 %" in text and "n = 20: 19,8 %" in text and "wächst mit n" in text


def test_the_counts_in_the_texts():
    """Texte: n! für n = 6, 8, 9, 12 (720, 40 320, 362 880, 479 001 600); 120 Instanzen = 6 Familien · 20 Seeds; 60 = 6 · 10; 200 Abstiege."""
    assert [math.factorial(n) for n in (6, 8, 9, 12)] == [720, 40320, 362880, 479001600] and C.n_text(math.factorial(12)) == "479 001 600"
    assert len(C.FAMILIES) * len(C.SWEEP_SEEDS) == 120 and len(C.FAMILIES) * len(C.LARGE_SEEDS) == 60 and C.STARTS == 200 and L.landscape is not None
