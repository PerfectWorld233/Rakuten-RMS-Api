"""商品API 2.0（ItemAPI 2.0）的数据模型。

对应 C# 原库 ItemAPI20 目录。字段保留 camelCase 原名，与 RMS API JSON 键一致。
注意：C# 的 DataAnnotations（Required/MaxLength 等）在 Python 侧仅对关键必填项做轻量校验，
复杂的条件校验交给 API 端；这里重点保证序列化/反序列化正确。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional

FMT_JST_DAY = "%Y-%m-%d+09:00"
FMT_JST_SEC = "%Y-%m-%dT%H:%M:%S+09:00"


# ---------------------------------------------------------------------------
# 枚举（对应 StringEnumConverter：输出枚举名字符串）
# ---------------------------------------------------------------------------

class ItemType(str, Enum):
    NORMAL = "NORMAL"
    PRE_ORDER = "PRE_ORDER"
    BUYING_CLUB = "BUYING_CLUB"


class ImageType(str, Enum):
    CABINET = "CABINET"
    GOLD = "GOLD"
    ABSOLUTE = "ABSOLUTE"


class CustomizationInputType(str, Enum):
    SINGLE_SELECTION = "SINGLE_SELECTION"
    MULTIPLE_SELECTION = "MULTIPLE_SELECTION"
    FREE_TEXT = "FREE_TEXT"


class SearchEnum(str, Enum):
    ALWAYS_VISIBLE = "ALWAYS_VISIBLE"
    ALWAYS_HIDDEN = "ALWAYS_HIDDEN"


class ReviewEnum(str, Enum):
    SHOP_SETTING = "SHOP_SETTING"
    VISIBLE = "VISIBLE"
    HIDDEN = "HIDDEN"


class InventoryDisplayEnum(str, Enum):
    DISPLAY_ABSOLUTE_STOCK_COUNT = "DISPLAY_ABSOLUTE_STOCK_COUNT"
    HIDDEN_STOCK = "HIDDEN_STOCK"
    DISPLAY_LOW_STOCK = "DISPLAY_LOW_STOCK"


class VideoType(str, Enum):
    HTML = "HTML"


class ReferencePriceDisplayType(str, Enum):
    REFERENCE_PRICE = "REFERENCE_PRICE"
    SHOP_SETTING = "SHOP_SETTING"
    OPEN_PRICE = "OPEN_PRICE"


class SearchSortKey(str, Enum):
    updated = "updated"
    created = "created"
    itemDisplaySequence = "itemDisplaySequence"
    manageNumber = "manageNumber"
    purchasablePeriodStart = "purchasablePeriodStart"
    purchasablePeriodEnd = "purchasablePeriodEnd"
    pointCampaignStart = "pointCampaignStart"
    pointCampaignEnd = "pointCampaignEnd"
    pointRate = "pointRate"
    reviewCount = "reviewCount"
    reviewAverageRating = "reviewAverageRating"


class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"


# ---------------------------------------------------------------------------
# 商品构成子模型
# ---------------------------------------------------------------------------

@dataclass
class ProductDescription:
    pc: Optional[str] = None
    sp: Optional[str] = None


@dataclass
class Precautions:
    description: Optional[str] = None
    agreement: Optional[str] = None


@dataclass
class WhiteBgImage:
    type: Optional[ImageType] = None
    location: Optional[str] = None


@dataclass
class Image(WhiteBgImage):
    alt: Optional[str] = None


@dataclass
class VideoParameters:
    value: Optional[str] = None


@dataclass
class Video:
    type: Optional[VideoType] = None
    parameters: Optional[VideoParameters] = None


@dataclass
class Period:
    start: Optional[datetime] = field(default=None, metadata={"date_format": FMT_JST_SEC})
    end: Optional[datetime] = field(default=None, metadata={"date_format": FMT_JST_SEC})


@dataclass
class Subscription:
    shippingDateFlag: Optional[bool] = None
    shippingIntervalFlag: Optional[bool] = None


@dataclass
class BuyingClub:
    numberOfDeliveries: Optional[int] = None
    displayItems: Optional[bool] = None
    items: Optional[list[str]] = None
    shippingDateFlag: Optional[bool] = None
    shippingIntervalFlag: Optional[bool] = None


@dataclass
class Feature:
    searchVisibility: Optional[SearchEnum] = None
    displayNormalCartButton: Optional[bool] = None
    displaySubscriptionCartButton: Optional[bool] = None
    inventoryDisplay: Optional[InventoryDisplayEnum] = None
    lowStockThreshold: Optional[int] = None
    shopContact: Optional[bool] = None
    review: Optional[ReviewEnum] = None
    displayManufacturerContents: Optional[bool] = None
    socialGiftFlag: Optional[bool] = None


@dataclass
class AccessControl:
    accessPassword: Optional[str] = None


@dataclass
class Payment:
    taxIncluded: Optional[bool] = None
    taxRate: Optional[str] = None
    cashOnDeliveryFeeIncluded: Optional[bool] = None


@dataclass
class PointCampaignBenefits:
    pointRate: Optional[int] = None


@dataclass
class PointCampaignOptimization:
    maxPointRate: Optional[int] = None


@dataclass
class PointCampaign:
    applicablePeriod: Optional[Period] = None
    benefits: Optional[PointCampaignBenefits] = None
    optimization: Optional[PointCampaignOptimization] = None


@dataclass
class Layout:
    itemLayoutId: Optional[int] = None
    navigationId: Optional[int] = None
    layoutSequenceId: Optional[int] = None
    smallDescriptionId: Optional[int] = None
    largeDescriptionId: Optional[int] = None
    showcaseId: Optional[int] = None


@dataclass
class PostageSegment:
    local: Optional[int] = None
    overseas: Optional[int] = None


@dataclass
class Shipping:
    fee: Optional[str] = None
    postageIncluded: Optional[bool] = None
    shopAreaSoryoPatternId: Optional[int] = None
    shippingMethodGroup: Optional[str] = None
    postageSegment: Optional[PostageSegment] = None
    overseasDeliveryId: Optional[int] = None
    singleItemShipping: Optional[int] = None
    okihaiSetting: Optional[bool] = None


@dataclass
class ArticleNumber:
    value: Optional[str] = None
    exemptionReason: Optional[int] = None


@dataclass
class ReferencePrice:
    displayType: Optional[ReferencePriceDisplayType] = None
    type: Optional[int] = None
    value: Optional[str] = None


@dataclass
class SubscriptionPrice:
    basePrice: Optional[str] = None


@dataclass
class OptionSelection:
    displayValue: Optional[str] = None


@dataclass
class CustomizationOption:
    displayName: Optional[str] = None
    inputType: Optional[CustomizationInputType] = None
    required: Optional[bool] = None
    selections: Optional[list[OptionSelection]] = None


@dataclass
class VariantSelectorValue:
    displayValue: Optional[str] = None


@dataclass
class VariantSelector:
    key: Optional[str] = None
    displayName: Optional[str] = None
    values: Optional[list[VariantSelectorValue]] = None


# ---------------------------------------------------------------------------
# Variant 及其嵌套类
# ---------------------------------------------------------------------------

@dataclass
class VariantFeature:
    restockNotification: Optional[bool] = None
    noshi: Optional[bool] = None


@dataclass
class VariantSpec:
    label: Optional[str] = None
    value: Optional[str] = None


@dataclass
class VariantAttribute:
    name: Optional[str] = None
    values: Optional[list[str]] = None
    unit: Optional[str] = None


@dataclass
class Variant:
    merchantDefinedSkuId: Optional[str] = None
    selectorValues: Optional[dict[str, str]] = None
    images: Optional[list[Image]] = None
    restockOnCancel: Optional[bool] = None
    backOrderFlag: Optional[bool] = None
    normalDeliveryDateId: Optional[int] = None
    backOrderDeliveryDateId: Optional[int] = None
    orderQuantityLimit: Optional[int] = None
    referencePrice: Optional[ReferencePrice] = None
    features: Optional[VariantFeature] = None
    hidden: Optional[bool] = None
    standardPrice: Optional[str] = None
    subscriptionPrice: Optional[SubscriptionPrice] = None
    articleNumberForSet: Optional[list[str]] = None
    articleNumber: Optional[ArticleNumber] = None
    shipping: Optional[Shipping] = None
    specs: Optional[list[VariantSpec]] = None
    attributes: Optional[list[VariantAttribute]] = None


# ---------------------------------------------------------------------------
# Item 主体
# ---------------------------------------------------------------------------

@dataclass
class ItemCommon:
    itemNumber: Optional[str] = None
    title: Optional[str] = None
    tagline: Optional[str] = None
    productDescription: Optional[ProductDescription] = None
    salesDescription: Optional[str] = None
    precautions: Optional[Precautions] = None
    itemType: Optional[ItemType] = None
    images: Optional[list[Image]] = None
    whiteBgImage: Optional[WhiteBgImage] = None
    video: Optional[Video] = None
    genreId: Optional[str] = None
    tags: Optional[list[int]] = None
    hideItem: Optional[bool] = None
    unlimitedInventoryFlag: Optional[bool] = None
    customizationOptions: Optional[list[CustomizationOption]] = None
    releaseDate: Optional[date] = field(default=None, metadata={"date_format": FMT_JST_DAY})
    purchasablePeriod: Optional[Period] = None
    subscription: Optional[Subscription] = None
    buyingClub: Optional[BuyingClub] = None
    features: Optional[Feature] = None
    accessControl: Optional[AccessControl] = None
    payment: Optional[Payment] = None
    pointCampaign: Optional[PointCampaign] = None
    itemDisplaySequence: Optional[int] = None
    layout: Optional[Layout] = None
    variantSelectors: Optional[list[VariantSelector]] = None
    variants: Optional[dict[str, Variant]] = None

    def validate_for_upsert(self) -> None:
        """Upsert 关键必填校验（对应 C# Required(Upsert=true)）。"""
        from ..exceptions import ValidationError

        if not self.title:
            raise ValidationError("title 为必填项", member="title")
        if self.itemType is None:
            raise ValidationError("itemType 为必填项", member="itemType")
        if not self.genreId:
            raise ValidationError("genreId 为必填项", member="genreId")
        if not self.variants:
            raise ValidationError("variants 至少需要 1 项", member="variants")

    def validate_for_patch(self) -> None:
        """Patch 无强制必填（C# 中 Required(Patch=false) 均跳过）。"""
        return None


