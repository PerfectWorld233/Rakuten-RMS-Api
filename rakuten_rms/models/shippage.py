"""ショップページ API (ShopPageAPI) 模型。

对应 C# ShopPageAPI/Models.cs。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional, TypeVar, Generic

from .common import ResultBase

T = TypeVar("T")


@dataclass
class ResultResponse(Generic[T]):
    result: Optional[T] = None


class WidgetType(str, Enum):
    SMALL_IMAGE = "SMALL_IMAGE"
    SMALL_COMMON_BANNER = "SMALL_COMMON_BANNER"
    LARGE_IMAGE = "LARGE_IMAGE"
    LARGE_COMMON_BANNERS = "LARGE_COMMON_BANNERS"
    ITEM_LIST = "ITEM_LIST"
    IN_SHOP_CATEGORY = "IN_SHOP_CATEGORY"
    FEATURED_ITEMS = "FEATURED_ITEMS"
    TITLE = "TITLE"
    TEXT = "TEXT"
    SHOP_NOTICE = "SHOP_NOTICE"
    ITEM_REVIEW = "ITEM_REVIEW"
    IN_SHOP_RANKING = "IN_SHOP_RANKING"
    HYPERLINK = "HYPERLINK"
    IN_SHOP_KEYWORDS = "IN_SHOP_KEYWORDS"
    COUPON = "COUPON"
    RECOMMENDATION = "RECOMMENDATION"


class ImageType(str, Enum):
    CABINET = "CABINET"
    RECOMMEND = "RECOMMEND"


class DisplayFormat(str, Enum):
    LANDSCAPE = "LANDSCAPE"
    PORTRAIT = "PORTRAIT"


class LayoutStatus(str, Enum):
    PUBLIC = "PUBLIC"
    DRAFT = "DRAFT"
    PREVIEW = "PREVIEW"


class LayoutType(str, Enum):
    SHOP_TOP = "SHOP_TOP"


class LayoutModuleType(str, Enum):
    HEADER = "HEADER"
    NAVIGATION = "NAVIGATION"
    COMMON = "COMMON"
    WIDGET = "WIDGET"


@dataclass
class NavigationOption:
    ranking: Optional[bool] = None
    coupon: Optional[bool] = None


@dataclass
class NavigationRequest:
    type: Optional[str] = None
    options: Optional[NavigationOption] = None


@dataclass
class Navigation(NavigationRequest):
    navigationId: Optional[str] = None


@dataclass
class WidgetBody:
    caption: Optional[str] = None
    imageType: Optional[ImageType] = None
    imagePath: Optional[str] = None
    linkUrl: Optional[str] = None


@dataclass
class WidgetToRequest:
    type: Optional[WidgetType] = None
    displayFormat: Optional[DisplayFormat] = None
    body: Optional[list[WidgetBody]] = None


@dataclass
class Widget(WidgetToRequest):
    widgetId: Optional[str] = None


@dataclass
class LayoutModule:
    type: Optional[LayoutModuleType] = None
    details: Optional[dict] = None  # {"navigationIds": [...]} 或 {"widgetIds": [...]}


@dataclass
class LayoutToReplace:
    type: Optional[LayoutType] = None
    title: Optional[str] = None
    modules: Optional[list[LayoutModule]] = None


@dataclass
class LayoutToRequest(LayoutToReplace):
    startTime: Optional[datetime] = None
    endTime: Optional[datetime] = None


@dataclass
class Layout(LayoutToRequest):
    layoutId: Optional[str] = None
    createTime: Optional[datetime] = None
    updateTime: Optional[datetime] = None


@dataclass
class LayoutResponse:
    layoutId: Optional[str] = None
