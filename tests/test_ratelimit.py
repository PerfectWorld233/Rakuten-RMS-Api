"""限流与退避的离线自检。

运行：PYTHONPATH=. python -m unittest tests/test_ratelimit.py -v
用假时钟/fake sleep，不真的等待、不联网。
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rakuten_rms import ServiceProvider
from rakuten_rms.exceptions import ErrorResponseException, RakutenRMSApiException
from rakuten_rms.ratelimit import (
    RateLimiter, get_rate_limiter, get_session, parse_retry_after, reset_registry,
)
from rakuten_rms.transport import JsonTransport, XmlTransport


class FakeClock:
    """可推进的单调时钟 + 记录 sleep 调用。"""

    def __init__(self, start=1000.0):
        self.now = start
        self.sleeps = []

    def time(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def make_response(status=200, body=b'{"ok":true}', headers=None, content_type="application/json"):
    resp = Mock()
    resp.status_code = status
    resp.content = body
    resp.text = body.decode("utf-8", "replace")
    resp.headers = dict(headers or {})
    if content_type:
        resp.headers["Content-Type"] = content_type
    resp.json = Mock(return_value={"ok": True})
    return resp


class TestParseRetryAfter(unittest.TestCase):
    def test_seconds(self):
        self.assertEqual(parse_retry_after("5"), 5.0)
        self.assertEqual(parse_retry_after(" 2.5 "), 2.5)
        self.assertEqual(parse_retry_after("0"), 0.0)

    def test_http_date(self):
        from datetime import datetime, timezone, timedelta
        future = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(seconds=7)
        from email.utils import format_datetime
        val = parse_retry_after(format_datetime(future), now=None)
        self.assertIsNotNone(val)
        self.assertTrue(5 <= val <= 8, f"expected ~7s, got {val}")

    def test_invalid(self):
        self.assertIsNone(parse_retry_after(None))
        self.assertIsNone(parse_retry_after("not-a-date"))
        self.assertIsNone(parse_retry_after(""))


class FakeResponse:
    def __init__(self, status, *, body=b"", headers=None, content_type="application/json"):
        self.status_code = status
        self._content = body
        self.headers = {"Content-Type": content_type}
        if headers:
            self.headers.update(headers)
        self.content = body

    def json(self):
        import json
        return json.loads(self._content.decode("utf-8"))


class TestJsonTransportRetry(unittest.TestCase):
    def setUp(self):
        reset_registry()

    def tearDown(self):
        reset_registry()

    def _make(self, responses, clock, max_retries=3, backoff_base=1.0):
        session = Mock()
        session.headers = {}
        session.request.side_effect = responses
        # 直接构造，注入假 session/limiter/sleep，绕开 provider
        limiter = RateLimiter(1000.0, requests_per_hour=10**6, clock=clock.time, sleep=clock.sleep)
        t = JsonTransport(
            "ESA x", session=session, limiter=limiter,
            max_retries=max_retries, backoff_base=backoff_base,
            backoff_cap=100.0, sleep=clock.sleep,
        )
        return t, session

    def test_success_no_retry_no_sleep(self):
        clock = FakeClock()
        resp = Mock(status_code=200, headers={"Content-Type": "application/json"}, content=b'{"ok":1}')
        resp.json.return_value = {"ok": 1}
        t, session = self._make([resp], clock)
        out = t.get("https://x/y")
        self.assertEqual(out, {"ok": 1})
        self.assertEqual(session.request.call_count, 1)
        self.assertEqual(clock.sleeps, [])

    def test_503_retry_after_header(self):
        clock = FakeClock()
        r503 = Mock(status_code=503, headers={"Retry-After": "5", "Content-Type": "application/json"}, content=b'')
        r200 = Mock(status_code=200, headers={"Content-Type": "application/json"}, content=b'{"ok":1}')
        r200.json.return_value = {"ok": 1}
        t, session = self._make([r503, r200], clock)
        out = t.get("https://x/y")
        self.assertEqual(out, {"ok": 1})
        self.assertEqual(session.request.call_count, 2)
        self.assertEqual(len(clock.sleeps), 1)
        self.assertEqual(clock.sleeps[0], 5.0)  # 尊重 Retry-After

    def test_500_exponential_backoff(self):
        clock = FakeClock()
        r500 = Mock(status_code=500, headers={"Content-Type": "application/json"}, content=b'')
        r200 = Mock(status_code=200, headers={"Content-Type": "application/json"}, content=b'{"ok":1}')
        r200.json.return_value = {"ok": 1}
        t, session = self._make([r500, r500, r200], clock, backoff_base=1.0)
        out = t.get("https://x/y")
        self.assertEqual(out, {"ok": 1})
        self.assertEqual(session.request.call_count, 3)
        self.assertEqual(len(clock.sleeps), 2)
        self.assertGreaterEqual(clock.sleeps[0], 1.0)   # 1s
        self.assertGreaterEqual(clock.sleeps[1], 1.9)   # 2s (含抖动<=10%)

    def test_429_exhausts_retries_then_raises(self):
        clock = FakeClock()
        r429 = Mock(status_code=429, headers={"Retry-After": "1", "Content-Type": "application/json"}, content=b'{"errors":[]}')
        r429.json.return_value = {"errors": []}
        t, session = self._make([r429] * 4, clock, max_retries=3)
        with self.assertRaises(ErrorResponseException) as ctx:
            t.get("https://x/y")
        self.assertEqual(ctx.exception.http_status, 429)
        self.assertEqual(session.request.call_count, 4)  # 首次 + 3 次重试

    def test_network_error_retried(self):
        clock = FakeClock()
        exc = requests.ConnectionError("boom")
        resp = Mock(status_code=200, headers={"Content-Type": "application/json"}, content=b'{"ok":1}')
        resp.json.return_value = {"ok": 1}
        session = Mock()
        session.headers = {}
        session.request.side_effect = [exc, resp]
        limiter = RateLimiter(100, 10000, clock=clock.time, sleep=clock.sleep)
        t = JsonTransport("ESA x", session=session, limiter=limiter, max_retries=2, sleep=clock.sleep)
        out = t.get("https://x/y")
        self.assertEqual(out, {"ok": 1})
        self.assertEqual(session.request.call_count, 2)

    def test_400_not_retried(self):
        clock = FakeClock()
        r400 = Mock(status_code=400, headers={"Content-Type": "application/json"}, content=b'{"errors":[]}')
        r400.json.return_value = {"errors": []}
        t, session = self._make([r400], clock)
        with self.assertRaises(ErrorResponseException):
            t.get("https://x/y")
        self.assertEqual(session.request.call_count, 1)


class TestRateLimiter(unittest.TestCase):
    def setUp(self):
        reset_registry()

    def tearDown(self):
        reset_registry()

    def test_min_interval_one_rps(self):
        clock = FakeClock()
        lim = RateLimiter(1.0, 3600, clock=clock.time, sleep=clock.sleep)
        lim.acquire()
        lim.acquire()
        lim.acquire()
        # 第1次不等待，第2/3次各等 1s
        self.assertEqual(clock.sleeps, [1.0, 1.0])

    def test_hourly_window_cap(self):
        clock = FakeClock()
        lim = RateLimiter(1000, 2, clock=clock.time, sleep=clock.sleep)  # 每小时只许2次
        lim.acquire()
        lim.acquire()
        before = len(clock.sleeps)
        lim.acquire()  # 第3次必须等到窗口滑出
        self.assertGreater(len(clock.sleeps), before)
        self.assertAlmostEqual(clock.sleeps[-1], 3600.0, delta=1.0)

    def test_registry_shared_per_token(self):
        a = get_rate_limiter("ESA-a")
        b = get_rate_limiter("ESA-a")
        c = get_rate_limiter("ESA-b")
        self.assertIs(a, b)
        self.assertIsNot(a, c)

    def test_session_shared_per_token_and_kind(self):
        j1 = get_session("ESA-a", "json")
        j2 = get_session("ESA-a", "json")
        x = get_session("ESA-a", "xml")
        self.assertIs(j1, j2)
        self.assertIsNot(j1, x)


class TestProviderSharing(unittest.TestCase):
    def setUp(self):
        reset_registry()

    def tearDown(self):
        reset_registry()

    def test_all_json_clients_share_transport(self):
        sp = ServiceProvider("SPx", "SLx")
        clients = [sp.get_rakuten_pay_order_api(), sp.get_inventory_api20(),
                   sp.get_item_api20(), sp.get_cabinet_api()]
        js = [c for c in clients[:3]]
        self.assertTrue(all(c._transport is js[0]._transport for c in js))
        self.assertIs(clients[3]._transport, sp.get_xml_transport())  # XML 系另一个

    def test_rate_options_forwarded(self):
        sp = ServiceProvider("SPx", "SLx", max_retries=7, backoff_base=2.5)
        self.assertEqual(sp.get_json_transport().max_retries, 7)
        self.assertEqual(sp.get_json_transport().backoff_base, 2.5)


if __name__ == "__main__":
    unittest.main()
