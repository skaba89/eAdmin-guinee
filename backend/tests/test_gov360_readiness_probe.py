"""Exercise readiness probe against a real loopback HTTP server."""

import importlib.util
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "gov360_readiness_probe",
    Path(__file__).resolve().parents[1] / "scripts" / "gov360_readiness_probe.py",
)
probe_module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe_module)


@pytest.mark.parametrize("status", [200, 503, 302])
def test_probe_observes_actual_http_status(status):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            assert self.path == "/health"
            self.send_response(status)
            if status == 302:
                self.send_header("Location", "http://example.invalid/")
            self.end_headers()

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            ok, elapsed = probe_module.probe(server.server_port)
            assert ok is (status == 200)
            assert elapsed >= 0
        finally:
            server.shutdown()
            thread.join()


def test_nearest_rank_p95():
    assert probe_module.percentile(list(range(1, 21)), 0.95) == 19
