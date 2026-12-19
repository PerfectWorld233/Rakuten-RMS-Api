"""扩展离线自检：验证新增 15 类 API 的请求构造与 XML 编解码。

运行：PYTHONPATH=. python -m unittest tests/test_extended.py -v
不访问真实 RMS 服务器，用 mock 拦截 transport。
"""

import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rakuten_rms import ServiceProvider
from rakuten_rms._serialization import to_payload
from rakuten_rms.exceptions import XmlStatusException, ErrorResponseException
from rakuten_rms.models import inventory as mInv
from rakuten_rms.models import bundle as mBundle
from rakuten_rms.models import category20 as mCat
from rakuten_rms.models import navigation as mNav
from rakuten_rms.models import reserve as mRes
from rakuten_rms.models import shippage as mShip
from rakuten_rms.xml_codec import (
    element_to_dict, from_xml, from_xml_text, parse_xml, to_xml, XmlNode,
)
import xml.etree.ElementTree as ET


class FakeTransport:
    """记录调用并返回预设响应。"""

    def __init__(self, response=None):
        self.response = response
        self.calls = []

    def _record(self, method, url, kwargs):
        self.calls.append((method, url, kwargs))
        return self.response

    def get(self, url, **kwargs): return self._record("GET", url, kwargs)
    def post(self, url, **kwargs): return self._record("POST", url, kwargs)
    def put(self, url, **kwargs): return self._record("PUT", url, kwargs)
    def patch(self, url, **kwargs): return self._record("PATCH", url, kwargs)
    def delete(self, url, **kwargs): return self._record("DELETE", url, kwargs)
    def request(self, method, url, **kwargs): return self._record(method, url, kwargs)


def make_client(client_cls, response=None):
    sp = ServiceProvider("SPx", "SLx")
    client = client_cls(sp)
    fake = FakeTransport(response)
    client._transport = fake
    return client, fake


# ---------------- XML codec ----------------

class TestXmlCodec(unittest.TestCase):
    def test_element_to_dict_repeated(self):
        root = ET.fromstring("<r><files><file><id>1</id></file><file><id>2</id></file></files></r>")
        d = element_to_dict(root)
        files = d["files"]["file"]
        self.assertIsInstance(files, list)
        self.assertEqual(files[0]["id"], 1)

    def test_parse_xml_dynamic(self):
        node = parse_xml("<result><systemStatus>OK</systemStatus><code>0</code></result>")
        self.assertEqual(node.get("systemStatus"), "OK")
        self.assertEqual(node["code"], 0)
        self.assertEqual(node.to_dict(), {"systemStatus": "OK", "code": 0})

    def test_to_xml_dataclass(self):
        xml = to_xml(mBundle.BundleItemToCreate(itemManageNumber="sku-1", mandatory=True, sequence=2),
                     root_tag="bundleItem")
        self.assertIn("<itemManageNumber>sku-1</itemManageNumber>", xml)
        self.assertIn("<mandatory>true</mandatory>", xml)
        self.assertIn("<sequence>2</sequence>", xml)

    def test_to_xml_dict_nested(self):
        xml = to_xml({"fileDeleteRequest": {"file": {"fileId": 123}}}, root_tag="request")
        self.assertIn("<fileDeleteRequest>", xml)
        self.assertIn("<fileId>123</fileId>", xml)

    def test_from_xml_with_array(self):
        data = {
            "resultCode": 0, "folderAllCount": 2, "folderCount": 2,
            "folders": {"folder": [
                {"FolderId": 1, "FolderName": "a"},
                {"FolderId": 2, "FolderName": "b"},
            ]},
        }
        from rakuten_rms.models.cabinet import FolderListResult
        obj = from_xml(FolderListResult, data)
        self.assertEqual(len(obj.folders), 2)
        self.assertEqual(obj.folders[1].FolderName, "b")

    def test_from_xml_single_item_becomes_list(self):
        data = {"resultCode": 0, "folderCount": 1, "folders": {"folder": {"FolderId": 9}}}
        from rakuten_rms.models.cabinet import FolderListResult
        obj = from_xml(FolderListResult, data)
        self.assertIsInstance(obj.folders, list)
        self.assertEqual(obj.folders[0].FolderId, 9)

    def test_from_xml_text_direct(self):
        obj = from_xml_text(mCat.InsertCategoryResult, "<result><categoryId>cat-9</categoryId></result>")
        self.assertEqual(obj.categoryId, "cat-9")


# ---------------- JSON 客户端请求构造 ----------------

