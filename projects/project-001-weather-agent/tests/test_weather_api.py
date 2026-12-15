import unittest
from typing import Any, AsyncIterator, Callable

import httpx

import weather_api


def geocoding_result(
    name: str,
    country: str,
    latitude: float,
    longitude: float,
    admin1: str,
) -> dict[str, Any]:
    return {
        "name": name,
        "country": country,
        "latitude": latitude,
        "longitude": longitude,
        "admin1": admin1,
    }


def valid_forecast() -> dict[str, Any]:
    return {
        "timezone": "Europe/Athens",
        "current": {
            "time": "2026-12-15T17:00",
            "temperature_2m": 18.2,
            "apparent_temperature": 17.6,
            "relative_humidity_2m": 55,
            "wind_speed_10m": 8.4,
            "weather_code": 2,
        },
    }


class WeatherApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        weather_api.app.dependency_overrides.clear()
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=weather_api.app),
            base_url="http://testserver",
        )

    async def asyncTearDown(self) -> None:
        weather_api.app.dependency_overrides.clear()
        await self.client.aclose()

    def mock_upstream(
        self,
        handler: Callable[[httpx.Request], httpx.Response],
    ) -> None:
        async def override_http_client() -> AsyncIterator[httpx.AsyncClient]:
            async with httpx.AsyncClient(
                transport=httpx.MockTransport(handler),
            ) as client:
                yield client

        weather_api.app.dependency_overrides[
            weather_api.get_http_client
        ] = override_http_client

    async def test_health_returns_ok_without_upstream_call(self) -> None:
        response = await self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    async def test_weather_returns_validated_current_conditions(self) -> None:
        requests: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            if request.url.path.endswith("/search"):
                return httpx.Response(
                    200,
                    json={
                        "results": [
                            geocoding_result(
                                "Athens",
                                "Greece",
                                37.9838,
                                23.7275,
                                "Attica",
                            ),
                            geocoding_result(
                                "Athens Center",
                                "Greece",
                                37.9755,
                                23.7348,
                                "Attica",
                            ),
                        ]
                    },
                )
            return httpx.Response(200, json=valid_forecast())

        self.mock_upstream(handler)
        response = await self.client.get(
            "/weather",
            params={"location": "Athens, Greece"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "location": "Athens",
                "country": "Greece",
                "latitude": 37.9838,
                "longitude": 23.7275,
                "temperature_c": 18.2,
                "apparent_temperature_c": 17.6,
                "relative_humidity_percent": 55,
                "wind_speed_kmh": 8.4,
                "weather_code": 2,
                "weather_description": "Partly cloudy",
                "weather_data_time": "2026-12-15T17:00:00",
                "timezone": "Europe/Athens",
                "data_source": "Open-Meteo",
            },
        )
        self.assertEqual(len(requests), 2)
        self.assertEqual(requests[0].url.params["name"], "Athens, Greece")
        self.assertEqual(requests[1].url.params["wind_speed_unit"], "kmh")
        self.assertEqual(requests[1].url.params["temperature_unit"], "celsius")

    async def test_blank_location_is_rejected(self) -> None:
        response = await self.client.get("/weather", params={"location": "   "})

        self.assertEqual(response.status_code, 422)

    async def test_empty_location_qualifier_is_rejected(self) -> None:
        response = await self.client.get(
            "/weather",
            params={"location": "Athens,,Greece"},
        )

        self.assertEqual(response.status_code, 422)

    async def test_location_not_found_returns_404(self) -> None:
        self.mock_upstream(
            lambda request: httpx.Response(
                200,
                json={"generationtime_ms": 0.1},
            )
        )

        response = await self.client.get(
            "/weather",
            params={"location": "NoSuchWeatherTownxyz"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Location not found.")

    async def test_ambiguous_location_returns_choices_without_forecast_request(self) -> None:
        requests: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            return httpx.Response(
                200,
                json={
                    "results": [
                        geocoding_result(
                            "Athens",
                            "Greece",
                            37.9838,
                            23.7275,
                            "Attica",
                        ),
                        geocoding_result(
                            "Athens",
                            "United States",
                            33.9519,
                            -83.3576,
                            "Georgia",
                        ),
                    ]
                },
            )

        self.mock_upstream(handler)
        response = await self.client.get("/weather", params={"location": "Athens"})

        self.assertEqual(response.status_code, 409)
        self.assertEqual(len(requests), 1)
        self.assertEqual(len(response.json()["detail"]["choices"]), 2)

    async def test_upstream_timeout_returns_504(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            if request.url.path.endswith("/search"):
                return httpx.Response(
                    200,
                    json={
                        "results": [
                            geocoding_result(
                                "Athens",
                                "Greece",
                                37.9838,
                                23.7275,
                                "Attica",
                            )
                        ]
                    },
                )
            raise httpx.ReadTimeout("test timeout")

        self.mock_upstream(handler)
        response = await self.client.get(
            "/weather",
            params={"location": "Athens, Greece"},
        )

        self.assertEqual(response.status_code, 504)

    async def test_upstream_failure_returns_502(self) -> None:
        self.mock_upstream(
            lambda request: httpx.Response(503, json={"error": "unavailable"})
        )

        response = await self.client.get(
            "/weather",
            params={"location": "Athens, Greece"},
        )

        self.assertEqual(response.status_code, 502)

    async def test_invalid_geocoding_payload_returns_502(self) -> None:
        self.mock_upstream(
            lambda request: httpx.Response(200, json={"unexpected": "shape"})
        )

        response = await self.client.get(
            "/weather",
            params={"location": "Athens, Greece"},
        )

        self.assertEqual(response.status_code, 502)

    async def test_invalid_forecast_payload_returns_502(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            if request.url.path.endswith("/search"):
                return httpx.Response(
                    200,
                    json={
                        "results": [
                            geocoding_result(
                                "Athens",
                                "Greece",
                                37.9838,
                                23.7275,
                                "Attica",
                            )
                        ]
                    },
                )
            return httpx.Response(
                200,
                json={"timezone": "Europe/Athens", "current": {}},
            )

        self.mock_upstream(handler)
        response = await self.client.get(
            "/weather",
            params={"location": "Athens, Greece"},
        )

        self.assertEqual(response.status_code, 502)

    async def test_invalid_forecast_timestamp_returns_502(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            if request.url.path.endswith("/search"):
                return httpx.Response(
                    200,
                    json={
                        "results": [
                            geocoding_result(
                                "Athens",
                                "Greece",
                                37.9838,
                                23.7275,
                                "Attica",
                            )
                        ]
                    },
                )
            forecast = valid_forecast()
            forecast["current"]["time"] = "not-a-timestamp"
            return httpx.Response(200, json=forecast)

        self.mock_upstream(handler)
        response = await self.client.get(
            "/weather",
            params={"location": "Athens, Greece"},
        )

        self.assertEqual(response.status_code, 502)


if __name__ == "__main__":
    unittest.main()
