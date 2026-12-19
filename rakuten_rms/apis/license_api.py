"""ライセンス管理 API 客户端（LicenseManagementAPI）。"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from .._serialization import from_dict
from ..models.license import LicenseResult

BASE = "https://api.rms.rakuten.co.jp/es/1.0/license-management/license-key/expiry-date"


class LicenseManagementClient:
    def __init__(self, provider):
        self._transport = provider.get_json_transport()
        self._license_key = provider.license_key

    def get_expiry_date(self, license_key: Optional[str] = None) -> Optional[datetime]:
        key = license_key or self._license_key
        data = self._transport.get(BASE, params={"licenseKey": key})
        return from_dict(LicenseResult, data).expiryDate

    GetExpiryDate = get_expiry_date
