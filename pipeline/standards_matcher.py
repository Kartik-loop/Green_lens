"""Stage 2: Standards Matcher — maps building analysis to GRIHA/IGBC criteria."""
from __future__ import annotations

from pipeline.gemini_client import GeminiClient
from pipeline.models import BuildingAnalysis, StandardsMatch
from pipeline.prompts import get_standards_matcher_prompt


def run_standards_matcher(
    client: GeminiClient,
    analysis: BuildingAnalysis,
    city: str,
    building_type: str,
) -> StandardsMatch:
    """Map the building analysis findings to specific GRIHA/IGBC criteria.

    This is Stage 2 of the pipeline — it identifies which green building
    standards are relevant and describes the gaps.
    """
    prompt_text = get_standards_matcher_prompt(
        analysis=analysis,
        city=city,
        building_type=building_type,
    )

    return client.call_structured(
        prompt_parts=[{"text": prompt_text}],
        response_model=StandardsMatch,
        temperature=0.2,
        stage_name="Standards Matcher",
    )
