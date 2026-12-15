"""Current-weather REST API backed by Open-Meteo."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any, AsyncIterator, Literal

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, ValidationError

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
UPSTREAM_TIMEOUT_SECONDS = 10.0

WEATHER_DESCRIPTIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


class WeatherResponse(BaseModel):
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
    data_source: Literal["Open-Meteo"] = "Open-Meteo"


class GeocodingResult(BaseModel):
    name: str
    country: str
    latitude: float
    longitude: float
    admin1: str | None = None


class GeocodingResponse(BaseModel):
    results: list[GeocodingResult]


class CurrentConditions(BaseModel):
    time: datetime
    temperature_2m: float
    apparent_temperature: float
    relative_humidity_2m: int
    wind_speed_10m: float
    weather_code: int


class ForecastResponse(BaseModel):
    timezone: str
    current: CurrentConditions


async def get_http_client() -> AsyncIterator[httpx.AsyncClient]:
    async with httpx.AsyncClient(timeout=UPSTREAM_TIMEOUT_SECONDS) as client:
        yield client


async def request_json(
    client: httpx.AsyncClient,
    url: str,
    params: dict[str, str | int | float],
) -> Any:
    try:
        response = await client.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=504,
            detail="The Open-Meteo request timed out.",
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail="Open-Meteo returned an unsuccessful response.",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail="Open-Meteo is unavailable.",
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=502,
            detail="Open-Meteo returned invalid JSON.",
        ) from exc


def parse_geocoding_response(payload: Any) -> list[GeocodingResult]:
    if not isinstance(payload, dict):
        raise HTTPException(
            status_code=502,
            detail="Open-Meteo returned an invalid geocoding response.",
        )

    # Open-Meteo omits `results` when a valid search returns no matches.
    if "results" not in payload and "generationtime_ms" in payload:
        return []

    try:
        return GeocodingResponse.model_validate(payload).results
    except ValidationError as exc:
        raise HTTPException(
            status_code=502,
            detail="Open-Meteo returned an invalid geocoding response.",
        ) from exc


def location_choice(result: GeocodingResult) -> dict[str, str]:
    choice = {"name": result.name, "country": result.country}
    if result.admin1:
        choice["admin1"] = result.admin1
    return choice


def select_location(
    query: str,
    results: list[GeocodingResult],
) -> GeocodingResult:
    if not results:
        raise HTTPException(status_code=404, detail="Location not found.")

    search_name = query.split(",", maxsplit=1)[0].strip().casefold()
    exact_matches = [
        result for result in results if result.name.casefold() == search_name
    ]
    candidates = exact_matches or results

    if len(candidates) > 1:
        choices = sorted(
            (location_choice(result) for result in candidates),
            key=lambda choice: (
                choice["name"].casefold(),
                choice.get("admin1", "").casefold(),
                choice["country"].casefold(),
            ),
        )
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Location is ambiguous; add a region or country.",
                "choices": choices,
            },
        )

    return candidates[0]


app = FastAPI(
    title="Project 001 Weather API",
    description="Current weather from the Open-Meteo Geocoding and Forecast APIs.",
    version="1.0.0",
)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse()


@app.get("/weather", response_model=WeatherResponse)
async def weather(
    location: Annotated[str, Query(min_length=1, max_length=100)],
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
) -> WeatherResponse:
    if any(ord(character) < 32 or ord(character) == 127 for character in location):
        raise HTTPException(
            status_code=422,
            detail="Location contains invalid characters.",
        )

    parts = [part.strip() for part in location.strip().split(",")]
    if not location.strip() or any(not part for part in parts):
        raise HTTPException(
            status_code=422,
            detail="Location must contain a name and non-empty qualifiers.",
        )
    normalized_location = ", ".join(parts)

    geocoding_payload = await request_json(
        client,
        GEOCODING_URL,
        {
            "name": normalized_location,
            "count": 10,
            "language": "en",
            "format": "json",
        },
    )
    results = parse_geocoding_response(geocoding_payload)
    resolved = select_location(normalized_location, results)

    forecast_payload = await request_json(
        client,
        FORECAST_URL,
        {
            "latitude": resolved.latitude,
            "longitude": resolved.longitude,
            "current": (
                "temperature_2m,apparent_temperature,relative_humidity_2m,"
                "wind_speed_10m,weather_code"
            ),
            "temperature_unit": "celsius",
            "wind_speed_unit": "kmh",
            "timezone": "auto",
        },
    )
    try:
        forecast = ForecastResponse.model_validate(forecast_payload)
    except ValidationError as exc:
        raise HTTPException(
            status_code=502,
            detail="Open-Meteo returned invalid current-weather data.",
        ) from exc

    current = forecast.current
    return WeatherResponse(
        location=resolved.name,
        country=resolved.country,
        latitude=resolved.latitude,
        longitude=resolved.longitude,
        temperature_c=current.temperature_2m,
        apparent_temperature_c=current.apparent_temperature,
        relative_humidity_percent=current.relative_humidity_2m,
        wind_speed_kmh=current.wind_speed_10m,
        weather_code=current.weather_code,
        weather_description=WEATHER_DESCRIPTIONS.get(
            current.weather_code,
            "Unknown weather conditions",
        ),
        weather_data_time=current.time,
        timezone=forecast.timezone,
    )
