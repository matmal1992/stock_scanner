from typing import Literal, TypedDict, get_args

Forecast = Literal["Silny wzrost", "Wzrost", "Neutralny", "Spadek", "Silny spadek"]
valid_forecasts_set: set[str] = set(get_args(Forecast))

FORECAST_ICONS: dict[str, str] = {
    "Silny wzrost": "🟩",
    "Wzrost": "🟩",
    "Neutralny": "⬜",
    "Spadek": "🟥",
    "Silny spadek": "🟥",
}


class NewsEntry(TypedDict):
    id: int
    source_type: str
    ticker: str | None
    title: str
    link: str
    published: str | None
    company_forecast: str
    sector_forecast: str
    justification: str
    content: str | None
    summary: str | None
    title_pl: str | None
    content_pl: str | None


class LLMResponse(TypedDict):
    company_forecast: Forecast
    sector_forecast: Forecast
    justification: str
