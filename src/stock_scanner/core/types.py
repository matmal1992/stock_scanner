from typing import Literal, TypedDict, get_args

Forecast = Literal["Silny wzrost", "Wzrost", "Neutralny", "Spadek"]
valid_forecasts_set: set[str] = set(get_args(Forecast))


class NewsEntry(TypedDict):
    id: int
    title: str
    link: str
    published: str | None
    source_type: str
    ticker: str | None
    llm: str
    justification: str
    content: str | None
    summary: str | None
    title_pl: str | None
    content_pl: str | None


class LLMResponse(TypedDict):
    forecast: Forecast
    justification: str
