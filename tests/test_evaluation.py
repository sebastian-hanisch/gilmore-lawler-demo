"""Zeilen für die Vergleiche, Zusammenfassungen und Instanzdaten: Handwerte und Eigenschaften."""

import math

import numpy as np
import pytest

import glb_bound as B
import glb_constants as C
import glb_evaluation as ev
import glb_instance as I
import glb_landscape as L


def test_the_hand_data_match_the_readme():
    h = ev.hand_data()
    assert [x["bound"].glb for x in h] == [6.0, 10.0, 5.0] and [x["opt"] for x in h] == [6, 10, 6] and [x["bound"].lap == 2 * x["opt"] for x in h] == [True, True, False]
    assert [x["inst"].n for x in h] == [3, 4, 4]


def test_exact_row_by_hand_values():
    r = ev.exact_row("netlist", 8, 35)
    assert r["ref"] == 31 and r["glb"] == 27.0 and r["rowmin"] == 26.0 and r["rounded"] == 43
    assert r["gap"] == pytest.approx(4 / 31) and r["gap_row"] == pytest.approx(5 / 31) and r["round_gap"] == pytest.approx(12 / 31) and r["valid"] and not r["sharp"] and r["exact"]


def test_exact_row_equals_the_landscape_and_the_bound(land6):
    inst, ls = land6
    r = ev.exact_row("netlist", 6, 35)
    b = B.gilmore_lawler(inst.F, inst.D)
    assert r["ref"] == ls.opt and r["glb"] == b.glb and r["mean_gap"] == pytest.approx(ls.mean_gap) and r["fd"] == pytest.approx(ev.flow_dominance(inst.F))


def test_large_row_uses_the_best_found_solution_as_reference():
    r = ev.large_row("uniform", 12, 100000)
    inst = I.make_instance("uniform", 12, 100000)
    ub, _ = B.best_found(inst.F, inst.D, 100000)
    b = B.gilmore_lawler(inst.F, inst.D)
    assert r["ref"] == ub and r["glb"] == b.glb and r["gap"] == pytest.approx((ub - b.glb) / ub) and r["valid"] and not r["exact"] and "mean_gap" not in r and r["gap"] > 0


def test_sweep_dispatches_on_the_size_and_uses_fixed_seeds():
    rows = ev.sweep("cluster", 6, seeds=(1, 2))
    assert [r["seed"] for r in rows] == [1, 2] and all(r["exact"] for r in rows)
    big = ev.sweep("cluster", 12, seeds=(1,))
    assert not big[0]["exact"] and len(ev.sweep("star", 12, seeds=None)) == len(C.LARGE_SEEDS) == 10 and len(C.SWEEP_SEEDS) == 20


def test_gap_summary_by_hand():
    rows = [{"gap": g, "gap_row": g * 2, "sharp": s, "valid": True, "dens": 0.5} for g, s in ((0.0, True), (0.1, False), (0.2, False), (0.3, False))]
    sm = ev.gap_summary(rows)
    assert sm["count"] == 4 and sm["median"] == pytest.approx(0.15) and sm["q1"] == pytest.approx(0.075) and sm["q3"] == pytest.approx(0.225) and sm["min"] == 0.0 and sm["max"] == 0.3 and sm["sharp"] == 1 and sm["valid"]
    assert ev.gap_summary(rows, "gap_row")["median"] == pytest.approx(0.3)
    rows[0]["valid"] = False
    assert not ev.gap_summary(rows)["valid"]


def test_correlations_by_hand_and_without_the_mean_gap_for_large_instances():
    rows = [{"gap": g, "dens": d, "fd": 100 - d * 100, "mean_gap": m} for g, d, m in ((0.1, 0.2, 5.0), (0.2, 0.4, 4.0), (0.3, 0.6, 3.0), (0.4, 0.8, 2.0))]
    c = {k: r for k, _, r in ev.correlations(rows)}
    assert c["dens"] == pytest.approx(1.0) and c["fd"] == pytest.approx(-1.0) and c["mean_gap"] == pytest.approx(-1.0)
    assert [k for k, _, _ in ev.correlations([{k: v for k, v in r.items() if k != "mean_gap"} for r in rows])] == ["dens", "fd"]


def test_pooled_keeps_the_family_order_and_median_of():
    assert [r["x"] for r in ev.pooled({"star": [{"x": 1}], "netlist": [{"x": 2}, {"x": 3}]})] == [2, 3, 1] and ev.median_of([{"v": 1}, {"v": 5}, {"v": 2}], "v") == 2.0


def test_instance_data_exact_and_large(land6):
    s = ev.Settings("netlist", 6, 35)
    v = ev.instance_data(s, land6[1])
    assert v["exact"] and v["ref"] == land6[1].opt and v["perms"] == 720 and v["mean"] == pytest.approx(land6[1].mean_cost) and sorted(v["best"]) == list(range(6))
    big = ev.instance_data(ev.Settings("uniform", 12, 35))
    assert not big["exact"] and big["ls"] is None and big["mean"] is None and big["perms"] == math.factorial(12) and big["gap"] > 0 and sorted(big["best"]) == list(range(12))
    assert big["ref"] == ev.large_row("uniform", 12, 35)["ref"]


def test_landscape_of_uses_the_settings():
    ls = ev.landscape_of(ev.Settings("cluster", 6, 3))
    assert ls.perms == 720 and ls.opt == L.landscape(I.make_instance("cluster", 6, 3)).opt
