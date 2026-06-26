from __future__ import annotations

import base64
import hashlib
import html
import io
import json
import re
from textwrap import dedent
from statistics import mean
from typing import Any

import google.generativeai as genai
import streamlit as st
from PIL import Image

APP_TITLE = "GreenLens"
MODEL_NAME = "gemini-2.5-flash"


st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=DM+Serif+Display:ital@0;1&display=swap');

:root {
    --bg: #081008;
    --panel: rgba(13, 22, 13, 0.92);
    --panel-strong: #0d160d;
    --surface: rgba(255, 255, 255, 0.03);
    --surface-strong: rgba(255, 255, 255, 0.06);
    --border: rgba(126, 180, 126, 0.16);
    --border-strong: rgba(126, 180, 126, 0.26);
    --text: #edf4ed;
    --muted: #96ad96;
    --muted-strong: #bcd0bc;
    --accent: #6ad26a;
    --accent-2: #8ee08e;
    --warning: #d0a04f;
    --danger: #df7070;
    --shadow: 0 20px 60px rgba(0, 0, 0, 0.28);
}

html, body, [class*="css"] {
    font-family: 'DM Sans', system-ui, -apple-system, sans-serif !important;
}

#root, .stApp {
    background:
        radial-gradient(circle at top left, rgba(106, 210, 106, 0.11), transparent 28%),
        radial-gradient(circle at top right, rgba(68, 112, 68, 0.16), transparent 22%),
        linear-gradient(180deg, #081008 0%, #070d07 100%) !important;
    color: var(--text) !important;
}

.stApp > header,
footer,
#MainMenu,
[data-testid="stToolbar"],
[data-testid="stStatusWidget"] {
    display: none !important;
}

.block-container {
    padding-top: 1rem !important;
    padding-bottom: 1.5rem !important;
    max-width: 1480px !important;
}

[data-testid="stAppViewContainer"] {
    background: transparent !important;
}

[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 18px 18px 14px;
    box-shadow: none;
}

[data-testid="stMetric"] label {
    color: var(--muted) !important;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-size: 0.66rem !important;
    font-weight: 700 !important;
}

[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: var(--text) !important;
    font-weight: 700 !important;
}

[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: var(--muted-strong) !important;
}

.gl-hero {
    background: linear-gradient(135deg, rgba(11, 19, 11, 0.98) 0%, rgba(15, 27, 15, 0.92) 100%);
    border: 1px solid var(--border);
    border-radius: 28px;
    box-shadow: var(--shadow);
    padding: 30px 32px;
    margin-bottom: 18px;
    position: relative;
    overflow: hidden;
}

.gl-hero::after {
    content: "";
    position: absolute;
    inset: auto -120px -140px auto;
    width: 360px;
    height: 360px;
    background: radial-gradient(circle, rgba(106, 210, 106, 0.13), transparent 68%);
    pointer-events: none;
}

.gl-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-size: 0.72rem;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: var(--accent);
    font-weight: 700;
    margin-bottom: 18px;
}

.gl-eyebrow::before {
    content: "";
    width: 28px;
    height: 1px;
    background: var(--accent);
}

.gl-title {
    font-family: "DM Serif Display", serif;
    font-size: clamp(2.4rem, 4vw, 4.2rem);
    line-height: 1.02;
    letter-spacing: -0.03em;
    margin: 0 0 10px 0;
    color: var(--text);
}

.gl-title em {
    font-style: italic;
    color: var(--accent-2);
}

.gl-subtitle {
    max-width: 760px;
    color: var(--muted);
    font-size: 1rem;
    line-height: 1.7;
    margin-bottom: 20px;
}

.gl-pills {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
}

.gl-pill {
    display: inline-flex;
    align-items: center;
    padding: 6px 11px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: rgba(255, 255, 255, 0.03);
    color: var(--muted-strong);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.04em;
}

.gl-shell {
    display: flex;
    gap: 18px;
    align-items: flex-start;
}

.gl-left,
.gl-right {
    border: 1px solid var(--border);
    border-radius: 24px;
    box-shadow: var(--shadow);
}

