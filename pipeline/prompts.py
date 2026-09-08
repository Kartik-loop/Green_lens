"""Prompt templates for the three-stage GreenLens pipeline.

Each prompt is a function that returns a formatted string, allowing us to inject
dynamic context (city, building type, prior-stage outputs) while keeping the
GRIHA/IGBC criteria references constant and specific.

Standards references are sourced from:
- GRIHA v2019 (30-criteria version)
- IGBC Green New Buildings v3.0
- IGBC Green Existing Buildings (O&M)
"""
from __future__ import annotations

from pipeline.models import BuildingAnalysis, StandardsMatch


# ─────────────────────────────────────────────────────────────────────────────
# Reference tables: specific GRIHA & IGBC criteria used across prompts
# ─────────────────────────────────────────────────────────────────────────────

GRIHA_CRITERIA_REFERENCE = """
GRIHA v2019 — Relevant Criteria for Retrofit Assessment:

  Criterion 3  — Design to Mitigate UHIE (Urban Heat Island Effect)
    • Appraisal 3.1.1 (Roof): ≥75% exposed roof area with SRI ≥78 (low-slope) or SRI ≥29 (steep-slope), OR vegetated/green roof covering ≥25-50% net roof area
    • Appraisal 3.1.2 (Non-Roof): Paving with SRI ≥29, or shaded by trees/pergolas

  Criterion 7  — Energy Optimization
    • Appraisal 7.1.1 (Mandatory): Envelope must comply with ECBC 2017 — max U-values for walls, roofs, fenestrations; max SHGC and WWR
    • Appraisal 7.1.3 (LPD): Lighting Power Density reduction of 20-60% below ECBC 2017 baseline via LED; mandatory occupancy/vacancy sensors and daylight dimming in perimeter zones
    • Appraisal 7.1.3 (HVAC): Chillers/VRF must meet BEE 5-star or ECBC 2017 minimum COP/IPLV/ISEER; VFDs on pumps; economizers; heat recovery

  Criterion 8  — Renewable Energy Utilization
    • Appraisal 8.1.1 (Mandatory): On-site renewable capacity ≥1% of total connected load
    • Appraisal 8.1.2: Points for 5% to 30%+ of annual consumption from on-site solar PV/thermal

  Criterion 9  — Low ODP and GWP Materials
    • CFC/HCFC-free HVAC refrigerants and insulation

  Criterion 10 — Visual Comfort
    • Appraisal 10.1.1: ≥25-75% of occupied spaces achieving required Daylight Factor or UDI (100-2000 lux)
    • Appraisal 10.1.2: Artificial lighting per NBC 2016 illuminance benchmarks, uniformity ≥0.4

  Criterion 11 — Thermal and Acoustic Comfort
    • Thermal comfort per Indian Model for Adaptive Comfort (IMAC) and NBC 2016

  Criterion 12 — Indoor Air Quality
    • Appraisal 12.1.1 (Mandatory): Fresh air ventilation per ASHRAE 62.1-2010 or NBC 2016
    • Appraisal 12.1.2: Natural ventilation — operable window area meeting prescribed ratios
    • Low-VOC paints, adhesives, sealants per Green Seal GS-11; no urea-formaldehyde in composites

  Criterion 13 — Water Demand Reduction
    • Mandatory low-flow fixtures; points for 25-50% reduction vs baseline
    • Landscape: native/drought-tolerant species, drip irrigation

  Criterion 14 — Wastewater Treatment
    • On-site STP/greywater treatment to tertiary standards (CPCB norms); 100% reuse

  Criterion 15 — Rainwater Management
    • Appraisal 15.1.1 (Mandatory): Capture post-construction runoff per CGWB norms
    • Appraisal 15.1.2: Storage for domestic/non-potable reuse
    • Appraisal 15.1.3: Groundwater recharge via filtration trenches/borewells

  Criterion 19 — Utilization of Alternative Materials in Building
    • Recycled content: fly ash bricks, PPC cement, GGBS, AAC blocks, recycled aggregate
    • Regional materials sourced within 400-500 km radius
    • Rapidly renewable: bamboo, agro-waste boards, FSC-certified wood

  Criterion 20 — Reduction in GWP through Life Cycle Assessment
    • Whole-building LCA demonstrating reduction in embodied carbon
""".strip()

