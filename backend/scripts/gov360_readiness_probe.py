"""Bounded local readiness smoke probe, not a production load benchmark."""

import argparse
import concurrent.futures
import json
import math
import time
import urllib.request


def percentile(values, fraction):
    if not values:
        raise ValueError("No observations")
    ordered = sorted(values)
    return ordered[max(0, math.ceil(len(ordered) * fraction) - 1)]


def probe(port):
    start = time.monotonic()
    try:
        # Disable proxies and redirects: this probe is local only.
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                return None

        opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}), NoRedirect()
        )
        with opener.open(f"http://127.0.0.1:{port}/health", timeout=5) as response:
            success = response.status == 200
    except (OSError, ValueError):
        success = False
    return success, (time.monotonic() - start) * 1000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--requests", type=int, default=30)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--p95-ms", type=float, default=1000)
    args = parser.parse_args()
    if not (
        1 <= args.port <= 65535
        and 1 <= args.requests <= 300
        and 1 <= args.workers <= min(10, args.requests)
        and math.isfinite(args.p95_ms)
        and args.p95_ms > 0
    ):
        parser.error("Invalid bounded local probe configuration")
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(probe, [args.port] * args.requests))
    failures = sum(not ok for ok, _ in results)
    p95 = percentile([ms for _, ms in results], 0.95)
    print(json.dumps({"requests": len(results), "failures": failures, "p95_ms": round(p95, 2)}))
    return int(failures > 0 or p95 > args.p95_ms)


if __name__ == "__main__":
    raise SystemExit(main())
