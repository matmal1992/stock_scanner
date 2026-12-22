import json
import logging
from typing import Any, cast

from openai import OpenAI

from config.app_config import ConfigKeys
from src.stock_scanner.core.types import Forecast, LLMResponse, valid_forecasts_set
from src.stock_scanner.strategies.news_tracker.llm.prompts import stock_analysing_prompt

logger = logging.getLogger(__name__)
Keys = ConfigKeys.from_json()
client = OpenAI(api_key=Keys.deepseek_api_key, base_url="https://api.deepseek.com", timeout=15)


stock_schema: dict[str, Any] = {
    "type": "object",
    "properties": {
        "analysis": {"type": "string"},
        "forecast": {
            "type": "string",
            "enum": ["Silny wzrost", "Wzrost", "Neutralny", "Spadek"],
        },
        "justification": {"type": "string"},
    },
    "required": ["analysis", "forecast", "justification"],
    "additionalProperties": False,
}


def _parse_stock_response(raw_text: str | None) -> LLMResponse | None:
    if not raw_text:
        return None

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        logger.warning("LLM zwrócił niepoprawny JSON")
        return None

    if not isinstance(data, dict):
        return None

    forecast = data.get("forecast")
    justification = data.get("justification")

    if forecast not in valid_forecasts_set:
        logger.warning("LLM zwrócił niepoprawny forecast")
        return None

    if not isinstance(justification, str) or not justification.strip():
        return None

    return {
        "forecast": cast(Forecast, forecast),
        "justification": justification.strip(),
    }


def send_stock_prompt(entry_content: str) -> LLMResponse | None:
    response = client.responses.create(
        model="deepseek-flash",
        instructions=stock_analysing_prompt,
        reasoning={"effort": "none"},
        input=[{"role": "user", "content": entry_content}],
        text={
            "format": {
                "type": "json_schema",
                "name": "stock_classification",
                "schema": stock_schema,
                "strict": True,
            }
        },
    )

    raw_text = getattr(response, "output_text", None)
    return _parse_stock_response(raw_text)
