"""Randfälle (DEMO-PLAYBOOK §1b): kleinste Instanzen, Nullfluss, gleiche Flüsse, ungültige Eingaben."""

import math

import numpy as np
import pytest

import glb_bound as B
import glb_constants as C
import glb_evaluation as ev
import glb_instance as I
import glb_landscape as L
from test_landscape import _inst


def test_zero_flow_gives_a_zero_bound_and_undefined_gaps():
    inst = _inst(np.zeros((4, 4)))
    b = B.gilmore_lawler(inst.F, inst.D)
    ls = L.landscape(inst)
    assert b.glb == 0 and ls.opt == 0 and math.isnan(ev.rel(ls.opt, b.glb)) and ls.n_opt == 24


def test_two_components_have_a_sharp_bound():
    inst = _inst([[0, 3], [3, 0]])
    b = B.gilmore_lawler(inst.F, inst.D)
    assert b.glb == 3.0 == L.landscape(inst).opt and b.rounded_cost == 3


def test_a_sharp_instance_is_flagged_sharp_in_the_row():
    found = [r for seed in range(100000, 100020) for r in [ev.exact_row("sparse", 6, seed)] if r["sharp"]]
    assert found and all(r["gap"] == 0 and r["valid"] for r in found)


def test_every_family_and_size_runs_through_the_measurement():
    for fam in C.FAMILIES:
        for n in (6, 12):
            r = ev.sweep(fam, n, seeds=(1,))[0]
            assert r["family"] == fam and r["n"] == n and r["valid"] and r["gap"] >= 0 and r["glb"] > 0


def test_seed_extremes_and_rejections():
    for seed in (0, C.SEED_MAX):
        assert B.gilmore_lawler(*(lambda i: (i.F, i.D))(I.make_instance("sparse", 6, seed))).glb >= 0
    with pytest.raises(ValueError):
        I.make_instance("uniform", 7, 1)
    with pytest.raises(ValueError):
        I.make_instance("gaussian", 6, 1)


def test_verdict_helpers_survive_a_single_family_and_a_single_size():
    rows = ev.sweep("star", 6, seeds=(1, 2))
    kind, text = ev.verdict_gap(6, {"star": rows})
    assert kind == "success" and "Stern" in text
    kind, text = ev.verdict_large({12: {"star": ev.sweep("star", 12, seeds=(1, 2))}})
    assert "nicht gleichmäßig" in text
