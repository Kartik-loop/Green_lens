"""Retry-enabled Gemini API client using the google-genai SDK.

Provides structured output by combining Gemini's JSON response mode with
Pydantic validation and automatic retries on transient failures.
"""
from __future__ import annotations

import json
import logging
import re
import time
from typing import Any

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError

from pipeline.models import PipelineError

from google.genai import errors as genai_errors

# Exceptions worth retrying — includes google.genai errors, api_core, and validation errors
_retryable_list: list[type[Exception]] = [
    genai_errors.ServerError,
    genai_errors.APIError,
    json.JSONDecodeError,
    ValidationError,
    ValueError,
]

try:
    from google.api_core import exceptions as api_exceptions

    _retryable_list.extend([
        api_exceptions.ResourceExhausted,
        api_exceptions.ServiceUnavailable,
        api_exceptions.DeadlineExceeded,
    ])
except ImportError:
    pass

try:
    import httpx
    _retryable_list.extend([httpx.TimeoutException, httpx.NetworkError])
except ImportError:
    pass

_RETRYABLE_EXCEPTIONS: tuple[type[Exception], ...] = tuple(_retryable_list)


def extract_json(text: str) -> dict:
    """Extract a JSON object from model output, handling markdown fences."""
    if not text:
        raise ValueError("Empty response text")

    # Strip markdown fences if present
    match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL | re.IGNORECASE)
    if match:
        text_to_parse = match.group(1)
    else:
        text_to_parse = text

    # Find the outermost '{' and '}'
    start_idx = text_to_parse.find("{")
    end_idx = text_to_parse.rfind("}")

    if start_idx != -1 and end_idx != -1 and start_idx < end_idx:
        text_to_parse = text_to_parse[start_idx : end_idx + 1]

    return json.loads(text_to_parse)


class GeminiClient:
    """Wrapper around the google-genai SDK with retries and Pydantic validation."""

    def __init__(self, api_key: str, model_name: str = "gemini-2.5-flash"):
        self._client = genai.Client(api_key=api_key)
        self._model_name = model_name

    def call_structured(
        self,
        prompt_parts: list[Any],
        response_model: type[BaseModel],
        temperature: float = 0.2,
        stage_name: str = "pipeline",
    ) -> BaseModel:
        """Make a Gemini call and validate the response against a Pydantic model.

        Retries up to 3 times with exponential backoff on transient failures,
        malformed JSON, or schema validation errors.
        """
        max_attempts = 3
        backoff = 2

        # Build the content parts for the new SDK
        contents: list[Any] = []
        for part in prompt_parts:
            if isinstance(part, dict):
                if "text" in part:
                    contents.append(part["text"])
                elif "inline_data" in part:
                    inline = part["inline_data"]
                    import base64

                    raw_data = inline["data"]
                    if isinstance(raw_data, str):
                        raw_data = base64.b64decode(raw_data)
                    contents.append(
                        types.Part.from_bytes(
                            data=raw_data,
                            mime_type=inline.get("mime_type", "image/jpeg"),
                        )
                    )
            elif isinstance(part, str):
                contents.append(part)

        config = types.GenerateContentConfig(
            temperature=temperature,
            response_mime_type="application/json",
            response_json_schema=response_model.model_json_schema(),
        )

        for attempt in range(1, max_attempts + 1):
            try:
                response = self._client.models.generate_content(
                    model=self._model_name,
                    contents=contents,
                    config=config,
                )

                response_text = response.text
                if not response_text:
                    raise ValueError("Received empty response from Gemini API.")

                json_data = extract_json(response_text)
                return response_model.model_validate(json_data)

            except _RETRYABLE_EXCEPTIONS as e:
                logger.warning(
                    "Attempt %d/%d failed for stage '%s': %s",
                    attempt,
                    max_attempts,
                    stage_name,
                    e,
                )
                if attempt == max_attempts:
                    raise PipelineError(
                        stage=stage_name,
                        message=f"Failed after {max_attempts} attempts: {e}",
                        original_error=e,
                    ) from e
                time.sleep(backoff)
                backoff *= 2
            except genai_errors.ClientError as e:
                # Retry if rate limited (429) or resource exhausted
                is_rate_limited = getattr(e, "code", None) == 429 or "429" in str(e) or "resource" in str(e).lower()
                if is_rate_limited and attempt < max_attempts:
                    logger.warning(
                        "Rate limit on attempt %d/%d for stage '%s': %s. Retrying in %ds...",
                        attempt,
                        max_attempts,
                        stage_name,
                        e,
                        backoff,
                    )
                    time.sleep(backoff)
                    backoff *= 2
                    continue
                raise PipelineError(
                    stage=stage_name,
                    message=f"API client error: {e}",
                    original_error=e,
                ) from e
            except Exception as e:
                raise PipelineError(
                    stage=stage_name,
                    message=f"Unexpected error: {e}",
                    original_error=e,
                ) from e

