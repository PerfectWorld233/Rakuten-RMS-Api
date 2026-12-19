"""在庫 API 客户端（InventoryAPI20 / InventoryAPI21）。

对应 C# RakutenInventoryServiceV2（基类）+ RakutenInventoryServiceV21（version="2.1"）。
同一个类通过 version 参数区分 2.0 / 2.1。
"""

from __future__ import annotations

from typing import Iterable, Optional

from .._serialization import from_dict, to_payload, to_payload_list
from ..exceptions import ErrorResponseException
from ..models.common import ResultBase
from ..models.inventory import (
    BulkGetResult,
    InventorySku,
    InventorySkuUpsert,
    InventoryStatusResult,
    UpsertMode,
)

BASE = "https://api.rms.rakuten.co.jp/es"


class InventoryClient:
    """库存 API。``version`` 取 "2.0" 或 "2.1"。"""

    MAX_UPDATE_RECORD = 400
    MAX_GET_STATUS_RECORD = 1000

    def __init__(self, provider, version: str = "2.0"):
        self.version = version or "2.0"
        self._transport = provider.get_json_transport()

    def _base(self) -> str:
        return f"{BASE}/{self.version}/inventories"

    def get(self, manage_number: str, variant_id: str) -> InventoryStatusResult:
        return from_dict(
            InventoryStatusResult,
            self._transport.get(f"{self._base()}/manage-numbers/{manage_number}/variants/{variant_id}"),
        )

    def bulk_get(self, inventories: Iterable[InventorySku | dict]) -> list[InventoryStatusResult]:
        items = to_payload_list(inventories)
        data = self._transport.post(f"{BASE}/2.0/inventories/bulk-get", json_body={"inventories": items})
        result = from_dict(BulkGetResult, data)
        self._raise_if_error(result)
        return result.inventories or []

    def bulk_get_by_range(
        self, min_quantity: Optional[int] = None, max_quantity: Optional[int] = None
    ) -> list[InventoryStatusResult]:
        params: dict = {}
        if min_quantity is not None:
            params["minQuantity"] = min_quantity
        if max_quantity is not None:
            params["maxQuantity"] = max_quantity
        data = self._transport.get(f"{BASE}/2.0/inventories/bulk-get/range", params=params)
        result = from_dict(BulkGetResult, data)
        self._raise_if_error(result)
        return result.inventories or []

    def upsert(
        self, manage_number: str, variant_id: str, mode: UpsertMode | str, quantity: int
    ) -> ResultBase:
        mode_val = mode.value if isinstance(mode, UpsertMode) else str(mode)
        data = self._transport.put(
            f"{self._base()}/manage-numbers/{manage_number}/variants/{variant_id}",
            json_body={"mode": mode_val, "quantity": quantity},
        )
        return from_dict(ResultBase, data) or ResultBase()

    def delete(self, manage_number: str, variant_id: str) -> ResultBase:
        data = self._transport.delete(
            f"{self._base()}/manage-numbers/{manage_number}/variants/{variant_id}"
        )
        return from_dict(ResultBase, data) or ResultBase()

    def bulk_upsert(self, inventories: Iterable[InventorySkuUpsert | dict]) -> ResultBase:
        items = to_payload_list(inventories)
        data = self._transport.post(f"{self._base()}/bulk-upsert", json_body={"inventories": items})
        return from_dict(ResultBase, data) or ResultBase()

    @staticmethod
    def _raise_if_error(result: ResultBase) -> None:
        if result is not None and getattr(result, "errors", None):
            raise ErrorResponseException(error=to_payload(result))

    # ---- C# 原名别名 ----
    Get = get
    BulkGet = bulk_get
    Upsert = upsert
    Delete = delete
    BulkUpsert = bulk_upsert
