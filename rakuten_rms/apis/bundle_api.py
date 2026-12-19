"""組み合わせ商品 API 客户端（ItemBundleAPI / BTO）。"""

from __future__ import annotations

from .._serialization import from_dict, to_payload
from ..exceptions import ErrorResponseException
from ..models.bundle import Bundle, BundleListRequest, BundleListResponse, BundleToCreate
from ..models.common import ResultBase

BASE = "https://api.rms.rakuten.co.jp/es/1.0/bto"


class ItemBundleClient:
    def __init__(self, provider):
        self._transport = provider.get_json_transport()

    def create(self, bundle: BundleToCreate | dict) -> Bundle:
        body = bundle if isinstance(bundle, dict) else to_payload(bundle)
        return from_dict(Bundle, self._transport.post(f"{BASE}/bundle", json_body=body))

    def delete(self, bundle_manage_number: str) -> None:
        data = self._transport.delete(f"{BASE}/bundle/{bundle_manage_number}")
        result = from_dict(ResultBase, data)
        if result is not None and result.errors:
            raise ErrorResponseException(error=to_payload(result))

    def get_bundle(self, bundle_manage_number: str) -> Bundle:
        return from_dict(Bundle, self._transport.get(f"{BASE}/bundle/{bundle_manage_number}"))

    def get_bundle_list(self, request: BundleListRequest | dict) -> BundleListResponse:
        params = (
            {k: v for k, v in request.items() if v is not None}
            if isinstance(request, dict)
            else {k: v for k, v in to_payload(request).items()}
        )
        return from_dict(BundleListResponse, self._transport.get(f"{BASE}/bundles", params=params))

    def update(self, bundle_manage_number: str, bundle: BundleToCreate | dict) -> Bundle:
        body = bundle if isinstance(bundle, dict) else to_payload(bundle)
        return from_dict(
            Bundle, self._transport.put(f"{BASE}/bundle/{bundle_manage_number}", json_body=body)
        )

    # ---- C# 原名别名 ----
    Create = create
    Delete = delete
    GetBundle = get_bundle
    GetBundleList = get_bundle_list
    Update = update
