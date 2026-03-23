#!/usr/bin/env python3
"""
Yudane — Termite risk scoring module.

Probabilistic risk assessment for termite (白蟻 / shiroari) damage in
Japanese wooden residential buildings, based on construction year, building
age, and geographic species zone.

This module implements the Yudane termite risk engine: a rule-based
probabilistic model requiring no computer vision or external API calls.

─────────────────────────────────────────────────────────────────────────────
METHODOLOGY

1. EMPIRICAL BASIS — MLIT 2013 SURVEY

The primary calibration source is:

  国土交通省補助事業 シロアリ被害実態調査報告書
  日本長期住宅メンテナンス有限責任事業組合, 2013-03-31
  n ≈ 5,300 wooden detached houses (木造戸建て住宅), Tohoku to Kyushu

  Source: Ministry of Land, Infrastructure, Transport and Tourism (MLIT)
  URL: https://www.mlit.go.jp/common/000171377.pdf

The survey reports damage rates by building age (築年数) bifurcated by
treatment status — whether the building had maintained retreatment under
the Japan Termite Control Association (JSTCA / 公益社団法人日本しろあり
対策協会) 5-year warranty standard:

  AGE BRACKET  | UNTREATED  | RETREATED (JSTCA 5yr standard)
  ─────────────┼────────────┼──────────────────────────────
  0–4 years    | ~0.5%      | ~0.2%
  5–9 years    | 4.9%       | 0.8%
  10–19 years  | 18.9%      | 5.6%
  20–29 years  | 32.6%      | 7.5%
  30–50 years  | >50%       | 19.9%
  40–44 years  | 50.4%      | —

  Source: MLIT 2013 survey, secondary sources:
    aripro-sesco.com/probability/ (Japanese industry site citing MLIT data)
    minato-anshin.com/column/termite/termite-damage-by-age-of-building/

2. TWO-TRACK MODEL — TREATMENT ASSUMPTION FOR AKIYA

The survey bifurcates results by retreatment status. For akiya-registered
properties (空き家バンク登録物件), this module defaults to the untreated
cohort for the following reason:

  Properties registered with akiya banks have typically passed through
  periods of vacancy and disengaged ownership during which the JSTCA 5-year
  commercial retreatment cycle (¥100,000–¥200,000 per treatment) is unlikely
  to have been maintained. This is an assumption, not a verifiable fact from
  listing data alone. Where buyers can confirm retreatment within the last
  five years, the retreated cohort provides a materially lower risk estimate.

The 5-year retreatment interval is the JSTCA warranty standard, reflecting
the effective chemical lifespan of standard soil treatment (土壌処理). This
is also the bifurcation interval used by the MLIT 2013 survey methodology.

3. SPECIES — YAMATO-SHIROARI AND IE-SHIROARI

Japan's two primary structural termite species have substantially different
risk profiles:

  ヤマトシロアリ (Yamato-shiroari / Reticulitermes speratus):
    Nationwide distribution. Accounts for 92.0% of all termite damage
    recorded in the MLIT 2013 survey. Moderate-size colonies (50,000–
    300,000 workers). The dominant species for most Japanese wooden housing.

  イエシロアリ (Ie-shiroari / Coptotermes formosanus):
    Distribution restricted to warm coastal regions: Okinawa, southern
    Kyushu (including Fukuoka), coastal Shikoku and Kochi, Mie, Shizuoka,
    Kanagawa coast, Ogasawara. Accounts for approximately 8% of national
    MLIT 2013 damage records — an underrepresentation, since the national
    survey includes low-risk northern prefectures where it is absent.
    Mature colonies: up to ~10 million workers (10–20× larger than R. speratus;
    mid-stage colonies 1–5 million). Wood consumption: ~400 g/day in a mature
    colony. A single large colony can span and damage multiple adjacent buildings
    simultaneously. Described as "the most serious structural pest in Japan despite
    its restricted range" — Tsunoda (2005), Fifth ICUP Proceedings, Singapore.

  The Ie-shiroari zone flag in this module's output indicates when both
  species are potentially active. This affects damage severity more than
  infestation probability — the MLIT 2013 national damage rates include
  Fukuoka and are used as the base; the ie_shiroari_zone flag informs the
  buyer of elevated severity risk, not a probability multiplier.

4. GROUND CONTACT ADJUSTMENT

The Korean National Research Institute of Cultural Heritage (NRICH) factor
analysis of termite damage in 182 wooden heritage buildings (Kim et al.,
Forests 13(3):465, 2022) identified three statistically significant risk
factors for termite damage:

  1. Type of contact between ground and wooden structural members
  2. Number of termite-active days (temperature-driven)
  3. Proportion of surrounding forest area

Factor 1 is the dominant variable. For Japanese residential construction,
ground contact type correlates with construction era:

  Pre-1950:  Traditional 礎石 (post-on-stone) construction. Timber columns
             sit directly on stone bases; moisture accumulates at the stone-
             wood interface. Highest ground-contact risk.  (+0.06)

  1950–1979: Standard post-war 束立て (crawl space) construction. Elevated
             timber floor with ventilated sub-floor void. High humidity
             environment. Moderate ground-contact risk.   (+0.04)

  1980–1999: Transitional era. Concrete-perimeter foundation (布基礎)
             increasingly common. Reduced direct ground contact.   (+0.02)

  2000+:     ベタ基礎 (concrete slab) widely adopted after 2000 Building
             Standards Law revisions. Substantially lower ground-contact
             risk. No adjustment.                          (0.00)

5. CLIMATE CALIBRATION — KOREAN ANALOGUE

The R. speratus kyushuensis subspecies is biologically identical across
Korea and Kyushu. Korean NRICH survey data (Kim & Kim, Forests 15(4):602,
2024; Kim et al., J. National Heritage 8(1), 2023) provides:

  - Activity threshold: mean monthly temperature ≥ 11°C
  - Activity period: 209 days/year national average (2000–2019 baseline,
    Korea), approximately 220 days/year for Fukuoka's warmer climate
  - Survival range: 10–30°C optimal; colony collapse above 32°C
  - 16-day increase in annual activity period documented 1920–2019

Fukuoka's warmer climate relative to the Korean national average is already
captured implicitly in the MLIT 2013 national survey data, which includes
Fukuoka. The Korean data calibrates the species-activity parameters used
in the paper rather than requiring a separate multiplier here.

─────────────────────────────────────────────────────────────────────────────
DATA SOURCES

  - MLIT 2013 survey: 国土交通省補助事業 シロアリ被害実態調査報告書
    https://www.mlit.go.jp/common/000171377.pdf

  - JSTCA retreatment standard: Japan Termite Control Association
    (公益社団法人日本しろあり対策協会) 5-year warranty guideline

  - Species data: MLIT 2013 (92% R. speratus / 8% C. formosanus);
    Tsunoda (2005) Fifth ICUP Proceedings, Singapore;
    Su & Tamashiro (1987); Vargo et al. (2003)

  - Ground contact factor: Kim et al. (2022) Forests 13(3):465 — NRICH
    factor analysis of 182 Korean wooden heritage buildings

  - Korean activity model: Kim & Kim (2024) Forests 15(4):602;
    Kim, Im & Lee (2023) J. National Heritage 8(1):19–28

  - C. formosanus colony data: Tsunoda (2005) Fifth ICUP Proceedings,
    Singapore; IFAS/TAMU literature

─────────────────────────────────────────────────────────────────────────────
OUTPUT FORMAT (JSON)

  {
    "level":                  "very_high" | "high" | "moderate" | "low" | "negligible",
    "level_jp":               str,
    "level_label_en":         str,
    "score":                  0.0–1.0,        # untreated track (default)
    "untreated_score":        0.0–1.0,        # MLIT 2013 untreated cohort
    "treated_score":          0.0–1.0,        # MLIT 2013 retreated cohort (JSTCA 5yr)
    "treatment_track":        "untreated" | "treated",
    "year_basis":             int | null,
    "building_age_years":     int | null,
    "ie_shiroari_zone":       bool,           # true for Fukuoka / warm coastal prefectures
    "ground_adjustment":      float,          # additive score adjustment from ground contact
    "jstca_retreatment_due":  bool,           # true if age > 5 and retreatment not confirmed
    "inspection_cost_low":    int,            # yen
    "inspection_cost_high":   int,            # yen
    "treatment_cost_low":     int,            # yen
    "treatment_cost_high":    int,            # yen
    "disclaimer_en":          str,
    "disclaimer_jp":          str,
    "model_version":          "1.0.0",
    "assessed_at":            "ISO-8601 UTC"
  }

Usage:
    from scanner.termite_risk import assess_termite_risk

    result = assess_termite_risk(year_built=1972)
    # result["level"] → "very_high"
    # result["ie_shiroari_zone"] → True  (Fukuoka prefix)

Standalone:
    python3 scanner/termite_risk.py --year 1972
    python3 scanner/termite_risk.py --year 1985 --retreated
    python3 scanner/termite_risk.py --demo
"""

