"""Stage 3: Recommender — generates prioritised retrofit recommendations with costs."""
from __future__ import annotations

from pipeline.gemini_client import GeminiClient
from pipeline.models import BuildingAnalysis, RecommenderOutput, StandardsMatch
from pipeline.prompts import get_recommender_prompt


def run_recommender(
    client: GeminiClient,
    analysis: BuildingAnalysis,
    standards_match: StandardsMatch,
    city: str,
    building_type: str,
) -> RecommenderOutput:
    """Generate actionable retrofit recommendations with cost-benefit estimates.

    This is Stage 3 of the pipeline — it synthesises Stages 1 and 2 into
    concrete, prioritised recommendations.
    """
    prompt_text = get_recommender_prompt(
        analysis=analysis,
        standards_match=standards_match,
        city=city,
        building_type=building_type,
    )

    return client.call_structured(
        prompt_parts=[{"text": prompt_text}],
        response_model=RecommenderOutput,
        temperature=0.3,
        stage_name="Recommender",
    )
