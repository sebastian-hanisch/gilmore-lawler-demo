"""Abbildungen: sie entstehen für jede Eingabe, Achsen sind gesperrt, Beschriftungen und Daten stimmen mit den Werten überein; PDF-Export."""

import glb_constants as C
import glb_evaluation as ev
import glb_instance as I
import glb_visualization as V
from glb_pdf_export import build_pdf


def _locked(fig):
    return fig.layout.xaxis.fixedrange and fig.layout.yaxis.fixedrange


def test_lower_heatmap_shows_L_and_outlines_the_assignment(land6):
    inst, ls = land6
    v = ev.instance_data(ev.Settings("netlist", 6, 35), ls)
    fig = V.build_lower_heatmap(inst, v["bound"])
    z = fig.data[0].z
    assert [list(r) for r in z] == v["bound"].L.tolist() and len(fig.layout.shapes) == 6 and list(fig.data[0].y) == list(inst.names) and _locked(fig)
    assert sorted((round(s.y0 + 0.5), round(s.x0 + 0.5)) for s in fig.layout.shapes) == sorted((i, int(v["bound"].assign[i])) for i in range(6))


def test_board_chart_for_every_family_and_size_and_the_hand_example(hand):
    for fam in C.FAMILIES:
        for n in (6, 9, 12, 20):
            inst = I.make_instance(fam, n, 3)
            fig = V.build_board(inst, list(range(n)), fam)
            assert len(fig.data[-1].x) == n and len(fig.data[0].x) == n and _locked(fig)
    assert len(V.build_board(hand, [0, 1, 2], "Hand").data[-1].x) == 3


def test_cost_bar_has_the_values_in_order(land6):
    s = ev.Settings("netlist", 6, 35)
    v = ev.instance_data(s, land6[1])
    fig = V.build_cost_bar(v)
    xs = list(fig.data[0].x)
    assert xs[0] == v["bound"].rowmin and xs[1] == v["bound"].glb and xs[2] == v["ref"] and xs[3] == v["bound"].rounded_cost and len(xs) == 5 and _locked(fig)
    big = ev.instance_data(ev.Settings("uniform", 12, 35))
    assert len(V.build_cost_bar(big).data[0].x) == 4 and list(V.build_cost_bar(big).data[0].y)[2] == "beste gefundene Lösung"


def _rows(n=6, seeds=(1, 2, 3)):
    return {f: ev.sweep(f, n, seeds) for f in C.FAMILIES}


def test_gap_boxes_and_assignment_bars_and_scatter_have_one_entry_per_instance_or_family():
    by = _rows()
    boxes = V.build_gap_boxes(6, by)
    assert len(boxes.data) == 6 and all(len(t.y) == 3 for t in boxes.data) and _locked(boxes)
    bars = V.build_assignment_bars(6, by, ev.median_of)
    assert [t.name for t in bars.data] == ["ohne Zuordnung (Zeilenminimum)", "mit Zuordnung (Gilmore–Lawler)"] and len(bars.data[0].x) == 6
    for key in ("dens", "fd"):
        sc = V.build_density_scatter(6, by, key, key)
        assert len(sc.data) == 6 and sum(len(t.x) for t in sc.data) == 18 and _locked(sc)


def test_charts_skip_families_without_rows():
    by = _rows()
    by["star"] = []
    assert len(V.build_gap_boxes(6, by).data) == 5 and len(V.build_density_scatter(6, by, "dens", "d").data) == 5 and len(V.build_assignment_bars(6, by, ev.median_of).data[0].x) == 5


def test_correlation_and_large_charts():
    by = _rows()
    corr = {6: ev.correlations(ev.pooled(by)), 8: ev.correlations(ev.pooled(by))}
    fig = V.build_correlations(corr)
    assert [t.name for t in fig.data] == ["n = 6", "n = 8"] and len(fig.data[0].x) == 3 and _locked(fig)
    big = {12: {f: ev.sweep(f, 12, (1, 2)) for f in C.FAMILIES}, 16: {f: ev.sweep(f, 16, (1, 2)) for f in C.FAMILIES}}
    lf = V.build_large(big, ev.median_of)
    assert [t.name for t in lf.data] == ["n = 12", "n = 16"] and len(lf.data[0].x) == 6 and _locked(lf)


def test_the_pdf_export_returns_a_pdf_for_an_exact_and_a_large_instance(land6):
    s = ev.Settings("netlist", 6, 35)
    assert build_pdf(s, ev.instance_data(s, land6[1]))[:5] == b"%PDF-"
    s2 = ev.Settings("uniform", 20, 35)
    data = build_pdf(s2, ev.instance_data(s2))
    assert data[:5] == b"%PDF-" and len(data) > 1500
