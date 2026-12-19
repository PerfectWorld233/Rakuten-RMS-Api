"""商品 API 1.0 客户端（XML）。对应 C# ItemAPI.cs。

C# 库中该类仅 Get 有效实现，UpdateItems 为空方法。
提供 get_item()（强类型常见字段视图）+ get_item_raw()（完整 XmlNode）。
"""

from __future__ import annotations

from ..exceptions import XmlStatusException
from ..models import item_v1 as m
from ..xml_codec import XmlNode, from_xml, parse_xml

BASE = "https://api.rms.rakuten.co.jp/es/1.0/item"


class ItemAPIClient:
    def __init__(self, provider):
        self._transport = provider.get_xml_transport()

    def _get_raw_node(self, item_url: str) -> dict:
        text = self._transport.get(f"{BASE}/get", params={"itemUrl": item_url})
        data = parse_xml(text).to_dict() if text else {}
        status = data.get("status") if isinstance(data, dict) else None
        if isinstance(status, dict) and str(status.get("systemStatus")).upper() == "NG":
            raise XmlStatusException(str(status.get("message") or "Item API 返回 NG"), error=status)
        return data

    def get_item(self, item_url: str) -> m.ItemModel:
        data = self._get_raw_node(item_url)
        result = data.get("itemGetResult") or {}
        return from_xml(m.ItemModel, result.get("item"))

    def get_item_raw(self, item_url: str) -> XmlNode:
        """返回完整结果 XmlNode（含 code / item 全部字段）。"""
        return XmlNode(self._get_raw_node(item_url))

    Get = get_item
