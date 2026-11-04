"""Kennzahlen der Flüsse und Statistik: Handwerte, Eigenschaften, Randfälle."""

import math

import numpy as np
import pytest

import glb_evaluation as ev
import glb_instance as I


def _F(values, n):
    """Symmetrische Matrix aus den Paarflüssen in der Reihenfolge (0,1), (0,2), …"""
    F = np.zeros((n, n), dtype=np.int16)
    k = 0
    for a in range(n):
        for b in range(a + 1, n):
            F[a, b] = F[b, a] = values[k]
            k += 1
    return F


def test_flow_statistics_of_the_hand_example_by_hand(hand):
    """Paarflüsse 5, 0, 1: Mittel 2, Varianz (9 + 4 + 1)/3, fd = 100 · √(14/3)/2 = 108,0; Dichte 2/3; Gini: aufsteigend 0, 1, 5 → (−2·0 + 0·1 + 2·5)/(3 · 6) = 5/9; die drei stärksten Paare tragen alles."""
    st = ev.flow_stats(hand.F)
    assert st["fd"] == pytest.approx(100 * math.sqrt(14 / 3) / 2) and round(st["fd"], 1) == 108.0
    assert st["dens"] == pytest.approx(2 / 3) and st["total"] == 6 and st["max"] == 5


def test_ranks_give_ties_the_mean_rank():
    assert ev.ranks([10, 20, 20, 30]).tolist() == [1.0, 2.5, 2.5, 4.0] and ev.ranks([3, 1, 2]).tolist() == [3.0, 1.0, 2.0]


def test_spearman_by_hand():
    """d = (−1, 1, −1, 1, 0), Σd² = 4: ρ = 1 − 6 · 4 / (5 · 24) = 0,8."""
    assert ev.spearman([1, 2, 3, 4, 5], [2, 1, 4, 3, 5]) == pytest.approx(0.8)
    assert ev.spearman([1, 2, 3], [3, 2, 1]) == pytest.approx(-1.0) and ev.spearman([1, 2, 3, 4], [1, 4, 9, 16]) == pytest.approx(1.0)


def test_spearman_degenerate_cases_are_nan():
    assert math.isnan(ev.spearman([1, 1, 1], [1, 2, 3])) and math.isnan(ev.spearman([1], [2])) and math.isnan(ev.spearman([1, float("nan"), 3], [1, 2, 3]))
    with pytest.raises(ValueError):
        ev.spearman([1, 2], [1, 2, 3])


def test_spearman_is_invariant_under_monotone_transformation_and_swap_of_arguments():
    rng = np.random.default_rng(3)
    a, b = rng.random(30), rng.random(30)
    assert ev.spearman(a, b) == pytest.approx(ev.spearman(b, a)) == pytest.approx(ev.spearman(np.exp(5 * a), b ** 3))


def test_spearman_band_by_hand():
    assert ev.spearman_band(120) == pytest.approx(1.96 * 1.06 / math.sqrt(117)) and ev.spearman_band(120) == pytest.approx(0.192, abs=0.001)
    assert ev.spearman_band(30) == pytest.approx(0.400, abs=0.001) and math.isnan(ev.spearman_band(3))


def test_equal_flows_have_no_dominance_and_degenerate_matrices_give_nan():
    assert ev.flow_dominance(_F([2, 2, 2], 3)) == 0.0 and ev.density(_F([2, 2, 2], 3)) == 1.0
    z = np.zeros((4, 4), dtype=np.int16)
    assert math.isnan(ev.flow_dominance(z)) and ev.density(z) == 0.0 and ev.flow_stats(z)["total"] == 0


def test_flow_statistics_are_invariant_under_relabelling_and_scaling():
    F = I.make_instance("skewed", 8, 4).F
    perm = np.random.default_rng(1).permutation(8)
    for k in ("fd", "dens"):
        assert ev.flow_stats(F)[k] == pytest.approx(ev.flow_stats(F[np.ix_(perm, perm)])[k]) == pytest.approx(ev.flow_stats((3 * F).astype(np.int16))[k])


def test_quartiles_by_hand():
    assert ev.quartiles([1, 2, 3, 4, 5]) == (2.0, 3.0, 4.0)


def test_formatting_helpers():
    assert ev.de(-1.5, 1) == "−1,5" and ev.pct(0.266, 1) == "26,6 %" and ev.sgn(0.44) == "+0,44" and ev.sgn(-0.13) == "−0,13" and ev.fam("star") == "Stern"
    assert ev.num(27.0) == "27" and ev.num(26.5) == "26,5" and ev.rel(10, 8) == pytest.approx(0.2) and math.isnan(ev.rel(0, 1))
