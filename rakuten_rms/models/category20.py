"""カテゴリ API 2.0 (CategoryAPI20) 模型。

对应 C# CategoryAPI20/Models.cs + ItemMappingModel.cs。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

from .common import ResultBase
from .item import ProductDescription, Image


class CategorySetField(str, Enum):
    TITLE = "TITLE"
    CATEGORY_SET_FEATURES = "CATEGORY_SET_FEATURES"
    CREATED = "CREATED"
    UPDATED = "UPDATED"


class CategoryField(str, Enum):
    CATEGORY_SET_ID = "CATEGORY_SET_ID"
    TITLE = "TITLE"
    CATEGORY_FEATURES = "CATEGORY_FEATURES"
    DESCRIPTION = "DESCRIPTION"
    ADDITIONALDESCRIPTION = "ADDITIONALDESCRIPTION"
    IMAGES = "IMAGES"
    LAYOUT = "LAYOUT"
    CREATED = "CREATED"
    UPDATED = "UPDATED"


class CategoryPageViewMode(str, Enum):
    LIST = "LIST"
    GALLERY = "GALLERY"
    PLURAL = "PLURAL"


@dataclass
class CategoryFeatures:
    display: Optional[bool] = None
    categoryPageViewMode: Optional[CategoryPageViewMode] = None


@dataclass
class Layout:
    navigationId: Optional[int] = None
    layoutCategorySequenceId: Optional[int] = None
    smallDescriptionId: Optional[int] = None
    showcaseId: Optional[int] = None
    largeDescriptionId: Optional[int] = None


@dataclass
class CategorySetFeatures:
    display: Optional[bool] = None


@dataclass
class CategorySet:
    categorySetId: Optional[str] = None
    title: Optional[str] = None
    categorySetFeatures: Optional[CategorySetFeatures] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None


@dataclass
class CategoryDescription(ProductDescription):
    pass


@dataclass
class CategoryImage(Image):
    pass


@dataclass
class NewCategory:
    categorySetId: Optional[str] = None
    title: Optional[str] = None
    categoryFeatures: Optional[CategoryFeatures] = None
    description: Optional[CategoryDescription] = None
    additionalDescription: Optional[str] = None
    images: Optional[list[CategoryImage]] = None
    layout: Optional[Layout] = None


@dataclass
class CategoryInBreadcrumbs(NewCategory):
    categoryId: Optional[str] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None


@dataclass
class Category(NewCategory):
    categoryId: Optional[str] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None


@dataclass
class CategoryWithBreadcrumbs(Category):
    breadcrumbList: Optional[list[CategoryInBreadcrumbs]] = None


@dataclass
class CategoryWithChildren:
    category: Optional[Category] = None
    children: Optional[list[CategoryWithChildren]] = None


@dataclass
class CategoryIdWithChildren:
    categoryId: Optional[str] = None
    children: Optional[list[CategoryIdWithChildren]] = None


@dataclass
class InsertCategoryResult:
    categoryId: Optional[str] = None


@dataclass
class CategoryTreeResult:
    categorySet: Optional[CategorySet] = None
    categorySetId: Optional[str] = None
    rootNode: Optional[dict] = None  # {"children": [CategoryWithChildren...]}
    created: Optional[datetime] = None
    updated: Optional[datetime] = None


@dataclass
class CategorySetKeyListResult(ResultBase):
    categorySetKeyList: Optional[list[str]] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None


@dataclass
class CategorySetFieldsResult(ResultBase):
    categorySetList: Optional[list[CategorySet]] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None


@dataclass
class GetItemMappingResponse:
    categoryIds: Optional[list[str]] = None
    mainPluralCategoryId: Optional[str] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None


@dataclass
class CategoryWithBreadcrumsForMapping(Category):
    categorySet: Optional[CategorySet] = None
    breadcrumbList: Optional[list[Category]] = None


@dataclass
class GetItemMappingWithBreadcrumbResponse:
    manageNumber: Optional[str] = None
    categories: Optional[list[CategoryWithBreadcrumsForMapping]] = None
    mainPluralCategoryId: Optional[str] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None
