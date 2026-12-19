"""CategoryAPI (1.0) 模型（XML）。对应 C# CategoryAPI/CategoryAPI.cs 内联类。"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from ..xml_codec import XmlNode


@dataclass
class CategorySet:
    categorySetManageNumber: Optional[str] = None
    categorySetId: Optional[int] = None
    categorySetName: Optional[str] = None
    categorySetStatus: Optional[int] = None
    categorySetOrder: Optional[int] = None


@dataclass
class CategorysetsGetResult:
    code: Optional[str] = None
    shipId: Optional[str] = None
    categorySetList: Optional[list[CategorySet]] = field(
        default=None, metadata={"array": "categorySetList", "item": "categorySet"}
    )


@dataclass
class GetCategorySetsResult:
    status: Optional[XmlNode] = None
    result: Optional[CategorysetsGetResult] = field(
        default=None, metadata={"tag": "categorysetsGetResult"}
    )