class TestInventoryClient(unittest.TestCase):
    def test_get_url(self):
        c, fake = make_client(__import__("rakuten_rms").apis.InventoryClient)
        c.get("item-1", "sku-1")
        self.assertEqual(fake.calls[0][1],
                         "https://api.rms.rakuten.co.jp/es/2.0/inventories/manage-numbers/item-1/variants/sku-1")

    def test_v21_version(self):
        sp = ServiceProvider("SPx", "SLx")
        from rakuten_rms.apis import InventoryClient
        c21 = InventoryClient(sp, version="2.1")
        c21._transport = FakeTransport({})
        c21.get("i", "v")
        self.assertIn("/es/2.1/inventories/", fake_url := c21._transport.calls[0][1])

    def test_upsert_body(self):
        from rakuten_rms.apis import InventoryClient
        c, fake = make_client(InventoryClient)
        c.upsert("i", "v", mInv.UpsertMode.RELATIVE, 5)
        method, url, kwargs = fake.calls[0]
        self.assertEqual(method, "PUT")
        self.assertEqual(kwargs["json_body"], {"mode": "RELATIVE", "quantity": 5})

    def test_bulk_get_by_range(self):
        from rakuten_rms.apis import InventoryClient
        c, fake = make_client(InventoryClient, {"inventories": []})
        c.bulk_get_by_range(min_quantity=1, max_quantity=10)
        self.assertEqual(fake.calls[0][2]["params"], {"minQuantity": 1, "maxQuantity": 10})


class TestCategory20Client(unittest.TestCase):
    def test_get_shop_categories_params(self):
        from rakuten_rms.apis import CategoryAPI20Client
        c, fake = make_client(CategoryAPI20Client, {})
        c.get_shop_categories("c1", breadcrumb=True,
                              categorysetfields=[mCat.CategorySetField.TITLE],
                              categoryfields=[mCat.CategoryField.IMAGES])
        method, url, kwargs = fake.calls[0]
        self.assertEqual(method, "GET")
        self.assertTrue(url.endswith("/shop-categories/category-ids/c1"))
        self.assertEqual(kwargs["params"]["breadcrumb"], "true")
        self.assertEqual(kwargs["params"]["categorysetfields"], "TITLE")
        self.assertEqual(kwargs["params"]["categoryfields"], "IMAGES")

    def test_upsert_mappings_multi_validation(self):
        from rakuten_rms.apis import CategoryAPI20Client
        c, _ = make_client(CategoryAPI20Client)
        with self.assertRaises(ValueError):
            c.upsert_item_mappings("i", ["a", "b"], "not-in-list")

    def test_upsert_mappings_body(self):
        from rakuten_rms.apis import CategoryAPI20Client
        c, fake = make_client(CategoryAPI20Client, {})
        c.upsert_item_mappings("i", ["a", "b"], "a")
        self.assertEqual(fake.calls[0][2]["json_body"],
                         {"categoryIds": ["a", "b"], "mainPluralCategoryId": "a"})


class TestNavigationClient(unittest.TestCase):
    def test_bool_params(self):
        from rakuten_rms.apis import NavigationAPI20Client
        c, fake = make_client(NavigationAPI20Client, {})
        c.get_genres(0, show_children=True)
        self.assertEqual(fake.calls[0][2]["params"], {"showChildren": "true"})

    def test_dict_values_url(self):
        from rakuten_rms.apis import NavigationAPI20Client
        c, fake = make_client(NavigationAPI20Client, {})
        c.get_attributes_dictionary_values(10, 20, page=2, limit=50)
        self.assertTrue(fake.calls[0][1].endswith("/genres/10/attributes/20/dictionaryValues"))


class TestReserveClient(unittest.TestCase):
    def test_query_params_date_format(self):
        req = mRes.InfoListRequest(dateType=1, startDate=datetime(2026, 1, 2), reserveType=[1, 2])
        p = req.to_query_params()
        self.assertEqual(p["startDate"], "2026-01-02")
        self.assertEqual(p["reserveType"], "1,2")

    def test_early_commit_validation(self):
        from rakuten_rms.apis import ReserveAPIClient
        c, _ = make_client(ReserveAPIClient)
        with self.assertRaises(ValueError):
            c.update_reserve_early_commit([])


class TestShopPageClient(unittest.TestCase):
    def test_insert_navigations(self):
        from rakuten_rms.apis import ShopPageAPIClient
        c, fake = make_client(ShopPageAPIClient, {"errors": None})
        c.insert_navigations(mShip.NavigationRequest(type="ranking"))
        self.assertEqual(fake.calls[0][0], "POST")
        self.assertTrue(fake.calls[0][1].endswith("/navigations"))

    def test_delete_layout(self):
        from rakuten_rms.apis import ShopPageAPIClient
        c, fake = make_client(ShopPageAPIClient, {})
        c.delete_layouts("L1", mShip.LayoutStatus.DRAFT)
        self.assertEqual(fake.calls[0][0], "DELETE")
        self.assertTrue(fake.calls[0][1].endswith("/layouts/L1/status/draft"))