import argparse
import json
from datetime import datetime, timezone

MODEL_VERSION = "1.0.0"

# ── MLIT 2013 age → damage rate breakpoints ────────────────────────────────────
#
# Piecewise linear interpolation anchored to MLIT 2013 survey brackets.
# X-axis is building age in years (築年数); Y-axis is damage incidence rate.
#
# Untreated cohort (buildings outside the JSTCA 5-year retreatment standard).
# This is the default track for akiya — vacant properties are unlikely to have
# maintained a ¥100,000–¥200,000 commercial retreatment cycle.
#
# Anchors by bracket:
#   age  0 → 0.005  near-zero (initial construction treatment still active)
#   age  5 → 0.049  MLIT 5–9yr bracket: 4.9%
#   age 10 → 0.189  MLIT 10–19yr bracket: 18.9%
#   age 20 → 0.326  MLIT 20–29yr bracket: 32.6%
#   age 30 → 0.420  interpolated between 32.6% (end of 20–29yr) and 50.4% (40yr)
#   age 40 → 0.502  MLIT 40–44yr bracket: 50.2–50.4%
#   age 55 → 0.575  extrapolated for 50+yr bracket (MLIT does not report separately)
#   age 80 → 0.610  plateau — survival-bias effect on standing stock

UNTREATED_BREAKPOINTS = [
    # (age_years, damage_rate)
    (0,  0.005),
    (5,  0.049),
    (10, 0.189),
    (20, 0.326),
    (30, 0.420),
    (40, 0.502),
    (55, 0.575),
    (80, 0.610),
]

