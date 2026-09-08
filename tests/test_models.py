"""Unit tests for pipeline Pydantic models — no Gemini API calls needed."""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from pipeline.models import (
    BuildingAnalysis,
    CostRange,
    MatchedCriterion,
    PipelineError,
    PipelineResult,
    RecommenderOutput,
    RetrofitRecommendation,
    StandardsMatch,
)


# ── BuildingAnalysis ─────────────────────────────────────────────────────────

def test_building_analysis_valid():
    analysis = BuildingAnalysis(
        roof_type="flat",
        facade_material="exposed brick",
        estimated_orientation="North-South",
        visible_issues=["cracked plaster", "no insulation"],
        green_potential_score=50,
        building_age_estimate="10-20 years",
        climate_zone="Hot-Dry",
    )
    assert analysis.roof_type == "flat"
    assert analysis.green_potential_score == 50
    assert len(analysis.visible_issues) == 2


def test_building_analysis_score_too_high():
    with pytest.raises(ValidationError):
        BuildingAnalysis(
            roof_type="flat",
            facade_material="brick",
            estimated_orientation="N-S",
            visible_issues=[],
            green_potential_score=150,
            building_age_estimate="old",
            climate_zone="Composite",
        )


def test_building_analysis_score_too_low():
    with pytest.raises(ValidationError):
        BuildingAnalysis(
            roof_type="flat",
            facade_material="brick",
            estimated_orientation="N-S",
            visible_issues=[],
            green_potential_score=-5,
            building_age_estimate="old",
            climate_zone="Composite",
        )


def test_building_analysis_invalid_roof_type():
    with pytest.raises(ValidationError):
        BuildingAnalysis(
            roof_type="dome",
            facade_material="brick",
            estimated_orientation="N-S",
            visible_issues=[],
            green_potential_score=50,
            building_age_estimate="old",
            climate_zone="Composite",
        )


# ── MatchedCriterion ─────────────────────────────────────────────────────────

def test_matched_criterion_valid():
    mc = MatchedCriterion(
        standard="GRIHA",
        criterion_id="Criterion 14",
        criterion_name="Renewable Energy Utilization",
        relevance_score=8,
        gap_description="No on-site renewable energy generation.",
    )
    assert mc.standard == "GRIHA"
    assert mc.relevance_score == 8


def test_matched_criterion_invalid_standard():
    with pytest.raises(ValidationError):
        MatchedCriterion(
            standard="LEED",
            criterion_id="C1",
            criterion_name="Test",
            relevance_score=5,
            gap_description="gap",
        )


def test_matched_criterion_relevance_out_of_range():
    with pytest.raises(ValidationError):
        MatchedCriterion(
            standard="IGBC",
            criterion_id="EE-1",
            criterion_name="Test",
            relevance_score=0,
            gap_description="gap",
        )


# ── StandardsMatch ───────────────────────────────────────────────────────────

def _make_criterion(**overrides) -> MatchedCriterion:
    defaults = dict(
        standard="GRIHA",
        criterion_id="C1",
        criterion_name="Test Criterion",
        relevance_score=5,
        gap_description="Test gap",
    )
    defaults.update(overrides)
    return MatchedCriterion(**defaults)


def test_standards_match_valid():
    sm = StandardsMatch(
        matched_criteria=[
            _make_criterion(criterion_id="C1"),
            _make_criterion(criterion_id="C2"),
            _make_criterion(criterion_id="C3"),
        ]
    )
    assert len(sm.matched_criteria) == 3


def test_standards_match_too_few_criteria():
    with pytest.raises(ValidationError, match="At least 3"):
        StandardsMatch(
            matched_criteria=[
                _make_criterion(criterion_id="C1"),
                _make_criterion(criterion_id="C2"),
            ]
        )


# ── CostRange ────────────────────────────────────────────────────────────────

def test_cost_range_valid():
    cr = CostRange(min_inr=50000, max_inr=200000)
    assert cr.min_inr == 50000
    assert cr.max_inr == 200000


def test_cost_range_min_greater_than_max():
    with pytest.raises(ValidationError, match="max_inr"):
        CostRange(min_inr=200000, max_inr=50000)


def test_cost_range_negative():
    with pytest.raises(ValidationError):
        CostRange(min_inr=-100, max_inr=500)


# ── RetrofitRecommendation ───────────────────────────────────────────────────

def _make_recommendation(**overrides) -> RetrofitRecommendation:
    defaults = dict(
        category="Solar",
        recommendation="Install rooftop solar panels",
        griha_criteria=["Criterion 14: Renewable Energy Utilization"],
        igbc_credits=["EE Credit 1: Enhanced Energy Performance"],
        priority="High",
        estimated_energy_saving_percent=25,
        implementation_difficulty="Moderate",
        estimated_cost=CostRange(min_inr=300000, max_inr=800000),
        estimated_annual_savings_inr=CostRange(min_inr=60000, max_inr=120000),
        payback_years=4.5,
    )
    defaults.update(overrides)
    return RetrofitRecommendation(**defaults)


