"""CategoryAPI (1.0) 客户端（XML）。对应 C# CategoryAPI.cs。"""

from __future__ import annotations

from ..models import category_v1 as m
from ..xml_codec import from_xml, parse_xml

BASE = "https://api.rms.rakuten.co.jp/es/1.0/categoryapi"


class CategoryAPIClient:
    def __init__(self, provider):
        self._transport = provider.get_xml_transport()

    def get_category_sets(self) -> m.CategorysetsGetResult:
        text = self._transport.get(f"{BASE}/shop/categorysets/get")
        data = parse_xml(text).to_dict() if text else {}
        return from_xml(m.GetCategorySetsResult, data).result

    GetCategorySets = get_category_sets