# Treated cohort (buildings with confirmed retreatment within JSTCA 5-year cycle).
# Anchors:
#   age  0 → 0.002  essentially zero under active warranty
#   age  5 → 0.008  MLIT 5–9yr retreated: 0.8%
#   age 10 → 0.056  MLIT 10–19yr retreated: 5.6%
#   age 20 → 0.075  MLIT 20–29yr retreated: 7.5%
#   age 40 → 0.199  MLIT 30–50yr retreated: 19.9% (bracket midpoint ~40yr)
#   age 55 → 0.270  extrapolated
#   age 80 → 0.310  plateau

TREATED_BREAKPOINTS = [
    # (age_years, damage_rate)
    (0,  0.002),
    (5,  0.008),
    (10, 0.056),
    (20, 0.075),
    (40, 0.199),
    (55, 0.270),
    (80, 0.310),
]


def _interpolate(age: int, breakpoints: list[tuple[int, float]]) -> float:
    """
    Piecewise linear interpolation of damage rate from building age.

    Returns float 0.0–1.0. Clamps to the final breakpoint value for ages
    beyond the last anchor.
    """
    prev_age, prev_rate = breakpoints[0]
    for bp_age, bp_rate in breakpoints[1:]:
        if age <= bp_age:
            if bp_age == prev_age:
                return bp_rate
            frac = (age - prev_age) / (bp_age - prev_age)
            return prev_rate + frac * (bp_rate - prev_rate)
        prev_age, prev_rate = bp_age, bp_rate
    return breakpoints[-1][1]


# ── Ground contact adjustment ──────────────────────────────────────────────────
#
# Additive score adjustment based on estimated ground-to-wood contact type,
# inferred from construction era. Justified by Kim et al. (2022) Forests
# 13(3):465 — the single strongest statistical predictor of termite damage
# in wooden buildings after activity-day count.
#
# Japanese construction era → estimated contact type:
#   Pre-1950:  礎石 (post-on-stone) — direct stone–timber interface, high moisture
#   1950–1979: 束立て (crawl space) — elevated but humid sub-floor void
#   1980–1999: 布基礎 (perimeter concrete) — reduced contact
#   2000+:     ベタ基礎 (concrete slab) — low contact, Building Standards revision