.gl-left {
    width: 360px;
    min-width: 320px;
    padding: 22px;
    background: linear-gradient(180deg, rgba(11, 17, 11, 0.96) 0%, rgba(8, 13, 8, 0.96) 100%);
}

.gl-right {
    flex: 1;
    min-width: 0;
    padding: 22px;
    background: linear-gradient(180deg, rgba(10, 16, 10, 0.92) 0%, rgba(7, 12, 7, 0.98) 100%);
}

.gl-section {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 12px;
    color: var(--accent);
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.18em;
}

.gl-section::after {
    content: "";
    height: 1px;
    flex: 1;
    background: rgba(255, 255, 255, 0.08);
}

.gl-helper {
    color: var(--muted);
    font-size: 0.92rem;
    line-height: 1.65;
    margin: 10px 0 0 0;
}

.gl-note {
    margin-top: 14px;
    padding: 14px 16px;
    border-radius: 16px;
    border: 1px solid var(--border);
    background: rgba(255, 255, 255, 0.025);
    color: var(--muted-strong);
    font-size: 0.93rem;
    line-height: 1.55;
}

[data-testid="stFileUploader"] section {
    border-radius: 18px !important;
    border: 1.5px dashed var(--border-strong) !important;
    background: rgba(255, 255, 255, 0.02) !important;
    transition: 0.18s ease;
}

[data-testid="stFileUploader"] section:hover {
    border-color: rgba(106, 210, 106, 0.46) !important;
    background: rgba(106, 210, 106, 0.05) !important;
}

[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] span {
    color: var(--muted) !important;
}

[data-testid="stTextInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: rgba(255, 255, 255, 0.03) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    min-height: 48px !important;
    box-shadow: none !important;
}

[data-testid="stTextInput"] input::placeholder {
    color: rgba(188, 208, 188, 0.48) !important;
}

[data-testid="stTextInput"] label,
[data-testid="stSelectbox"] label,
[data-testid="stFileUploader"] label {
    color: var(--muted) !important;
    text-transform: uppercase;
    letter-spacing: 0.16em;
    font-size: 0.66rem !important;
    font-weight: 700 !important;
}

[data-testid="stButton"] button {
    width: 100%;
    border-radius: 999px !important;
    border: 1px solid rgba(106, 210, 106, 0.5) !important;
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent-2) 100%) !important;
    color: #071007 !important;
    font-weight: 700 !important;
    min-height: 48px !important;
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}

[data-testid="stButton"] button:hover {
    transform: translateY(-1px);
    box-shadow: 0 12px 26px rgba(106, 210, 106, 0.22);
}

.gl-preview img,
[data-testid="stImage"] img {
    border-radius: 18px !important;
    border: 1px solid var(--border) !important;
}

.gl-empty {
    min-height: 520px;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 30px 18px;
}

.gl-empty-inner {
    max-width: 420px;
}

.gl-empty-icon {
    font-size: 3rem;
    margin-bottom: 12px;
    opacity: 0.9;
}

.gl-empty-title {
    font-family: "DM Serif Display", serif;
    font-size: 2rem;
    line-height: 1.05;
    margin: 0 0 10px 0;
    color: var(--text);
}

.gl-empty-copy {
    color: var(--muted);
    font-size: 0.98rem;
    line-height: 1.7;
    margin: 0 0 18px 0;
}

.gl-hero-chiprow {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
}

.gl-score {
    background: linear-gradient(135deg, rgba(106, 210, 106, 0.12), rgba(255, 255, 255, 0.03));
    border: 1px solid rgba(106, 210, 106, 0.18);
    border-radius: 22px;
    padding: 22px 22px 18px;
    margin-bottom: 18px;
}

.gl-score-label {
    color: var(--accent);
    text-transform: uppercase;
    letter-spacing: 0.16em;
    font-size: 0.68rem;
    font-weight: 700;
    margin-bottom: 8px;
}

.gl-score-row {
    display: flex;
    align-items: baseline;
    gap: 8px;
}

