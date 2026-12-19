"""ショップページ API 客户端（ShopPageAPI）。对应 C# ShopPageAPI.cs。"""

from __future__ import annotations

from typing import Optional

from .._serialization import from_dict, from_dict_list, to_payload
from ..models.common import ResultBase
from ..models.shippage import (
    LayoutResponse,
    LayoutStatus,
    LayoutToReplace,
    LayoutToRequest,
    LayoutType,
    Navigation,
    NavigationRequest,
    Widget,
    WidgetToRequest,
)

BASE = "https://api.rms.rakuten.co.jp/es/1.0/shop-page"


class ShopPageAPIClient:
    def __init__(self, provider):
        self._transport = provider.get_json_transport()

    @staticmethod
    def _body(obj) -> dict:
        return obj if isinstance(obj, dict) else to_payload(obj)

    @staticmethod
    def _val(enum_or_str) -> str:
        return enum_or_str.value if hasattr(enum_or_str, "value") else str(enum_or_str)

    # ---- Navigation ----

    def insert_navigations(self, navigation: NavigationRequest | dict) -> ResultBase:
        data = self._transport.post(f"{BASE}/navigations", json_body=self._body(navigation))
        return from_dict(ResultBase, data) or ResultBase()

    def list_navigations(self) -> list[Navigation]:
        data = self._transport.get(f"{BASE}/navigations")
        return from_dict_list(Navigation, (data or {}).get("result"))

    def get_navigations(self, navigation_id: str) -> Navigation:
        return from_dict(Navigation, self._transport.get(f"{BASE}/navigations/{navigation_id}"))

    def update_navigations(self, navigation_id: str, navigation: NavigationRequest | dict) -> ResultBase:
        data = self._transport.put(f"{BASE}/navigations/{navigation_id}", json_body=self._body(navigation))
        return from_dict(ResultBase, data) or ResultBase()

    # ---- Widget ----

    def insert_widgets(self, widget: WidgetToRequest | dict) -> ResultBase:
        data = self._transport.post(f"{BASE}/widgets", json_body=self._body(widget))
        return from_dict(ResultBase, data) or ResultBase()

    def list_widgets(self) -> list[Widget]:
        data = self._transport.get(f"{BASE}/widgets")
        return from_dict_list(Widget, (data or {}).get("result"))

    def get_widgets(self, widget_id: str) -> dict:
        """C# 版 GetWidgets 未返回解析结果，这里返回原始 dict。"""
        return self._transport.get(f"{BASE}/widgets/{widget_id}")

    def update_widgets(self, widget_id: str, widget: WidgetToRequest | dict) -> ResultBase:
        data = self._transport.put(f"{BASE}/widgets/{widget_id}", json_body=self._body(widget))
        return from_dict(ResultBase, data) or ResultBase()

    def delete_widgets(self, widget_id: str) -> None:
        self._transport.delete(f"{BASE}/widgets/{widget_id}")

    # ---- Layout ----

    def insert_layouts(
        self, layout: LayoutToRequest | dict, status: LayoutStatus, migrate_pc_top_page: Optional[bool] = None
    ) -> Optional[str]:
        url = f"{BASE}/layouts/status/{self._val(status).lower()}"
        if migrate_pc_top_page is not None:
            url += "?migratePcTopPage=" + str(migrate_pc_top_page).lower()
        data = self._transport.post(url, json_body=self._body(layout))
        return from_dict(LayoutResponse, data).layoutId

    def list_layouts(self, status: LayoutStatus) -> list:
        data = self._transport.get(f"{BASE}/layouts/status/{self._val(status)}")
        return (data or {}).get("result") or []

    def list_published_layouts(self, layout_type: LayoutType) -> list:
        data = self._transport.get(f"{BASE}/layouts/published", params={"layoutType": self._val(layout_type)})
        return (data or {}).get("result") or []

    def get_layouts(self, layout_id: str, status: LayoutStatus, is_full_contents: Optional[bool] = None) -> dict:
        url = f"{BASE}/layouts/{layout_id}/status/{self._val(status)}"
        if is_full_contents is not None:
            url += "?isFullContents=" + str(is_full_contents).lower()
        return self._transport.get(url)

    def replace_layouts(self, target_layout_id: str, layout: LayoutToReplace | dict) -> Optional[str]:
        data = self._transport.post(
            f"{BASE}/layouts/replace/{target_layout_id}", json_body=self._body(layout)
        )
        return from_dict(LayoutResponse, data).layoutId

    def update_layouts(self, layout_id: str, layout: LayoutToReplace | dict) -> None:
        self._transport.put(f"{BASE}/layouts/{layout_id}/status/draft", json_body=self._body(layout))

    def delete_layouts(self, layout_id: str, status: LayoutStatus) -> None:
        self._transport.delete(f"{BASE}/layouts/{layout_id}/status/{self._val(status).lower()}")

    # ---- C# 原名别名 ----
    InsertNavigations = insert_navigations
    ListNavigations = list_navigations
    GetNavigations = get_navigations
    UpdateNavigations = update_navigations
    InsertWidgets = insert_widgets
    ListWidgets = list_widgets
    GetWidgets = get_widgets
    UpdateWidgets = update_widgets
    DeleteWidgets = delete_widgets
    InsertLayouts = insert_layouts
    ListLayouts = list_layouts
    ListPublishedLayouts = list_published_layouts
    GetLayouts = get_layouts
    ReplaceLayouts = replace_layouts
    UpdateLayouts = update_layouts
    DeleteLayouts = delete_layouts