_GROUND_ADJUSTMENTS = [
    # (year_built_threshold, additive_adjustment)
    # Buildings constructed BEFORE this year receive this adjustment.
    (1950, 0.06),   # 礎石 / direct stone bearing
    (1980, 0.04),   # 束立て / crawl space
    (2000, 0.02),   # 布基礎 / perimeter concrete
    (9999, 0.00),   # ベタ基礎 / slab
]


def _ground_adjustment(year_built: int) -> float:
    """Return additive score adjustment for estimated ground contact type."""
    for threshold, adj in _GROUND_ADJUSTMENTS:
        if year_built < threshold:
            return adj
    return 0.00


# ── Species zone ───────────────────────────────────────────────────────────────
#
# Ie-shiroari (Coptotermes formosanus) distribution in Japan:
# Confirmed in: Okinawa, southern Kyushu (Fukuoka, Saga, Nagasaki, Kumamoto,
# Oita, Miyazaki, Kagoshima), Kochi, Mie, coastal Wakayama, Shizuoka,
# Kanagawa (coastal), Ogasawara. Absent from: Tohoku, Hokkaido, most of
# northern and inland Honshu.
#
# Source: Tsunoda (2003) ICUP; MLIT 2013 survey species breakdown.
#
# All Yudane properties are currently in Fukuoka prefecture — confirmed
# C. formosanus territory. This flag is included for portability to future
# prefectures.

_IE_SHIROARI_PREFECTURES = {
    "福岡", "fukuoka",
    "佐賀", "saga",
    "長崎", "nagasaki",
    "熊本", "kumamoto",
    "大分", "oita",
    "宮崎", "miyazaki",
    "鹿児島", "kagoshima",
    "沖縄", "okinawa",
    "高知", "kochi",
    "三重", "mie",
    "静岡", "shizuoka",
}

_DEFAULT_PREFECTURE = "福岡"  # All current Yudane properties are in Fukuoka


def _is_ie_shiroari_zone(prefecture: str | None) -> bool:
    """Return True if the property is in confirmed C. formosanus territory."""
    pref = (prefecture or _DEFAULT_PREFECTURE).strip().lower()
    return any(pref in name.lower() or name.lower() in pref
               for name in _IE_SHIROARI_PREFECTURES)


# ── Risk level thresholds ──────────────────────────────────────────────────────

RISK_LEVELS = [
    # (min_score_inclusive, level_key, label_en, label_jp)
    (0.45, "very_high", "Very High Risk",  "非常に高いリスク"),
    (0.25, "high",      "High Risk",       "高いリスク"),
    (0.10, "moderate",  "Moderate Risk",   "中程度のリスク"),
    (0.03, "low",       "Low Risk",        "低いリスク"),
    (0.00, "negligible","Negligible Risk", "極めて低いリスク"),
]


def _score_to_level(score: float) -> tuple[str, str, str]:
    """Return (level_key, label_en, label_jp) for a given score."""
    for threshold, key, en, jp in RISK_LEVELS:
        if score >= threshold:
            return key, en, jp
    return "negligible", "Negligible Risk", "極めて低いリスク"


# ── Cost estimation ────────────────────────────────────────────────────────────
#
# Inspection costs (JSTCA-certified 防除施工士):
#   Standard pre-purchase termite inspection (公益社団法人日本しろあり対策協会
#   認定施工士による蟻害診断):
#     Small property (<80 m²):   ¥15,000–¥25,000
#     Medium (80–150 m²):        ¥20,000–¥35,000
#     Large (>150 m²):           ¥25,000–¥50,000
#
# Treatment costs depend on damage level:
#   Preventive soil treatment (土壌処理, no active infestation):
#     ¥80,000–¥200,000 (typical 100 m² house)
#   Active infestation — treatment only (baiting system or injection):
#     ¥150,000–¥400,000
#   Treatment + structural repair (minor damage):
#     ¥300,000–¥800,000
#   Treatment + structural repair (major damage, typically buildings >40yr):
#     ¥500,000–¥2,000,000
#   Ie-shiroari (C. formosanus): add 30–50% to upper bound — larger colonies
#     require more extensive treatment; tent fumigation may be required
#     for severe infestations: ¥300,000–¥800,000 fumigation alone.
#
# These are indicative buyer-disclosure ranges. Actual costs depend on
# infestation extent, contractor, and local rates.


