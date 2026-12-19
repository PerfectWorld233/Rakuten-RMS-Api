"""購入商品 API 客户端（PurchaseItemAPI）。

对应 C# PurchaseItemAPI.cs。请求/响应模型复用 RakutenPayOrderAPI 的
SearchOrderItemRequest / SearchOrderResponse / GetOrderResponse。
"""

from __future__ import annotations

from typing import Iterable

from .._serialization import from_dict, to_payload
from ..models.order import GetOrderResponse, SearchOrderItemRequest, SearchOrderResponse

BASE = "https://api.rms.rakuten.co.jp/es/2.0/purchaseItem"


class PurchaseItemClient:
    def __init__(self, provider):
        self._transport = provider.get_json_transport()

    def search_order_item(self, request: SearchOrderItemRequest | dict) -> SearchOrderResponse:
        body = request if isinstance(request, dict) else to_payload(request)
        return from_dict(SearchOrderResponse, self._transport.post(f"{BASE}/searchOrderItem/", json_body=body))

    def get_order_item(self, order_number_list: Iterable[str]) -> GetOrderResponse:
        return from_dict(
            GetOrderResponse,
            self._transport.post(
                f"{BASE}/getOrderItem/", json_body={"orderNumberList": list(order_number_list)}
            ),
        )

    # ---- C# 原名别名 ----
    SearchOrderItem = search_order_item
    GetOrderItem = get_order_item
