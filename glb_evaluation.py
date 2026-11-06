"""Kennzahlen, Vergleiche über Instanzen und Verdikte. Jedes Verdikt ist eine reine Funktion (Art, Text); die App ruft st.<Art>(Text).

Alle Aussagen gelten für die gerechneten Instanzen und die sechs erfundenen Familien (siehe README), nicht für echte Platinen oder QAPLIB; Zeiten stehen nie in Verdikten.
Lücke bei aufgezähltem Optimum: (Optimum − Schranke) / Optimum. Bei großen Instanzen ersetzt die beste gefundene Lösung das Optimum: (beste Lösung − Schranke) / beste Lösung ist dann eine **obere** Grenze der wahren Lücke."""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import permutations

import numpy as np

import glb_bound as B
import glb_constants as C
import glb_cost as K
import glb_landscape as L
from glb_instance import hand_instance, make_instance


@dataclass(frozen=True)
class Settings:
    family: str = C.DEFAULT_FAMILY
    n: int = C.DEFAULT_N
    seed: int = C.DEFAULT_SEED


# ----------------------------------------------------------------------------- Formatierung

def de(x: float, digits: int = 2) -> str:
    """Zahl mit deutschem Dezimalkomma und typografischem Minuszeichen."""
    return f"{x:.{digits}f}".replace(".", ",").replace("-", "−")


def pct(x: float, digits: int = 0) -> str:
    return de(100.0 * x, digits) + " %"


def sgn(x: float, digits: int = 2) -> str:
    """Mit Vorzeichen: +0,44 / −0,13."""
    return ("+" if x >= 0 else "") + de(x, digits)


def fam(name: str) -> str:
    return C.FAMILY_NAMES.get(name, name)


def num(x: float) -> str:
    """Ganze Zahl ohne Nachkommastelle, halbe Zahl mit einer: 27 / 27,5."""
    return str(int(x)) if float(x).is_integer() else de(x, 1)


# ----------------------------------------------------------------------------- Kennzahlen der Flussmatrix (wie in Stück 2)

def pair_values(F) -> np.ndarray:
    return np.asarray(F)[np.triu_indices(len(F), 1)].astype(float)


def flow_dominance(F) -> float:
    """fd = 100 · Standardabweichung / Mittel der Paarflüsse (Grundgesamtheit); NaN, wenn der Mittelwert 0 ist."""
    v = pair_values(F)
    return float(100.0 * v.std() / v.mean()) if v.size and v.mean() > 0 else float("nan")


def density(F) -> float:
    """Anteil der Paare mit Fluss größer als 0."""
    v = pair_values(F)
    return float((v > 0).mean()) if v.size else float("nan")


def flow_stats(F) -> dict:
    return {"fd": flow_dominance(F), "dens": density(F), "total": int(pair_values(F).sum()), "max": int(pair_values(F).max()) if len(F) > 1 else 0}


# ----------------------------------------------------------------------------- Statistik

def ranks(x) -> np.ndarray:
    """Ränge 1..N, Gleichstände erhalten den mittleren Rang."""
    x = np.asarray(x, dtype=float)
    order = x.argsort(kind="mergesort")
    r = np.empty(len(x))
    r[order] = np.arange(1, len(x) + 1)
    for u in np.unique(x):
        m = x == u
        r[m] = r[m].mean()
    return r


