"""The hello-world: an OpenAI-compatible request round-trips through the proxy."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from client.proxy_api.app import create_app


@pytest.fixture
def client():
    with TestClient(create_app()) as test_client:
        yield test_client


def _chat(client, content: str, **extra):
    return client.post(
        "/v1/chat/completions",
        json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": content}], **extra},
    )


def test_raw_roundtrip_and_headers(client):
    resp = _chat(client, "explain how B-trees work")
    assert resp.status_code == 200
    assert resp.headers["X-Sentinia-Lane"] == "raw"
    body = resp.json()
    assert body["object"] == "chat.completion"
    assert body["choices"][0]["message"]["content"]


def test_credentials_take_local_lane(client):
    resp = _chat(client, "here is my key api_key = sk-ABCDEFGHIJKLMNOP1234567890")
    assert resp.status_code == 200
    assert resp.headers["X-Sentinia-Lane"] == "local"


def test_models_endpoint(client):
    resp = client.get("/v1/models")
    assert resp.status_code == 200
    assert resp.json()["object"] == "list"
    assert resp.json()["data"]


def test_streaming_returns_sse(client):
    resp = _chat(client, "hello there", stream=True)
    assert resp.status_code == 200
    assert "data:" in resp.text
    assert "[DONE]" in resp.text


def test_native_ledger_endpoint(client):
    _chat(client, "explain how B-trees work")  # commit a raw-lane disclosure
    resp = client.get("/sentinia/ledger")
    assert resp.status_code == 200
    assert resp.json()["provider"] == "mock"
