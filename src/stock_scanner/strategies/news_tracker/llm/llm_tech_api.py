import json
import logging
import time
from typing import Any, cast

from openai import OpenAI

from config.app_config import ConfigKeys
from src.stock_scanner.core.types import Forecast, LLMResponse, valid_forecasts_set

logger = logging.getLogger(__name__)
llm_logger = logging.getLogger("llm.api")

Keys = ConfigKeys.from_json()
client = OpenAI(api_key=Keys.deepseek_tech_api_key, base_url="https://api.deepseek.com", timeout=15)

tech_response_schema: dict[str, Any] = {
    "type": "object",
    "properties": {
        "company": {"type": "string"},
        "company_analysis": {"type": "string"},
        "company_forecast": {"type": "string", "enum": list(valid_forecasts_set)},
        "sector": {"type": "string"},
        "sector_analysis": {"type": "string"},
        "sector_forecast": {"type": "string", "enum": list(valid_forecasts_set)},
        "justification": {"type": "string"},
    },
    "required": [
        "company",
        "company_analysis",
        "company_forecast",
        "sector",
        "sector_analysis",
        "sector_forecast",
        "justification",
    ],
    "additionalProperties": False,
}


def _parse_llm_tech_response(raw_text: str | None) -> LLMResponse | None:
    if not raw_text:
        return None
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        logger.warning("LLM zwrócił niepoprawny JSON")
        return None

    if not isinstance(data, dict):
        return None

    company_forecast = data.get("company_forecast")
    sector_forecast = data.get("sector_forecast")

    if company_forecast not in valid_forecasts_set or sector_forecast not in valid_forecasts_set:
        logger.warning("LLM zwrócił niepoprawny forecast")
        return None

    return {
        "company": _as_stripped_str(data.get("company")),
        "sector": _as_stripped_str(data.get("sector")),
        "company_forecast": cast(Forecast, company_forecast),
        "sector_forecast": cast(Forecast, sector_forecast),
        "justification": _as_stripped_str(data.get("justification")),
    }


def _as_stripped_str(value: Any, default: str = "") -> str:
    return value.strip() if isinstance(value, str) else default


def send_tech_prompt(entry_content: str, system_prompt: str) -> LLMResponse | None:
    started_at = time.perf_counter()

    response = client.responses.create(
        model="deepseek-flash",
        instructions=system_prompt,
        reasoning={"effort": "none"},
        input=[{"role": "user", "content": entry_content}],
        text={
            "format": {
                "type": "json_schema",
                "name": "tech_stock_classification",
                "schema": tech_response_schema,
                "strict": True,
            }
        },
    )

    raw_text = getattr(response, "output_text", None)
    elapsed_s = time.perf_counter() - started_at
    llm_logger.info(f"Tech prompt processing time: {elapsed_s: .2f} s")

    return _parse_llm_tech_response(raw_text)
