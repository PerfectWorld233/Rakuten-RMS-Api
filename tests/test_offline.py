"""离线自检：不访问 RMS 服务器，验证序列化/反序列化与请求构造。

运行：python -m unittest tests/test_offline.py -v
"""

import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rakuten_rms import ServiceProvider
from rakuten_rms._serialization import from_dict, from_dict_list, to_payload
from rakuten_rms.models import item as mi
from rakuten_rms.models import order as mo


class TestAuth(unittest.TestCase):
    def test_esa_header(self):
        sp = ServiceProvider("SPabc", "SLxyz")
        self.assertEqual(sp.authorization_header, "ESA U1BhYmM6U0x4eXo=")

    def test_combined_secret(self):
        sp = ServiceProvider("SPabc:SLxyz", None)
        self.assertEqual(sp.service_secret, "SPabc")
        self.assertEqual(sp.license_key, "SLxyz")


class TestItemSerialization(unittest.TestCase):
    def test_release_date_format(self):
        obj = mi.UpsertItem(
            title="test", itemType=mi.ItemType.NORMAL, genreId="123456",
            releaseDate=datetime(2026, 3, 1), variants={"sku1": mi.Variant(standardPrice="100")}
        )
        payload = to_payload(obj)
        self.assertEqual(payload["releaseDate"], "2026-03-01+09:00")
        self.assertEqual(payload["itemType"], "NORMAL")
        self.assertIsNone(payload.get("tagline"))  # None 被忽略

    def test_variant_nested(self):
        v = mi.Variant(
            standardPrice="1500",
            referencePrice=mi.ReferencePrice(
                displayType=mi.ReferencePriceDisplayType.REFERENCE_PRICE, type=1, value="2000"),
            selectorValues={"カラー": "赤"},
        )
        payload = to_payload(v)
        self.assertEqual(payload["referencePrice"]["displayType"], "REFERENCE_PRICE")
        self.assertEqual(payload["selectorValues"], {"カラー": "赤"})

    def test_search_query_params(self):
        cond = mi.SearchCondition(
            itemType=mi.ItemType.NORMAL, isHiddenItem=False,
            sortOrder=mi.SortOrder.desc, hits=10,
        )
        params = cond.to_query_params()
        self.assertEqual(params["itemType"], "NORMAL")
        self.assertEqual(params["isHiddenItem"], "false")
        self.assertEqual(params["sortOrder"], "desc")

    def test_deserialize_item(self):
        data = {
            "manageNumber": "M-001", "title": "商品A", "itemType": "NORMAL",
            "created": "2026-01-02T03:04:05+0900",
            "variants": {"sku1": {"standardPrice": "980"}},
        }
        obj = from_dict(mi.Item, data)
        self.assertEqual(obj.manageNumber, "M-001")
        self.assertEqual(obj.itemType, mi.ItemType.NORMAL)
        self.assertEqual(obj.created, datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone(timedelta(hours=9))))
        self.assertEqual(obj.variants["sku1"].standardPrice, "980")


class TestOrderSerialization(unittest.TestCase):
    def test_search_request_date_format(self):
        req = mo.SearchOrderRequest(
            dateType=1,
            startDatetime=datetime(2026, 1, 1, 0, 0, 0),
            endDatetime=datetime(2026, 1, 31, 23, 59, 59),
            orderProgressList=[100, 300],
        )
        payload = to_payload(req)
        self.assertEqual(payload["startDatetime"], "2026-01-01T00:00:00+0900")
        self.assertEqual(payload["orderProgressList"], [100, 300])

    def test_memo_operator_alias(self):
        req = mo.UpdateOrderMemoRequest(orderNumber="N-1", operator="staff01")
        payload = to_payload(req)
        self.assertIn("operator", payload)
        self.assertEqual(payload["operator"], "staff01")

    def test_deserialize_order(self):
        data = {
            "orderNumber": "367312-20260220-0413208662",
            "orderProgress": 300,
            "orderDatetime": "2026-02-20T04:13:08+0900",
            "OrdererModel": {"familyName": "山田", "firstName": "太郎"},
            "PackageModelList": [{
                "basketId": 123, "ItemModelList": [
                    {"itemName": "商品X", "units": 2, "SkuModelList": [{"variantId": "v1"}]}
                ],
            }],
        }
        obj = from_dict(mo.OrderModel, data)
        self.assertEqual(obj.orderNumber, "367312-20260220-0413208662")
        self.assertEqual(obj.orderDatetime, datetime(2026, 2, 20, 4, 13, 8, tzinfo=timezone(timedelta(hours=9))))
        self.assertEqual(obj.OrdererModel.familyName, "山田")
        self.assertEqual(obj.PackageModelList[0].ItemModelList[0].SkuModelList[0].variantId, "v1")

    def test_get_order_response_with_error(self):
        data = {
            "MessageModelList": [{"messageType": "ERROR", "messageCode": "E01", "message": "bad"}],
            "OrderModelList": [],
        }
        resp = from_dict(mo.GetOrderResponse, data)
        self.assertTrue(resp.has_error())
        self.assertTrue(resp.MessageModelList[0].is_error())

    def test_from_dict_list(self):
        items = from_dict_list(mo.MessageModel, [
            {"messageType": "INFO", "message": "ok"},
            {"messageType": "WARNING", "message": "careful"},
        ])
        self.assertEqual(len(items), 2)
        self.assertEqual(items[1].messageType, "WARNING")


class TestRequestConstruction(unittest.TestCase):
    """用假 transport 检查 API 方法构造的 URL / method / body 是否正确。"""

    def test_item_search_all_paging(self):
        from rakuten_rms.apis.item_api import ItemAPI20Client

        class FakeTransport:
            def __init__(self): self.calls = []
            def get(self, url, params=None):
                self.calls.append((url, params))
                page = params.get("offset", 0)
                if page == 0:
                    return {"numFound": 3, "offset": 0, "results": [
                        {"manageNumber": "A"}, {"manageNumber": "B"}]}
                return {"numFound": 3, "offset": 2, "results": [{"manageNumber": "C"}]}

        client = ItemAPI20Client(ServiceProvider("SPx", "SLx"))
        client._transport = FakeTransport()
        results = list(client.search_all(mi.SearchCondition(hits=2)))
        self.assertEqual(len(results), 3)
        self.assertEqual(len(client._transport.calls), 2)

    def test_order_get_method(self):
        from rakuten_rms.apis.order_api import RakutenPayOrderClient
        self.assertTrue(hasattr(RakutenPayOrderClient, "GetOrder"))
        self.assertTrue(hasattr(RakutenPayOrderClient, "UpdateOrderRemarks"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
