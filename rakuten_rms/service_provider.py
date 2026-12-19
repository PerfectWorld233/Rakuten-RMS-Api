"""ServiceProvider：认证入口 + 全部 API 客户端工厂。

对应 C# 原库 ServiceProvider：
  - serviceSecret + licenseKey 生成 ESA Base64 认证头
  - 也支持 serviceSecret = "secret:key" 的单参数形式
  - 持有进程级共享的限流器与 transport：同一 provider 下所有 client 复用同一个
    Session 连接池，同一店铺（同一认证 token）跨 provider 共享 1 rps 限流桶

注册的客户端（共 17 个，覆盖原库全部 API 分类）：
  JSON 系：商品/订单/Category20/库存2.0/2.1/组合商品/Navigation/许可/
           PurchaseItem/Reserve/ShopPage/Inquiry
  XML  系：Cabinet/Category1.0/Coupon/Item1.0/Product/Shop
"""

from __future__ import annotations

import base64

from .apis.bundle_api import ItemBundleClient
from .apis.cabinet_api import CabinetAPIClient
from .apis.category20_api import CategoryAPI20Client
from .apis.category_v1_api import CategoryAPIClient
from .apis.coupon_api import CouponAPIClient
from .apis.inquiry_api import InquiryManagementClient
from .apis.inventory_api import InventoryClient
from .apis.item_api import ItemAPI20Client
from .apis.item_v1_api import ItemAPIClient
from .apis.license_api import LicenseManagementClient
from .apis.navigation_api import NavigationAPI20Client
from .apis.order_api import RakutenPayOrderClient
from .apis.product_api import ProductAPIClient
from .apis.reserve_api import ReserveAPIClient
from .apis.shop_api import ShopAPIClient, ShopApiException
from .apis.shop_page_api import ShopPageAPIClient
from .ratelimit import get_rate_limiter, get_session
from .transport import JsonTransport, XmlTransport