def _estimate_inspection_cost(area_m2: float | None) -> tuple[int, int]:
    """Return (low_yen, high_yen) inspection cost estimate."""
    if area_m2 is None:
        return 15_000, 50_000
    if area_m2 < 80:
        return 15_000, 25_000
    elif area_m2 < 150:
        return 20_000, 35_000
    else:
        return 25_000, 50_000


def _estimate_treatment_cost(
    score: float,
    area_m2: float | None,
    ie_shiroari: bool,
) -> tuple[int, int]:
    """
    Return (low_yen, high_yen) treatment cost estimate.

    Scales with risk level (proxy for likely damage extent) and area.
    Ie-shiroari zone adds to the upper bound.
    """
    area_factor = max(1.0, (area_m2 or 100) / 100)

    if score < 0.10:
        # Low / negligible — likely preventive only
        low  = int(80_000  * area_factor)
        high = int(200_000 * area_factor)
    elif score < 0.25:
        # Moderate — possible active treatment needed
        low  = int(150_000 * area_factor)
        high = int(500_000 * area_factor)
    elif score < 0.45:
        # High — treatment + likely some repair
        low  = int(300_000 * area_factor)
        high = int(800_000 * area_factor)
    else:
        # Very High — treatment + significant structural repair likely
        low  = int(500_000 * area_factor)
        high = int(2_000_000 * area_factor)

    if ie_shiroari and score >= 0.25:
        # C. formosanus colonies are larger; upper bound elevated
        high = int(high * 1.4)

    return low, min(high, 3_000_000)


# ── Disclaimer text ────────────────────────────────────────────────────────────

_DISCLAIMER_EN = (
    "This assessment is a probabilistic risk indicator based on building age, "
    "construction era, and species zone. It is not a professional termite "
    "inspection and cannot confirm or exclude the presence of termite damage "
    "or active infestation. A pre-purchase inspection by a JSTCA-certified "
    "termite control operator (公益社団法人日本しろあり対策協会 認定施工士) is "
    "strongly recommended for all wooden properties built before 1990. "
    "Treatment history, sub-floor conditions, and surrounding environment "
    "materially affect actual risk and cannot be assessed from listing data alone."
)

_DISCLAIMER_JP = (
    "この評価は、築年数・建築年代・生息種ゾーンに基づく確率的リスク指標です。"
    "専門家による蟻害診断ではなく、シロアリ被害または現在の蟻害の有無を確認・否定"
    "するものではありません。1990年以前に建築された木造物件については、"
    "公益社団法人日本しろあり対策協会の認定施工士による事前調査を強くお勧めします。"
    "防除履歴・床下環境・周辺環境によって実際のリスクは大きく異なり、"
    "物件情報のみからは評価できません。"
)

_IE_SHIROARI_NOTE_EN = (
    "This property is in Coptotermes formosanus (イエシロアリ) territory. "
    "If infestation occurs, damage can be substantially more extensive than typical "
    "R. speratus (ヤマトシロアリ) infestation: established C. formosanus colonies "
    "reach 1–8 million workers in field conditions (laboratory upper bounds ~10M), "
    "and a single large colony can span multiple adjacent buildings. "
    "Tent fumigation may be required for established infestations."
)

_IE_SHIROARI_NOTE_JP = (
    "この物件はイエシロアリ（Coptotermes formosanus）の生息域内にあります。"
    "被害が発生した場合、成熟したコロニーは100〜500万匹に達し、複数棟に"
    "またがる被害を引き起こす可能性があります。ヤマトシロアリの10〜20倍の"
    "規模の被害になることがあり、テント燻蒸が必要になる場合があります。"
)


# ── Public API ─────────────────────────────────────────────────────────────────

