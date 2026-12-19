"""予約・定期購入 API (ReserveAPI) 模型。

对应 C# ReserveAPI/Models.cs。C# 中多数类是 InfoListResponse 的内部类，
这里拍平到模块级。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class InfoListRequest:
    dateType: Optional[int] = None  # 1:申込日 2:お届け予定日 3:注文確定日
    reserveType: Optional[list[int]] = None  # 1:定期 2:頒布会 3:予約
    keywordType: Optional[int] = None
    keyword: Optional[str] = None
    startDate: Optional[date] = None
    endDate: Optional[date] = None
    reserveStatusName: Optional[str] = None
    deviceCode: Optional[list[int]] = None
    settlementName: Optional[str] = None
    deliveryName: Optional[str] = None
    modifyFlag: Optional[int] = None
    limit: Optional[int] = None
    offset: Optional[int] = None

    def to_query_params(self) -> dict:
        """按 C# 行为：DateTime -> yyyy-MM-dd，其余 -> str，忽略空值。"""
        out: dict = {}
        for key in (
            "dateType", "reserveType", "keywordType", "keyword", "startDate", "endDate",
            "reserveStatusName", "deviceCode", "settlementName", "deliveryName",
            "modifyFlag", "limit", "offset",
        ):
            v = getattr(self, key, None)
            if v is None:
                continue
            if isinstance(v, (datetime, date)):
                out[key] = v.strftime("%Y-%m-%d")
            elif isinstance(v, list):
                out[key] = ",".join(str(x) for x in v)
            else:
                out[key] = str(v)
        return out


@dataclass
class ReserveItem:
    itemId: Optional[int] = None
    itemName: Optional[str] = None
    itemNumber: Optional[str] = None
    url: Optional[str] = None
    price: Optional[int] = None
    firstPrice: Optional[int] = None
    lastPrice: Optional[int] = None
    units: Optional[int] = None
    includePostageFlag: Optional[int] = None
    includeTaxFlag: Optional[int] = None
    taxRate: Optional[float] = None
    includeCodFeeFlag: Optional[int] = None
    selectedChoice: Optional[str] = None
    pointRate: Optional[float] = None
    pointType: Optional[int] = None
    inventoryType: Optional[int] = None
    singleItemShippingFlag: Optional[int] = None
    variantId: Optional[str] = None
    merchantDefinedSkuId: Optional[str] = None
    skuInfo: Optional[str] = None


@dataclass
class ReserveOrderer:
    differentSenderAddressFlag: Optional[int] = None
    zipCode1: Optional[str] = None
    zipCode2: Optional[str] = None
    prefecture: Optional[str] = None
    city: Optional[str] = None
    subAddress: Optional[str] = None
    familyName: Optional[str] = None
    firstName: Optional[str] = None
    familyNameKana: Optional[str] = None
    firstNameKana: Optional[str] = None
    phoneNumber1: Optional[str] = None
    phoneNumber2: Optional[str] = None
    phoneNumber3: Optional[str] = None
    emailAddress: Optional[str] = None
    sex: Optional[str] = None
    birthday: Optional[str] = None
    deliveryName: Optional[str] = None
    comment: Optional[str] = None


@dataclass
class ReserveSender:
    familyName: Optional[str] = None
    firstName: Optional[str] = None
    familyNameKana: Optional[str] = None
    firstNameKana: Optional[str] = None
    zipCode1: Optional[str] = None
    zipCode2: Optional[str] = None
    prefecture: Optional[str] = None
    city: Optional[str] = None
    subAddress: Optional[str] = None
    phoneNumber1: Optional[str] = None
    phoneNumber2: Optional[str] = None
    phoneNumber3: Optional[str] = None
    shippingNumber: Optional[str] = None
    isolatedIslandFlag: Optional[int] = None


@dataclass
class ReserveSettlement:
    settlementName: Optional[str] = None
    cardName: Optional[str] = None
    cardOwner: Optional[str] = None
    cardInstallmentType: Optional[str] = None
    cardInstallmentDesc: Optional[str] = None


@dataclass
class ReserveAmount:
    taxAmount: Optional[int] = None
    postageAmount: Optional[int] = None
    codFeeAmount: Optional[int] = None


@dataclass
class ReserveDetails:
    detailId: Optional[int] = None
    shippingDate: Optional[date] = None
    commitDate: Optional[date] = None
    releaseDate: Optional[date] = None
    itemDetailName: Optional[str] = None
    shippingStatus: Optional[int] = None
    earlyFlag: Optional[int] = None
    totalAmount: Optional[int] = None
    reserveSettlement: Optional[ReserveSettlement] = None
    reserveAmount: Optional[ReserveAmount] = None


@dataclass
class ReserveModel:
    shopId: Optional[int] = None
    reserveNumber: Optional[str] = None
    reserveStatus: Optional[int] = None
    reserveStatusName: Optional[str] = None
    reserveType: Optional[int] = None
    shippingCycle: Optional[str] = None
    rakutenMemberFlag: Optional[int] = None
    reserveDatetime: Optional[datetime] = None
    memo: Optional[str] = None
    carrierCode: Optional[int] = None
    emailCarrierCode: Optional[int] = None
    reserveItem: Optional[ReserveItem] = None
    reserveOrderer: Optional[ReserveOrderer] = None
    reserveSender: Optional[ReserveSender] = None
    # C# 字段名拼写为 reserveDatails（原文如此）
    reserveDatails: Optional[list[ReserveDetails]] = None
    # 兼容正确拼写
    reserveDetails: Optional[list[ReserveDetails]] = None


@dataclass
class InfoListResponse:
    resultCodeInt: Optional[int] = None
    resultCode: Optional[str] = None
    resultMessage: Optional[str] = None
    responseDatetime: Optional[datetime] = None
    totalCount: Optional[int] = None
    resultCount: Optional[int] = None
    limit: Optional[int] = None
    offset: Optional[int] = None
    publicReserveModelList: Optional[list[ReserveModel]] = None


@dataclass
class ReserveKeyListModel:
    reserveNumber: Optional[str] = None
    detailId: Optional[int] = None


@dataclass
class UpdateUnitResponseModel:
    reserveNumber: Optional[str] = None
    detailId: Optional[int] = None
    resultCode: Optional[str] = None
    resultMessage: Optional[str] = None


@dataclass
class ReserveUpdateResponse:
    date: Optional[datetime] = None
    summaryResultMessage: Optional[str] = None
    updateResultList: Optional[list[UpdateUnitResponseModel]] = None