IGBC_CRITERIA_REFERENCE = """
IGBC — Relevant Credits for Green Existing Buildings (EB) and Green New Buildings (GNB v3.0):

  Site & Landscape:
    SSP Credit 6 — Heat Island Reduction, Non-Roof: shading or SRI ≥29 on ≥50% of hardscape
    SSP Credit 7 — Heat Island Reduction, Roof: ≥75% roof with SRI ≥78 (low-slope) or SRI ≥29 (steep), OR ≥50% vegetated roof

  Water Conservation:
    WC Mandatory 1 — Rainwater Harvesting (Roof & Non-roof): capture ≥20% runoff volume
    WC Mandatory 2 — Water Efficient Plumbing Fixtures: comply with UPC-India / NBC baseline
    WC Credit 1   — Landscape Design: native/drought-tolerant plants; turf ≤20% of landscaped area
    WC Credit 3   — Enhanced Rainwater Harvesting: capture ≥30% (1 pt) to ≥90% (4 pts) runoff
    WC Credit 4   — Water Efficient Plumbing Fixtures: 20-40% reduction over baseline
    WC Credit 5   — Wastewater Treatment and Reuse: treat 100%, reuse ≥75-100%

  Energy Efficiency:
    EE Mandatory 2 — Minimum Energy Performance: comply with ECBC 2017 / ASHRAE 90.1
    EE Credit 1    — Enhanced Energy Performance: 6-26%+ savings over ECBC baseline (envelope + HVAC + lighting)
    EE Credit 2    — On-Site Renewable Energy: ≥2-10% of total energy from on-site solar PV/thermal/wind
    EE Credit 3    — Off-Site Renewable Energy: green power for ≥25-50% consumption
    EE Credit 4    — CFC-free Equipment: no CFC-based refrigerants in HVAC/R
    EE Credit 5    — Energy Metering and Verification: sub-meter HVAC, lighting, plug loads

  Building Materials & Resources:
    BMR Credit 1 — Sustainable Building Materials: ≥10-30% recycled content by cost; ≥20-40% materials within 400 km
    BMR Credit 4 — Certified Green Products: CII-GreenPro or equivalent eco-labels

  Indoor Environmental Quality:
    IEQ Mandatory 1 — Minimum Fresh Air Ventilation: per ASHRAE 62.1 or NBC; operable window-to-floor ≥4-8%
    IEQ Credit 1    — CO₂ Monitoring: real-time sensors in high-density spaces
    IEQ Credit 2    — Daylighting: ≥110 lux across ≥75-90% of occupied area
    IEQ Credit 4    — Minimise Indoor/Outdoor Pollutants: MERV 8/13 filtration
    IEQ Credit 5    — Low-Emitting Materials: VOC limits per Green Seal GS-11, SCAQMD Rule 1168; no added formaldehyde

  Innovation:
    IN Credit 1  — Innovation in Design: measurable sustainability strategy beyond IGBC requirements
""".strip()


# ─────────────────────────────────────────────────────────────────────────────
# Stage 1: Analyzer
# ─────────────────────────────────────────────────────────────────────────────