def assess_termite_risk(
    year_built: int | None,
    area_m2: float | None = None,
    prefecture: str | None = None,
    retreated_within_5yr: bool = False,
) -> dict:
    """
    Compute a termite risk assessment for a Japanese wooden building.

    Parameters
    ----------
    year_built : int | None
        Year construction was completed. The primary scoring input.
        If None, score is set to the maximum uncertainty level (moderate,
        score=0.40) with an explicit unknown flag.
    area_m2 : float | None
        Total floor area in square metres. Used for cost estimation only;
        does not affect risk score.
    prefecture : str | None
        Prefecture name (Japanese or romaji). Used to determine species zone.
        Defaults to Fukuoka (all current Yudane properties). Pass explicitly
        if extending to other prefectures.
    retreated_within_5yr : bool
        True if the property is known to have had professional termite
        retreatment within the last 5 years (JSTCA standard). When True,
        the treated cohort rates are used as the primary score. Default is
        False (untreated assumption for akiya).

    Returns
    -------
    dict
        JSON-serialisable assessment dict. See module docstring for schema.
    """
    assessed_at = datetime.now(timezone.utc).isoformat()
    current_year = datetime.now().year

    # ── Building age ───────────────────────────────────────────────────────────
    if year_built is not None:
        building_age = max(0, current_year - year_built)
    else:
        building_age = None

    # ── Species zone ───────────────────────────────────────────────────────────
    ie_shiroari = _is_ie_shiroari_zone(prefecture)

    # ── Base scores (both tracks) ──────────────────────────────────────────────
    if building_age is None:
        # No year — use moderate uncertainty score
        untreated_base = 0.40
        treated_base   = 0.12
        ground_adj     = 0.02  # conservative default
        year_note      = "year_unknown"
    else:
        untreated_base = _interpolate(building_age, UNTREATED_BREAKPOINTS)
        treated_base   = _interpolate(building_age, TREATED_BREAKPOINTS)
        ground_adj     = _ground_adjustment(year_built)
        year_note      = None

    # ── Apply ground contact adjustment ───────────────────────────────────────
    untreated_score = min(0.95, untreated_base + ground_adj)
    treated_score   = min(0.95, treated_base   + ground_adj)

    # ── Select active track ────────────────────────────────────────────────────
    track = "treated" if retreated_within_5yr else "untreated"
    score = treated_score if retreated_within_5yr else untreated_score

    # ── Risk level ─────────────────────────────────────────────────────────────
    level_key, level_en, level_jp = _score_to_level(score)

    # ── JSTCA retreatment flag ─────────────────────────────────────────────────
    # True if the building is old enough that retreatment would be due and
    # it has not been confirmed as retreated.
    jstca_due = (building_age is not None and building_age >= 5
                 and not retreated_within_5yr)

    # ── Cost estimates ─────────────────────────────────────────────────────────
    inspection_low,  inspection_high  = _estimate_inspection_cost(area_m2)
    treatment_low,   treatment_high   = _estimate_treatment_cost(score, area_m2, ie_shiroari)

    result = {
        "level":                 level_key,
        "level_jp":              level_jp,
        "level_label_en":        level_en,
        "score":                 round(score, 4),
        "untreated_score":       round(untreated_score, 4),
        "treated_score":         round(treated_score, 4),
        "treatment_track":       track,
        "year_basis":            year_built,
        "building_age_years":    building_age,
        "ie_shiroari_zone":      ie_shiroari,
        "ground_adjustment":     round(ground_adj, 3),
        "jstca_retreatment_due": jstca_due,
        "inspection_cost_low":   inspection_low,
        "inspection_cost_high":  inspection_high,
        "treatment_cost_low":    treatment_low,
        "treatment_cost_high":   treatment_high,
        "disclaimer_en":         _DISCLAIMER_EN,
        "disclaimer_jp":         _DISCLAIMER_JP,
        "model_version":         MODEL_VERSION,
        "assessed_at":           assessed_at,
    }

    if year_note:
        result["year_note"] = year_note

    if ie_shiroari:
        result["ie_shiroari_note_en"] = _IE_SHIROARI_NOTE_EN
        result["ie_shiroari_note_jp"] = _IE_SHIROARI_NOTE_JP

    return result


