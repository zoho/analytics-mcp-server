"""The retry after an expired token must send the same file bytes (issue #59)."""

import json
from types import SimpleNamespace

import pytest
import requests

from src.sdk import analytics_client
from src.sdk.analytics_client import AnalyticsClient

CSV = "id,name\n1,a\n2,b\n3,c\n"
EXPIRED = (401, {"data": {"errorCode": 8535}})
OK = (200, {"data": {"batchKey": "k1"}})


def fake_server(monkeypatch, client, replies):
    """Replay `replies` and record the file bytes each request sends."""
    sent = []

    def post(session, url, params=None, files=None, headers=None):
        if files:
            body = files["FILE"].read()
            sent.append(body.encode() if isinstance(body, str) else body)
        else:
            sent.append(None)
        status, payload = replies.pop(0)
        return SimpleNamespace(status_code=status, text=json.dumps(payload), headers={})

    monkeypatch.setattr(requests.Session, "post", post)
    monkeypatch.setattr(client, "regenerate_analytics_oauth_token", lambda: None)
    monkeypatch.setattr(analytics_client.time, "sleep", lambda seconds: None)
    return sent


@pytest.fixture
def client():
    client = AnalyticsClient.from_refresh_token("id", "secret", "refresh")
    client.auth.set_access_token("token")
    return client


@pytest.fixture
def csv_file(tmp_path):
    path = tmp_path / "data.csv"
    path.write_bytes(CSV.encode())
    return str(path)


@pytest.mark.parametrize("replies, attempts", [([OK], 1), ([EXPIRED, OK], 2)])
def test_import_sends_whole_file_on_every_try(monkeypatch, client, csv_file, replies, attempts):
    sent = fake_server(monkeypatch, client, list(replies))
    client.send_import_api_request("/import", {}, {}, csv_file)
    assert sent == [CSV.encode()] * attempts


@pytest.mark.parametrize("replies, attempts", [([OK], 1), ([EXPIRED, OK], 2)])
def test_batch_import_sends_header_and_rows_on_every_try(monkeypatch, client, csv_file, replies, attempts):
    sent = fake_server(monkeypatch, client, list(replies))
    client.send_batch_import_api_request("/import", {}, {}, csv_file, 10, None)
    assert sent == [CSV.encode()] * attempts


def test_text_data_retry_sends_no_file(monkeypatch, client):
    sent = fake_server(monkeypatch, client, [EXPIRED, OK])
    client.send_import_api_request("/import", {}, {}, None, data=[{"id": 1}])
    assert sent == [None, None]
