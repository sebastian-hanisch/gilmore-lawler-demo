"""Orakel (ORACLE-PLAYBOOK §5): `scipy` löst die lineare Zuordnung unabhängig, die Aufzählung ist das Orakel für die Gültigkeit der Schranke, und `scipy.stats.spearmanr` rechnet die Rangkorrelation nach.
Ohne scipy (nur requirements-dev.txt) werden die Tests übersprungen."""

import numpy as np
import pytest

import glb_bound as B
import glb_constants as C
import glb_evaluation as ev
import glb_instance as I
import glb_landscape as L
from glb_assignment import hungarian

scipy_opt = pytest.importorskip("scipy.optimize")
stats = pytest.importorskip("scipy.stats")


def test_the_hungarian_method_equals_scipy_on_integer_and_float_matrices():
    rng = np.random.default_rng(0)
    for n in (1, 2, 3, 5, 8, 12, 20):
        for _ in range(4):
            a = rng.integers(-10, 100, size=(n, n))
            r, c = scipy_opt.linear_sum_assignment(a)
            assert hungarian(a)[1] == int(a[r, c].sum())
            f = rng.random((n, n)) * 50
            r, c = scipy_opt.linear_sum_assignment(f)
            assert hungarian(f)[1] == pytest.approx(float(f[r, c].sum()), abs=1e-9)


@pytest.mark.parametrize("family", C.FAMILIES)
def test_the_bound_matrix_assignment_equals_scipy_for_every_family_and_size(family):
    for n in C.SIZES:
        inst = I.make_instance(family, n, 4)
        L_ = B.lower_matrix(inst.F, inst.D)
        r, c = scipy_opt.linear_sum_assignment(L_)
        assert B.gilmore_lawler(inst.F, inst.D).lap == int(L_[r, c].sum())


def test_the_bound_never_exceeds_the_enumerated_optimum_on_many_instances():
    for family in C.FAMILIES:
        for seed in range(100000, 100008):
            inst = I.make_instance(family, 8, seed)
            assert 2 * L.landscape(inst).opt >= B.gilmore_lawler(inst.F, inst.D).lap


def test_spearman_equals_scipy():
    rng = np.random.default_rng(1)
    for _ in range(10):
        a, b = rng.random(40), rng.random(40)
        assert ev.spearman(a, b) == pytest.approx(float(stats.spearmanr(a, b).statistic), abs=1e-12)
    a, b = rng.integers(0, 5, 60), rng.integers(0, 4, 60)
    assert ev.spearman(a, b) == pytest.approx(float(stats.spearmanr(a, b).statistic), abs=1e-12)


def test_the_two_opt_solver_never_beats_the_best_found_bound_relation():
    """scipy-2opt-Lösungen liegen nie unter der Schranke und die beste gefundene Lösung nie unter dem aufgezählten Optimum."""
    for family in ("cluster", "skewed", "sparse"):
        inst = I.make_instance(family, 6, 2)
        opt = L.landscape(inst).opt
        found = scipy_opt.quadratic_assignment(inst.F.astype(float), inst.D.astype(float), method="2opt", options={"rng": 1, "maximize": False}).fun / 2.0
        assert found >= opt - 1e-9 and found >= B.gilmore_lawler(inst.F, inst.D).glb - 1e-9 and B.best_found(inst.F, inst.D, 2)[0] >= opt