@dataclass
class Item(ItemCommon):
    manageNumber: Optional[str] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None


@dataclass
class UpsertItem(ItemCommon):
    pass


@dataclass
class PatchItem(ItemCommon):
    pass


# ---------------------------------------------------------------------------
# 搜索
# ---------------------------------------------------------------------------

@dataclass
class SearchCondition:
    title: Optional[str] = None
    tagline: Optional[str] = None
    manageNumber: Optional[str] = None
    itemNumber: Optional[str] = None
    articleNumber: Optional[str] = None
    variantId: Optional[str] = None
    merchantDefinedSkuId: Optional[str] = None
    genreId: Optional[str] = None
    itemType: Optional[ItemType] = None
    standardPriceFrom: Optional[int] = None
    standardPriceTo: Optional[int] = None
    isVariantStockout: Optional[bool] = None
    isItemStockout: Optional[bool] = None
    purchasablePeriodFrom: Optional[datetime] = None
    purchasablePeriodTo: Optional[datetime] = None
    isHiddenItem: Optional[bool] = None
    isHiddenVariant: Optional[bool] = None
    isSearchable: Optional[bool] = None
    isYamiichi: Optional[bool] = None
    pointApplicablePeriodFrom: Optional[datetime] = None
    pointApplicablePeriodTo: Optional[datetime] = None
    isOptimizedPoint: Optional[bool] = None
    pointRate: Optional[int] = None
    maxPointRate: Optional[int] = None
    categoryId: Optional[str] = None
    isBackOrder: Optional[bool] = None
    isPostageIncluded: Optional[bool] = None
    createdFrom: Optional[datetime] = None
    createdTo: Optional[datetime] = None
    updatedFrom: Optional[datetime] = None
    updatedTo: Optional[datetime] = None
    sortKey: Optional[SearchSortKey] = None
    sortOrder: Optional[SortOrder] = None
    offset: Optional[int] = None
    hits: Optional[int] = None
    cursorMark: Optional[str] = None
    isCategoryIncluded: Optional[bool] = None
    isReviewIncluded: Optional[bool] = None
    isInventoryIncluded: Optional[bool] = None
    isSubscription: Optional[bool] = None
    basePriceFrom: Optional[int] = None
    basePriceTo: Optional[int] = None

    def to_query_params(self) -> dict:
        """转成 query dict，枚举取 value、bool 转小写字符串、datetime 转 ISO。"""
        from .._serialization import _serialize_value

        params: dict = {}
        for f in __import__("dataclasses").fields(self):
            value = getattr(self, f.name, None)
            if value is None or value == "":
                continue
            converted = _serialize_value(value, f.metadata)
            if isinstance(converted, bool):
                converted = str(converted).lower()
            elif isinstance(converted, datetime):
                converted = converted.isoformat()
            params[f.name] = converted
        return params


