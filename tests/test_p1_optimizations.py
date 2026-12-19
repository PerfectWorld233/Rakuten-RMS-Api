"""P1 优化离线自检：200-body 业务错误统一检查 + get_order 分批。

运行：PYTHONPATH=. python -m unittest tests/test_p1_optimizations.py -v
不联网、不依赖真实密钥。
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rakuten_rms.business_errors import find_business_errors, check_business_error
from rakuten_rms.exceptions import RakutenRMSApiException
from rakuten_rms.transport import JsonTransport
from rakuten_rms.ratelimit import RateLimiter
from rakuten_rms.apis.order_api import RakutenPayOrderClient
from rakuten_rms.models import order as mo


class _NoWaitLimiter(RateLimiter):
    """测试用：不限流、不等待。"""

    def acquire(self) -> None:
        return None


def make_response(body: dict, status: int = 200):
    resp = Mock()
    resp.status_code = status
    resp.content = __import__("json").dumps(body).encode("utf-8")
    resp.headers = {"Content-Type": "application/json"}
    resp.json = Mock(return_value=body)
    return resp


class TestBusinessErrorDetection(unittest.TestCase):
    """三种 200-body 错误结构的识别；INFO/WARNING 不误报。"""

    def test_errors_code_message(self):
        data = {"errors": [{"code": "RMS001", "message": "参数错误"}]}
        errs = find_business_errors(data)
        self.assertEqual(len(errs), 1)
        self.assertIn("RMS001", errs[0])
        self.assertIn("参数错误", errs[0])

    def test_errors_multiple(self):
        data = {"errors": [
            {"code": "E1", "message": "bad1"},
            {"code": "E2", "message": "bad2"},
        ]}
        self.assertEqual(len(find_business_errors(data)), 2)

    def test_empty_errors_not_reported(self):
        # 成功响应常带 errors: []，不能误报
        self.assertEqual(find_business_errors({"errors": []}), [])

    def test_message_list_error(self):
        data = {"MessageModelList": [
            {"messageType": "INFO", "messageCode": "I1", "message": "ok"},
            {"messageType": "ERROR", "messageCode": "E9", "message": "注文がありません"},
        ]}
        errs = find_business_errors(data)
        self.assertEqual(len(errs), 1)
        self.assertIn("E9", errs[0])

    def test_info_warning_only_not_reported(self):
        data = {"MessageModelList": [
            {"messageType": "INFO", "message": "fyi"},
            {"messageType": "WARNING", "message": "careful"},
        ]}
        self.assertEqual(find_business_errors(data), [])

    def test_message_error_with_order_number(self):
        data = {"MessageModelList": [
            {"messageType": "ERROR", "messageCode": "E1", "message": "bad", "orderNumber": "N-123"},
        ]}
        errs = find_business_errors(data)
        self.assertEqual(len(errs), 1)
        self.assertIn("N-123", errs[0])

    def test_results_error_code(self):
        data = {"Results": {"errorCode": "SYSERR", "message": "system down"}}
        errs = find_business_errors(data)
        self.assertEqual(len(errs), 1)
        self.assertIn("SYSERR", errs[0])
        self.assertIn("system down", errs[0])

    def test_lowercase_results(self):
        data = {"results": {"errorCode": "E2", "message": "oops"}}
        self.assertEqual(len(find_business_errors(data)), 1)

    def test_empty_results_not_reported(self):
        self.assertEqual(find_business_errors({"Results": {}}), [])

    def test_clean_success_response(self):
        data = {"orderNumberList": ["1", "2"], "PaginationResponseModel": {"totalRecordsAmount": 2}}
        self.assertEqual(find_business_errors(data), [])

    def test_check_raises_with_all_messages(self):
        data = {"errors": [{"code": "E1", "message": "bad"}],
                "MessageModelList": [{"messageType": "ERROR", "messageCode": "E2", "message": "worse"}]}
        with self.assertRaises(RakutenRMSApiException) as ctx:
            check_business_error(data)
        self.assertIn("E1", str(ctx.exception))
        self.assertIn("E2", str(ctx.exception))
        self.assertIs(ctx.exception.error, data)

    def test_check_ok_no_raise(self):
        check_business_error({"errors": [], "MessageModelList": [{"messageType": "INFO"}]})


class TestTransportIntegration(unittest.TestCase):
    """JsonTransport 2xx 分支自动检查 + 开关。"""

    def _transport(self, check: bool):
        session = Mock()
        session.headers = {}
        limiter = _NoWaitLimiter(1000, 10**6)
        return JsonTransport(
            "ESA x", session=session, limiter=limiter,
            check_business_errors=check,
        ), session

    def test_200_with_errors_raises(self):
        t, session = self._transport(check=True)
        session.request.return_value = make_response(
            {"errors": [{"code": "E", "message": "boom"}]}
        )
        with self.assertRaises(RakutenRMSApiException):
            t.get("https://x/y")

    def test_200_clean_passes(self):
        t, session = self._transport(check=True)
        session.request.return_value = make_response({"ok": 1})
        self.assertEqual(t.get("https://x/y"), {"ok": 1})

    def test_switch_off_skips_check(self):
        t, session = self._transport(check=False)
        session.request.return_value = make_response(
            {"errors": [{"code": "E", "message": "boom"}]}
        )
        # 关闭后原样返回，不抛
        self.assertEqual(t.get("https://x/y"),
                         {"errors": [{"code": "E", "message": "boom"}]})


class _FakeOrderTransport:
    """记录 getOrder 请求并返回预设的分批响应。"""

    def __init__(self, responder):
        self.responder = responder  # fn(chunk) -> dict
        self.calls = []

    def post(self, url, **kwargs):
        body = kwargs["json_body"]
        chunk = body["orderNumberList"]
        self.calls.append((url, chunk, body.get("version")))
        return self.responder(chunk)


def make_order_client(responder):
    class _Provider:
        def get_json_transport(self):
            return None
    c = RakutenPayOrderClient(_Provider())
    c._transport = _FakeOrderTransport(responder)
    return c


class TestGetOrderBatching(unittest.TestCase):
    """get_order 按 100 分批 + 结果合并 + 边界。"""

    def test_empty_input_no_request(self):
        c = make_order_client(lambda chunk: {})
        resp = c.get_order([])
        self.assertEqual(resp.OrderModelList, [])
        self.assertEqual(resp.MessageModelList, [])
        self.assertEqual(len(c._transport.calls), 0)

    def test_exactly_100_single_request(self):
        nums = [str(i) for i in range(100)]
        c = make_order_client(lambda chunk: {
            "OrderModelList": [{"orderNumber": n} for n in chunk]
        })
        resp = c.get_order(nums)
        self.assertEqual(len(c._transport.calls), 1)
        self.assertEqual(len(resp.OrderModelList), 100)

    def test_101_two_requests_merged(self):
        nums = [str(i) for i in range(101)]
        c = make_order_client(lambda chunk: {
            "OrderModelList": [{"orderNumber": n} for n in chunk],
            "MessageModelList": [{"messageType": "INFO", "message": "ok"}],
        })
        resp = c.get_order(nums)
        self.assertEqual(len(c._transport.calls), 2)
        self.assertEqual([len(chunk) for _, chunk, _ in c._transport.calls], [100, 1])
        self.assertEqual(len(resp.OrderModelList), 101)
        self.assertEqual(len(resp.MessageModelList), 2)  # 每批各一条

    def test_250_three_requests(self):
        nums = [str(i) for i in range(250)]
        c = make_order_client(lambda chunk: {
            "OrderModelList": [{"orderNumber": n} for n in chunk]
        })
        resp = c.get_order(nums)
        self.assertEqual([len(chunk) for _, chunk, _ in c._transport.calls], [100, 100, 50])
        self.assertEqual(len(resp.OrderModelList), 250)

    def test_custom_batch_size(self):
        nums = [str(i) for i in range(10)]
        c = make_order_client(lambda chunk: {
            "OrderModelList": [{"orderNumber": n} for n in chunk]
        })
        resp = c.get_order(nums, batch_size=3)
        self.assertEqual([len(chunk) for _, chunk, _ in c._transport.calls], [3, 3, 3, 1])
        self.assertEqual(len(resp.OrderModelList), 10)

    def test_batch_size_zero_clamped_to_one(self):
        nums = ["a", "b"]
        c = make_order_client(lambda chunk: {
            "OrderModelList": [{"orderNumber": n} for n in chunk]
        })
        c.get_order(nums, batch_size=0)
        self.assertEqual(len(c._transport.calls), 2)

    def test_version_forwarded(self):
        c = make_order_client(lambda chunk: {"OrderModelList": []})
        c.get_order(["a"], version=6)
        self.assertEqual(c._transport.calls[0][2], "6")

    def test_error_in_batch_propagates(self):
        def responder(chunk):
            if "bad" in chunk:
                return {"MessageModelList": [
                    {"messageType": "ERROR", "messageCode": "E", "message": "not found"}
                ], "OrderModelList": []}
            return {"OrderModelList": [{"orderNumber": n} for n in chunk]}
        c = make_order_client(responder)
        with self.assertRaises(RakutenRMSApiException):
            c.get_order(["ok", "bad"])

    def test_get_order_one_uses_batching(self):
        c = make_order_client(lambda chunk: {
            "OrderModelList": [{"orderNumber": n} for n in chunk]
        })
        obj = c.get_order_one("X-1")
        self.assertIsNotNone(obj)
        self.assertEqual(obj.orderNumber, "X-1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
