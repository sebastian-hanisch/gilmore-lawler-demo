# Die Gilmore–Lawler-Schranke – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-gilmore-lawler-demo.streamlit.app/)**

Stück 3 von 15 der **Konzepte-Reihe „Anordnen: relaxieren und runden“** für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ ([Konzepte-Seite der Reihe](https://sebastianhanisch.net/konzepte-anordnen.html)). Stück 1, [QAP an einer Mini-Halle](https://github.com/sebastian-hanisch/quadratische-zuordnung-demo), und Stück 2, [Instanzstruktur und Schwierigkeit](https://github.com/sebastian-hanisch/instanzstruktur-demo), zählen alle Anordnungen auf (bis neun Bauteile). Dieses Stück macht den ersten Schritt von der Aufzählung zur **Schranke**: ein Wert, der **ohne Aufzählung** beweisbar unter dem Optimum liegt.

## Warum dieses Problem

Eine Tauschsuche findet Anordnungen, aber sie beweist nichts: ob ihre Lösung gut ist, weiß man ohne Schranke nur durch Aufzählung aller Anordnungen, und die geht nur bis etwa neun Bauteile. Die **Gilmore–Lawler-Schranke** (GLB) liefert für jede Instanz in Millisekunden eine Zahl, unter die keine Anordnung fallen kann. Die Kernfrage: **Welche Zahl lässt sich beweisen, ohne alles zu probieren, und wie grob ist sie?**

Die Messung bestätigt die Vermutung (aus Stück 1 und 2) nicht, die Schranke sei bei dichtem Fluss schwach: Über alle sechs Familien gepoolt hängt die Lücke bei sechs und acht Bauteilen nicht an der Dichte; bei zwölf und mehr Bauteilen ist die gepoolte Rangkorrelation sogar stark negativ (−0,68 / −0,71 / −0,78: dichterer Fluss, kleinere Lücke), also umgekehrt zur Vermutung. Das kann ein Familieneffekt der Gruppierung sein (je Familie nicht untersucht; die dünn besetzte Familie hat ab n = 12 die größte Lücke). Die Schranke liegt bei sechs und acht Bauteilen im Median über alle Familien 7 bis 9 % unter dem Optimum (je Familie 3 bis 17 %), sie ist nur bei dünn besetzten und wenigen starken Flüssen (viele Nullen) gelegentlich scharf, und bei Instanzen jenseits der Aufzählung wächst die ausgewiesene Lücke (eine obere Grenze der wahren) auf rund 20 %. Das sind **Befunde an sechs erfundenen Familien**, keine Sätze über Instanzen im Allgemeinen.

## Modell

- **Aufgabe** (wie in Stück 1 und 2): `n` Bauteile auf `n` Plätze, Kosten gleich der Summe über alle Paare von Fluss mal Abstand der Plätze. Die Module für Kosten, Tausch, Aufzählung und Zufall (`glb_cost.py`, `glb_landscape.py`, `glb_rng.py`) und die sechs Familien der Flussmatrix (`glb_instance.py`: Netzliste, gleichverteilt, dünn besetzt, zwei Cluster, Stern, wenige starke Flüsse) sind Kopien aus Stück 1 und 2 (Tests vergleichen die Instanzen, wenn die Schwester-Repos nebenan liegen). Die Familien sind **eigene, einfache Erfindungen**, keine echten Platinen und keine QAPLIB-Instanzen. Plätze liegen auf einem Raster (2×3, 2×4, 3×3, 3×4, 4×4, 4×5, Manhattan-Abstand).
- **Die Matrix `L`** (`glb_bound.py`): `L[i,k]` ist das kleinste Skalarprodukt der Flusszeile von Bauteil `i` (ohne `i`, aufsteigend sortiert) mit der Abstandszeile von Platz `k` (ohne `k`, absteigend sortiert): die kleinsten Kosten, die die übrigen Bauteile haben können, wenn `i` auf `k` sitzt, **wenn man vergisst, dass sie verschiedene Plätze brauchen** (Umordnungsungleichung). Jede Anordnung `p` kostet mindestens `½ · Σ_i L[i, p_i]` (die Hälfte, weil jedes Paar zweimal vorkommt).
- **Die Schranke:** die kleinste solche Summe über alle Permutationen ist ein **lineares Zuordnungsproblem (LAP)**, gelöst mit einer eigenen **Ungarischen Methode** (`glb_assignment.py`, `O(n³)`, ganzzahlig, ohne `scipy`); ihr halber Wert ist die GLB (halbzahlig). Die **Zeilenminimum-Schranke** `½ · Σ_i min_k L[i,k]` lässt die Zuordnung weg.
- **Das Runden:** die Zuordnung des LAP ist selbst eine Anordnung; ihre echten Kosten sind eine **obere** Schranke. Bei mehreren gleich guten Zuordnungen liefert die Ungarische Methode eine davon; die Zahlen unten gelten für die gelieferte.
- **Vergleichswert und Lücke:** bis `n = 9` das aufgezählte Optimum, Lücke `(Optimum − Schranke) / Optimum`. Ab `n = 12` ersetzt die **beste von 200 steilsten Abstiegen** aus Zufallsstarts das Optimum (alle Starts gleichzeitig gerechnet, bei n = 20 in etwa einer Sekunde); die Lücke `(beste Lösung − Schranke) / beste Lösung` ist dann eine **obere Grenze** der wahren Lücke.
- **Experimente:** (1) die Schranke Schritt für Schritt (Matrix `L`, Zuordnung, Handbeispiele); (2) die Lücke je Familie über 20 feste Instanzen; (3) was die Zuordnung bringt; (4) hängt die Lücke am Fluss; (5) jenseits der Aufzählung (`n` = 12, 16, 20). Formeln und Beweisskizze im 📐-Expander der App.

## Methodik

Experiment 1 rechnet **eine** Instanz (n = 6 oder 8 sofort, n = 9 auf Knopfdruck, rund eine Viertelminute; n = 12, 16, 20 sofort). Experiment 2 bis 4 rechnen auf Knopfdruck **feste Instanzen**: je Familie die Seeds 100000 bis 100019, bei n = 6 in Sekunden, bei n = 8 rund vier Minuten (120 Instanzen mit Aufzählung; Zeiten hängen vom Rechner ab und werden nicht getestet). Experiment 5 rechnet je Familie die Seeds 100000 bis 100009 für n = 12, 16 und 20 (rund eine halbe Minute). Alle Aussagen laufen über feste Seeds, nie über einen einzelnen. Die „Unsicherheit grob ±“ der Rangkorrelation ist `1,96 · 1,06 / √(N − 3)` (`spearman_band` in `glb_evaluation.py`). Curran ([arXiv 1411.3816](https://arxiv.org/abs/1411.3816), 2015, Abschnitt 2) rechnet für die Fisher-transformierte Spearman-Korrelation `z = artanh(r) · √((N − 3) / 1,06)` als näherungsweise standardnormalverteilt, also mit der Streuung `√(1,06 / (N − 3)) ≈ 1,03 / √(N − 3)`; die Demo nimmt 1,06 selbst für die Streuung (rund 3 % breiter) und rechnet nicht von der Fisher-Skala zurück, nur als Größenordnung gemeint.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen stehen in `tests/test_claims.py` (alles ist deterministisch; die Zahlen sind exakt bis auf die genannte Rundung). Reihenfolge der Familien in allen Zeilen: Netzliste, gleichverteilt, dünn besetzt, zwei Cluster, Stern, wenige starke Flüsse.

| Frage | Befund |
|---|---|
| Handbeispiele (von Hand nachrechenbar) | Drei Bauteile auf einer Zeile (Fluss A–B 5, B–C 1): Schranke 6 = Optimum 6 (`L` = 5 5 5 / 7 6 7 / 1 1 1, Zuordnung 12); Raster 2×2 (Fluss 3, 1, 2, 4): 10 = 10; vier Bauteile auf einer Zeile (Fluss A–C, A–D, B–C, B–D je 1): **Schranke 5, Optimum 6** |
| Standardinstanz (Netzliste, n = 8, Seed 35: Instanz aus Stück 1) | Schranke 27, Optimum 31 (Lücke 12,9 %); ohne Zuordnung 26 (16,1 %); die Anordnung aus der Zuordnung kostet 43 (38,7 % über dem Optimum) |
| Lücke zum aufgezähltem Optimum, n = 6 (Median [Spanne] in %, je 20 Instanzen) | 7,3 [1,3; 18,8]; 5,2 [1,4; 8,0]; 10,3 [0,0; 19,4]; 17,0 [14,1; 19,7]; 7,7 [2,4; 12,5]; 3,4 [0,0; 10,8]; über alle 120 Instanzen 7,3 % |
| Lücke, n = 8 | 9,2 [4,0; 16,3]; 7,9 [5,3; 10,9]; 6,9 [0,0; 14,0]; 9,7 [8,2; 10,5]; 13,3 [8,8; 16,9]; 6,1 [2,9; 12,2]; über alle 120 Instanzen 8,9 % |
| Gültigkeit und scharfe Treffer | in allen 240 Instanzen (n = 6, 8) liegt die Schranke höchstens beim Optimum; **scharf** (Lücke 0) war sie nur bei dünn besetzten Flüssen (n = 6: 7 von 20; n = 8: 3 von 20) und bei wenigen starken Flüssen (n = 6: 3 von 20), sonst nie |
| Lücke ohne Zuordnung (Zeilenminimum), Median in % | n = 6: 15,2 / 14,2 / 10,3 / 20,9 / 11,2 / 7,7; n = 8: 13,7 / 16,6 / 6,9 / 20,5 / 15,5 / 7,2; die Zuordnung verkleinert die Lücke auf höchstens 60 % des Werts ohne Zuordnung: bei n = 6 für Netzliste (15,2 → 7,3 %), gleichverteilte (14,2 → 5,2 %) und wenige starke Flüsse (7,7 → 3,4 %), bei n = 8 für gleichverteilte (16,6 → 7,9 %) und Cluster-Flüsse (20,5 → 9,7 %); bei dünn besetzten ändert sie im Median **nichts** (10,3 gegen 10,3 % bei n = 6, 6,9 gegen 6,9 % bei n = 8; bei n = 6 in allen 20 Instanzen kein Unterschied, bei n = 8 in 16 von 20) |
| Rangkorrelation der Lücke mit … (Spearman, 120 Instanzen, Unsicherheit grob ±0,19), n = 6 / n = 8 | Dichte +0,07 / +0,05; Flussdominanz −0,11 / −0,16; Kostenlücke einer Zufallsanordnung −0,37 / −0,35: **kein nachweisbarer Zusammenhang mit der Dichte** über alle Familien gepoolt |
| Lücke gegen die beste gefundene Lösung (obere Grenze), Median in %, je 10 Instanzen | n = 12: 12,1 / 10,2 / 16,4 / 11,6 / 15,3 / 12,8; n = 16: 16,7 / 12,9 / 22,5 / 14,4 / 18,0 / 15,7; n = 20: 20,1 / 15,1 / 28,5 / 14,6 / 19,9 / 22,5; über alle Familien 12,3 / 16,0 / 19,8 %; die Schranke war in allen 180 Instanzen gültig (geprüft nur gegen die beste gefundene Lösung, eine obere Grenze des Optimums: ein schwächerer Test als gegen das aufgezählte Optimum bei n ≤ 8); **die ausgewiesene (obere) Grenze der Lücke wächst mit n** |
| Rangkorrelation der Lücke mit der Dichte, n = 12 / 16 / 20 (je 60 Instanzen, Unsicherheit grob ±0,28) | −0,68 / −0,71 / −0,78 (dichterer Fluss, **kleinere** Lücke); mit der Flussdominanz +0,57 / +0,57 / +0,74 (über alle sechs Familien gepoolt; innerhalb einer Familie nicht untersucht) |
| Runden der Zuordnung, Median der Kosten über dem Vergleichswert | n = 8: 26,2 / 16,6 / 81,1 / 41,2 / 18,8 / 39,0 %; n = 12 / 16 / 20 über alle Familien: 31,8 / 33,0 / 34,9 %; das Optimum trifft sie bei n = 6 in 11 von 120 Instanzen, bei n = 8 in 0 von 120, die beste gefundene Lösung bei n ≥ 12 nie |
| Orakel | die Ungarische Methode gleich `scipy.optimize.linear_sum_assignment` auf Zufallsmatrizen und auf den Matrizen `L` aller Familien und Größen; Rangkorrelation gleich `scipy.stats.spearmanr`; die Schranke nie über dem aufgezählten Optimum |

**Was die Zahlen nicht sagen:** Die Familien sind erfunden; eine andere Wahl der Parameter kann die Rangfolge der Familien ändern. Die Lücken ab n = 12 sind **obere Grenzen**: das Optimum ist unbekannt und die beste gefundene Lösung kann darüber liegen, die wahre Lücke ist also höchstens so groß. Die negative Rangkorrelation bei großen Instanzen ist über alle Familien gepoolt; ob sie innerhalb einer Familie bestehen bleibt und warum die dünn besetzte Familie ab n = 12 die größte Lücke hat (bei n = 6 und 8 liegt sie im unteren bis mittleren Bereich), wurde nicht untersucht.

## Ehrliche Grenzen

- **Erfundene Familien:** keine echten Platinen, keine QAPLIB-Instanzen.
- **Optimum nur bis n = 9:** ab n = 12 steht die beste von 200 Abstiegen an seiner Stelle; Zahlen für n = 9 gibt es nur als Einzelinstanz, nicht im Vergleich.
- **Die gröbste Schranke:** stärkere (Eigenwerte, Linearisierung, semidefinit) folgen in Stück 4, 5 und 7 und kosten mehr Rechenzeit.
- **Wenige Instanzen:** 20 je Familie (n = 6, 8), 10 (n ≥ 12); die Rangkorrelationen schwanken um grob ±0,19 bzw. ±0,28, Unterschiede von wenigen Prozentpunkten zwischen Familien sind nicht belastbar.
- **Runden ist keine Suche:** die Anordnung aus der Zuordnung ist nur eine obere Schranke, weit über dem Optimum; Metaheuristiken sind hier nicht gemessen (Fall-Demo Tor-Zuordnung). Ab n = 12 ist der beste Abstieg der Vergleichswert, das Runden liegt im Median 31,8 / 33,0 / 34,9 % darüber (n = 12 / 16 / 20), bei n = 8 im Median 16,6 bis 81,1 % über dem Optimum.
- **Nur die symmetrische Koopmans–Beckmann-Form** mit ganzzahligen Flüssen und Abständen.
- **Quellen:** Die Schranke und die Umordnungsungleichung stehen in der Übersicht von Burkard, Çela, Pardalos und Pitsoulis, [*The Quadratic Assignment Problem*](https://www.opt.math.tugraz.at/~cela/papers/qap_bericht.pdf) (Fassung der TU Graz), Abschnitt 6.1; sie nennt die Schranke einfach zu berechnen, aber mit wachsendem n schnell schwächer. Gilmore (1962), Lawler (1963) und Hardy–Littlewood–Pólya (1952) sind nach dieser Übersicht zitiert, nicht selbst gelesen. Die Formeln werden außerdem durch Tests (Aufzählung, `scipy`) geprüft, die Zahlen sind eigene Rechnungen.

## Verifikation

- **Tests** (`pytest tests/`): **228 Tests**, rund vier Minuten (Windows, Python 3.14). Handwerte (die drei Handbeispiele, Kosten, Tausch-`Δ`, Matrix `L`, Zuordnung, Statistik), Eigenschaften (die Schranke ist gültig und geordnet für jede Familie, jede Anordnung kostet mindestens die halbe Summe über `L`, Invarianz unter Umnummerierung von Bauteilen und Plätzen und Skalierung des Flusses, Zuordnung gleich der Aufzählung, Abstiege enden in lokalen Optima und gleichen der Einzelrechnung), Orakel (die Aufzählung für die Gültigkeit; `scipy` für die Zuordnung, die Rangkorrelation und `quadratic_assignment`, nur mit `requirements-dev.txt`), Randfälle (ein und zwei Bauteile, Nullfluss, gleiche Flüsse, ungültige Eingaben), Verdikte an handgesetzten Werten, Abbildungen, PDF, Rauchtest und Pfade der App (jede Familie, große Instanzen, Knopf `n = 9`, beide Vergleiche), Layout, Footer und Laufzeit-Importe. `test_claims.py` rechnet die Messwerte dieser README nach (rund zwei Minuten).
- **Kopie:** Tests vergleichen die Familien mit denen von Stück 1 und 2, sofern die Schwester-Repos nebenan liegen.
- **Nicht getestet:** Zeiten; kein Mutationstest. Die Linux-CI läuft bei jedem Push mit Python 3.12; dort werden 2 Tests übersprungen, weil die Schwester-Repos fehlen.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: fünf Experimente, Grenzen, Formulierung |
| `glb_rng.py` | SplitMix64 (Kopie aus Stück 1) |
| `glb_instance.py` | Instanzen: sechs Familien der Flussmatrix, Raster, Handbeispiele |
| `glb_cost.py` | Kosten, Tausch-`Δ` (Kopie aus Stück 2) |
| `glb_landscape.py` | Aufzählung für das Optimum (Kopie aus Stück 2) |
| `glb_assignment.py` | Ungarische Methode (lineare Zuordnung), ganzzahlig |
| `glb_bound.py` | Matrix `L`, Gilmore–Lawler-Schranke, Zeilenminimum, Runden, Abstiege und beste gefundene Lösung |
| `glb_evaluation.py` | Kennzahlen der Flüsse, Zeilen für die Vergleiche, Statistik, Verdikte |
| `glb_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `glb_pdf_export.py` | PDF-Export des Ergebnisses |
| `glb_constants.py` | Größen, Familien, feste Reihen, Farben, Presets |
| `glb_presets.py` | Permalink (Begrenzen), Presets (Schnellstart in der Seitenleiste, aktives Preset hervorgehoben), Zufalls-Button |
| `glb_layout.py` | Fester Kopf (Stylesheet) |
| `requirements-dev.txt` | Laufzeit plus pytest und scipy |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Zuordnung, Schranke, Kosten, Instanzen, Landschaft, Statistik, Auswertung, Randfälle, Verdikte, Abbildungen, Presets, Layout, AppTest, Orakel, Zahlen der README, Footer, Laufzeit-Importe |

## Bewusst nicht umgesetzt

- **Stärkere Schranken:** Eigenwerte und Projektion (Stück 4), Linearisierung und Dual Ascent (Stück 5), semidefinit (Stück 7), Branch and Bound (Stück 8).
- **Doppeltstochastische Relaxation** (Stück 6) und Platzierung mit reellen Orten (Stück 9 bis 11).
- **Nachbesserung der gerundeten Anordnung per Abstieg:** wäre Suche, nicht Rundung (die Tauschsuche steht in Stück 1 und 2).
- **n = 9 im Vergleich und n = 24:** zu langsam für den Vergleich bzw. nicht gerechnet; n = 9 nur als Einzelinstanz.
- **Asymmetrische Flüsse und Abstände.**

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Streamlit Cloud: Python-Version in den App-Einstellungen prüfen (lokal Python 3.14, CI Python 3.12); der Code verwendet nur Merkmale, die in Python 3.12 laufen. <!-- lint-ok: dezimalpunkt -->

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy, pandas und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
