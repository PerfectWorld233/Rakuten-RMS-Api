"""商品検索 API 客户端（ProductAPI 2.0，XML）。对应 C# ProductAPI.cs。"""

from __future__ import annotations

from typing import Iterable, Optional

from ..exceptions import XmlStatusException
from ..models.product import Product, SearchCondition, SearchResponse
from ..xml_codec import from_xml, parse_xml

BASE = "https://api.rms.rakuten.co.jp/es/2.0/product"


class ProductAPIClient:
    def __init__(self, provider):
        self._transport = provider.get_xml_transport()

    def search(self, condition: SearchCondition | dict) -> SearchResponse:
        params = condition.to_query_params() if isinstance(condition, SearchCondition) else dict(condition)
        text = self._transport.get(f"{BASE}/search", params=params)
        data = parse_xml(text).to_dict() if text else {}
        result = from_xml(SearchResponse, data)
        self._check(result)
        return result

    def search_all(self, condition: SearchCondition | str) -> Iterable[Product]:
        if isinstance(condition, str):
            condition = SearchCondition(keyword=condition)
        while True:
            result = self.search(condition)
            container = result.productSearchResult
            if container is None:
                break
            for p in container.products or []:
                yield p
            pagination = container.pagination
            if pagination is None:
                break
            num_found = pagination.numFound or 0
            offset = pagination.offset or 0
            limit = condition.limit or 30
            if num_found <= offset + len(container.products or []):
                break
            condition.offset = offset + limit
            condition.limit = limit

    @staticmethod
    def _check(result: SearchResponse) -> None:
        status = result.status
        if status is not None:
            sys = status.get("systemStatus") if hasattr(status, "get") else None
            if str(sys).upper() == "NG":
                msg = status.get("message") if hasattr(status, "get") else None
                raise XmlStatusException(str(msg or "Product API 返回 NG"), error=status)

    Search = search
    SearchAll = search_all