@dataclass
class SearchResultItem:
    item: Optional[Item] = None
    category: Optional[SearchCategory] = None
    review: Optional[SearchReview] = None
    inventory: Optional[dict] = None


@dataclass
class SearchCategory:
    categoryIds: Optional[list[str]] = None


@dataclass
class SearchReview:
    count: Optional[int] = None
    averageRating: Optional[float] = None


@dataclass
class SearchResult:
    numFound: Optional[int] = None
    offset: Optional[int] = None
    nextCursorMark: Optional[str] = None
    results: Optional[list[SearchResultItem]] = None


# ---------------------------------------------------------------------------
# 其它响应
# ---------------------------------------------------------------------------

@dataclass
class BulkGetResult:
    result: Optional[list[Item]] = None


@dataclass
class InventoryRelatedVariant:
    restockOnCancel: Optional[bool] = None
    backOrderFlag: Optional[bool] = None
    backOrderDeliveryDateId: Optional[int] = None
    normalDeliveryDateId: Optional[int] = None


@dataclass
class InventoryRelatedFeatures:
    inventoryDisplay: Optional[InventoryDisplayEnum] = None
    lowStockThreshold: Optional[int] = None


@dataclass
class InventoryRelatedSettings:
    unlimitedInventoryFlag: Optional[bool] = None
    features: Optional[InventoryRelatedFeatures] = None
    variants: Optional[dict[str, InventoryRelatedVariant]] = None
