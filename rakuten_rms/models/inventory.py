"""库存 API (InventoryAPI20 / InventoryAPI21) 模型。

对应 C#: namespace Rakuten.RMS.Api.InventoryAPI20.Models。
InventoryAPI21 与 2.0 共享模型，仅端点版本与新增字段不同。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional

from .common import ResultBase


class UpsertMode(str, Enum):
    ABSOLUTE = "ABSOLUTE"
    RELATIVE = "RELATIVE"


@dataclass
class OperationLeadTime:
    normalDeliveryTimeId: Optional[int] = None
    backOrderDeliveryTimeId: Optional[int] = None


@dataclass
class InventorySku:
    manageNumber: Optional[str] = None
    variantId: Optional[str] = None


@dataclass
class InventoryStatusResult(InventorySku):
    quantity: Optional[int] = None
    created: Optional[datetime] = None
    updated: Optional[datetime] = None
    # V2.1 字段
    operationLeadTime: Optional[OperationLeadTime] = None
    shipFromIds: Optional[list[int]] = None


@dataclass
class InventorySkuUpsert(InventorySku):
    mode: Optional[UpsertMode] = None
    quantity: Optional[int] = None
    # V2.1 字段
    operationLeadTime: Optional[OperationLeadTime] = None
    shipFromIds: Optional[list[int]] = None


@dataclass
class BulkGetResult(ResultBase):
    inventories: Optional[list[InventoryStatusResult]] = None