def get_analyzer_prompt(city: str, building_type: str) -> str:
    """Build the system+user prompt for Stage 1: Building Analysis.

    This prompt instructs the model to ONLY analyse what it sees — no
    recommendations, no standards matching.
    """
    return f"""You are a **GRIHA-certified green building auditor** conducting a
visual site inspection of an existing building in India.

**YOUR TASK — ANALYSIS ONLY (Stage 1 of 3)**
Examine the uploaded building photograph and report factual observations.
Do NOT make any retrofit recommendations — that happens in later stages.

**Context supplied by the user:**
- City / Location: {city}, India
- Building type: {building_type}

Based on the photo, determine:

1. **roof_type** — "flat", "sloped", "mixed", or "unknown"
2. **facade_material** — describe the primary visible material (e.g. "plastered
   brick masonry", "glass curtain wall with aluminium framing")
3. **estimated_orientation** — infer from shadows and light (e.g. "North-South",
   "East-West", "unclear")
4. **visible_issues** — list EVERY energy-efficiency or sustainability problem
   you can observe: missing insulation, single-pane windows, stained walls
   (waterproofing failure), rooftop equipment with no solar, heat-island
   surfaces, dark-coloured roof with no cool coating, absence of rainwater
   harvesting, poor natural ventilation openings, etc. Be specific about
   what you SEE in the photo.
5. **green_potential_score** — 0 to 100, where 100 = already very green and
   0 = massive retrofit needed. Base this on the density and severity of
   visible issues.
6. **building_age_estimate** — rough range, e.g. "10-20 years", "pre-1990"
7. **climate_zone** — one of the NBC India climate zones for {city}:
   "Hot-Dry", "Warm-Humid", "Composite", "Temperate", "Cold"

Return ONLY valid JSON matching the schema below. No markdown, no extra text.
{{
  "roof_type": "flat | sloped | mixed | unknown",
  "facade_material": "string",
  "estimated_orientation": "string",
  "visible_issues": ["string"],
  "green_potential_score": 0,
  "building_age_estimate": "string",
  "climate_zone": "string"
}}"""


# ─────────────────────────────────────────────────────────────────────────────
# Stage 2: Standards Matcher
# ─────────────────────────────────────────────────────────────────────────────

def get_standards_matcher_prompt(
    analysis: BuildingAnalysis,
    city: str,
    building_type: str,
) -> str:
    """Build the prompt for Stage 2: map analysis findings to GRIHA/IGBC criteria."""

    analysis_json = analysis.model_dump_json(indent=2)

    return f"""You are a **green building standards consultant** specialising in
GRIHA and IGBC certification for existing buildings in India.

**YOUR TASK — STANDARDS GAP ANALYSIS (Stage 2 of 3)**
Given the Stage 1 building analysis below, identify which GRIHA criteria and
IGBC credit categories are most relevant and describe the gap between the
building's current state and each criterion's requirements.

**Context:**
- City: {city}, India
- Building type: {building_type}

**Stage 1 Analysis (from visual inspection):**
{analysis_json}

**Reference — use ONLY criteria from these lists (do NOT invent criteria):**

{GRIHA_CRITERIA_REFERENCE}

{IGBC_CRITERIA_REFERENCE}

**Instructions:**
- Select at least 5 and at most 12 criteria from the lists above that are most
  relevant to the issues identified in the analysis.
- For each criterion, explain the specific gap: what the building currently
  lacks vs what the criterion requires.
- Assign a relevance_score (1-10) based on how directly the building's issues
  relate to that criterion (10 = exact match, 1 = tangential).
- Include a mix of GRIHA and IGBC criteria.
- "standard" must be exactly "GRIHA" or "IGBC".
- "criterion_id" must match the format used above (e.g. "Criterion 7", "EE Credit 2", "WC Mandatory 1").
- "criterion_name" must match the exact name from the reference lists above.

Return ONLY valid JSON matching the schema below. No markdown, no extra text.
{{
  "matched_criteria": [
    {{
      "standard": "GRIHA | IGBC",
      "criterion_id": "e.g. Criterion 8 or EE Credit 2",
      "criterion_name": "exact name from reference above",
      "relevance_score": 1-10,
      "gap_description": "specific gap for this building"
    }}
  ]
}}"""


# ─────────────────────────────────────────────────────────────────────────────
# Stage 3: Recommender (with cost-benefit)
# ─────────────────────────────────────────────────────────────────────────────

