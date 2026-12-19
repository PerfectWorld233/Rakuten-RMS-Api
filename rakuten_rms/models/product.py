"""商品検索 API (ProductAPI 2.0) 模型（XML）。对应 C# ProductAPI/Models.cs。"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional

from ..xml_codec import XmlNode


@dataclass
class SearchCondition:
    productId: Optional[str] = None
    keyword: Optional[str] = None
    genreId: Optional[str] = None
    makerName: Optional[str] = None
    releaseDateFrom: Optional[date] = None
    releaseDataTo: Optional[date] = None  # C# 原字段名拼写如此
    sortBy: Optional[str] = None
    offset: Optional[int] = None
    limit: Optional[int] = None

    def to_query_params(self) -> dict:
        out: dict = {}
        for k in (
            "productId", "keyword", "genreId", "makerName", "releaseDateFrom",
            "releaseDataTo", "sortBy", "offset", "limit",
        ):
            v = getattr(self, k, None)
            if v is None:
                continue
            if isinstance(v, (datetime, date)):
                out[k] = v.strftime("%Y-%m-%dT%H:%M:%S+09:00")
            else:
                out[k] = str(v)
        return out


@dataclass
class Pagination:
    numFound: Optional[int] = None
    offset: Optional[int] = None


@dataclass
class Product:
    productId: Optional[str] = None
    productNo: Optional[str] = None
    reviewCount: Optional[int] = None
    reviewAverage: Optional[float] = None
    reviewUrlPC: Optional[str] = None
    reviewUrlMobile: Optional[str] = None
    rank: Optional[str] = None  # XML 中为文本，可能为数字字符串
    rankTargetGenreId: Optional[str] = None
    rankTargetProductCount: Optional[str] = None
    genreId: Optional[str] = None
    genreName: Optional[str] = None
    productName: Optional[str] = None
    releaseDateDisp: Optional[str] = None
    detailInfo: Optional[str] = None
    brandName: Optional[str] = None
    standardPrice: Optional[str] = None
    isOpenPrice: Optional[int] = None
    taxCategory: Optional[int] = None
    releaseDate: Optional[str] = None
    makerName: Optional[str] = None
    updateDate: Optional[str] = None


@dataclass
class ProductSearchResultContainer:
    pagination: Optional[Pagination] = field(default=None, metadata={"tag": "pagination"})
    products: Optional[list[Product]] = field(
        default=None, metadata={"array": "products", "item": "product"}
    )


@dataclass
class SearchResponse:
    status: Optional[XmlNode] = None
    productSearchResult: Optional[ProductSearchResultContainer] = None
