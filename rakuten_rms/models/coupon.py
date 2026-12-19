"""クーポン API (CouponAPI) 模型（XML）。

对应 C# CouponAPI/Models.cs + ThanksCouponToIssue.cs。
XML 系 API 的响应用 from_xml 解析，字段 tag 与属性名一致（首小写）。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from ..xml_codec import XmlNode


@dataclass
class Error:
    code: Optional[str] = None
    message: Optional[str] = None


@dataclass
class IssuedCoupon:
    couponCode: Optional[str] = None
    pcGetUrl: Optional[str] = None


@dataclass
class CouponItem:
    itemUrl: Optional[str] = None


@dataclass
class OtherCondition:
    conditionTypeCode: Optional[str] = None
    startValue: Optional[str] = None


@dataclass
class OtherConditions:
    otherCondition: Optional[OtherCondition] = None


@dataclass
class CouponToIssue:
    couponName: Optional[str] = None
    couponCaption: Optional[str] = None
    couponStartDate: Optional[datetime] = None
    couponEndDate: Optional[datetime] = None
    couponImage: Optional[str] = None
    issueCount: Optional[int] = None
    itemType: Optional[int] = None
    discountType: Optional[int] = None
    discountFactor: Optional[int] = None
    memberAvailMaxCount: Optional[int] = None
    multiRankCond: Optional[list[int]] = field(
        default=None, metadata={"array": "multiRankCond", "item": "rankCond"}
    )
    combineFlag: Optional[int] = None
    displayFlag: Optional[int] = None
    items: Optional[list[CouponItem]] = field(
        default=None, metadata={"array": "items", "item": "item"}
    )
    otherConditions: Optional[OtherConditions] = None


@dataclass
class Coupon(CouponToIssue):
    couponCode: Optional[str] = None


@dataclass
class CouponToDelete:
    couponCode: Optional[str] = None


@dataclass
class SearchCondition:
    couponName: Optional[str] = None
    couponCode: Optional[str] = None
    itemUrl: Optional[str] = None
    couponStartDate: Optional[datetime] = None
    couponEndDate: Optional[datetime] = None
    hits: Optional[int] = None
    page: Optional[int] = None

    def to_query_params(self) -> dict:
        out: dict = {}
        for k in (
            "couponName", "couponCode", "itemUrl", "couponStartDate", "couponEndDate",
            "hits", "page",
        ):
            v = getattr(self, k, None)
            if v is None:
                continue
            if isinstance(v, datetime):
                out[k] = v.strftime("%Y-%m-%dT%H:%M:%S")
            else:
                out[k] = str(v)
        return out


@dataclass
class ThanksOtherCondition:
    conditionTypeCode: Optional[str] = None
    startValue: Optional[str] = None


@dataclass
class ThanksAutoGetCondition:
    getCondCd: Optional[str] = None
    startValue: Optional[str] = None
    endValue: Optional[str] = None
    compOperatorCd: Optional[int] = None


@dataclass
class ThanksCouponToIssue:
    couponImage: Optional[str] = None
    couponName: Optional[str] = None
    couponCaption: Optional[str] = None
    discountType: Optional[int] = None
    discountFactor: Optional[int] = None
    couponUnavailableTerm: Optional[int] = None
    couponTerm: Optional[int] = None
    memberAvailMaxCount: Optional[int] = None
    combineFlag: Optional[int] = None
    thanksOtherConditions: Optional[list[ThanksOtherCondition]] = field(
        default=None, metadata={"array": "thanksOtherConditions", "item": "thanksOtherCondition"}
    )
    thanksAutoGetConditions: Optional[list[ThanksAutoGetCondition]] = field(
        default=None, metadata={"array": "thanksAutoGetConditions", "item": "thanksAutoGetCondition"}
    )


@dataclass
class ThanksCoupon(ThanksCouponToIssue):
    thanksCouponId: Optional[int] = None
    shopId: Optional[str] = None
    shopName: Optional[str] = None
    shopUrl: Optional[str] = None


@dataclass
class ThanksCouponId:
    thanksCouponId: Optional[int] = None


@dataclass
class SearchThanksCouponCondition:
    issueStats: Optional[int] = None
    grantStartDate: Optional[datetime] = None
    grantEndDate: Optional[datetime] = None
    regDate: Optional[datetime] = None
    hits: Optional[int] = None
    page: Optional[int] = None

    def to_query_params(self) -> dict:
        out: dict = {}
        for k in (
            "issueStats", "grantStartDate", "grantEndDate", "regDate", "hits", "page",
        ):
            v = getattr(self, k, None)
            if v is None:
                continue
            if isinstance(v, datetime):
                out[k] = v.strftime("%Y-%m-%dT%H:%M:%S")
            else:
                out[k] = str(v)
        return out