def spearman(a, b) -> float:
    """Rangkorrelation (Pearson-Korrelation der Ränge); NaN, wenn eine Seite konstant ist, Werte fehlen oder weniger als zwei vorliegen."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if len(a) != len(b):
        raise ValueError("gleich lange Reihen")
    if len(a) < 2 or np.isnan(a).any() or np.isnan(b).any():
        return float("nan")
    ra, rb = ranks(a), ranks(b)
    if ra.std() == 0 or rb.std() == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])


def spearman_band(count: int) -> float:
    """Grobe 95-%-Unsicherheit einer Rangkorrelation bei `count` Instanzen: 1,96 · 1,06 / √(count − 3) (nur eine Größenordnung)."""
    return 1.96 * 1.06 / math.sqrt(count - 3) if count > 3 else float("nan")


def quartiles(x) -> tuple:
    x = np.asarray(x, dtype=float)
    return float(np.percentile(x, 25)), float(np.median(x)), float(np.percentile(x, 75))


def landscape_of(s: Settings) -> L.Landscape:
    return L.landscape(make_instance(s.family, s.n, s.seed))


# ----------------------------------------------------------------------------- Zeilen für die Vergleiche

def rel(a: float, b: float) -> float:
    """(a − b) / a; NaN, wenn a = 0."""
    return (a - b) / a if a else float("nan")


def exact_row(family: str, n: int, seed: int) -> dict:
    """Eine Instanz mit aufgezähltem Optimum: Schranke, Zeilenminimum, gerundete Anordnung und Lücken."""
    inst = make_instance(family, n, seed)
    ls = L.landscape(inst)
    b = B.gilmore_lawler(inst.F, inst.D)
    st = flow_stats(inst.F)
    return {"family": family, "n": n, "seed": seed, "ref": ls.opt, "glb": b.glb, "rowmin": b.rowmin, "rounded": b.rounded_cost, "gap": rel(ls.opt, b.glb), "gap_row": rel(ls.opt, b.rowmin),
            "round_gap": (b.rounded_cost - ls.opt) / ls.opt if ls.opt else float("nan"), "sharp": b.lap == 2 * ls.opt, "valid": b.lap <= 2 * ls.opt, "fd": st["fd"], "dens": st["dens"],
            "mean_gap": ls.mean_gap, "exact": True}


def large_row(family: str, n: int, seed: int, starts: int = C.STARTS) -> dict:
    """Eine große Instanz: die beste gefundene Lösung (obere Schranke) ersetzt das Optimum."""
    inst = make_instance(family, n, seed)
    b = B.gilmore_lawler(inst.F, inst.D)
    ub, _ = B.best_found(inst.F, inst.D, seed, starts)
    st = flow_stats(inst.F)
    return {"family": family, "n": n, "seed": seed, "ref": ub, "glb": b.glb, "rowmin": b.rowmin, "rounded": b.rounded_cost, "gap": rel(ub, b.glb), "gap_row": rel(ub, b.rowmin),
            "round_gap": (b.rounded_cost - ub) / ub if ub else float("nan"), "sharp": b.lap == 2 * ub, "valid": b.lap <= 2 * ub, "fd": st["fd"], "dens": st["dens"], "exact": False}


def sweep(family: str, n: int, seeds=None) -> list:
    """Die festen Instanzen einer Familie: bei n ≤ 9 mit aufgezähltem Optimum, sonst mit der besten gefundenen Lösung."""
    if n in C.EXACT_SIZES:
        return [exact_row(family, n, s) for s in (seeds if seeds is not None else C.SWEEP_SEEDS)]
    return [large_row(family, n, s) for s in (seeds if seeds is not None else C.LARGE_SEEDS)]


def gap_summary(rows: list, key: str = "gap") -> dict:
    """Quartile und Spanne der Lücke `key`, Zahl der scharfen Treffer (Lücke 0) und ob die Schranke überall gültig war."""
    g = np.array([r[key] for r in rows], dtype=float)
    q1, med, q3 = quartiles(g)
    return {"count": len(rows), "q1": q1, "median": med, "q3": q3, "min": float(g.min()), "max": float(g.max()), "sharp": int(sum(1 for r in rows if r["sharp"])), "valid": all(r["valid"] for r in rows),
            "dens": float(np.median([r["dens"] for r in rows]))}


def pooled(by_family: dict) -> list:
    return [r for f in C.FAMILIES for r in by_family.get(f, [])]


def correlations(rows: list) -> list:
    """Rangkorrelation der Lücke mit Kennzahlen: [(Schlüssel, Name, Korrelation)]; die Kostenlücke einer Zufallsanordnung gibt es nur bei aufgezähltem Optimum."""
    gap = [r["gap"] for r in rows]
    keys = [("dens", "Dichte"), ("fd", "Flussdominanz fd")] + ([("mean_gap", "Kostenlücke einer Zufallsanordnung")] if all("mean_gap" in r for r in rows) else [])
    return [(k, name, spearman([r[k] for r in rows], gap)) for k, name in keys]


# ----------------------------------------------------------------------------- Experiment 1: eine Instanz

def instance_data(s: Settings, ls: L.Landscape | None = None) -> dict:
    """Schranke und Vergleichswert einer Instanz. n ≤ 9: `ls` ist die aufgezählte Landschaft (wird gerechnet, wenn nicht übergeben); sonst die beste von 200 Abstiegen."""
    inst = make_instance(s.family, s.n, s.seed)
    b = B.gilmore_lawler(inst.F, inst.D)
    out = {"inst": inst, "bound": b, "stats": flow_stats(inst.F), "exact": s.n in C.EXACT_SIZES}
    if out["exact"]:
        ls = ls if ls is not None else L.landscape(inst)
        out.update(ls=ls, ref=ls.opt, best=[int(x) for x in ls.optima[0]], mean=ls.mean_cost, perms=ls.perms)
    else:
        ub, p = B.best_found(inst.F, inst.D, s.seed)
        out.update(ls=None, ref=ub, best=[int(x) for x in p], mean=None, perms=math.factorial(s.n))
    out.update(gap=rel(out["ref"], b.glb), gap_row=rel(out["ref"], b.rowmin), round_gap=(b.rounded_cost - out["ref"]) / out["ref"] if out["ref"] else float("nan"))
    return out


def hand_data() -> dict:
    """Die drei Handbeispiele der README: (Instanz, L, Schranke, Optimum)."""
    out = []
    for name, flows, (rows, cols) in (("Drei Bauteile auf einer Zeile", C.HAND_FLOWS, C.HAND_GRID), ("Vier Bauteile auf dem 2×2-Raster", C.HAND_GRID_FLOWS, C.HAND_GRID_GRID),
                                      ("Vier Bauteile auf einer Zeile (mit Lücke)", C.HAND_GAP_FLOWS, C.HAND_GAP_GRID)):
        inst = hand_instance(flows, rows, cols)
        b = B.gilmore_lawler(inst.F, inst.D)
        opt = min(K.cost(p, inst.F, inst.D) for p in permutations(range(inst.n)))
        out.append({"name": name, "inst": inst, "bound": b, "opt": opt})
    return out


# ----------------------------------------------------------------------------- Verdikte

def verdict_bound(s: Settings, v: dict):
    inst, b = v["inst"], v["bound"]
    head = f"Familie **{fam(s.family)}**, {s.n} Bauteile, Raster {inst.rows}×{inst.cols}, Seed {s.seed}: "
    if v["exact"]:
        sharp = b.lap == 2 * v["ref"]
        return ("success" if sharp else "info"), (head + f"Jede der {C.n_text(v['perms'])} Anordnungen kostet mindestens **{num(b.glb)}** (Gilmore–Lawler-Schranke, ohne Aufzählung bewiesen); das aufgezählte Optimum ist **{v['ref']}**, "
                                                  f"die Lücke {pct(v['gap'], 1)} des Optimums{' (die Schranke ist scharf)' if sharp else ''}. Ohne die Zuordnung (Zeilenminimum) wäre die Schranke {num(b.rowmin)} (Lücke {pct(v['gap_row'], 1)}). "
                                                  f"Die Anordnung aus der Zuordnung kostet {b.rounded_cost}, das sind {pct(v['round_gap'], 1)} über dem Optimum.")
    lo = math.ceil(b.glb)
    return "info", (head + f"{C.n_text(v['perms'])} Anordnungen: nicht aufzählbar. Die Schranke beweist trotzdem: jede Anordnung kostet mindestens **{num(b.glb)}**{'' if float(b.glb).is_integer() else f', also mindestens {lo}'}. Die beste von {C.STARTS} steilsten Abstiegen kostet **{v['ref']}**; "
                    f"das Optimum liegt damit zwischen {lo} und {v['ref']}, die wahre Lücke ist höchstens **{pct(v['gap'], 1)}**. Ohne die Zuordnung wäre sie höchstens {pct(v['gap_row'], 1)}. "
                    f"Die Anordnung aus der Zuordnung kostet {b.rounded_cost}, das sind {pct(v['round_gap'], 1)} über der besten gefundenen Lösung.")


def verdict_gap(n: int, by_family: dict):
    summ = {f: gap_summary(r) for f, r in by_family.items() if r}
    total = sum(x["count"] for x in summ.values())
    best = min(summ, key=lambda f: summ[f]["median"])
    worst = max(summ, key=lambda f: summ[f]["median"])
    sharp = {f: x["sharp"] for f, x in summ.items() if x["sharp"]}
    valid = all(x["valid"] for x in summ.values())
    parts = "; ".join(f"{fam(f)} {pct(x['median'], 1)} ({pct(x['min'])} bis {pct(x['max'])})" for f, x in summ.items())
    sharp_txt = ("Scharf (Lücke 0) war sie nur bei " + ", ".join(f"{fam(f)} ({k} von {summ[f]['count']})" for f, k in sharp.items()) + ".") if sharp else "Scharf (Lücke 0) war sie in keiner Instanz."
    return ("success" if valid else "error"), (f"Lücke der Schranke zum aufgezählten Optimum bei n = {n}, Median und Spanne über {total} Instanzen ({summ[best]['count']} je Familie): {parts}. Am kleinsten ist sie im Median bei **{fam(best)}**, am größten bei **{fam(worst)}**. "
                                               f"{'Die Schranke lag in jeder Instanz höchstens beim Optimum (gültig).' if valid else 'ACHTUNG: in mindestens einer Instanz lag die Schranke über dem Optimum.'} {sharp_txt}")


def verdict_assignment(n: int, by_family: dict):
    summ = {f: (gap_summary(r)["median"], gap_summary(r, "gap_row")["median"]) for f, r in by_family.items() if r}
    halved = [f for f, (g, gr) in summ.items() if gr > 0 and g <= 0.6 * gr]
    same = [f for f, (g, gr) in summ.items() if abs(g - gr) < 1e-9]
    parts = "; ".join(f"{fam(f)} {pct(g, 1)} gegen {pct(gr, 1)}" for f, (g, gr) in summ.items())
    tail = ("Die Zuordnung verkleinert die Lücke bei " + ", ".join(fam(f) for f in halved) + " auf höchstens 60 % des Werts ohne Zuordnung. " if halved else "Die Zuordnung verkleinert die Lücke in keiner Familie auf 60 % des Werts ohne Zuordnung. ")
    tail += (("Bei " + ", ".join(fam(f) for f in same) + " ändert sie im Median nichts.") if same else "In jeder Familie ändert sie im Median etwas.")
    return "info", f"Lücke mit der Zuordnung gegen die ohne (Zeilenminimum), Median bei n = {n}: {parts}. {tail}"


def verdict_density(corr_by_n: dict, counts: dict):
    """corr_by_n: {n: correlations(rows)}; counts: {n: Zahl der Instanzen}. Prüft die Annahme „bei dichtem Fluss ist die Schranke schwächer“ (Rangkorrelation Lücke ~ Dichte positiv)."""
    sizes = sorted(corr_by_n)
    dens = {n: next(c for c in corr_by_n[n] if c[0] == "dens")[2] for n in sizes}
    band = {n: spearman_band(counts[n]) for n in sizes}
    parts = "; ".join(f"n = {n}: {sgn(dens[n])} ({counts[n]} Instanzen, Unsicherheit grob ±{de(band[n], 2)})" for n in sizes)
    clear = [n for n in sizes if abs(dens[n]) > band[n]]
    if not clear:
        return "warning", (f"Rangkorrelation (Spearman) der Lücke mit der Dichte des Flusses: {parts}. In keiner gerechneten Größe liegt sie außerhalb der Unsicherheit: dass die Schranke bei dichtem Fluss schwächer wird, ist in dieser Messung "
                           f"nicht nachweisbar.")
    pos = [n for n in clear if dens[n] > 0]
    where = ", ".join(f"n = {n}" for n in clear)
    claim = "Bei dichterem Fluss ist die Lücke größer" if len(pos) == len(clear) else ("Bei dichterem Fluss ist die Lücke kleiner" if not pos else "Das Vorzeichen ist uneinheitlich")
    return "info", f"Rangkorrelation (Spearman) der Lücke mit der Dichte des Flusses: {parts}. Außerhalb der Unsicherheit liegt sie nur bei {where}: {claim}. Das gilt für diese Familien und Größen."


def verdict_large(by_n: dict):
    """by_n: {n: {Familie: Zeilen}} der großen Instanzen."""
    sizes = sorted(by_n)
    med = {n: float(np.median([r["gap"] for r in pooled(by_n[n])])) for n in sizes}
    grows = len(sizes) > 1 and all(med[sizes[i + 1]] > med[sizes[i]] for i in range(len(sizes) - 1))
    parts = "; ".join(f"n = {n}: {pct(med[n], 1)} ({', '.join(f'{fam(f)} {pct(gap_summary(by_n[n][f])['median'])}' for f in C.FAMILIES if by_n[n].get(f))})" for n in sizes)
    claim = "Die ausgewiesene obere Grenze der Lücke wächst mit n" if grows else "Die ausgewiesene obere Grenze der Lücke wächst in dieser Messung nicht gleichmäßig mit n"
    return ("warning" if grows else "info"), (f"Schranke gegen die beste gefundene Lösung (beste von {C.STARTS} Abstiegen), Median der Lücke über alle Familien: {parts}. {claim}. Die Zahlen sind obere Grenzen der wahren Lücke: das Optimum ist unbekannt "
                                             f"und die gefundene Lösung kann über ihm liegen.")


def verdict_core(s: Settings, v: dict):
    gap = v["gap"]
    return "info", (f"An einer Instanz sieht man nur eine Zahl: hier liegt die Schranke {pct(gap, 1)} {'unter dem Optimum' if v['exact'] else 'unter der besten gefundenen Lösung (höchstens so viel unter dem Optimum)'}. "
                    f"Ob das typisch ist, ob die Zuordnung hilft und ob die Lücke mit dem Fluss oder mit n zusammenhängt, zeigen Experiment 2 bis 5.")


def median_of(rows: list, key: str) -> float:
    return float(np.median([r[key] for r in rows]))