.gl-score-value {
    font-family: "DM Serif Display", serif;
    font-size: clamp(3rem, 6vw, 4.4rem);
    color: var(--text);
    line-height: 1;
}

.gl-score-max {
    color: var(--muted);
    font-size: 1.15rem;
}

.gl-score-bar {
    margin-top: 16px;
    height: 5px;
    background: rgba(255, 255, 255, 0.06);
    border-radius: 999px;
    overflow: hidden;
}

.gl-score-fill {
    height: 100%;
    border-radius: inherit;
    background: linear-gradient(90deg, var(--accent) 0%, var(--accent-2) 100%);
}

.gl-grid-2 {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 18px;
}

.gl-info-card,
.gl-section-card {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 16px 16px 15px;
}

.gl-info-label {
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.15em;
    font-size: 0.66rem;
    font-weight: 700;
    margin-bottom: 6px;
}

.gl-info-value {
    color: var(--text);
    font-size: 0.98rem;
    line-height: 1.55;
}

.gl-issues {
    background: rgba(208, 160, 79, 0.07);
    border: 1px solid rgba(208, 160, 79, 0.16);
    border-radius: 18px;
    padding: 16px 16px 14px;
    margin-bottom: 18px;
}

.gl-issues-title {
    color: var(--warning);
    text-transform: uppercase;
    letter-spacing: 0.16em;
    font-size: 0.68rem;
    font-weight: 700;
    margin-bottom: 10px;
}

.gl-issue-row {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 7px 0;
    color: var(--muted-strong);
    line-height: 1.55;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}

.gl-issue-row:last-child {
    border-bottom: 0;
    padding-bottom: 0;
}

.gl-bullet {
    width: 7px;
    height: 7px;
    border-radius: 999px;
    background: var(--warning);
    margin-top: 8px;
    flex: 0 0 auto;
}

.gl-summary {
    background: rgba(106, 210, 106, 0.06);
    border: 1px solid rgba(106, 210, 106, 0.14);
    border-left: 4px solid var(--accent);
    border-radius: 18px;
    padding: 16px 18px;
    color: var(--muted-strong);
    line-height: 1.8;
    font-size: 0.98rem;
    margin-bottom: 18px;
}

.gl-card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
    gap: 14px;
    margin-bottom: 18px;
}

.gl-card {
    position: relative;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 18px 18px 16px;
    overflow: hidden;
}

.gl-card::before {
    content: "";
    position: absolute;
    inset: 0 auto auto 0;
    width: 100%;
    height: 3px;
}

.gl-card.high::before { background: linear-gradient(90deg, rgba(223, 112, 112, 1), transparent); }
.gl-card.medium::before { background: linear-gradient(90deg, rgba(208, 160, 79, 1), transparent); }
.gl-card.low::before { background: linear-gradient(90deg, rgba(106, 210, 106, 1), transparent); }

.gl-card-top {
    display: flex;
    justify-content: space-between;
    gap: 10px;
    align-items: flex-start;
    margin-bottom: 12px;
}

.gl-card-cat {
    color: var(--accent);
    text-transform: uppercase;
    letter-spacing: 0.14em;
    font-size: 0.67rem;
    font-weight: 700;
}

.gl-badge {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    padding: 5px 9px;
    border-radius: 999px;
    white-space: nowrap;
}

.badge-high {
    color: #ffb2b2;
    background: rgba(223, 112, 112, 0.12);
    border: 1px solid rgba(223, 112, 112, 0.18);
}

.badge-medium {
    color: #f0cf8d;
    background: rgba(208, 160, 79, 0.12);
    border: 1px solid rgba(208, 160, 79, 0.18);
}

.badge-low {
    color: #a7e6a7;
    background: rgba(106, 210, 106, 0.12);
    border: 1px solid rgba(106, 210, 106, 0.18);
}

.gl-card-text {
    color: var(--muted-strong);
    font-size: 0.96rem;
    line-height: 1.7;
    margin: 0 0 14px 0;
}