class TestBundleClient(unittest.TestCase):
    def test_create_body(self):
        from rakuten_rms.apis import ItemBundleClient
        c, fake = make_client(ItemBundleClient, {})
        c.create(mBundle.BundleToCreate(bundleManageNumber="b1", bundleName="set"))
        self.assertEqual(fake.calls[0][2]["json_body"]["bundleManageNumber"], "b1")


# ---------------- XML 客户端请求构造 ----------------

class TestCabinetClient(unittest.TestCase):
    def test_get_folders_params(self):
        from rakuten_rms.apis import CabinetAPIClient
        fake = FakeTransport(
            "<result><status><systemStatus>OK</systemStatus></status>"
            "<cabinetFoldersGetResult><resultCode>0</resultCode><folderCount>0</folderCount>"
            "</cabinetFoldersGetResult></result>"
        )
        c, _ = make_client(CabinetAPIClient, "")
        c._transport = fake
        c.get_folders(1, 20)
        method, url, kwargs = fake.calls[0]
        self.assertEqual(method, "GET")
        self.assertTrue(url.endswith("/folders/get"))
        self.assertEqual(kwargs["params"], {"offset": 1, "limit": 20})

    def test_delete_file_xml_body(self):
        from rakuten_rms.apis import CabinetAPIClient
        c, fake = make_client(CabinetAPIClient, "")
        fake.response = "<result><status><systemStatus>OK</systemStatus></status><cabinetFileDeleteResult><resultCode>0</resultCode></cabinetFileDeleteResult></result>"
        c.delete_file(456)
        method, url, kwargs = fake.calls[0]
        self.assertEqual(method, "POST")
        self.assertIn("file/delete", url)
        self.assertIn("<fileId>456</fileId>", kwargs["xml_body"])

    def test_status_ng_raises(self):
        from rakuten_rms.apis import CabinetAPIClient
        c, fake = make_client(CabinetAPIClient, "")
        fake.response = "<result><status><systemStatus>NG</systemStatus><message>err</message></status></result>"
        with self.assertRaises(XmlStatusException):
            c.get_usage()


class TestCouponClient(unittest.TestCase):
    def test_search_params(self):
        from rakuten_rms.apis import CouponAPIClient
        from rakuten_rms.models.coupon import SearchCondition
        c, fake = make_client(CouponAPIClient, "")
        fake.response = "<result><coupons><coupon><couponCode>C1</couponCode></coupon></coupons></result>"
        result = c.search(SearchCondition(couponName="test", hits=10))
        self.assertEqual(fake.calls[0][2]["params"], {"couponName": "test", "hits": "10"})
        self.assertEqual(result[0].couponCode, "C1")

    def test_errors_raise(self):
        from rakuten_rms.apis import CouponAPIClient
        c, fake = make_client(CouponAPIClient, "")
        fake.response = "<result><errors><error><code>E1</code><message>bad</message></error></errors></result>"
        with self.assertRaises(Exception):
            c.get("c1")


class TestProductClient(unittest.TestCase):
    def test_search_all_pagination(self):
        from rakuten_rms.apis import ProductAPIClient
        from rakuten_rms.models.product import SearchCondition
        c, fake = make_client(ProductAPIClient, "")
        page1 = ("<result><status><systemStatus>OK</systemStatus></status>"
                 "<productSearchResult><pagination><numFound>2</numFound><offset>0</offset></pagination>"
                 "<products><product><productId>p1</productId></product></products></productSearchResult></result>")
        page2 = ("<result><status><systemStatus>OK</systemStatus></status>"
                 "<productSearchResult><pagination><numFound>2</numFound><offset>1</offset></pagination>"
                 "<products><product><productId>p2</productId></product></products></productSearchResult></result>")
        responses = [page1, page2]
        counter = {"i": 0}
        def seq(url, **kwargs):
            r = responses[min(counter["i"], len(responses) - 1)]
            counter["i"] += 1
            return r
        fake.get = seq
        # limit=1: 第一页 offset=0 -> 第二页 offset=1 -> 第二页 numFound(2) <= 1+1 终止
        items = list(c.search_all(SearchCondition(keyword="x", limit=1)))
        self.assertEqual(counter["i"], 2)
        self.assertEqual([p.productId for p in items], ["p1", "p2"])


class TestShopClient(unittest.TestCase):
    def test_get_top_display(self):
        from rakuten_rms.apis import ShopAPIClient
        c, fake = make_client(ShopAPIClient, "")
        fake.response = "<result><resultCode>N000</resultCode><result><topDisplay><title>hi</title></topDisplay></result></result>"
        node = c.get_top_display()
        self.assertEqual(node.get("title"), "hi")

    def test_result_code_raises(self):
        from rakuten_rms.apis import ShopAPIClient
        from rakuten_rms.apis.shop_api import ShopApiException
        c, fake = make_client(ShopAPIClient, "")
        fake.response = "<result><resultCode>E999</resultCode><message>err</message></result>"
        with self.assertRaises(ShopApiException):
            c.get_top_display()


if __name__ == "__main__":
    unittest.main()