class ServiceProvider:
    """RMS API 客户端工厂，持有认证信息与共享的限流/传输基础设施。

    Usage::

        sp = ServiceProvider("SPxxxx", "SLxxxx")
        orders = sp.get_rakuten_pay_order_api()
        items = sp.get_item_api20()
        inventory = sp.get_inventory_api20()

    :param requests_per_second: 每店铺每秒请求数，默认 1（RMS 硬约束）
    :param requests_per_hour: 每店铺每小时请求数，默认 3600
    :param max_retries: 429/5xx 最大重试次数，默认 3
    :param backoff_base: 指数退避基数（秒），默认 1.0
    :param backoff_cap: 单次退避上限（秒），默认 30
    :param check_business_errors: 是否自动检查 HTTP 200 体内的业务错误
        （errors / MessageModelList / Results），默认 True；设为 False 则原样返回，
        由调用方自行检查（对齐 C# 原库 2xx 不抛的行为）。
    """

    def __init__(
        self,
        service_secret: str,
        license_key: str | None = None,
        *,
        requests_per_second: float = 1.0,
        requests_per_hour: int = 3600,
        max_retries: int = 3,
        backoff_base: float = 1.0,
        backoff_cap: float = 30.0,
        check_business_errors: bool = True,
    ):
        if not service_secret:
            raise ValueError("service_secret 不能为空")
        secret = service_secret
        key = license_key
        if not key and ":" in service_secret:
            idx = service_secret.index(":")
            secret = service_secret[:idx]
            key = service_secret[idx + 1 :]
        if not key:
            raise ValueError("license_key 不能为空；或使用 'serviceSecret:licenseKey' 形式")
        self.service_secret = secret
        self.license_key = key
        token = base64.b64encode(f"{secret}:{key}".encode("ascii")).decode("ascii")
        self.authorization_header = f"ESA {token}"

        # 进程级共享：同一 token 的所有 provider/client 共用一个限流桶
        self._limiter = get_rate_limiter(
            self.authorization_header, requests_per_second, requests_per_hour
        )
        self._retry_options = dict(
            max_retries=max_retries, backoff_base=backoff_base, backoff_cap=backoff_cap
        )
        # 每个 provider 复用一对 transport（各自持有共享 session 连接池）
        self._json_transport = JsonTransport(
            self.authorization_header,
            session=get_session(self.authorization_header, "json"),
            limiter=self._limiter,
            check_business_errors=check_business_errors,
            **self._retry_options,
        )
        self._xml_transport = XmlTransport(
            self.authorization_header,
            session=get_session(self.authorization_header, "xml"),
            limiter=self._limiter,
            **self._retry_options,
        )

    def get_json_transport(self) -> JsonTransport:
        """返回共享的 JSON 传输器（所有 JSON client 复用同一实例）。"""
        return self._json_transport

    def get_xml_transport(self) -> XmlTransport:
        """返回共享的 XML 传输器（所有 XML client 复用同一实例）。"""
        return self._xml_transport

    # --- 已完成的两类 ---
    def get_item_api20(self) -> ItemAPI20Client:
        return ItemAPI20Client(self)

    def get_rakuten_pay_order_api(self) -> RakutenPayOrderClient:
        return RakutenPayOrderClient(self)

    # --- 本次新增：JSON 系 ----
    def get_inventory_api20(self) -> InventoryClient:
        return InventoryClient(self, version="2.0")

    def get_inventory_api21(self) -> InventoryClient:
        return InventoryClient(self, version="2.1")

    def get_category_api20(self) -> CategoryAPI20Client:
        return CategoryAPI20Client(self)

    def get_item_bundle_api(self) -> ItemBundleClient:
        return ItemBundleClient(self)

    def get_navigation_api20(self) -> NavigationAPI20Client:
        return NavigationAPI20Client(self)

    def get_license_management_api(self) -> LicenseManagementClient:
        return LicenseManagementClient(self)

    def get_purchase_item_api(self):
        from .apis.purchase_api import PurchaseItemClient

        return PurchaseItemClient(self)

    def get_reserve_api(self) -> ReserveAPIClient:
        return ReserveAPIClient(self)

    def get_shop_page_api(self) -> ShopPageAPIClient:
        return ShopPageAPIClient(self)

    def get_inquiry_management_api(self) -> InquiryManagementClient:
        return InquiryManagementClient(self)

    # --- 本次新增：XML 系 ---
    def get_cabinet_api(self) -> CabinetAPIClient:
        return CabinetAPIClient(self)

    def get_category_api(self) -> CategoryAPIClient:
        return CategoryAPIClient(self)

    def get_coupon_api(self) -> CouponAPIClient:
        return CouponAPIClient(self)

    def get_item_api(self) -> ItemAPIClient:
        return ItemAPIClient(self)

    def get_product_api(self) -> ProductAPIClient:
        return ProductAPIClient(self)

    def get_shop_api(self) -> ShopAPIClient:
        return ShopAPIClient(self)

    # --- 兼容 C# / pythonnet 原名的别名 ---
    GetItemAPI20 = get_item_api20
    GetRakutenPayOrderAPI = get_rakuten_pay_order_api
    GetInventoryAPI20 = get_inventory_api20
    GetInventoryAPI21 = get_inventory_api21
    GetCategoryAPI20 = get_category_api20
    GetItemBundleAPI = get_item_bundle_api
    GetNavigationAPI20 = get_navigation_api20
    GetLicenseManagementAPI = get_license_management_api
    GetPurchaseItemAPI = get_purchase_item_api
    GetReserveAPI = get_reserve_api
    GetShopPageAPI = get_shop_page_api
    GetInquiryManagementAPI = get_inquiry_management_api
    GetCabinetAPI = get_cabinet_api
    GetCategoryAPI = get_category_api
    GetCouponAPI = get_coupon_api
    GetItemAPI = get_item_api
    GetProductAPI = get_product_api
    GetShopAPI = get_shop_api
