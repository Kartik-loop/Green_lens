from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BuildingAnalysis(BaseModel):
    """Output from the building analysis stage (Stage 1)."""
    model_config = ConfigDict(strict=False)

    roof_type: Literal["flat", "sloped", "mixed", "unknown"]
    facade_material: str
    estimated_orientation: str
    visible_issues: list[str]
    green_potential_score: int = Field(ge=0, le=100)
    building_age_estimate: str
    climate_zone: str


class MatchedCriterion(BaseModel):
    """A matched criterion from green building standards."""
    model_config = ConfigDict(strict=False)

    standard: Literal["GRIHA", "IGBC"]
    criterion_id: str
    criterion_name: str
    relevance_score: int = Field(ge=1, le=10)
    gap_description: str


class StandardsMatch(BaseModel):
    """Output from the standards matcher stage (Stage 2)."""
    model_config = ConfigDict(strict=False)

    matched_criteria: list[MatchedCriterion]

    @field_validator("matched_criteria")
    @classmethod
    def check_min_criteria(cls, v: list[MatchedCriterion]) -> list[MatchedCriterion]:
        if len(v) < 3:
            raise ValueError("At least 3 matched criteria are required.")
        return v


class CostRange(BaseModel):
    """A cost range representation."""
    model_config = ConfigDict(strict=False)

    min_inr: int = Field(ge=0)
    max_inr: int = Field(ge=0)

    @field_validator("max_inr")
    @classmethod
    def check_max_inr_greater_than_min(cls, v: int, info) -> int:
        if "min_inr" in info.data and v < info.data["min_inr"]:
            raise ValueError("max_inr must be greater than or equal to min_inr.")
        return v


class RetrofitRecommendation(BaseModel):
    """A specific retrofit recommendation."""
    model_config = ConfigDict(strict=False)

    category: str
    recommendation: str
    griha_criteria: list[str]
    igbc_credits: list[str]
    priority: Literal["High", "Medium", "Low"]
    estimated_energy_saving_percent: int = Field(ge=0, le=100)
    implementation_difficulty: Literal["Easy", "Moderate", "Complex"]
    estimated_cost: CostRange
    estimated_annual_savings_inr: CostRange
    payback_years: float = Field(ge=0, le=50)


class RecommenderOutput(BaseModel):
    """Output from the recommender stage (Stage 3)."""
    model_config = ConfigDict(strict=False)

    recommendations: list[RetrofitRecommendation]
    climate_considerations: str
    summary: str

    @field_validator("recommendations")
    @classmethod
    def check_and_disambiguate_recommendations(
        cls, v: list[RetrofitRecommendation]
    ) -> list[RetrofitRecommendation]:
        if len(v) < 1:
            raise ValueError("At least 1 recommendation is required.")

        # First pass: refine generic categories (e.g. Insulation -> Roof Insulation vs Wall Insulation)
        for rec in v:
            cat = rec.category.strip()
            text = (
                rec.recommendation
                + " "
                + " ".join(rec.griha_criteria)
                + " "
                + " ".join(rec.igbc_credits)
            ).lower()

            if cat.lower() in ("insulation", "thermal insulation"):
                if any(w in text for w in ("roof", "deck", "slab", "terrace", "ceiling", "over-deck", "under-deck")):
                    cat = "Roof Insulation"
                elif any(w in text for w in ("wall", "facade", "envelope", "cavity", "plaster")):
                    cat = "Wall Insulation"
                elif any(w in text for w in ("window", "glaz", "glass", "fenestration", "film")):
                    cat = "Window & Glazing Retrofit"
                elif any(w in text for w in ("pipe", "duct", "chiller", "hvac")):
                    cat = "HVAC & Pipe Insulation"
            elif cat.lower() in ("solar", "solar energy"):
                if any(w in text for w in ("water", "thermal", "heating", "hot water", "geyser")):
                    cat = "Solar Water Heating"
                elif any(w in text for w in ("pv", "photovoltaic", "electricity", "panel", "kw", "inverter")):
                    cat = "Rooftop Solar PV"
            elif cat.lower() in ("lighting",):
                if any(w in text for w in ("sensor", "occupancy", "daylight", "dimming", "control", "timer")):
                    cat = "Lighting Controls & Sensors"
                elif any(w in text for w in ("led", "luminaire", "lamp", "fixture", "bulb")):
                    cat = "LED Lighting Retrofit"
            elif cat.lower() in ("water", "water efficiency"):
                if any(w in text for w in ("rain", "harvest", "catchment", "runoff", "recharge", "storage tank")):
                    cat = "Rainwater Harvesting"
                elif any(w in text for w in ("stp", "treatment", "greywater", "blackwater", "sewage", "recycle")):
                    cat = "Wastewater Treatment & Reuse"
                elif any(w in text for w in ("fixture", "aerator", "tap", "faucet", "toilet", "urinal", "flush")):
                    cat = "Low-Flow Water Fixtures"

            rec.category = cat

        # Second pass: ensure every category label is strictly unique
        category_counts: dict[str, int] = {}
        for rec in v:
            category_counts[rec.category] = category_counts.get(rec.category, 0) + 1

        seen_instances: dict[str, int] = {}
        for rec in v:
            if category_counts[rec.category] > 1:
                seen_instances[rec.category] = seen_instances.get(rec.category, 0) + 1
                rec.category = f"{rec.category} (Phase {seen_instances[rec.category]})"

        return v


class PipelineResult(BaseModel):
    """Combined pipeline result."""
    model_config = ConfigDict(strict=False)

    building_analysis: BuildingAnalysis
    standards_match: StandardsMatch
    recommender_output: RecommenderOutput


class PipelineError(Exception):
    """Raised when a pipeline stage fails after retries."""
    def __init__(self, stage: str, message: str, original_error: Exception | None = None):
        self.stage = stage
        self.original_error = original_error
        super().__init__(f"[{stage}] {message}")
