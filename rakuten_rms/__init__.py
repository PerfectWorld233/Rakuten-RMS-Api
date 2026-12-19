"""Rakuten RMS WEB API 的纯 Python 客户端库。

用 requests 重写自 .NET 库 Rakuten.RMS.Api（Yokinsoft），去掉 pythonnet 依赖。

覆盖原库全部 API 分类：
  商品(Item 2.0/1.0)、订单楽天ペイ、Category(2.0/1.0)、库存(2.0/2.1)、
  组合商品(BTO)、Navigation2.0、许可管理、购入商品、予約定期、
  ShopPage、咨询管理，以及 XML 系的 Cabinet/Coupon/Product/Shop。

快速开始::

    from rakuten_rms import ServiceProvider

    sp = ServiceProvider("SPxxxx", "SLxxxx")
    orders = sp.get_rakuten_pay_order_api().get_order(["367312-20260220-0413208662"])
    items = sp.get_item_api20().search()
"""

from .business_errors import check_business_error, find_business_errors
from .exceptions import (
    ErrorResponseException,
    RakutenRMSApiException,
    ValidationError,
    XmlStatusException,
)
from .ratelimit import RateLimiter, get_rate_limiter, reset_registry
from .service_provider import ServiceProvider
from .transport import JsonTransport, XmlTransport

__version__ = "0.0.1"

__all__ = [
    "ServiceProvider",
    "RakutenRMSApiException",
    "ErrorResponseException",
    "ValidationError",
    "XmlStatusException",
    "JsonTransport",
    "XmlTransport",
    "RateLimiter",
    "get_rate_limiter",
    "reset_registry",
    "find_business_errors",
    "check_business_error",
    "__version__",
]
