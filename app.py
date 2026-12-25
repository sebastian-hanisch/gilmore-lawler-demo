"""Die Gilmore-Lawler-Schranke - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Stück 3 der Reihe „Anordnen: relaxieren und runden“: die erste Schranke. Ohne alle Anordnungen aufzuzählen lässt sich beweisen, dass keine Anordnung billiger sein kann als ein bestimmter Wert (Gilmore–Lawler-Schranke, mit einer
linearen Zuordnung als Baustein). Gemessen wird, wie weit die Schranke unter dem Optimum liegt (bis neun Bauteile aufgezählt), ob die Zuordnung hilft, ob die Lücke am Fluss hängt und wie sie bei Instanzen wächst,
die sich nicht mehr aufzählen lassen. Aufbau und Regeln: DEMO-PLAYBOOK.md (§2).

Lauffähig mit: streamlit run app.py
"""

import pandas as pd
import streamlit as st

import glb_constants as C
from glb_evaluation import (
    Settings,
    correlations,
    de,
    fam,
    gap_summary,
    hand_data,
    instance_data,
    landscape_of,
    median_of,
    num,
    pct,
    pooled,
    spearman_band,
    sweep,
    verdict_assignment,
    verdict_bound,
    verdict_core,
    verdict_density,
    verdict_gap,
    verdict_large,
)
from glb_layout import dunkles_design, kopf_css
from glb_pdf_export import build_pdf
from glb_presets import bounds, init_session_state_defaults, load_permalink_settings, randomize_seed, sidebar_presets, sync_query_params
from glb_visualization import build_assignment_bars, build_board, build_correlations, build_cost_bar, build_density_scatter, build_gap_boxes, build_large, build_lower_heatmap

