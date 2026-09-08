"""Integration tests for the GreenLens pipeline.

These tests call the real Gemini API and require a valid GEMINI_API_KEY
environment variable or .streamlit/secrets.toml.

Run with:
    GEMINI_API_KEY=<key> python -m pytest tests/test_pipeline.py -v --timeout=120
"""
from __future__ import annotations

import os
import sys

import pytest

# Allow imports from project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pipeline.gemini_client import GeminiClient, extract_json
from pipeline.models import (
    BuildingAnalysis,
    PipelineError,
    RecommenderOutput,
    StandardsMatch,
)
from pipeline.standards_matcher import run_standards_matcher
from pipeline.recommender import run_recommender
from tests.sample_buildings import SAMPLE_BUILDINGS


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────────────────────

def _get_api_key() -> str:
    """Try multiple sources for the API key."""
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key
    # Try reading from .streamlit/secrets.toml
    secrets_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        ".streamlit",
        "secrets.toml",
    )
    if os.path.exists(secrets_path):
        import tomllib
        with open(secrets_path, "rb") as f:
            secrets = tomllib.load(f)
        key = secrets.get("GEMINI_API_KEY")
        if key:
            return key
    pytest.skip("No GEMINI_API_KEY available — skipping integration tests.")


@pytest.fixture(scope="module")
def client() -> GeminiClient:
    return GeminiClient(api_key=_get_api_key())


# ─────────────────────────────────────────────────────────────────────────────
# Unit tests (no API key needed)
# ─────────────────────────────────────────────────────────────────────────────

class TestExtractJson:
    def test_plain_json(self):
        result = extract_json('{"name": "test"}')
        assert result == {"name": "test"}

    def test_fenced_json(self):
        result = extract_json('```json\n{"a": 1}\n```')
        assert result == {"a": 1}

    def test_json_with_surrounding_text(self):
        result = extract_json('Here is the result: {"b": 2} end.')
        assert result == {"b": 2}

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            extract_json("")

    def test_no_json_raises(self):
        with pytest.raises(Exception):
            extract_json("no json here at all")


# ─────────────────────────────────────────────────────────────────────────────
# Integration tests (require API key)
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.integration
class TestStandardsMatcher:
    """Test Stage 2 with each sample building."""

    @pytest.mark.parametrize(
        "sample",
        SAMPLE_BUILDINGS,
        ids=[s["name"] for s in SAMPLE_BUILDINGS],
    )
    def test_standards_match(self, client: GeminiClient, sample: dict):
        result = run_standards_matcher(
            client=client,
            analysis=sample["analysis"],
            city=sample["city"],
            building_type=sample["building_type"],
        )
        assert isinstance(result, StandardsMatch)
        assert len(result.matched_criteria) >= 3
        # Check that we get a mix of standards
        standards_seen = {c.standard for c in result.matched_criteria}
        assert len(standards_seen) >= 1  # At least one standard type


@pytest.mark.integration
class TestRecommender:
    """Test Stage 3 with a pre-built standards match."""

    def test_recommender_delhi(self, client: GeminiClient):
        sample = SAMPLE_BUILDINGS[0]  # Old Delhi Heritage

        # First run standards matcher
        standards = run_standards_matcher(
            client=client,
            analysis=sample["analysis"],
            city=sample["city"],
            building_type=sample["building_type"],
        )

        # Then run recommender
        result = run_recommender(
            client=client,
            analysis=sample["analysis"],
            standards_match=standards,
            city=sample["city"],
            building_type=sample["building_type"],
        )

        assert isinstance(result, RecommenderOutput)
        assert len(result.recommendations) >= 1
        assert result.summary != ""
        assert result.climate_considerations != ""

        # Verify cost estimates are present and reasonable
        for rec in result.recommendations:
            assert rec.estimated_cost.min_inr >= 0
            assert rec.estimated_cost.max_inr >= rec.estimated_cost.min_inr
            assert rec.estimated_annual_savings_inr.min_inr >= 0
            assert rec.payback_years >= 0


@pytest.mark.integration
class TestFullPipeline:
    """Test the full Standards Matcher → Recommender flow for all samples."""

    @pytest.mark.parametrize(
        "sample",
        SAMPLE_BUILDINGS[:3],  # Test first 3 to save API costs
        ids=[s["name"] for s in SAMPLE_BUILDINGS[:3]],
    )
    def test_end_to_end(self, client: GeminiClient, sample: dict):
        # Stage 2
        standards = run_standards_matcher(
            client=client,
            analysis=sample["analysis"],
            city=sample["city"],
            building_type=sample["building_type"],
        )
        assert isinstance(standards, StandardsMatch)

        # Stage 3
        recs = run_recommender(
            client=client,
            analysis=sample["analysis"],
            standards_match=standards,
            city=sample["city"],
            building_type=sample["building_type"],
        )
        assert isinstance(recs, RecommenderOutput)
        assert len(recs.recommendations) >= 1

        # Verify every recommendation has GRIHA/IGBC references
        for rec in recs.recommendations:
            has_refs = len(rec.griha_criteria) > 0 or len(rec.igbc_credits) > 0
            assert has_refs, f"Recommendation '{rec.category}' has no standards references"
