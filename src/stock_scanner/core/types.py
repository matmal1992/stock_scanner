from dataclasses import dataclass
from pathlib import Path
from typing import Literal, TypedDict, get_args

Forecast = Literal["Silny wzrost", "Wzrost", "Neutralny", "Spadek", "Silny spadek"]
valid_forecasts_set: set[str] = set(get_args(Forecast))

FORECAST_ICONS: dict[str, str] = {
    "Silny wzrost": "🟩🟩🟩",
    "Wzrost": "🟩",
    "Neutralny": "⬜",
    "Spadek": "🟥",
    "Silny spadek": "🟥🟥🟥",
}


class NewsEntry(TypedDict):
    id: int
    source_type: str
    company: str | None
    sector: str | None
    title: str
    title_pl: str | None
    content: str | None
    link: str
    published: str | None
    company_forecast: str
    sector_forecast: str
    justification: str


class LLMResponse(TypedDict):
    company: str
    sector: str
    company_forecast: Forecast
    sector_forecast: Forecast
    justification: str


@dataclass(frozen=True)
class Paths:
    root_dir: Path
    app_dir: Path
    internal_dir: Path
    assets_dir: Path
    browsers_dir: Path
    log_dir: Path
    app_log: Path
    llm_api_log: Path
