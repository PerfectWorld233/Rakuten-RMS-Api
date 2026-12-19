"""問い合わせ管理 API (InquiryManagementAPI) 模型。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Attachment:
    label: Optional[str] = None
    path: Optional[str] = None


@dataclass
class Reply:
    id: Optional[int] = None
    message: Optional[str] = None
    regDate: Optional[datetime] = None
    isRead: Optional[bool] = None
    isMessageDeleted: Optional[bool] = None
    attachments: Optional[list[Attachment]] = None


@dataclass
class Inquiry:
    inquiryNumber: Optional[str] = None
    shopId: Optional[int] = None
    userName: Optional[str] = None
    userMaskEmail: Optional[str] = None
    message: Optional[str] = None
    regDate: Optional[datetime] = None
    itemUrl: Optional[str] = None
    itemName: Optional[str] = None
    itemNumber: Optional[str] = None
    isCompleted: Optional[bool] = None
    completedDate: Optional[datetime] = None
    orderNumber: Optional[str] = None
    readByMerchant: Optional[bool] = None
    attachments: Optional[list[Attachment]] = None
    replies: Optional[list[Reply]] = None
    category: Optional[str] = None
    type: Optional[str] = None
    isMessageDeleted: Optional[bool] = None
    lastUpdateDate: Optional[datetime] = None


@dataclass
class CountResult:
    count: Optional[int] = None


@dataclass
class CountResponse:
    result: Optional[CountResult] = None


@dataclass
class GetInquiriesResponse:
    totalCount: Optional[int] = None
    totalPageCount: Optional[int] = None
    page: Optional[int] = None
    list: Optional[list[Inquiry]] = None


@dataclass
class GetInquiryResponse:
    result: Optional[Inquiry] = None


@dataclass
class ReplyResult:
    inquiryNumber: Optional[str] = None
    message: Optional[str] = None
    regDate: Optional[datetime] = None
    replyFrom: Optional[str] = None
    isRead: Optional[bool] = None
    attachments: Optional[list[Attachment]] = None


@dataclass
class ReplyResponse:
    result: Optional[ReplyResult] = None


@dataclass
class PostAttachmentResult:
    label: Optional[str] = None
    path: Optional[str] = None


@dataclass
class PostAttachmentResponse:
    result: Optional[PostAttachmentResult] = None


@dataclass
class MarkError:
    inquiryNumber: Optional[str] = None
    errorMessage: Optional[str] = None


@dataclass
class MarkInquiriesResult:
    ok: Optional[list[str]] = None
    error: Optional[list[MarkError]] = None


@dataclass
class MarkInquiriesResponse:
    result: Optional[MarkInquiriesResult] = None
