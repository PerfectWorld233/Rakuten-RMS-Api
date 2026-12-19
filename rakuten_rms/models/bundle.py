"""组合商品 API (ItemBundleAPI / BTO) 模型。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class BundleListRequest:
    bundleState: Optional[str] = None  # ACTIVE / INACTIVE
    pageSize: Optional[int] = None
    pageNumber: Optional[int] = None
    itemManageNumber: Optional[str] = None
    type: Optional[str] = None  # parent / child
    bundleName: Optional[str] = None


@dataclass
class BundleItemToCreate:
    itemManageNumber: Optional[str] = None
    mandatory: Optional[bool] = None
    sequence: Optional[int] = None


@dataclass
class BundleToCreate:
    parentItemManageNumber: Optional[str] = None
    bundleManageNumber: Optional[str] = None
    bundleState: Optional[str] = None
    bundleItems: Optional[list[BundleItemToCreate]] = None
    bundleName: Optional[str] = None
    bundleDescription: Optional[str] = None


@dataclass
class BundleItem:
    itemManageNumber: Optional[str] = None
    isDeletedItem: Optional[bool] = None
    mandatory: Optional[bool] = None
    sequence: Optional[int] = None


@dataclass
class Bundle:
    bundleManageNumber: Optional[str] = None
    bundleName: Optional[str] = None
    bundleDescription: Optional[str] = None
    bundleState: Optional[str] = None
    parentItemManageNumber: Optional[str] = None
    bundleItems: Optional[list[BundleItem]] = None
    createdDate: Optional[datetime] = None
    updatedDate: Optional[datetime] = None


@dataclass
class BundleListResponse:
    numberOfBundles: Optional[int] = None
    bundles: Optional[list[Bundle]] = None
