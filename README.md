# Fukuoka Termite Risk Model

**A Cross-National Termite Damage Probability Model for Wooden Residential Buildings in Fukuoka Prefecture**

Sebastian Larsen · Yudane, Fukuoka, Japan · ORCID: [0009-0008-9711-9556](https://orcid.org/0009-0008-9711-9556)

Preprint: [medRxiv MEDRXIV/2026/349072](https://www.medrxiv.org/content/MEDRXIV/2026/349072)
Archive: [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.19186235.svg)](https://doi.org/10.5281/zenodo.19186235)
License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

---

## Contents

| File | Description |
|---|---|
| `termite_risk.py` | Scoring module — probabilistic termite damage risk assessment |
| `termite-methodology-paper.md` | Full methodology paper (preprint source) |
| `figure1_risk_choropleth.png` | Figure 1 — district-level termite risk choropleth, Fukuoka Prefecture |

---

## Model Overview

`termite_risk.py` implements a rule-based probabilistic risk model for termite (*Reticulitermes speratus* / 白蟻 / shiroari) structural damage in Japanese wooden residential buildings. It requires no computer vision or external API calls.

**Primary calibration source:**
国土交通省補助事業 シロアリ被害実態調査報告書 (MLIT 2013), n ≈ 5,300 wooden detached houses.
URL: https://www.mlit.go.jp/common/000171377.pdf

**Cross-national validation sources:**
- Nakashima et al. (2022), Australia–Japan comparison study (n = 14,238)
- CSIRO (2015–2021), Australian termite damage survey

**Inputs:**
- `year_built` — integer construction year
- `prefecture` — string (defaults to "fukuoka")
- `zone` — optional override for geographic species zone

**Output:**
- `risk_score` — float [0.0, 1.0], probability of structural damage
- `risk_level` — string: "low" / "medium" / "high" / "very_high"
- `confidence` — float [0.0, 1.0], model confidence given available inputs

## Usage

```python
from termite_risk import score

result = score(year_built=1975, prefecture="fukuoka")
print(result)
# {'risk_score': 0.71, 'risk_level': 'high', 'confidence': 0.85, ...}
```

---

## Citation

```
Larsen, S. (2026). A Cross-National Termite Damage Probability Model for
Wooden Residential Buildings in Fukuoka Prefecture. medRxiv.
https://doi.org/10.1101/MEDRXIV/2026/349072

Code archive: https://doi.org/10.5281/zenodo.19186235
```
