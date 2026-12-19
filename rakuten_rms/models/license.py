"""许可管理 API (LicenseManagementAPI) 模型。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class LicenseResult:
    expiryDate: Optional[datetime] = None
