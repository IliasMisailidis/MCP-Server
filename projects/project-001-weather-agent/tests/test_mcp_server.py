import asyncio
import socket
import unittest
from typing import Any, Callable
from unittest.mock import patch

import httpx
import uvicorn
from fastmcp import Client
from mcp.server.mcpserver.exceptions import ToolError

import mcp_server

HTTPX_ASYNC_CLIENT = httpx.AsyncClient


def valid_weather() -> dict[str, Any]:
    return {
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
    }


class McpWeatherServerTests(unittest.IsolatedAsyncioTestCase):
    async def call_weather(
        self,
        handler: Callable[[httpx.Request], httpx.Response],
        location: str = "Athens, Greece",
    ) -> Any:
        transport = httpx.MockTransport(handler)
        with patch.dict(
            "os.environ",
            {"WEATHER_API_URL": "http://weather-api:9001"},
        ):
            async with Client(mcp_server.mcp) as client:
                with patch(
                    "mcp_server.httpx.AsyncClient",
                    side_effect=lambda **kwargs: HTTPX_ASYNC_CLIENT(
                        transport=transport,
                        **kwargs,
                    ),
                ):
                    return await client.call_tool(
                        "get_weather",
                        {"location": location},
                        raise_on_error=False,
                    )

    async def test_initialization_and_tools_list_expose_exact_schema(self) -> None:
        async with Client(mcp_server.mcp) as client:
            self.assertEqual(client.server_info.name, "Weather MCP Server")
            tools = await client.list_tools()

        self.assertEqual(len(tools), 1)
        self.assertEqual(tools[0].name, "get_weather")
        self.assertEqual(tools[0].input_schema["type"], "object")
        self.assertEqual(tools[0].input_schema["properties"]["location"]["type"], "string")
        self.assertEqual(tools[0].input_schema["required"], ["location"])

    async def test_streamable_http_initialization_and_tool_call(self) -> None:
        backend_transport = httpx.MockTransport(
            lambda request: httpx.Response(200, json=valid_weather())
        )
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]

        app = mcp_server.mcp.http_app(
            path="/mcp",
            host_origin_protection=True,
            allowed_hosts=[f"127.0.0.1:{port}"],
        )
        config = uvicorn.Config(
            app,
            host="127.0.0.1",
            port=port,
            log_level="critical",
        )
        server = uvicorn.Server(config)
        server_task = asyncio.create_task(server.serve())
        try:
            for _ in range(100):
                if server.started:
                    break
                if server_task.done():
                    await server_task
                await asyncio.sleep(0.05)
            self.assertTrue(server.started, "Local Streamable HTTP server did not start.")

            async with HTTPX_ASYNC_CLIENT(
                base_url=f"http://127.0.0.1:{port}"
            ) as health_client:
                health_response = await health_client.get("/health")
            self.assertEqual(health_response.status_code, 200)
            self.assertEqual(health_response.json(), {"status": "ok"})

            with (
                patch.dict(
                    "os.environ",
                    {"WEATHER_API_URL": "http://weather-api:9001"},
                ),
                patch(
                    "mcp_server.httpx.AsyncClient",
                    side_effect=lambda **kwargs: HTTPX_ASYNC_CLIENT(
                        transport=backend_transport,
                        **kwargs,
                    ),
                ),
            ):
                async with Client(f"http://127.0.0.1:{port}/mcp") as client:
                    self.assertEqual(client.server_info.name, "Weather MCP Server")
                    tools = await client.list_tools()
                    result = await client.call_tool(
                        "get_weather",
                        {"location": "Athens, Greece"},
                    )

            self.assertEqual([tool.name for tool in tools], ["get_weather"])
            self.assertFalse(result.is_error)
            self.assertEqual(
                result.structured_content["location"],
                "Athens",
            )
        finally:
            server.should_exit = True
            await asyncio.wait_for(server_task, timeout=5)

    async def test_tool_returns_structured_weather_and_preserves_fields(self) -> None:
        result = await self.call_weather(
            lambda request: httpx.Response(200, json=valid_weather())
        )

        self.assertFalse(result.is_error)
        self.assertEqual(result.structured_content["temperature_c"], 18.2)
        self.assertEqual(
            result.structured_content["weather_data_time"],
            "2026-12-15T17:00:00",
        )
        self.assertEqual(result.structured_content["data_source"], "Open-Meteo")
        self.assertEqual(result.structured_content["wind_speed_kmh"], 8.4)

    async def test_invalid_location_returns_clear_tool_error(self) -> None:
        def unexpected_request(request: httpx.Request) -> httpx.Response:
            raise AssertionError(f"Invalid input called the backend: {request.url}")

        result = await self.call_weather(
            unexpected_request,
            "   ",
        )

        self.assertTrue(result.is_error)
        self.assertIn("1 to 100 printable characters", result.content[0].text)

    async def test_empty_location_qualifier_is_rejected(self) -> None:
        def unexpected_request(request: httpx.Request) -> httpx.Response:
            raise AssertionError(f"Invalid input called the backend: {request.url}")

        result = await self.call_weather(
            unexpected_request,
            "Athens,,Greece",
        )

        self.assertTrue(result.is_error)
        self.assertIn("non-empty", result.content[0].text)

    async def test_location_not_found_maps_404(self) -> None:
        result = await self.call_weather(
            lambda request: httpx.Response(404, json={"detail": "Location not found."})
        )

        self.assertTrue(result.is_error)
        self.assertIn("could not find", result.content[0].text)

    async def test_ambiguous_location_maps_409_with_choices(self) -> None:
        result = await self.call_weather(
            lambda request: httpx.Response(
                409,
                json={
                    "detail": {
                        "message": "Location is ambiguous.",
                        "choices": [
                            {
                                "name": "Athens",
                                "country": "Greece",
                                "admin1": "Attica",
                            }
                        ],
                    }
                },
            )
        )

        self.assertTrue(result.is_error)
        self.assertIn("Athens, Attica, Greece", result.content[0].text)

    async def test_validation_error_maps_422(self) -> None:
        result = await self.call_weather(
            lambda request: httpx.Response(422, json={"detail": "Invalid location"})
        )

        self.assertTrue(result.is_error)
        self.assertIn("rejected the location", result.content[0].text)

    async def test_backend_timeout_is_reported(self) -> None:
        def timeout(request: httpx.Request) -> httpx.Response:
            raise httpx.ReadTimeout("test timeout")

        result = await self.call_weather(timeout)

        self.assertTrue(result.is_error)
        self.assertIn("timed out", result.content[0].text)

    async def test_backend_unavailable_is_reported(self) -> None:
        def unavailable(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectError("test connection failure")

        result = await self.call_weather(unavailable)

        self.assertTrue(result.is_error)
        self.assertIn("unavailable", result.content[0].text)

    async def test_backend_failure_is_reported(self) -> None:
        result = await self.call_weather(
            lambda request: httpx.Response(503, json={"detail": "unavailable"})
        )

        self.assertTrue(result.is_error)
        self.assertIn("HTTP 503", result.content[0].text)

    async def test_invalid_backend_response_is_not_returned_as_weather(self) -> None:
        result = await self.call_weather(
            lambda request: httpx.Response(200, json={"temperature_c": "unknown"})
        )

        self.assertTrue(result.is_error)
        self.assertIn("invalid weather data", result.content[0].text)

    async def test_backend_url_must_be_configured(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(ToolError):
                mcp_server._weather_api_url()


if __name__ == "__main__":
    unittest.main()