def format_risk_summary(result: dict, language: str = "en") -> str:
    """
    Return a human-readable one-paragraph summary of the risk assessment.

    Parameters
    ----------
    result : dict
        Output of assess_termite_risk().
    language : str
        "en" for English, "ja" for Japanese.
    """
    level   = result["level_label_en"]
    year    = result["year_basis"]
    age     = result["building_age_years"]
    score   = f"{result['score'] * 100:.0f}%"
    track   = result["treatment_track"]
    inspect = f"¥{result['inspection_cost_low']:,}–¥{result['inspection_cost_high']:,}"
    treat   = f"¥{result['treatment_cost_low']:,}–¥{result['treatment_cost_high']:,}"

    if language == "ja":
        year_str  = f"{year}年建築" if year else "建築年不明"
        age_str   = f"（築{age}年）" if age is not None else ""
        track_str = "防除未実施（推定）" if track == "untreated" else "直近5年以内に防除済"
        lines = [
            f"シロアリリスク評価: {result['level_jp']}（スコア {score}）",
            f"根拠: {year_str}{age_str}、{track_str}",
        ]
        if result.get("ie_shiroari_zone"):
            lines.append("⚠ イエシロアリ生息域 — 被害発生時の規模に注意")
        if result.get("jstca_retreatment_due"):
            lines.append("• 日本しろあり対策協会の5年定期防除が未確認")
        lines.append(f"蟻害診断費用の目安: {inspect}")
        lines.append(f"防除・補修費用の目安: {treat}")
        lines.append(result["disclaimer_jp"])
        return "\n".join(lines)

    year_str  = f"built {year}" if year else "year unknown"
    age_str   = f", {age} years old" if age is not None else ""
    track_str = "untreated assumption" if track == "untreated" else "retreated within 5yr"
    lines = [
        f"Termite Risk: {level} (score {score})",
        f"Basis: {year_str}{age_str} — {track_str}",
    ]
    if result.get("ie_shiroari_zone"):
        lines.append("⚠ Ie-shiroari (C. formosanus) zone — damage can be 10–20× more extensive if infested")
    if result.get("jstca_retreatment_due"):
        lines.append("• JSTCA 5-year retreatment not confirmed — untreated rates applied")
    lines.append(f"Inspection estimate: {inspect}")
    lines.append(f"Treatment estimate: {treat}")
    lines.append(result["disclaimer_en"])
    return "\n".join(lines)


# ── CLI ────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Yudane termite risk scoring — standalone test",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--year",      type=int,   help="Year built")
    parser.add_argument("--area",      type=float, default=None, help="Floor area in m²")
    parser.add_argument("--pref",      type=str,   default=None, help="Prefecture (default: 福岡)")
    parser.add_argument("--retreated", action="store_true",
                        help="Confirmed retreatment within last 5 years (JSTCA standard)")
    parser.add_argument("--json",      action="store_true",  help="Output raw JSON")
    parser.add_argument("--lang",      choices=["en", "ja"], default="en")
    parser.add_argument("--demo",      action="store_true",
                        help="Print assessment for representative cases")

    args = parser.parse_args()

    if args.demo:
        demo_cases = [
            (1952, None,  False, "Pre-1950 construction (Very High)"),
            (1968, None,  False, "1968 — typical rural akiya (Very High)"),
            (1978, 85.0,  False, "1978 — post-war wooden (Very High)"),
            (1988, 90.0,  False, "1988 — high risk (High)"),
            (1998, 100.0, False, "1998 — moderate (High)"),
            (2006, 95.0,  False, "2006 — untreated (Moderate)"),
            (2006, 95.0,  True,  "2006 — retreated within 5yr (Low)"),
            (2016, 80.0,  False, "2016 — recent build (Low)"),
            (None, None,  False, "Year unknown"),
        ]
        for year, area, retreated, label in demo_cases:
            r = assess_termite_risk(year, area, retreated_within_5yr=retreated)
            print(f"\n{'─' * 60}")
            print(f"Case: {label}")
            print(format_risk_summary(r, "en"))
        return

    result = assess_termite_risk(
        year_built=args.year,
        area_m2=args.area,
        prefecture=args.pref,
        retreated_within_5yr=args.retreated,
    )

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_risk_summary(result, args.lang))


if __name__ == "__main__":
    main()
