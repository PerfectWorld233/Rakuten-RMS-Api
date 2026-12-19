"""商品API 2.0 客户端（ItemAPI20）。

对应 C# ItemAPI20.cs。端点 URL、HTTP 方法与原库完全一致。
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Optional

from .._serialization import from_dict, to_payload
from ..exceptions import ValidationError
from ..models.common import ResultBase
from ..models.item import (
    InventoryRelatedSettings,
    Item,
    PatchItem,
    SearchCondition,
    SearchResult,
    UpsertItem,
)

BASE = "https://api.rms.rakuten.co.jp/es/2.0/items"


class ItemAPI20Client:
    """商品 API。同时提供 Pythonic 与 C# 原名方法。"""

    def __init__(self, provider):
        self._transport = provider.get_json_transport()

    # ---- 单商品 CRUD ----

    def get(self, manage_number: str) -> Optional[Item]:
        if not manage_number:
            raise ValueError("manage_number 不能为空")
        data = self._transport.get(f"{BASE}/manage-numbers/{manage_number}")
        return from_dict(Item, data)

    def upsert(self, manage_number: str, item: UpsertItem | dict, validation: bool = True) -> ResultBase:
        if not manage_number:
            raise ValueError("manage_number 不能为空")
        obj = self._coerce(item, UpsertItem)
        if validation:
            obj.validate_for_upsert()
        data = self._transport.put(
            f"{BASE}/manage-numbers/{manage_number}", json_body=to_payload(obj)
        )
        return from_dict(ResultBase, data) or ResultBase()

    def patch(self, manage_number: str, item: PatchItem | dict, validation: bool = True) -> ResultBase:
        if not manage_number:
            raise ValueError("manage_number 不能为空")
        obj = self._coerce(item, PatchItem)
        if validation:
            obj.validate_for_patch()
        data = self._transport.patch(
            f"{BASE}/manage-numbers/{manage_number}", json_body=to_payload(obj)
        )
        return from_dict(ResultBase, data) or ResultBase()

    def delete(self, manage_number: str) -> ResultBase:
        if not manage_number:
            raise ValueError("manage_number 不能为空")
        data = self._transport.delete(f"{BASE}/manage-numbers/{manage_number}")
        return from_dict(ResultBase, data) or ResultBase()

    # ---- 搜索 ----

    def search(self, condition: Optional[SearchCondition] = None) -> SearchResult:
        params = condition.to_query_params() if isinstance(condition, SearchCondition) else (condition or {})
        data = self._transport.get(f"{BASE}/search", params=params)
        return from_dict(SearchResult, data)

    def search_all(self, condition: SearchCondition) -> Iterator:
        """内置分页的搜索生成器（对应 C# SearchAll）。"""
        if condition is None:
            raise ValueError("condition 不能为空")
        condition.offset = condition.offset or 0
        condition.hits = condition.hits or 10
        while True:
            result = self.search(condition)
            for item in result.results or []:
                yield item
            num_found = result.numFound or 0
            if (result.offset or 0) + condition.hits >= num_found:
                break
            condition.offset += condition.hits

    # ---- 库存相关设置 ----

    def get_inventory_related_settings(self, manage_number: str) -> InventoryRelatedSettings:
        if not manage_number:
            raise ValueError("manage_number 不能为空")
        data = self._transport.get(
            f"{BASE}/inventory-related-settings/manage-numbers/{manage_number}"
        )
        return from_dict(InventoryRelatedSettings, data)

    def update_inventory_related_settings(
        self, manage_number: str, settings: InventoryRelatedSettings | dict
    ) -> ResultBase:
        if not manage_number:
            raise ValueError("manage_number 不能为空")
        obj = settings if isinstance(settings, dict) else to_payload(settings)
        variants = obj.get("variants")
        if not variants or not (1 <= len(variants) <= 400):
            raise ValidationError("variants 必须包含 1 到 400 条记录", member="variants")
        data = self._transport.put(
            f"{BASE}/inventory-related-settings/manage-numbers/{manage_number}",
            json_body=obj,
        )
        return from_dict(ResultBase, data) or ResultBase()

    # ---- 批量获取 ----

    def bulk_get(self, manage_numbers) -> list[Item]:
        numbers = list(manage_numbers)
        data = self._transport.post(f"{BASE}/bulk-get", json_body={"manageNumbers": numbers})
        result = data.get("result") if isinstance(data, dict) else None
        return _items_from(result)

    @staticmethod
    def _coerce(value, cls):
        if isinstance(value, dict):
            return from_dict(cls, value)
        if isinstance(value, cls):
            return value
        raise TypeError(f"需要 {cls.__name__} 或 dict，收到 {type(value)!r}")

    # ---- C# 原名别名 ----
    Get = get
    Upsert = upsert
    Patch = patch
    Delete = delete
    Search = search
    SearchAll = search_all
    GetInventoryRelatedSettings = get_inventory_related_settings
    UpdateInventoryRelatedSettings = update_inventory_related_settings
    BulkGet = bulk_get


def _items_from(data) -> list[Item]:
    from .._serialization import from_dict_list

    return from_dict_list(Item, data or [])
