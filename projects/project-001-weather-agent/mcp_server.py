"""MCP weather tool backed by the internal Weather REST API."""

from __future__ import annotations

import os
from datetime import datetime
from typing import Literal
from urllib.parse import urlsplit

import httpx
from fastmcp import FastMCP
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, ValidationError
from starlette.requests import Request
from starlette.responses import JSONResponse

BACKEND_TIMEOUT_SECONDS = 25.0
TOOL_TIMEOUT_SECONDS = 30.0
MAX_LOCATION_LENGTH = 100


class WeatherResult(BaseModel):
    location: str
    country: str
    latitude: float
    longitude: float
    temperature_c: float
    apparent_temperature_c: float
    relative_humidity_percent: int
    wind_speed_kmh: float
    weather_code: int
    weather_description: str
    weather_data_time: datetime
    timezone: str
    data_source: Literal["Open-Meteo"]


mcp = FastMCP(
    name="Weather MCP Server",
    instructions=(
        "Use get_weather for current weather. Ask for a country or region "
        "when a location is ambiguous."
    ),
)


def _weather_api_url() -> str:
    value = os.environ.get("WEATHER_API_URL", "").strip()
    parsed = urlsplit(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ToolError("WEATHER_API_URL must be an HTTP or HTTPS service URL.")
    return value.rstrip("/")


def _validate_location(location: str) -> str:
    if not isinstance(location, str):
        raise ToolError("Location must be provided as text.")

    normalized = location.strip()
    if (
        not normalized
        or len(normalized) > MAX_LOCATION_LENGTH
        or any(
            ord(character) < 32 or ord(character) == 127
            for character in normalized
        )
    ):
        raise ToolError(
            "Enter a location with 1 to 100 printable characters."
        )

    parts = [part.strip() for part in normalized.split(",")]
    if any(not part for part in parts):
        raise ToolError(
            "Use a city name, optionally followed by "
            "non-empty region or country names."
        )
    return ", ".join(parts)


def _ambiguity_message(response: httpx.Response) -> str:
    try:
        detail = response.json().get("detail")
    except (ValueError, AttributeError):
        detail = None

    if isinstance(detail, dict):
        choices = detail.get("choices")
        if isinstance(choices, list):
            labels = []
            for choice in choices:
                if not isinstance(choice, dict):
                    continue
                name = choice.get("name")
                country = choice.get("country")
                if isinstance(name, str) and isinstance(country, str):
                    region = choice.get("admin1")
                    label = (
                        f"{name}, {region}, {country}"
                        if region
                        else f"{name}, {country}"
                    )
                    labels.append(label)
            if labels:
                return (
                    "Location is ambiguous. Add a region or country. "
                    f"Possible matches: {'; '.join(labels)}."
                )

    return "Location is ambiguous. Add a region or country."


@mcp.tool(timeout=TOOL_TIMEOUT_SECONDS)
async def get_weather(location: str) -> WeatherResult:
    """Get current weather for a city or city-and-country string.

    Args:
        location: A city name, optionally followed by a region or country.
    """
    normalized_location = _validate_location(location)
    backend_url = _weather_api_url()

    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(BACKEND_TIMEOUT_SECONDS, connect=5.0)
        ) as client:
            response = await client.get(
                f"{backend_url}/weather",
                params={"location": normalized_location},
            )
    except httpx.TimeoutException as exc:
        raise ToolError("The Weather API request timed out.") from exc
    except httpx.RequestError as exc:
        raise ToolError("The Weather API is unavailable.") from exc

    if response.status_code == 404:
        raise ToolError(
            "The Weather API could not find that location. Add a country or region."
        )
    if response.status_code == 409:
        raise ToolError(_ambiguity_message(response))
    if response.status_code == 422:
        raise ToolError(
            "The Weather API rejected the location. Use a valid city name "
            "and qualifiers."
        )
    if response.status_code >= 500:
        raise ToolError(
            f"The Weather API failed with HTTP {response.status_code}."
        )

    try:
        response.raise_for_status()
        return WeatherResult.model_validate(response.json())
    except httpx.HTTPStatusError as exc:
        raise ToolError(
            f"The Weather API rejected the request with HTTP {response.status_code}."
        ) from exc
    except (ValueError, ValidationError) as exc:
        raise ToolError("The Weather API returned invalid weather data.") from exc


@mcp.custom_route("/health", methods=["GET"])
async def health(_request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=8001,
        path="/mcp",
        host_origin_protection=True,
        allowed_hosts=[
            "mcp-server:8001",
            "localhost:8001",
            "127.0.0.1:8001",
        ],
    )
