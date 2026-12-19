"""商品 API 1.0 (ItemAPI) 模型（XML）。对应 C# ItemAPI/ItemModel.cs。

ItemAPI 1.0 在 C# 库中只有 Get 有效实现，且字段极多（百余个）。
响应采用 XmlNode 动态承载，避免遗漏字段；同时提供常见字段的 dataclass 视图。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from ..xml_codec import XmlNode


@dataclass
class ItemImage:
    imageUrl: Optional[str] = None
    imageAlt: Optional[str] = None


@dataclass
class ItemOptionValue:
    value: Optional[str] = None


@dataclass
class ItemOption:
    optionName: Optional[str] = None
    optionStyle: Optional[int] = None
    isOptionRequired: Optional[int] = None
    optionValues: Optional[list[ItemOptionValue]] = field(
        default=None, metadata={"array": "optionValues", "item": "optionValue"}
    )


@dataclass
class CategoryInfo:
    categorySetManageNumber: Optional[str] = None
    categoryId: Optional[int] = None
    isPluralItemPage: Optional[bool] = None


@dataclass
class ItemModel:
    """商品 1.0 常见字段视图。完整字段请用 get_item_raw() 返回的 XmlNode。"""

    itemUrl: Optional[str] = None
    itemNumber: Optional[str] = None
    itemName: Optional[str] = None
    itemPrice: Optional[int] = None
    genreId: Optional[int] = None
    catalogId: Optional[str] = None
    catchCopyForPC: Optional[str] = None
    catchCopyForMobile: Optional[str] = None
    descriptionForPC: Optional[str] = None
    descriptionForMobile: Optional[str] = None
    descriptionForSmartPhone: Optional[str] = None
    isIncludedTax: Optional[bool] = None
    isIncludedPostage: Optional[bool] = None
    displayPrice: Optional[int] = None
    images: Optional[list[ItemImage]] = field(
        default=None, metadata={"array": "images", "item": "image"}
    )
    options: Optional[list[ItemOption]] = field(
        default=None, metadata={"array": "options", "item": "option"}
    )
    categories: Optional[list[CategoryInfo]] = field(
        default=None, metadata={"array": "categories", "item": "categoryInfo"}
    )


@dataclass
class ItemGetResult:
    code: Optional[str] = None
    item: Optional[ItemModel] = None


@dataclass
class GetItemResult:
    status: Optional[XmlNode] = None
    result: Optional[ItemGetResult] = field(default=None, metadata={"tag": "itemGetResult"})
