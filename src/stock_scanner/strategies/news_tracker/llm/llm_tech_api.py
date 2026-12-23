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
        "company_analysis": {"type": "string"},
        "company_forecast": {"type": "string", "enum": list(valid_forecasts_set)},
        "sector_analysis": {"type": "string"},
        "sector_forecast": {"type": "string", "enum": list(valid_forecasts_set)},
        "justification": {"type": "string"},
    },
    "required": ["company_analysis", "company_forecast", "sector_analysis", "sector_forecast", "justification"],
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
    justification = data.get("justification")

    if company_forecast not in valid_forecasts_set or sector_forecast not in valid_forecasts_set:
        logger.warning("LLM zwrócił niepoprawny forecast")
        return None
    if not isinstance(justification, str) or not justification.strip():
        return None

    return {
        "company_forecast": cast(Forecast, company_forecast),
        "sector_forecast": cast(Forecast, sector_forecast),
        "justification": justification.strip(),
    }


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
    elapsed_ms = (time.perf_counter() - started_at) * 1000
    llm_logger.info(f"Tech prompt processing time: {elapsed_ms}")

    return _parse_llm_tech_response(raw_text)
