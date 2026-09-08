"""Stage 1: Building Analyzer — extracts building characteristics from an image."""
from __future__ import annotations

from pipeline.gemini_client import GeminiClient
from pipeline.models import BuildingAnalysis
from pipeline.prompts import get_analyzer_prompt


def run_analyzer(
    client: GeminiClient,
    image_bytes: bytes,
    mime_type: str,
    city: str,
    building_type: str,
) -> BuildingAnalysis:
    """Analyse a building photograph and return structured observations.

    This is Stage 1 of the pipeline — it performs visual analysis only and
    does NOT make retrofit recommendations.
    """
    prompt_text = get_analyzer_prompt(city=city, building_type=building_type)

    # Pass raw bytes — GeminiClient handles the conversion to Part.from_bytes
    prompt_parts = [
        {"text": prompt_text},
        {
            "inline_data": {
                "mime_type": mime_type or "image/jpeg",
                "data": image_bytes,  # raw bytes, not base64-encoded
            }
        },
    ]

    return client.call_structured(
        prompt_parts=prompt_parts,
        response_model=BuildingAnalysis,
        temperature=0.2,
        stage_name="Analyzer",
    )