def test_retrofit_recommendation_valid():
    rec = _make_recommendation()
    assert rec.category == "Solar"
    assert rec.priority == "High"
    assert rec.estimated_cost.min_inr == 300000


def test_retrofit_recommendation_invalid_priority():
    with pytest.raises(ValidationError):
        _make_recommendation(priority="Urgent")


def test_retrofit_recommendation_saving_out_of_range():
    with pytest.raises(ValidationError):
        _make_recommendation(estimated_energy_saving_percent=120)


# ── RecommenderOutput ────────────────────────────────────────────────────────

def test_recommender_output_valid():
    output = RecommenderOutput(
        recommendations=[_make_recommendation()],
        climate_considerations="Hot-dry climate requires cool roofs.",
        summary="The building needs solar panels and better insulation.",
    )
    assert len(output.recommendations) == 1
    assert output.summary != ""


def test_recommender_output_disambiguates_duplicate_insulation():
    rec_roof = _make_recommendation(
        category="Insulation",
        recommendation="Apply 50mm under-deck PUF roof insulation on the exposed terrace slab.",
    )
    rec_wall = _make_recommendation(
        category="Insulation",
        recommendation="Install external wall rockwool insulation with fiberglass mesh on south and west facades.",
    )
    output = RecommenderOutput(
        recommendations=[rec_roof, rec_wall],
        climate_considerations="Hot-dry climate.",
        summary="Building envelope upgrades.",
    )
    categories = [r.category for r in output.recommendations]
    assert categories == ["Roof Insulation", "Wall Insulation"]
    assert len(set(categories)) == 2


def test_recommender_output_disambiguates_identical_categories():
    rec1 = _make_recommendation(
        category="Solar",
        recommendation="Install 20kW rooftop solar photovoltaic system.",
    )
    rec2 = _make_recommendation(
        category="Solar",
        recommendation="Install solar thermal hot water system with evacuated tubes.",
    )
    output = RecommenderOutput(
        recommendations=[rec1, rec2],
        climate_considerations="Solar potential.",
        summary="Solar upgrades.",
    )
    categories = [r.category for r in output.recommendations]
    assert categories == ["Rooftop Solar PV", "Solar Water Heating"]
    assert len(set(categories)) == 2


def test_recommender_output_guarantees_unique_labels():
    rec1 = _make_recommendation(category="Custom Upgrade", recommendation="Upgrade unit 1")
    rec2 = _make_recommendation(category="Custom Upgrade", recommendation="Upgrade unit 2")
    output = RecommenderOutput(
        recommendations=[rec1, rec2],
        climate_considerations="Considerations.",
        summary="Summary.",
    )
    categories = [r.category for r in output.recommendations]
    assert len(set(categories)) == 2
    assert "Custom Upgrade (Phase 1)" in categories
    assert "Custom Upgrade (Phase 2)" in categories

def test_recommender_output_empty_recommendations():
    with pytest.raises(ValidationError, match="At least 1"):
        RecommenderOutput(
            recommendations=[],
            climate_considerations="text",
            summary="text",
        )


# ── PipelineResult ───────────────────────────────────────────────────────────

def test_pipeline_result_valid():
    analysis = BuildingAnalysis(
        roof_type="flat",
        facade_material="brick",
        estimated_orientation="N-S",
        visible_issues=["cracks"],
        green_potential_score=50,
        building_age_estimate="10 years",
        climate_zone="Composite",
    )
    standards = StandardsMatch(
        matched_criteria=[
            _make_criterion(criterion_id=f"C{i}") for i in range(1, 4)
        ]
    )
    recommender = RecommenderOutput(
        recommendations=[_make_recommendation()],
        climate_considerations="Hot climate.",
        summary="Needs work.",
    )
    result = PipelineResult(
        building_analysis=analysis,
        standards_match=standards,
        recommender_output=recommender,
    )
    assert result.building_analysis.roof_type == "flat"
    assert len(result.standards_match.matched_criteria) == 3
    assert len(result.recommender_output.recommendations) == 1


# ── PipelineError ────────────────────────────────────────────────────────────

def test_pipeline_error_message_format():
    err = PipelineError(stage="Analyzer", message="Image too dark")
    assert str(err) == "[Analyzer] Image too dark"
    assert err.stage == "Analyzer"


def test_pipeline_error_with_original():
    original = ValueError("bad json")
    err = PipelineError(stage="Recommender", message="Failed", original_error=original)
    assert err.original_error is original
