"""The localhost backend must refuse requests from ordinary web pages."""

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

import main

client = TestClient(main.app)  # no lifespan: startup needs LanguageTool/Ollama

EXT = "chrome-extension://" + "a" * 32


@pytest.mark.parametrize(
    "origin, allowed",
    [
        (None, True),  # desktop app (httpx sends no Origin)
        (EXT, True),
        ("https://evil.example", False),
        ("http://localhost:3000", False),
        ("null", False),
    ],
)
def test_origin_allowed(origin, allowed):
    assert main.origin_allowed(origin) is allowed


@pytest.mark.parametrize("path", ["/history", "/stats", "/coach-tip"])
def test_web_page_cannot_read_private_endpoints(path):
    r = client.get(path, headers={"Origin": "https://evil.example"})
    assert r.status_code == 403


def test_web_page_cannot_post_text():
    r = client.post(
        "/rewrite",
        json={"text": "hello", "mode": "professional"},
        headers={"Origin": "https://evil.example"},
    )
    assert r.status_code == 403


def test_web_page_cannot_open_websocket():
    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect("/ws", headers={"Origin": "https://evil.example"}):
            pass
    assert exc.value.code == 1008


def test_preflight_from_web_page_is_refused():
    r = client.options(
        "/check",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"},
    )
    assert "access-control-allow-origin" not in r.headers