.gl-chiprow {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.gl-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 9px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid var(--border);
    color: var(--muted-strong);
    font-size: 0.74rem;
}

.gl-chip b {
    color: var(--text);
    font-weight: 700;
}

.gl-climate {
    background: rgba(84, 113, 199, 0.08);
    border: 1px solid rgba(84, 113, 199, 0.18);
    border-radius: 20px;
    padding: 18px 18px 16px;
}

.gl-climate-label {
    color: #a8bff4;
    text-transform: uppercase;
    letter-spacing: 0.16em;
    font-size: 0.68rem;
    font-weight: 700;
    margin-bottom: 10px;
}

.gl-climate-text {
    color: #d8e1f7;
    line-height: 1.75;
    font-size: 0.98rem;
    margin: 0;
}

.gl-error {
    margin-bottom: 14px;
    padding: 14px 16px;
    border-radius: 16px;
    border: 1px solid rgba(223, 112, 112, 0.18);
    background: rgba(223, 112, 112, 0.08);
    color: #ffcdcd;
    line-height: 1.6;
}

.gl-debug {
    margin-top: 12px;
    color: var(--muted);
}

::-webkit-scrollbar {
    width: 10px;
}

::-webkit-scrollbar-track {
    background: #061006;
}

::-webkit-scrollbar-thumb {
    background: rgba(126, 180, 126, 0.24);
    border-radius: 999px;
}

