"""GreenLens Pipeline — three-stage green building retrofit advisor.

Stages:
    1. Analyzer         — visual analysis of building photographs
    2. Standards Matcher — maps findings to GRIHA/IGBC criteria
    3. Recommender       — generates costed retrofit recommendations
"""
from .analyzer import run_analyzer
from .gemini_client import GeminiClient
from .models import (
    BuildingAnalysis,
    CostRange,
    MatchedCriterion,
    PipelineError,
    PipelineResult,
    RecommenderOutput,
    RetrofitRecommendation,
    StandardsMatch,
)
from .recommender import run_recommender
from .standards_matcher import run_standards_matcher

__all__ = [
    "BuildingAnalysis",
    "CostRange",
    "GeminiClient",
    "MatchedCriterion",
    "PipelineError",
    "PipelineResult",
    "RecommenderOutput",
    "RetrofitRecommendation",
    "StandardsMatch",
    "run_analyzer",
    "run_recommender",
    "run_standards_matcher",
]
