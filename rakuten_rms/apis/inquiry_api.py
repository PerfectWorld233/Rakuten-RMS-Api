"""問い合わせ管理 API 客户端（InquiryManagementAPI）。"""

from __future__ import annotations

from datetime import datetime
from typing import Iterable, Optional

from .._serialization import from_dict, to_payload
from ..models.inquiry import (
    Attachment,
    CountResponse,
    GetInquiriesResponse,
    GetInquiryResponse,
    Inquiry,
    MarkInquiriesResponse,
    PostAttachmentResponse,
    ReplyResult,
    ReplyResponse,
)

BASE = "https://api.rms.rakuten.co.jp/es/1.0/inquirymng-api"


class InquiryManagementClient:
    def __init__(self, provider):
        self._transport = provider.get_json_transport()

    @staticmethod
    def _fmt_dt(dt: datetime) -> str:
        return dt.strftime("%Y-%m-%dT%H:%M:%S")

    def get_count(
        self, from_date: datetime, to_date: datetime, no_merchant_reply: Optional[bool] = None
    ) -> int:
        params = {"fromDate": self._fmt_dt(from_date), "toDate": self._fmt_dt(to_date)}
        if no_merchant_reply is not None:
            params["noMerchantReply"] = str(no_merchant_reply).lower()
        return from_dict(CountResponse, self._transport.get(f"{BASE}/inquiries/count", params=params)).result.count

    def get_inquiries(
        self,
        from_date: datetime,
        to_date: datetime,
        limit: Optional[int] = None,
        page: Optional[int] = None,
        no_merchant_reply: Optional[bool] = None,
    ) -> GetInquiriesResponse:
        params = {"fromDate": self._fmt_dt(from_date), "toDate": self._fmt_dt(to_date)}
        if limit is not None:
            params["limit"] = limit
        if page is not None:
            params["page"] = page
        if no_merchant_reply is not None:
            params["noMerchantReply"] = str(no_merchant_reply).lower()
        return from_dict(GetInquiriesResponse, self._transport.get(f"{BASE}/inquiries", params=params))

    def get_inquiry(self, inquiry_number: str) -> Inquiry:
        return from_dict(GetInquiryResponse, self._transport.get(f"{BASE}/inquiry/{inquiry_number}")).result

    def reply(
        self,
        inquiry_number: str,
        shop_id: str,
        message: str,
        attachments: Optional[Iterable[Attachment | dict]] = None,
    ) -> ReplyResult:
        items = [a if isinstance(a, dict) else to_payload(a) for a in attachments] if attachments else None
        body = {"inquiryNumber": inquiry_number, "shopId": shop_id, "message": message, "attachments": items}
        body = {k: v for k, v in body.items() if v is not None}
        return from_dict(ReplyResponse, self._transport.post(f"{BASE}/inquiry/reply", json_body=body)).result

    def post_attachment(self, file_bytes: bytes, content_type: str = "application/octet-stream"):
        """上传附件，返回 PostAttachmentResult（含 label / path）。"""
        data = self._transport.request(
            "POST",
            f"{BASE}/attachment",
            files={"file": ("file", file_bytes, content_type)},
        )
        return from_dict(PostAttachmentResponse, data).result

    def get_attachment(self, path: str, label: str) -> bytes:
        """下载附件，返回二进制。"""
        return self._transport.request(
            "GET",
            f"{BASE}/attachment",
            params={"path": path, "label": label},
            expect="bytes",
        )

    def mark_inquiries_as_read(self, inquiry_numbers: Iterable[str]) -> MarkInquiriesResponse:
        return self._mark("read", inquiry_numbers)

    def mark_inquiries_as_complete(self, inquiry_numbers: Iterable[str]) -> MarkInquiriesResponse:
        return self._mark("complete", inquiry_numbers)

    def mark_inquiries_as_incomplete(self, inquiry_numbers: Iterable[str]) -> MarkInquiriesResponse:
        return self._mark("incomplete", inquiry_numbers)

    def _mark(self, action: str, inquiry_numbers: Iterable[str]) -> MarkInquiriesResponse:
        return from_dict(
            MarkInquiriesResponse,
            self._transport.request(
                "PATCH", f"{BASE}/inquiries/{action}", json_body={"inquiryNumbers": list(inquiry_numbers)}
            ),
        )

    # ---- C# 原名别名 ----
    GetCount = get_count
    GetInquiries = get_inquiries
    GetInquiry = get_inquiry
    Reply = reply
    PostAttachment = post_attachment
    GetAttachment = get_attachment
    MarkInquiriesAsRead = mark_inquiries_as_read
    MarkInquiriesAsComplete = mark_inquiries_as_complete
    MarkInquiriesAsIncomplete = mark_inquiries_as_incomplete