st.set_page_config(page_title="Die Gilmore–Lawler-Schranke – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner="Rechne alle Anordnungen …")
def _landscape(family, n, seed):
    return landscape_of(Settings(family, n, seed))


@st.cache_data(show_spinner=False)
def _sweep(family, n):
    return sweep(family, n)


def verdict(pair):
    kind, text = pair
    getattr(st, kind)(text)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in glb_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("📉 Die Gilmore–Lawler-Schranke")
st.markdown(
    """
**Welche Zahl lässt sich beweisen, ohne alles zu probieren?** Dieselbe Aufgabe wie in Stück 1 und 2: `n` Bauteile auf `n` Plätze, Kosten gleich der Summe aus **Fluss mal Abstand** über alle Paare. Die **Gilmore–Lawler-Schranke** rechnet für jedes Paar
(Bauteil, Platz), was die übrigen Bauteile **mindestens** kosten, und wählt dann per **linearer Zuordnung** die kleinste Summe: ein Wert, unter den keine Anordnung fallen kann, in Millisekunden, auch bei Instanzen, die sich nicht aufzählen lassen.
Gemessen wird, **wie grob** sie ist: bei bis zu neun Bauteilen gegen das aufgezählte Optimum, darüber gegen die beste gefundene Lösung. Die sechs Familien der Flussmatrix sind **eigene, einfache Erfindungen** (aus Stück 2), keine echten Platinen und keine QAPLIB-Instanzen.
Stück 3 der Reihe „Anordnen: relaxieren und runden“; Heuristiken wie Tabu-Suche und Annealing stehen in der Fall-Demo [Tor-Zuordnung](https://sebastianhanisch-dockdoor-demo.streamlit.app/).

Wer die Frage zuerst ohne Fachbegriffe verstehen will, öffnet „💬 In einfachen Worten“. Weiter unten: **fünf Experimente** (**🔬**), **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/schranke-ohne-aufzaehlen-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Gegeben sind Bauteile und ebenso viele Plätze auf einem Raster. Zwischen manchen Bauteilen läuft Verkehr, der Fluss, zwischen anderen keiner. Gesucht ist die Anordnung, bei der die Summe aus Fluss mal Abstand am kleinsten ist. Alle Anordnungen durchzuprobieren geht nur bei kleinen Aufgaben. Die Schranke geht anders vor: Für jedes Bauteil und jeden Platz rechnet sie aus, was die übrigen Bauteile mindestens kosten, wenn man vergisst, dass jeder Platz nur einmal vergeben wird. Dann wählt sie für jedes Bauteil genau einen Platz so, dass die Summe dieser Mindestwerte möglichst klein ist, und halbiert sie. Das Ergebnis ist eine Zahl, unter die keine Anordnung fallen kann. Wie nah sie am Besten liegt, messen die Experimente. Die Aufgaben sind erfunden.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/schranke-ohne-aufzaehlen-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert es", expanded=True):
    st.markdown(
        """
1. **Die Matrix `L`:** für jedes Bauteil `i` und jeden Platz `k` die kleinsten Kosten, die die übrigen Bauteile haben können, wenn `i` auf `k` sitzt: Flüsse von `i` aufsteigend, Abstände von `k` absteigend sortiert und multipliziert. Dabei wird **nicht** darauf geachtet, dass die übrigen Bauteile verschiedene Plätze brauchen: darum ist es nur ein Mindestwert.
2. **Die Zuordnung:** jedes Bauteil bekommt genau einen Platz, die Summe der `L`-Werte soll klein sein (**Ungarische Methode**). Der halbe Wert (jedes Paar kommt zweimal vor) ist die **Schranke**: keine Anordnung kostet weniger.
3. **Die Lücke:** (Optimum − Schranke) / Optimum. Bei Instanzen, die sich nicht aufzählen lassen, steht die beste gefundene Lösung (beste von 200 steilsten Abstiegen) an der Stelle des Optimums; die Lücke ist dann **höchstens** so groß.
4. **Das Runden:** die Zuordnung des linearen Zuordnungsproblems (LAP) ist selbst eine Anordnung; ihre echten Kosten sind eine **obere** Schranke.
5. **Feste Instanzen:** Vergleiche laufen über je 20 feste Seeds (n = 6, 8) oder 10 (n = 12, 16, 20), nie über einen einzelnen.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Die Instanz (Experiment 1)**")
    family = st.selectbox("Familie der Flussmatrix", C.FAMILIES, key="family_select", format_func=lambda f: C.FAMILY_NAMES[f], help="Wie der Fluss zwischen den Bauteilen verteilt ist. Die Beschreibung steht unter dem Regler.")
    st.caption(C.FAMILY_HELP[family])
    n = st.select_slider("Bauteile n", options=C.SIZES, key="n_select", help="Bis n = 9 wird alles aufgezählt (n = 9 auf Knopfdruck, rund eine Viertelminute); ab n = 12 gibt es nur die Schranke und die beste von 200 Abstiegen.")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1)
    st.button("🎲 Neue Instanz", width="stretch", on_click=randomize_seed)

sync_query_params({"family_select": family, "n_select": int(n), "seed_input": int(seed)})
settings = Settings(family, int(n), int(seed))

gated = settings.n == 9 and not st.session_state.get("n9_ok")
if gated:
    st.info("Bei n = 9 sind es 362 880 Anordnungen; die vollständige Rechnung dauert rund eine Viertelminute (auf Streamlit Cloud eher länger). Mit dem Knopf starten:")
    if st.button("⏱️ n = 9 rechnen", key="n9_button"):
        st.session_state["n9_ok"] = True
        st.rerun()
else:
    ls = _landscape(settings.family, settings.n, settings.seed) if settings.n in C.EXACT_SIZES else None
    v = instance_data(settings, ls)
    b = v["bound"]
    ref_label = "Optimum" if v["exact"] else "Beste gefundene Lösung"

    # --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

    st.markdown("## 🎯 Ergebnis")
    m1, m2, m3 = st.columns(3)
    m4, m5 = st.columns(2)
    m1.metric("Gilmore–Lawler-Schranke", num(b.glb), help="Keine Anordnung kostet weniger: ohne Aufzählung bewiesen.")
    m2.metric(ref_label, str(v["ref"]), help="Die kleinsten Kosten aller n! Anordnungen (aufgezählt, also bewiesen)." if v["exact"] else "Die beste von 200 steilsten Abstiegen aus Zufallsstarts: eine obere Schranke des Optimums, kein Beweis.")
    m3.metric("Lücke" if v["exact"] else "Lücke (höchstens)", pct(v["gap"], 1), help="(Vergleichswert − Schranke) / Vergleichswert.")
    m4.metric("Ohne Zuordnung", num(b.rowmin), delta=f"Lücke {pct(v['gap_row'], 1)}", delta_color="off", help="Zeilenminimum der Matrix L: die Schranke ohne die lineare Zuordnung.")
    m5.metric("Anordnung aus der Zuordnung", str(b.rounded_cost), delta=f"{pct(v['round_gap'], 1)} über dem Vergleichswert", delta_color="off", help="Die echten Kosten der Anordnung, die die lineare Zuordnung liefert (Runden).")
    st.plotly_chart(build_cost_bar(v), width="stretch", key="cost_chart")

    if st.button("📄 PDF des aktuellen Ergebnisses erstellen", key="pdf_make"):
        st.session_state["pdf_made"] = (settings, build_pdf(settings, v))
    made = st.session_state.get("pdf_made")
    if made and made[0] == settings:
        st.download_button("⬇️ PDF herunterladen", data=made[1], file_name="gilmore-lawler.pdf", mime="application/pdf", key="pdf_download")

    # --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

    st.markdown("## ❓ Kernfrage: Welche Zahl lässt sich beweisen, ohne alles zu probieren?")
    verdict(verdict_core(settings, v))

    st.markdown("---")

    # --- Experiment 1 ---------------------------------------------------------------------------------------------------------------------------

    st.subheader("🔬 Experiment 1: Die Schranke Schritt für Schritt")
    st.caption("Links die Matrix `L` mit der gewählten Zuordnung (grün umrandet), rechts die Anordnung der Zuordnung und die beste Anordnung (Optimum bzw. beste gefundene Lösung). Darunter drei Handbeispiele zum Nachrechnen.")
    st.plotly_chart(build_lower_heatmap(v["inst"], b), width="stretch", key="heatmap_chart")
    a1, a2 = st.columns(2)
    with a1:
        st.plotly_chart(build_board(v["inst"], [int(x) for x in b.assign], f"Anordnung aus der Zuordnung (Kosten {b.rounded_cost})"), width="stretch", key="board_rounded")
    with a2:
        st.plotly_chart(build_board(v["inst"], v["best"], f"{ref_label} (Kosten {v['ref']})"), width="stretch", key="board_best")
    verdict(verdict_bound(settings, v))
    with st.expander("Drei Handbeispiele zum Nachrechnen"):
        for h in hand_data():
            hi, hb = h["inst"], h["bound"]
            result = " (scharf)" if hb.lap == 2 * h["opt"] else f", Lücke {num(h['opt'] - hb.glb)}"
            st.markdown(f"**{h['name']}** (Plätze auf einem {hi.rows}×{hi.cols}-Raster): Schranke **{num(hb.glb)}**, Optimum **{h['opt']}**{result}.")
            st.dataframe(pd.DataFrame(hb.L, index=list(hi.names), columns=[f"Platz {k + 1}" for k in range(hi.n)]), width="stretch")

    st.markdown("---")

# --- Experimente 2 bis 4: Vergleiche mit aufgezähltem Optimum ----------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Wie weit liegt die Schranke unter dem Optimum?")
st.caption("Je Familie 20 feste Instanzen (Seeds 100000 bis 100019), alle Anordnungen aufgezählt: die Lücke der Schranke zum Optimum. Die Größe wählen und die Rechnung starten (n = 6: Sekunden, n = 8: rund vier Minuten).")
sweep_n = st.radio("Größe des Vergleichs", C.SWEEP_SIZES, key="sweep_n", horizontal=True, format_func=lambda x: f"n = {x}")
done = st.session_state.setdefault("sweeps_done", {})
if not done.get(sweep_n):
    wait = "wenige Sekunden" if sweep_n == 6 else "rund vier Minuten (auf Streamlit Cloud eher länger)"
    st.info(f"Der Vergleich für n = {sweep_n} rechnet 6 Reihen zu je 20 Instanzen und dauert {wait}. Mit dem Knopf starten:")
    if st.button(f"⏱️ Vergleich für n = {sweep_n} rechnen", key=f"sweep_button_{sweep_n}"):
        bar = st.progress(0.0, text="Rechne die Familien …")
        for i, f in enumerate(C.FAMILIES):
            _sweep(f, sweep_n)
            bar.progress((i + 1) / len(C.FAMILIES), text=f"{C.FAMILY_NAMES[f]} fertig")
        done[sweep_n] = True
        st.rerun()
else:
    by = {f: _sweep(f, sweep_n) for f in C.FAMILIES}
    st.plotly_chart(build_gap_boxes(sweep_n, by), width="stretch", key="gap_chart")
    table = []
    for f in C.FAMILIES:
        s = gap_summary(by[f])
        table.append({"Familie": fam(f), "Lücke (Median)": pct(s["median"], 1), "Quartile": f"{pct(s['q1'])} bis {pct(s['q3'])}", "Spanne": f"{pct(s['min'])} bis {pct(s['max'])}", "Scharf (Lücke 0)": f"{s['sharp']} von {s['count']}",
                      "Dichte (Median)": pct(s["dens"])})
    st.dataframe(pd.DataFrame(table), hide_index=True, width="stretch")
    verdict(verdict_gap(sweep_n, by))

    st.markdown("---")

    st.subheader("🔬 Experiment 3: Was bringt die Zuordnung?")
    st.caption("Dieselben Instanzen, die Schranke einmal mit der linearen Zuordnung (Gilmore–Lawler) und einmal ohne (Zeilenminimum der Matrix `L`).")
    st.plotly_chart(build_assignment_bars(sweep_n, by, median_of), width="stretch", key="assign_chart")
    verdict(verdict_assignment(sweep_n, by))

    st.markdown("---")

    st.subheader("🔬 Experiment 4: Hängt die Lücke am Fluss?")
    st.caption("Vermutung: Die Schranke wird bei dichtem Fluss schwächer. Ein Punkt je Instanz: Dichte (oder Flussdominanz) gegen Lücke, und die Rangkorrelation (Spearman) für alle gerechneten Größen. Die Unsicherheit steht in der Tabelle.")
    labels = {"dens": "Dichte (Anteil Paare mit Fluss)", "fd": "Flussdominanz fd"}
    pick = st.selectbox("Kennzahl im Streudiagramm", list(labels), key="predictor_select", format_func=lambda k: labels[k])
    p1, p2 = st.columns(2)
    with p1:
        st.plotly_chart(build_density_scatter(sweep_n, by, pick, labels[pick]), width="stretch", key="scatter_chart")
    corr_by_n, counts = {}, {}
    for m in C.SWEEP_SIZES:
        if done.get(m):
            rows_m = pooled({f: _sweep(f, m) for f in C.FAMILIES})
            corr_by_n[m] = correlations(rows_m)
            counts[m] = len(rows_m)
    with p2:
        st.plotly_chart(build_correlations(corr_by_n), width="stretch", key="corr_chart")
    st.dataframe(pd.DataFrame([{"Größe": f"n = {m}", "Instanzen": counts[m], "Unsicherheit grob ±": de(spearman_band(counts[m]), 2), **{name: de(r, 2) for _, name, r in corr_by_n[m]}} for m in corr_by_n]), hide_index=True, width="stretch")
    verdict(verdict_density(corr_by_n, counts))
    if len(corr_by_n) < len(C.SWEEP_SIZES):
        st.caption("Ob sich das Vorzeichen mit n ändert, zeigt erst der Vergleich für die zweite Größe: oben die andere Größe wählen und rechnen.")

st.markdown("---")

# --- Experiment 5: große Instanzen --------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 5: Jenseits der Aufzählung")
st.caption("Für n = 12, 16 und 20 gibt es keine Aufzählung: die Schranke gegen die beste gefundene Lösung (beste von 200 steilsten Abstiegen), je Familie zehn feste Instanzen. Die Lücke ist eine **obere Grenze** der wahren Lücke.")
if not st.session_state.get("large_ok"):
    st.info("Die Rechnung für n = 12, 16 und 20 dauert rund eine halbe Minute (auf Streamlit Cloud eher länger). Mit dem Knopf starten:")
    if st.button("⏱️ Große Instanzen rechnen (n = 12, 16, 20)", key="large_button"):
        bar = st.progress(0.0, text="Rechne die großen Instanzen …")
        todo = [(f, m) for m in C.LARGE_SIZES for f in C.FAMILIES]
        for i, (f, m) in enumerate(todo):
            _sweep(f, m)
            bar.progress((i + 1) / len(todo), text=f"n = {m}, {C.FAMILY_NAMES[f]} fertig")
        st.session_state["large_ok"] = True
        st.rerun()
else:
    by_n = {m: {f: _sweep(f, m) for f in C.FAMILIES} for m in C.LARGE_SIZES}
    st.plotly_chart(build_large(by_n, median_of), width="stretch", key="large_chart")
    table = []
    for m in C.LARGE_SIZES:
        for f in C.FAMILIES:
            s = gap_summary(by_n[m][f])
            r_ = median_of(by_n[m][f], "round_gap")
            table.append({"n": m, "Familie": fam(f), "Lücke höchstens (Median)": pct(s["median"], 1), "Spanne": f"{pct(s['min'])} bis {pct(s['max'])}", "Anordnung aus der Zuordnung über der besten Lösung (Median)": pct(r_)})
    st.dataframe(pd.DataFrame(table), hide_index=True, width="stretch")
    verdict(verdict_large(by_n))
    corr_large = {m: correlations(pooled(by_n[m])) for m in C.LARGE_SIZES}
    counts_large = {m: len(pooled(by_n[m])) for m in C.LARGE_SIZES}
    st.markdown("**Hängt die Lücke hier am Fluss?** Rangkorrelation der Lücke (gegen die beste gefundene Lösung) mit der Dichte und der Flussdominanz, je Größe über alle 60 Instanzen:")
    st.dataframe(pd.DataFrame([{"Größe": f"n = {m}", "Instanzen": counts_large[m], "Unsicherheit grob ±": de(spearman_band(counts_large[m]), 2), **{name: de(r, 2) for _, name, r in corr_large[m]}} for m in C.LARGE_SIZES]), hide_index=True, width="stretch")
    verdict(verdict_density(corr_large, counts_large))

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Die sechs Familien sind erfunden** | Echte Platinen oder QAPLIB-Instanzen haben andere Strukturen. Jede Aussage gilt nur für diese Familien mit diesen Parametern. | – |
| **Das Optimum ist nur bis n = 9 bekannt** | Ab n = 12 steht die beste von 200 steilsten Abstiegen an seiner Stelle: sie ist eine obere Schranke, kein Optimum. Die angegebene Lücke ist dann eine obere Grenze der wahren Lücke und ist höchstens so groß wie angegeben; wie viel kleiner die wahre Lücke ist, ist hier nicht bekannt. | Stück 8 (Branch and Bound) |
| **Eine Schranke, die einfachste** | Die Gilmore–Lawler-Schranke ist die gröbste der Schrankenleiter; stärkere (Eigenwerte, Linearisierung, Semidefinit) folgen in späteren Stücken und kosten mehr Rechenzeit. | Stück 4, 5, 7 |
| **Wenige Instanzen** | 20 Instanzen je Familie (n = 6, 8) und 10 (n ≥ 12): Unterschiede von wenigen Prozentpunkten zwischen Familien sind nicht belastbar; die Rangkorrelationen schwanken um grob ±0,19. | – |
| **Runden ist keine Suche** | Die Anordnung aus der Zuordnung ist keine gute Lösung (sie liegt weit über dem Optimum); wie gut Tabu-Suche oder Annealing sind, ist hier nicht gemessen und steht dort; ab n = 12 ist der beste Abstieg der Vergleichswert, das Runden liegt im Median 31,8 / 33,0 / 34,9 % darüber (n = 12 / 16 / 20). | Fall-Demo Tor-Zuordnung, Trajektorien-Metaheuristiken |
| **Nur das quadratische Zuordnungsproblem (QAP) in der Koopmans–Beckmann-Form** | Symmetrische Flüsse und Abstände, ganzzahlig; asymmetrische Fälle brauchen eine leicht andere Rechnung und sind hier nicht umgesetzt. | – |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/schranke-ohne-aufzaehlen-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind $n$ Bauteile mit einem Fluss zwischen je zwei Bauteilen und $n$ Plätze mit Abständen. Gesucht ist die Anordnung mit den kleinsten Kosten. Die Schranke ist eine Zahl, unter die keine Anordnung fallen kann.

| Symbol | Bedeutung |
|---|---|
| $F_{ij}$ | Fluss zwischen Bauteil $i$ und Bauteil $j$ (symmetrisch, ganzzahlig) |
| $D_{kl}$ | Abstand zwischen Platz $k$ und Platz $l$ |
| $p$, $p_i$ | die Anordnung: Bauteil $i$ sitzt auf Platz $p_i$ |
| $\mathrm{cost}(p)$ | Summe über alle Paare von Fluss mal Abstand der beiden Plätze |
| $f^{(i)}_\uparrow$ | Flüsse von Bauteil $i$ zu den anderen Bauteilen, aufsteigend sortiert |
| $d^{(k)}_\downarrow$ | Abstände von Platz $k$ zu den anderen Plätzen, absteigend sortiert |
| $L_{ik}$ | Mindestkosten der übrigen Bauteile, wenn Bauteil $i$ auf Platz $k$ sitzt und man vergisst, dass sie verschiedene Plätze brauchen |
| $\mathrm{GLB}$ | die Gilmore–Lawler-Schranke: der halbe Wert der besten Zuordnung über die Matrix $L$ |
| $\mathrm{opt}$ | kleinste Kosten über alle Anordnungen (aufgezählt, nur bis $n = 9$) |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/schranke-ohne-aufzaehlen-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Die Aufgabe (wie in Stück 1).** Symmetrischer Fluss $F \in \mathbb{N}^{n \times n}$, symmetrischer Abstand $D$ der Plätze, beide mit Diagonale 0; gesucht ist die Permutation $p$ (Bauteil $i$ auf Platz $p_i$) mit kleinsten Kosten $\mathrm{cost}(p) = \sum_{i<k} F_{ik}\, D_{p_i p_k}$.

**Die Matrix $L$.** Für Bauteil $i$ und Platz $k$ seien $f^{(i)}_\uparrow$ die Flüsse von $i$ zu den anderen Bauteilen, aufsteigend sortiert, und $d^{(k)}_\downarrow$ die Abstände von $k$ zu den anderen Plätzen, absteigend sortiert (beide ohne die Diagonale, Länge $n-1$). Dann ist
$$L_{ik} = \langle f^{(i)}_\uparrow,\; d^{(k)}_\downarrow \rangle.$$
Nach der Umordnungsungleichung ist das die kleinste Summe $\sum_{j \ne i} F_{ij}\, D_{k\,q(j)}$ über alle Zuordnungen $q$ der anderen Bauteile zu den anderen Plätzen; weil $q$ hier **nicht** mit den Plätzen der anderen Bauteile in $p$ übereinstimmen muss, ist es ein Mindestwert.

**Die Schranke.** Für jede Permutation $p$ ist $\mathrm{cost}(p) = \tfrac12 \sum_i \sum_{j \ne i} F_{ij} D_{p_i p_j} \ge \tfrac12 \sum_i L_{i p_i}$. Die kleinste rechte Seite über alle Permutationen ist ein lineares Zuordnungsproblem (LAP)
$$\mathrm{GLB} = \tfrac12 \min_{p} \sum_i L_{i p_i},$$
lösbar in $O(n^3)$ (Ungarische Methode). Die **Zeilenminimum-Schranke** $\tfrac12 \sum_i \min_k L_{ik}$ lässt die Forderung weg, dass die Plätze verschieden sind; sie ist nie größer als die GLB.

**Lücke und Runden.** Die Lücke ist $(\mathrm{opt} - \mathrm{GLB})/\mathrm{opt}$. Ohne bekanntes Optimum steht die beste gefundene Lösung $U \ge \mathrm{opt}$ an dessen Stelle: wegen $\mathrm{GLB}/U \le \mathrm{GLB}/\mathrm{opt}$ ist $(U - \mathrm{GLB})/U \ge (\mathrm{opt} - \mathrm{GLB})/\mathrm{opt}$,
also eine **obere Grenze** der wahren Lücke. Die Zuordnung $p^\ast$ des LAP ist selbst eine Anordnung; $\mathrm{cost}(p^\ast) \ge \mathrm{opt}$ ist eine obere Schranke.

**Rangkorrelation.** Spearman: Pearson-Korrelation der Ränge (Gleichstände mit mittlerem Rang), Unsicherheit grob $1{,}96 \cdot 1{,}06/\sqrt{N-3}$ (nur eine Größenordnung). Curran ([arXiv 1411.3816](https://arxiv.org/abs/1411.3816), 2015, Abschnitt 2) rechnet für die Fisher-transformierte Spearman-Korrelation $z = \operatorname{artanh}(r)\,\sqrt{(N-3)/1{,}06}$ als näherungsweise standardnormalverteilt, also mit der Streuung $\sqrt{1{,}06/(N-3)}$; die Demo nimmt 1,06 selbst für die Streuung (rund 3 % breiter) und rechnet nicht von der Fisher-Skala zurück.

**Literatur.** R. E. Burkard, E. Çela, P. M. Pardalos, L. S. Pitsoulis, [*The Quadratic Assignment Problem*](https://www.opt.math.tugraz.at/~cela/papers/qap_bericht.pdf) (Fassung der TU Graz), Abschnitt 6.1: die Gilmore–Lawler-Schranke und die Umordnungsungleichung (Proposition 6.1). P. C. Gilmore (1962), E. L. Lawler (1963) und G. H. Hardy, J. E. Littlewood, G. Pólya (1952) sind nach dieser Übersicht zitiert, nicht selbst gelesen.
Die Formeln werden durch Tests (Aufzählung an kleinen Instanzen, `scipy` für die Zuordnung) geprüft. Die Zahlen dieser Demo sind eigene Rechnungen an eigenen, erfundenen Familien.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
