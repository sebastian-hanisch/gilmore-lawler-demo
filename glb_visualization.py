"""Plotly-Abbildungen. Alle 2D-Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

import glb_constants as C


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=380, legend_below=True):
    legend = dict(orientation="h", yanchor="top", y=-0.22, x=0) if legend_below else dict(orientation="h", yanchor="bottom", y=1.02, x=0)
    fig.update_layout(height=height + (40 if legend_below else 0), margin=dict(l=10, r=10, t=50, b=10), legend=legend, plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


# ----------------------------------------------------------------------------- Experiment 1: Matrix L und Zuordnung

def build_lower_heatmap(inst, b) -> go.Figure:
    """Die Matrix L (kleinste Kosten der übrigen Bauteile, wenn Bauteil i auf Platz k sitzt) als Heatmap; die Zuordnung der linearen Aufgabe ist grün umrandet."""
    n = inst.n
    names, places = list(inst.names), [f"Platz {k + 1}" for k in range(n)]
    fig = go.Figure(go.Heatmap(z=b.L.tolist(), x=places, y=names, colorscale=[[0, "rgba(150,150,150,0.10)"], [1, C.COLORS["line"]]], text=b.L.tolist(), texttemplate="%{text}" if n <= 12 else None,
                               hovertemplate="%{y} auf %{x}: mindestens %{z}<extra></extra>", colorbar=dict(title="L", thickness=12), xgap=2, ygap=2))
    for i in range(n):
        k = int(b.assign[i])
        fig.add_shape(type="rect", x0=k - 0.5, x1=k + 0.5, y0=i - 0.5, y1=i + 0.5, line=dict(color=C.COLORS["best"], width=3))
    fig.update_layout(title="Matrix L und gewählte Zuordnung (grün umrandet)")
    fig.update_yaxes(autorange="reversed")
    return _base(fig, height=max(320, 26 * n + 120), legend_below=False)


def build_board(inst, p, title: str) -> go.Figure:
    """Plätze als graue Quadrate, Bauteile als Punkte mit Namen auf ihrem Platz; Verbindungen mit Fluss als Linien (Dicke nach dem größten Fluss der Instanz skaliert)."""
    xs_, ys_ = inst.xy[:, 0].astype(float), -inst.xy[:, 1].astype(float)
    pos = [(xs_[int(p[i])], ys_[int(p[i])]) for i in range(inst.n)]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs_, y=ys_, mode="markers", marker=dict(symbol="square", size=34 if inst.n > 12 else 40, color="rgba(150,150,150,0.18)", line=dict(width=1, color="rgba(150,150,150,0.5)")), hoverinfo="skip", showlegend=False))
    fmax = max(1, int(inst.F.max()))
    level = lambda a, b: min(4, 1 + int(3 * int(inst.F[a, b]) / fmax))
    levels = sorted({level(a, b) for a in range(inst.n) for b in range(a + 1, inst.n) if inst.F[a, b]})
    for lv in levels:
        xs, ys = [], []
        for a in range(inst.n):
            for b in range(a + 1, inst.n):
                if inst.F[a, b] and level(a, b) == lv:
                    xs += [pos[a][0], pos[b][0], None]
                    ys += [pos[a][1], pos[b][1], None]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(width=0.6 + 1.2 * lv, color="rgba(76,120,168,0.35)"), name=("schwacher Fluss", "mittlerer Fluss", "starker Fluss", "stärkster Fluss")[lv - 1], hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[q[0] for q in pos], y=[q[1] for q in pos], mode="markers+text", text=list(inst.names), textposition="middle center", showlegend=False,
                             marker=dict(size=24 if inst.n > 12 else 28, color=C.COLORS["best"]), textfont=dict(color="white", size=10), hovertemplate="%{text}<extra></extra>"))
    fig.update_layout(title=title)
    fig.update_xaxes(visible=False, range=[xs_.min() - 0.7, xs_.max() + 0.7])
    fig.update_yaxes(visible=False, range=[ys_.min() - 0.7, ys_.max() + 0.7])
    return _base(fig, height=300, legend_below=True)


def build_cost_bar(v: dict) -> go.Figure:
    """Die Zahlen einer Instanz auf einer Achse: Schranke ohne Zuordnung, Schranke, Optimum (oder beste gefundene Lösung), gerundete Anordnung, Mittel (nur bei Aufzählung)."""
    b = v["bound"]
    rows = [("Schranke ohne Zuordnung", b.rowmin, C.COLORS["other"]), ("Gilmore–Lawler-Schranke", b.glb, C.COLORS["line"]), ("Optimum" if v["exact"] else "beste gefundene Lösung", v["ref"], C.COLORS["best"]),
            ("Anordnung aus der Zuordnung", b.rounded_cost, C.COLORS["local"])]
    if v["mean"] is not None:
        rows.append(("Mittel aller Anordnungen", v["mean"], C.COLORS["other"]))
    fig = go.Figure(go.Bar(x=[r[1] for r in rows], y=[r[0] for r in rows], orientation="h", marker_color=[r[2] for r in rows], hovertemplate="%{y}: %{x}<extra></extra>", showlegend=False,
                           text=[f"{r[1]:.1f}".replace(".0", "") for r in rows], textposition="outside"))
    fig.update_layout(title="Schranke, Optimum und gerundete Anordnung")
    fig.update_xaxes(title_text="Kosten", rangemode="tozero")
    fig.update_yaxes(autorange="reversed")
    return _base(fig, height=300, legend_below=False)


# ----------------------------------------------------------------------------- Experiment 2: Lücke je Familie

def _boxes(by_family: dict, key: str, title: str, ytitle: str) -> go.Figure:
    fig = go.Figure()
    names = [C.FAMILY_NAMES[f] for f in C.FAMILIES if by_family.get(f)]
    for f in C.FAMILIES:
        rows = by_family.get(f)
        if not rows:
            continue
        y = [100.0 * r[key] for r in rows]
        fig.add_trace(go.Box(y=y, x=[C.FAMILY_NAMES[f]] * len(y), name=C.FAMILY_NAMES[f], boxpoints="all", jitter=0.5, pointpos=0, marker=dict(color=C.COLORS["family"][f], size=6, opacity=0.7),
                             line=dict(color=C.COLORS["family"][f]), fillcolor="rgba(0,0,0,0)", hovertemplate="%{y:.1f} %<extra></extra>", showlegend=False))
    fig.update_layout(title=title)
    fig.update_xaxes(categoryorder="array", categoryarray=names)
    fig.update_yaxes(title_text=ytitle, rangemode="tozero")
    return _base(fig, legend_below=False)


def build_gap_boxes(n: int, by_family: dict) -> go.Figure:
    return _boxes(by_family, "gap", f"Lücke der Schranke zum Optimum je Instanz (n = {n})", "Lücke (% des Optimums)")


# ----------------------------------------------------------------------------- Experiment 3: mit und ohne Zuordnung

def build_assignment_bars(n: int, by_family: dict, median_of) -> go.Figure:
    """Median der Lücke je Familie: mit Zuordnung (Gilmore–Lawler) gegen ohne (Zeilenminimum). `median_of(rows, key)` liefert den Median."""
    fams = [f for f in C.FAMILIES if by_family.get(f)]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=[C.FAMILY_NAMES[f] for f in fams], y=[100 * median_of(by_family[f], "gap_row") for f in fams], name="ohne Zuordnung (Zeilenminimum)", marker_color=C.COLORS["other"]))
    fig.add_trace(go.Bar(x=[C.FAMILY_NAMES[f] for f in fams], y=[100 * median_of(by_family[f], "gap") for f in fams], name="mit Zuordnung (Gilmore–Lawler)", marker_color=C.COLORS["line"]))
    fig.update_layout(title=f"Lücke mit und ohne Zuordnung (Median, n = {n})", barmode="group")
    fig.update_yaxes(title_text="Lücke (%)", rangemode="tozero")
    return _base(fig)


# ----------------------------------------------------------------------------- Experiment 4: Lücke gegen Kennzahl

def build_density_scatter(n: int, by_family: dict, key: str, label: str) -> go.Figure:
    fig = go.Figure()
    for f in C.FAMILIES:
        rows = by_family.get(f)
        if not rows:
            continue
        fig.add_trace(go.Scatter(x=[r[key] for r in rows], y=[100.0 * r["gap"] for r in rows], mode="markers", name=C.FAMILY_NAMES[f], marker=dict(size=8, color=C.COLORS["family"][f], opacity=0.75),
                                 hovertemplate=f"{label} %{{x:.2f}}: Lücke %{{y:.1f}} %<extra>{C.FAMILY_NAMES[f]}</extra>"))
    fig.update_layout(title=f"{label} gegen Lücke (n = {n})")
    fig.update_xaxes(title_text=label)
    fig.update_yaxes(title_text="Lücke (%)", rangemode="tozero")
    return _base(fig)


def build_correlations(corr_by_n: dict) -> go.Figure:
    fig = go.Figure()
    palette = {6: "#4c78a8", 8: "#c0504d"}
    for n in sorted(corr_by_n):
        c = corr_by_n[n]
        fig.add_trace(go.Bar(x=[name for _, name, _ in c], y=[r for _, _, r in c], name=f"n = {n}", marker_color=palette.get(n, "#888"), hovertemplate="%{x}: %{y:+.2f}<extra>n = " + str(n) + "</extra>"))
    fig.update_layout(title="Rangkorrelation mit der Lücke", barmode="group")
    fig.update_yaxes(title_text="Spearman", range=[-1, 1], zeroline=True)
    fig.update_xaxes(tickangle=-15)
    return _base(fig)


# ----------------------------------------------------------------------------- Experiment 5: große Instanzen

def build_large(by_n: dict, median_of) -> go.Figure:
    """Median der Lücke gegen die beste gefundene Lösung je Familie und Größe."""
    fig = go.Figure()
    palette = {12: "#4c78a8", 16: "#b08a2e", 20: "#c0504d"}
    fams = [f for f in C.FAMILIES]
    for n in sorted(by_n):
        fig.add_trace(go.Bar(x=[C.FAMILY_NAMES[f] for f in fams if by_n[n].get(f)], y=[100 * median_of(by_n[n][f], "gap") for f in fams if by_n[n].get(f)], name=f"n = {n}", marker_color=palette.get(n, "#888")))
    fig.update_layout(title="Schranke gegen beste gefundene Lösung (Median der Lücke)", barmode="group")
    fig.update_yaxes(title_text="Lücke (höchstens, %)", rangemode="tozero")
    return _base(fig)