@media (max-width: 1100px) {
    .gl-shell {
        flex-direction: column;
    }

    .gl-left {
        width: 100%;
        min-width: 0;
    }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


SYSTEM_PROMPT = """
You are an expert green building consultant specializing in Indian urban buildings.
Analyze the uploaded building photograph and provide concise, practical retrofit recommendations
aligned with GRIHA (Green Rating for Integrated Habitat Assessment) and IGBC standards.

Return only valid JSON, with no markdown and no extra text, in exactly this shape:
{
  "building_analysis": {
    "roof_type": "flat/sloped/mixed/unknown",
    "facade_material": "observed material",
    "estimated_orientation": "based on shadows/visible features",
    "visible_issues": ["list of observed problems"],
    "green_potential_score": 0
  },
  "retrofit_recommendations": [
    {
      "category": "Solar/Green Roof/Insulation/Rainwater/Ventilation/Lighting",
      "recommendation": "specific actionable advice",
      "griha_igbc_standard": "relevant standard reference",
      "priority": "High/Medium/Low",
      "estimated_energy_saving_percent": 0,
      "implementation_difficulty": "Easy/Moderate/Complex"
    }
  ],
  "climate_considerations": "location-specific advice for Indian climate",
  "summary": "2-3 sentence executive summary"
}
"""


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def clean_text(value: Any, default: str = "Unknown") -> str:
    text = "" if value is None else str(value).strip()
    return text or default


def coerce_int(value: Any, default: int = 0, min_value: int = 0, max_value: int = 100) -> int:
    try:
        number = int(round(float(value)))
    except (TypeError, ValueError):
        number = default
    return max(min(number, max_value), min_value)


def safe_items(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    items = []
    for item in value:
        text = clean_text(item, default="")
        if text:
            items.append(text)
    return items


def extract_json_payload(text: str) -> dict[str, Any]:
    raw = (text or "").strip()
    if not raw:
        raise ValueError("The model returned an empty response.")

    fenced = re.search(r"```(?:json)?\s*(.*?)\s*```", raw, flags=re.IGNORECASE | re.DOTALL)
    if fenced:
        raw = fenced.group(1).strip()
    else:
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1 and end > start:
            raw = raw[start : end + 1].strip()

    parsed = json.loads(raw)
    if not isinstance(parsed, dict):
        raise ValueError("The model returned JSON, but not an object.")
    return parsed


def normalize_result(payload: dict[str, Any]) -> dict[str, Any]:
    analysis = payload.get("building_analysis") if isinstance(payload, dict) else {}
    if not isinstance(analysis, dict):
        analysis = {}

    recs = payload.get("retrofit_recommendations") if isinstance(payload, dict) else []
    if not isinstance(recs, list):
        recs = []

    normalized_recs: list[dict[str, Any]] = []
    for rec in recs:
        if not isinstance(rec, dict):
            continue
        normalized_recs.append(
            {
                "category": clean_text(rec.get("category")),
                "recommendation": clean_text(rec.get("recommendation"), default="No recommendation provided."),
                "griha_igbc_standard": clean_text(rec.get("griha_igbc_standard")),
                "priority": clean_text(rec.get("priority"), default="Low").title(),
                "estimated_energy_saving_percent": coerce_int(rec.get("estimated_energy_saving_percent")),
                "implementation_difficulty": clean_text(rec.get("implementation_difficulty"), default="Moderate"),
            }
        )

    return {
        "building_analysis": {
            "roof_type": clean_text(analysis.get("roof_type")),
            "facade_material": clean_text(analysis.get("facade_material")),
            "estimated_orientation": clean_text(analysis.get("estimated_orientation")),
            "visible_issues": safe_items(analysis.get("visible_issues")),
            "green_potential_score": coerce_int(analysis.get("green_potential_score")),
        },
        "retrofit_recommendations": normalized_recs,
        "climate_considerations": clean_text(payload.get("climate_considerations"), default="No climate guidance returned."),
        "summary": clean_text(payload.get("summary"), default="No summary returned."),
    }


@st.cache_resource
def get_model() -> genai.GenerativeModel:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception as exc:  # pragma: no cover - user-facing runtime guard
        raise RuntimeError("Missing GEMINI_API_KEY in Streamlit secrets.") from exc

    genai.configure(api_key=api_key)
    return genai.GenerativeModel(MODEL_NAME)


def analyze_building(image_bytes: bytes, mime_type: str, city: str, building_type: str) -> dict[str, Any]:
    user_prompt = f"""
Location: {city}, India
Building Type: {building_type}
Task: Analyze this building photograph and provide green retrofit recommendations.
Return valid JSON only.
"""

    response = get_model().generate_content(
        [
            {
                "role": "user",
                "parts": [
                    {"text": SYSTEM_PROMPT.strip() + "\n\n" + user_prompt.strip()},
                    {
                        "inline_data": {
                            "mime_type": mime_type or "image/jpeg",
                            "data": base64.b64encode(image_bytes).decode("utf-8"),
                        }
                    },
                ],
            }
        ],
        generation_config={"temperature": 0.2},
    )

    parsed = extract_json_payload(getattr(response, "text", "") or "")
    return normalize_result(parsed)


def input_signature(image_bytes: bytes | None, city: str, building_type: str) -> tuple[str, str, str] | None:
    if not image_bytes or not city.strip():
        return None
    file_id = hashlib.sha256(image_bytes).hexdigest()
    return (file_id, city.strip().lower(), building_type)


def safe_preview(uploaded_file: Any) -> Image.Image | None:
    try:
        return Image.open(io.BytesIO(uploaded_file.getvalue()))
    except Exception:
        return None


def render_detail(label: str, value: Any, column) -> None:
    with column:
        st.markdown(
            f"""
            <div class="gl-info-card">
              <div class="gl-info-label">{esc(label)}</div>
              <div class="gl-info-value">{esc(value)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_recommendation_grid(recommendations: list[dict[str, Any]]) -> None:
    cards = []
    for rec in recommendations:
        priority = clean_text(rec.get("priority"), default="Low").title()
        card_class = {"High": "high", "Medium": "medium", "Low": "low"}.get(priority, "low")
        badge_class = {"High": "badge-high", "Medium": "badge-medium", "Low": "badge-low"}.get(priority, "badge-low")
        cards.append(
            dedent(
                f"""
                <div class="gl-card {card_class}">
                  <div class="gl-card-top">
                    <div class="gl-card-cat">{esc(rec.get("category"))}</div>
                    <div class="gl-badge {badge_class}">{esc(priority)} Priority</div>
                  </div>
                  <div class="gl-card-text">{esc(rec.get("recommendation"))}</div>
                  <div class="gl-chiprow">
                    <span class="gl-chip">Saving <b>~{coerce_int(rec.get("estimated_energy_saving_percent"))}%</b></span>
                    <span class="gl-chip">Effort <b>{esc(rec.get("implementation_difficulty"))}</b></span>
                    <span class="gl-chip">Reference <b>{esc(rec.get("griha_igbc_standard"))}</b></span>
                  </div>
                </div>
                """
            ).strip()
        )

    st.markdown(f'<div class="gl-card-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


st.markdown(
    """
    <div class="gl-hero">
      <div class="gl-eyebrow">Green Building Intelligence</div>
      <h1 class="gl-title">See your building's <em>green future</em></h1>
      <p class="gl-subtitle">
        Upload a facade or rooftop photo, add the city and building type, and GreenLens will translate the image
        into GRIHA and IGBC-aligned retrofit guidance.
      </p>
      <div class="gl-pills">
        <span class="gl-pill">Vision analysis</span>
        <span class="gl-pill">India-specific guidance</span>
        <span class="gl-pill">GRIHA and IGBC aligned</span>
        <span class="gl-pill">Professional UX</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns([0.95, 2.05], gap="large")

with left:
    st.markdown('<div class="gl-left">', unsafe_allow_html=True)
    st.markdown('<div class="gl-section">Project inputs</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Building photograph",
        type=["jpg", "jpeg", "png", "webp"],
        label_visibility="collapsed",
    )
    st.markdown(
        '<div class="gl-note">Best results: daylight photos, minimal tilt, and as much of the roof or front facade as possible.</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height: 14px;"></div>', unsafe_allow_html=True)
    city = st.text_input("City / Location", placeholder="e.g. Bangalore, Jaipur, Mumbai", label_visibility="collapsed")

    st.markdown('<div style="height: 14px;"></div>', unsafe_allow_html=True)
    building_type = st.selectbox(
        "Building type",
        ["Residential", "Commercial", "Institutional", "Industrial", "Mixed Use"],
        label_visibility="collapsed",
    )

    st.markdown('<div style="height: 14px;"></div>', unsafe_allow_html=True)
    analyze_clicked = st.button("Analyze building", use_container_width=True)

    if uploaded_file:
        st.markdown('<div style="height: 14px;"></div>', unsafe_allow_html=True)
        st.markdown('<div class="gl-section">Preview</div>', unsafe_allow_html=True)
        preview_image = safe_preview(uploaded_file)
        if preview_image is None:
            st.markdown(
                '<div class="gl-note">The uploaded file could not be opened as an image. Please try a JPG, PNG, or WebP photo.</div>',
                unsafe_allow_html=True,
            )
        else:
            st.image(preview_image, use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown('<div class="gl-right">', unsafe_allow_html=True)

    current_image_bytes = uploaded_file.getvalue() if uploaded_file else None
    current_signature = input_signature(current_image_bytes, city, building_type)

    if "analysis_state" in st.session_state:
        stored_signature = st.session_state["analysis_state"].get("signature")
        if stored_signature != current_signature:
            del st.session_state["analysis_state"]

    error_message = None
    parsed_result: dict[str, Any] | None = None

    if analyze_clicked:
        if not uploaded_file or not city.strip():
            error_message = "Please upload a building photo and enter the city before running the analysis."
        elif current_signature is None or current_image_bytes is None:
            error_message = "Please upload a valid image before running the analysis."
        else:
            try:
                analysis_cache = st.session_state.setdefault("analysis_cache", {})
                if current_signature in analysis_cache:
                    parsed_result = analysis_cache[current_signature]
                else:
                    parsed_result = analyze_building(
                        image_bytes=current_image_bytes,
                        mime_type=uploaded_file.type or "image/jpeg",
                        city=city.strip(),
                        building_type=building_type,
                    )
                    analysis_cache[current_signature] = parsed_result

                st.session_state["analysis_state"] = {
                    "signature": current_signature,
                    "result": parsed_result,
                }
                st.session_state.pop("analysis_error", None)
            except Exception as exc:
                error_message = (
                    "The analysis could not be completed right now. "
                    "Please try again with a clearer image."
                )
                st.session_state.pop("analysis_state", None)
                st.session_state["analysis_error"] = str(exc)
    elif "analysis_state" in st.session_state:
        parsed_result = st.session_state["analysis_state"].get("result")

    if error_message:
        st.markdown(f'<div class="gl-error">{esc(error_message)}</div>', unsafe_allow_html=True)
        debug_error = st.session_state.get("analysis_error")
        if debug_error:
            with st.expander("Technical details"):
                st.code(debug_error)
    elif parsed_result:
        analysis = parsed_result["building_analysis"]
        recommendations = parsed_result["retrofit_recommendations"]
        score = coerce_int(analysis.get("green_potential_score"))
        high_count = sum(1 for item in recommendations if clean_text(item.get("priority"), default="Low").title() == "High")
        avg_saving = round(mean([coerce_int(item.get("estimated_energy_saving_percent")) for item in recommendations]), 1) if recommendations else 0

        st.markdown(
            f"""
            <div class="gl-score">
              <div class="gl-score-label">Green potential score</div>
              <div class="gl-score-row">
                <div class="gl-score-value">{score}</div>
                <div class="gl-score-max">/ 100</div>
              </div>
              <div class="gl-score-bar">
                <div class="gl-score-fill" style="width: {score}%"></div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        metrics = st.columns(4)
        metrics[0].metric("Recommendations", len(recommendations))
        metrics[1].metric("High priority", high_count)
        metrics[2].metric("Average saving", f"{avg_saving}%")
        metrics[3].metric("Location", city.strip() or "N/A")

        st.markdown('<div style="height: 12px;"></div>', unsafe_allow_html=True)
        st.markdown('<div class="gl-section">Building analysis</div>', unsafe_allow_html=True)
        detail_cols = st.columns(2, gap="small")
        render_detail("Roof type", analysis["roof_type"], detail_cols[0])
        render_detail("Facade material", analysis["facade_material"], detail_cols[1])
        detail_cols_2 = st.columns(2, gap="small")
        render_detail("Estimated orientation", analysis["estimated_orientation"], detail_cols_2[0])
        render_detail("Building type", building_type, detail_cols_2[1])

        issues = analysis.get("visible_issues", [])
        if issues:
            st.markdown('<div style="height: 14px;"></div>', unsafe_allow_html=True)
            issues_html = "".join(
                f'<div class="gl-issue-row"><span class="gl-bullet"></span><span>{esc(issue)}</span></div>'
                for issue in issues
            )
            st.markdown(
                f"""
                <div class="gl-issues">
                  <div class="gl-issues-title">Visible issues</div>
                  {issues_html}
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown('<div class="gl-section">Executive summary</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="gl-summary">{esc(parsed_result["summary"])}</div>', unsafe_allow_html=True)

        st.markdown('<div class="gl-section">Retrofit recommendations</div>', unsafe_allow_html=True)
        if recommendations:
            render_recommendation_grid(recommendations)
        else:
            st.markdown(
                '<div class="gl-note">No recommendations were returned by the model. Please run the analysis again with a sharper photo.</div>',
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="gl-climate">
              <div class="gl-climate-label">Climate considerations for {esc(city.strip())}</div>
              <p class="gl-climate-text">{esc(parsed_result["climate_considerations"])}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="gl-empty">
              <div class="gl-empty-inner">
                <div class="gl-empty-icon">🌿</div>
                <h2 class="gl-empty-title">Ready when you are</h2>
                <p class="gl-empty-copy">
                  Add a building photo, tell us the city, pick the building type, and we will generate a
                  polished retrofit brief that reads like a real consultant's first pass.
                </p>
                <div class="gl-hero-chiprow">
                  <span class="gl-pill">Upload photo</span>
                  <span class="gl-pill">Set city</span>
                  <span class="gl-pill">Run analysis</span>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)