def get_recommender_prompt(
    analysis: BuildingAnalysis,
    standards_match: StandardsMatch,
    city: str,
    building_type: str,
) -> str:
    """Build the prompt for Stage 3: generate prioritised retrofit
    recommendations with cost-benefit estimates."""

    analysis_json = analysis.model_dump_json(indent=2)
    standards_json = standards_match.model_dump_json(indent=2)

    return f"""You are a **senior green building retrofit consultant** preparing
an actionable retrofit brief for a client in India.

**YOUR TASK — RETROFIT RECOMMENDATIONS WITH COST-BENEFIT (Stage 3 of 3)**
Synthesise the building analysis and standards gap analysis into concrete,
prioritised retrofit recommendations. For each recommendation, provide rough
cost and savings estimates in Indian Rupees (₹ / INR).

**Context:**
- City: {city}, India
- Building type: {building_type}

**Stage 1 — Building Analysis:**
{analysis_json}

**Stage 2 — Standards Gap Analysis:**
{standards_json}

**Instructions:**
- Generate 4-8 retrofit recommendations, each addressing one or more of the
  identified standards gaps.
- For each recommendation cite the specific GRIHA criteria AND IGBC credits it
  helps satisfy (use the exact criterion IDs and names from Stage 2).
- Assign a priority: "High" (critical for compliance + high energy impact),
  "Medium" (important but lower energy impact), or "Low" (nice-to-have).
- Estimate costs in INR based on typical 2024-25 market rates for {city}:
  - estimated_cost: give a min/max range in INR (whole rupee numbers).
  - estimated_annual_savings_inr: give a min/max range of expected yearly
    energy/water cost savings in INR.
  - payback_years: estimated simple payback = mid-range cost / mid-range annual
    savings. Round to 1 decimal place.
- All cost estimates are rough/indicative for planning purposes only.
- implementation_difficulty: "Easy" (drop-in, minimal disruption), "Moderate"
  (requires some construction/downtime), or "Complex" (major work, phased).
- estimated_energy_saving_percent: expected % reduction in relevant energy end
  use (0-100).
- Provide a climate_considerations paragraph specific to {city}'s climate zone
  (reference the climate_zone from the Stage 1 analysis).
- CRITICAL ON CATEGORY NAMING: Every recommendation MUST have a UNIQUE, specific category label.
  Do NOT use a generic "Insulation" or "Solar" label if there are multiple interventions.
  Always distinguish what is being upgraded:
  - Use "Roof Insulation" (under-deck/over-deck insulation) vs "Wall Insulation" (external/cavity wall insulation) vs "Window & Glazing Retrofit" (double glazing, solar control films)
  - Use "Rooftop Solar PV" (electricity) vs "Solar Water Heating" (thermal)
  - Use "LED Lighting Retrofit" vs "Lighting Controls & Daylight Sensors"
  - Use "Rainwater Harvesting" vs "Low-Flow Water Fixtures" vs "Wastewater Treatment & Reuse"
  Every recommendation row MUST be uniquely and descriptively labeled so they appear as distinct options in tables and charts.

Return ONLY valid JSON matching this schema. No markdown, no extra text.
{{
  "recommendations": [
    {{
      "category": "e.g. Roof Insulation | Wall Insulation | Window & Glazing Retrofit | Rooftop Solar PV | Solar Water Heating | Cool Roof / Green Roof | Rainwater Harvesting | HVAC Optimization | Natural Ventilation | LED Lighting Retrofit | Low-Flow Water Fixtures | Sustainable Materials",
      "recommendation": "specific actionable advice",
      "griha_criteria": ["Criterion X: Name"],
      "igbc_credits": ["XX Credit Y: Name"],
      "priority": "High | Medium | Low",
      "estimated_energy_saving_percent": 0,
      "implementation_difficulty": "Easy | Moderate | Complex",
      "estimated_cost": {{ "min_inr": 0, "max_inr": 0 }},
      "estimated_annual_savings_inr": {{ "min_inr": 0, "max_inr": 0 }},
      "payback_years": 0.0
    }}
  ],
  "climate_considerations": "string",
  "summary": "2-3 sentence executive summary"
}}"""
