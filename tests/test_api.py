import http.client
import json
import threading
from http.server import ThreadingHTTPServer

import pytest

from app import CalculatorHandler


@pytest.fixture()
def server():
    http_server = ThreadingHTTPServer(("127.0.0.1", 0), CalculatorHandler)
    thread = threading.Thread(target=http_server.serve_forever, daemon=True)
    thread.start()
    yield http_server
    http_server.shutdown()
    http_server.server_close()
    thread.join(timeout=2)


def request(server, method, path, body=None, content_type="application/json"):
    connection = http.client.HTTPConnection(*server.server_address)
    headers = {}
    encoded = None
    if body is not None:
        encoded = body if isinstance(body, bytes) else json.dumps(body).encode()
        headers["Content-Type"] = content_type
        headers["Content-Length"] = str(len(encoded))
    connection.request(method, path, body=encoded, headers=headers)
    response = connection.getresponse()
    payload = response.read()
    connection.close()
    return response.status, json.loads(payload)


def raw_request(server, method, path):
    connection = http.client.HTTPConnection(*server.server_address)
    connection.request(method, path)
    response = connection.getresponse()
    payload = response.read()
    status = response.status
    connection.close()
    return status, payload


def test_successful_calculation(server):
    status, payload = request(server, "POST", "/api/calculate", {"expression": "(2 + 3) * 4"})
    assert status == 200
    assert payload == {"result": 20}


@pytest.mark.parametrize(
    ("body", "status"),
    [
        ({}, 400),
        ({"expression": 5}, 400),
        ({"expression": "1 / 0"}, 400),
        ({"expression": "2 ** 101"}, 400),
    ],
)
def test_invalid_calculations_return_client_errors(server, body, status):
    actual_status, payload = request(server, "POST", "/api/calculate", body)
    assert actual_status == status
    assert "error" in payload


def test_malformed_json(server):
    status, payload = request(server, "POST", "/api/calculate", b"{not-json")
    assert status == 400
    assert "error" in payload


def test_incorrect_content_type(server):
    status, payload = request(
        server, "POST", "/api/calculate", {"expression": "1 + 1"}, "text/plain"
    )
    assert status == 415
    assert payload["error"] == "Content-Type must be application/json."


def test_oversized_request(server):
    oversized = b"x" * 2049
    status, payload = request(server, "POST", "/api/calculate", oversized)
    assert status == 413
    assert payload["error"] == "Request is too large."


def test_unknown_endpoint_and_method(server):
    status, payload = request(server, "GET", "/missing")
    assert status == 404
    assert payload["error"] == "Not found."
    status, payload = request(server, "PUT", "/api/calculate", {"expression": "1 + 1"})
    assert status == 405
    assert payload["error"] == "Method not allowed."


def test_api_query_string_and_security_headers(server):
    status, payload = request(server, "POST", "/api/calculate?format=json", {"expression": "1 + 1"})
    assert status == 200
    assert payload == {"result": 2}

    connection = http.client.HTTPConnection(*server.server_address)
    connection.request("GET", "/")
    response = connection.getresponse()
    response.read()
    assert response.getheader("X-Content-Type-Options") == "nosniff"
    connection.close()


def test_missing_content_length_is_rejected(server):
    connection = http.client.HTTPConnection(*server.server_address)
    connection.putrequest("POST", "/api/calculate")
    connection.putheader("Content-Type", "application/json")
    connection.endheaders()
    response = connection.getresponse()
    payload = json.loads(response.read())
    connection.close()
    assert response.status == 411
    assert payload["error"] == "Content-Length is required."


def test_static_path_traversal_is_rejected(server):
    status, payload = request(server, "GET", "/../calculator.py")
    assert status == 404
    assert payload["error"] == "Not found."


def test_static_index_is_served(server):
    status, payload = raw_request(server, "GET", "/")
    assert status == 200
    assert "Rosé".encode() in payload
