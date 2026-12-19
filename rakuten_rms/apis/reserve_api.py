"""予約・定期購入 API 客户端（ReserveAPI）。"""

from __future__ import annotations

from typing import Iterable

from .._serialization import from_dict, to_payload
from ..models.reserve import (
    InfoListRequest,
    InfoListResponse,
    ReserveKeyListModel,
    ReserveUpdateResponse,
)

BASE = "https://api.rms.rakuten.co.jp/es/1.0/reserve"


class ReserveAPIClient:
    def __init__(self, provider):
        self._transport = provider.get_json_transport()

    def get_reserve_info_list(self, request: InfoListRequest | dict) -> InfoListResponse:
        params = request.to_query_params() if isinstance(request, InfoListRequest) else dict(request)
        return from_dict(InfoListResponse, self._transport.get(f"{BASE}/reserveInfoList", params=params))

    def update_reserve_early_commit(
        self, reserve_key_list: Iterable[ReserveKeyListModel | dict]
    ) -> ReserveUpdateResponse:
        items = [x if isinstance(x, dict) else to_payload(x) for x in reserve_key_list]
        if not 1 <= len(items) <= 500:
            raise ValueError("reserveKeyList 数量必须在 1 到 500 之间")
        return from_dict(
            ReserveUpdateResponse,
            self._transport.post(f"{BASE}/earlyCommitReservations", json_body={"reserveKeyList": items}),
        )

    # ---- C# 原名别名 ----
    GetReserveInfoList = get_reserve_info_list
    UpdateReserveEarlyCommit = update_reserve_early_commit
