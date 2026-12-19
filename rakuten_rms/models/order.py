"""楽天ペイ受注API（RakutenPayOrderAPI）的数据模型。

对应 C# 原库 RakutenPayOrderAPI 目录：Models.cs / OrderModel.cs / CommonErrorResponse.cs。
字段与 JSON 键名一一对应（保留 camelCase / PascalCase 原样，与 RMS API 一致）。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any, Optional

# C# DateTimeFormatConverter 常用格式
FMT_JST = "%Y-%m-%dT%H:%M:%S+0900"
FMT_DATE = "%Y-%m-%d"


# ---------------------------------------------------------------------------
# 通用消息 / 错误
# ---------------------------------------------------------------------------

@dataclass
class MessageModel:
    messageType: Optional[str] = None  # INFO / ERROR / WARNING
    messageCode: Optional[str] = None
    message: Optional[str] = None

    def is_error(self) -> bool:
        return self.messageType == "ERROR"


@dataclass
class OrderMessageModel(MessageModel):
    orderNumber: Optional[str] = None


@dataclass
class OrderShippingMessageModel(MessageModel):
    dataNumber: Optional[int] = None
    shippingDetailId: Optional[int] = None


@dataclass
class CommonErrorResponseResult:
    errorCode: Optional[str] = None
    message: Optional[str] = None


@dataclass
class CommonErrorResponse:
    Results: Optional[CommonErrorResponseResult] = None


# ---------------------------------------------------------------------------
# SearchOrder
# ---------------------------------------------------------------------------

@dataclass
class SortModel:
    sortColumn: int = 1
    sortDirection: int = 2


@dataclass
class PaginationRequestModel:
    requestRecordsAmount: int = 100
    requestPage: int = 1
    SortModelList: Optional[list[SortModel]] = None


@dataclass
class SearchOrderItemRequest:
    orderProgressList: Optional[list[int]] = None
    subStatusIdList: Optional[list[int]] = None
    dateType: Optional[int] = None
    startDatetime: Optional[datetime] = field(default=None, metadata={"date_format": FMT_JST})
    endDatetime: Optional[datetime] = field(default=None, metadata={"date_format": FMT_JST})
    orderTypeList: Optional[list[int]] = None
    searchKeywordType: Optional[int] = None
    searchKeyword: Optional[str] = None
    PaginationRequestModel: Optional[PaginationRequestModel] = None


@dataclass
class SearchOrderRequest(SearchOrderItemRequest):
    settlementMethod: Optional[int] = None
    deliveryName: Optional[str] = None
    shippingNumberBlankFlag: Optional[int] = None
    mailSendType: Optional[int] = None
    ordererMailAddress: Optional[str] = None
    phoneNumberType: Optional[int] = None
    phoneNumber: Optional[str] = None
    reserveNumber: Optional[str] = None
    purchaseSiteType: Optional[int] = None
    asurakuFlag: Optional[int] = None
    couponUseFlag: Optional[int] = None
    drugFlag: Optional[int] = None
    overseasFlag: Optional[int] = None


@dataclass
class PaginationResponseModel:
    totalRecordsAmount: Optional[int] = None
    totalPages: Optional[int] = None
    requestPage: Optional[int] = None


@dataclass
class SearchOrderResponse:
    MessageModelList: Optional[list[MessageModel]] = None
    orderNumberList: Optional[list[str]] = None
    PaginationResponseModel: Optional[PaginationResponseModel] = None

    def has_error(self) -> bool:
        return bool(self.MessageModelList and any(m.is_error() for m in self.MessageModelList))


# ---------------------------------------------------------------------------
# GetOrder 响应
# ---------------------------------------------------------------------------

@dataclass
class GetOrderResponse:
    MessageModelList: Optional[list[OrderMessageModel]] = None
    OrderModelList: Optional[list[OrderModel]] = None

    def has_error(self) -> bool:
        return bool(self.MessageModelList and any(m.is_error() for m in self.MessageModelList))


@dataclass
class OrderMessageResponse:
    MessageModelList: Optional[list[OrderMessageModel]] = None

    def has_error(self) -> bool:
        return bool(self.MessageModelList and any(m.is_error() for m in self.MessageModelList))


# ---------------------------------------------------------------------------
# 订单详情（OrderModel 及其子模型）
# ---------------------------------------------------------------------------

@dataclass
class OrdererModel:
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
    birthYear: Optional[int] = None
    birthMonth: Optional[int] = None
    birthDay: Optional[int] = None


@dataclass
class SettlementModel:
    settlementMethod: Optional[str] = None
    rpaySettlementFlag: Optional[int] = None
    cardName: Optional[str] = None
    cardNumber: Optional[str] = None
    cardOwner: Optional[str] = None
    cardYm: Optional[str] = None
    cardPayType: Optional[int] = None
    cardInstallmentDesc: Optional[str] = None


@dataclass
class DeliveryModel:
    deliveryName: Optional[str] = None
    deliveryClass: Optional[int] = None


@dataclass
class PointModel:
    usedPoint: Optional[int] = None


@dataclass
class WrappingModel:
    title: Optional[int] = None
    name: Optional[str] = None
    price: Optional[int] = None
    includeTaxFlag: Optional[int] = None
    deleteWrappingFlag: Optional[int] = None


@dataclass
class SkuModel:
    variantId: Optional[str] = None
    merchantDefinedSkuId: Optional[str] = None
    skuInfo: Optional[str] = None


@dataclass
class SenderModelToUpdate:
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


@dataclass
class SenderModel(SenderModelToUpdate):
    isolatedIslandFlag: Optional[int] = None


@dataclass
class ItemModelToUpdate:
    itemDetailId: Optional[int] = None
    itemName: Optional[str] = None
    itemNumber: Optional[str] = None
    price: Optional[int] = None
    taxRate: Optional[float] = None
    units: Optional[int] = None
    includePostageFlag: Optional[int] = None
    includeTaxFlag: Optional[int] = None
    includeCashOnDeliveryPostageFlag: Optional[int] = None
    selectedChoice: Optional[str] = None
    restoreInventoryFlag: Optional[int] = None
    deleteItemFlag: Optional[int] = None
    SkuModelList: Optional[list[SkuModel]] = None


@dataclass
class ItemModel(ItemModelToUpdate):
    itemId: Optional[int] = None
    manageNumber: Optional[str] = None
    pointRate: Optional[int] = None
    pointType: Optional[int] = None
    inventoryType: Optional[int] = None
    delvdateInfo: Optional[str] = None
    dealFlag: Optional[int] = None
    drugFlag: Optional[int] = None
    priceTaxIncl: Optional[int] = None
    isSingleItemShipping: Optional[int] = None


@dataclass
class ShippingModel:
    shippingDetailId: Optional[int] = None
    shippingNumber: Optional[str] = None
    deliveryCompany: Optional[str] = None
    deliveryCompanyName: Optional[str] = None
    shippingDate: Optional[datetime] = None


@dataclass
class DeliveryCVSModel:
    cvsCode: Optional[int] = None
    storeGenreCode: Optional[str] = None
    storeCode: Optional[str] = None
    storeName: Optional[str] = None
    storeZip: Optional[str] = None
    storePrefecture: Optional[str] = None
    storeAddress: Optional[str] = None
    areaCode: Optional[str] = None
    depo: Optional[str] = None
    openTime: Optional[str] = None
    closeTime: Optional[str] = None
    cvsRemarks: Optional[str] = None


@dataclass
class PackageModel:
    basketId: Optional[int] = None
    postagePrice: Optional[int] = None
    deliveryPrice: Optional[int] = None
    goodsTax: Optional[int] = None
    goodsPrice: Optional[int] = None
    totalPrice: Optional[int] = None
    noshi: Optional[str] = None
    packageDeleteFlag: Optional[int] = None
    SenderModel: Optional[SenderModel] = None
    ItemModelList: Optional[list[ItemModel]] = None
    ShippingModelList: Optional[list[ShippingModel]] = None
    DeliveryCvsModel: Optional[DeliveryCVSModel] = None
    defaultDeliveryCompanyCode: Optional[str] = None


@dataclass
class CouponModelBase:
    couponCode: Optional[str] = None
    itemId: Optional[int] = None
    couponPrice: Optional[int] = None
    couponUnit: Optional[int] = None


@dataclass
class CouponModel(CouponModelBase):
    couponName: Optional[str] = None
    couponSummary: Optional[str] = None
    couponCapital: Optional[str] = None
    expiryDate: Optional[datetime] = None
    couponTotalPrice: Optional[int] = None
    itemDetailId: Optional[int] = None


@dataclass
class ChangeReasonModel:
    changeId: Optional[int] = None
    changeType: Optional[int] = None
    changeTypeDetail: Optional[int] = None
    changeReason: Optional[int] = None
    changeReasonDetail: Optional[int] = None
    changeApplyDatetime: Optional[datetime] = None
    changeFixDatetime: Optional[datetime] = None
    changeCmplDatetime: Optional[datetime] = None


@dataclass
class OrderModel:
    orderNumber: Optional[str] = None
    orderProgress: Optional[int] = None
    orderFixDatetime: Optional[datetime] = None
    shippingInstDatetime: Optional[datetime] = None
    shippingCmplRptDatetime: Optional[datetime] = None
    shopOrderCfmDatetime: Optional[datetime] = None
    orderDatetime: Optional[datetime] = None
    cancelDueDate: Optional[datetime] = None
    deliveryDate: Optional[datetime] = None
    shippingTerm: Optional[int] = None
    remarks: Optional[str] = None
    giftCheckFlag: Optional[int] = None
    severalSenderFlag: Optional[int] = None
    equalSenderFlag: Optional[int] = None
    isolatedIslandFlag: Optional[int] = None
    rakutenMemberFlag: Optional[int] = None
    carrierCode: Optional[int] = None
    emailCarrierCode: Optional[int] = None
    orderType: Optional[int] = None
    reserveNumber: Optional[str] = None
    reserveDeliveryCount: Optional[int] = None
    cautionDisplayType: Optional[int] = None
    rakutenConfirmFlag: Optional[int] = None
    subStatusId: Optional[int] = None
    subStatusName: Optional[str] = None
    goodsPrice: Optional[int] = None
    goodsTax: Optional[int] = None
    postagePrice: Optional[int] = None
    deliveryPrice: Optional[int] = None
    paymentCharge: Optional[int] = None
    totalPrice: Optional[int] = None
    requestPrice: Optional[int] = None
    couponAllTotalPrice: Optional[int] = None
    couponShopPrice: Optional[int] = None
    couponOtherPrice: Optional[int] = None
    additionalFeeOccurAmountToUser: Optional[int] = None
    additionalFeeOccurAmountToShop: Optional[int] = None
    asurakuFlag: Optional[int] = None
    drugFlag: Optional[int] = None
    dealFlag: Optional[int] = None
    membershipType: Optional[int] = None
    memo: Optional[str] = None
    operator: Optional[str] = None  # JsonProperty("operator")
    mailPlugSentence: Optional[str] = None
    modifyFlag: Optional[int] = None
    isTaxRecalc: Optional[int] = None
    receiptIssueCount: Optional[int] = None
    receiptIssueHistoryList: Optional[list[datetime]] = None
    OrdererModel: Optional[OrdererModel] = None
    SettlementModel: Optional[SettlementModel] = None
    DeliveryModel: Optional[DeliveryModel] = None
    PointModel: Optional[PointModel] = None
    WrappingModel1: Optional[WrappingModel] = None
    WrappingModel2: Optional[WrappingModel] = None
    PackageModelList: Optional[list[PackageModel]] = None
    CouponModelList: Optional[list[CouponModel]] = None
    ChangeReasonModelList: Optional[list[ChangeReasonModel]] = None


# ---------------------------------------------------------------------------
# 更新系请求 / 响应
# ---------------------------------------------------------------------------

@dataclass
class BasketidModel:
    """UpdateOrderShipping 用。"""

    basketId: Optional[int] = None
    ShippingModelList: Optional[list[ShippingModelForUpdate]] = None


@dataclass
class ShippingModelForUpdate:
    shippingDetailId: Optional[int] = None
    shippingNumber: Optional[str] = None
    deliveryCompany: Optional[str] = None
    shippingDate: Optional[date] = field(default=None, metadata={"date_format": FMT_DATE})
    shippingDeleteFlag: Optional[int] = None


@dataclass
class UpdateOrderShippingResponse:
    MessageModelList: Optional[list[OrderShippingMessageModel]] = None


@dataclass
class UpdateOrderMemoRequest:
    orderNumber: Optional[str] = None
    subStatusId: Optional[int] = None
    deliveryClass: Optional[int] = None
    deliveryDate: Optional[date] = field(default=None, metadata={"date_format": FMT_DATE})
    shippingTerm: Optional[int] = None
    memo: Optional[str] = None
    operator: Optional[str] = field(default=None, metadata={"alias": "operator"})
    mailPlugSentence: Optional[str] = None


@dataclass
class UpdateOrderMemoMessage:
    messageType: Optional[str] = None
    messageCode: Optional[str] = None
    message: Optional[str] = None
    orderNumber: Optional[str] = None


@dataclass
class UpdateOrderMemoResponse:
    MessageModelList: Optional[list[UpdateOrderMemoMessage]] = None


@dataclass
class UpdateOrderRemarksRequest:
    orderNumber: Optional[str] = None
    giftCheck: Optional[int] = None
    remarks: Optional[str] = None


@dataclass
class UpdateOrderRemarksMessage:
    messageType: Optional[str] = None
    messageCode: Optional[str] = None
    message: Optional[str] = None
    orderNumber: Optional[str] = None


@dataclass
class UpdateOrderRemarksResponse:
    MessageModelList: Optional[list[UpdateOrderRemarksMessage]] = None


@dataclass
class PackageModelToUpdate:
    basketId: Optional[int] = None
    postagePrice: Optional[int] = None
    postageTaxRate: Optional[float] = None
    deliveryPrice: Optional[int] = None
    deliveryTaxRate: Optional[float] = None
    goodsTax: Optional[int] = None
    noshi: Optional[str] = None
    packageDeleteFlag: Optional[int] = None
    SenderModel: Optional[SenderModelToUpdate] = None
    ItemModelList: Optional[list[ItemModelToUpdate]] = None


@dataclass
class OrderSenderRequest:
    orderNumber: Optional[str] = None
    reductionReason: Optional[int] = None
    taxRecalcFlag: Optional[int] = None
    WrappingModel1: Optional[WrappingModel] = None
    WrappingModel2: Optional[WrappingModel] = None
    PackageModelList: Optional[list[PackageModelToUpdate]] = None
    CouponModelList: Optional[list[CouponModelBase]] = None
    afterSettlementMethodCode: Optional[int] = None


@dataclass
class StatusSubModel:
    subStatusId: Optional[int] = None
    subStatusName: Optional[str] = None
    orderby: Optional[int] = None


@dataclass
class StatusModel:
    orderProgress: Optional[int] = None
    SubStatusModelList: Optional[list[StatusSubModel]] = None


@dataclass
class GetSubStatusListResponse:
    MessageModelList: Optional[list[MessageModel]] = None
    StatusModelList: Optional[list[StatusModel]] = None


@dataclass
class AsyncMessageModel(OrderMessageModel):
    requestId: Optional[str] = None
    dataNumber: Optional[int] = None
    shippingDetailId: Optional[int] = None


@dataclass
class UpdateOrderShippingAsyncResponse:
    MessageModelList: Optional[list[AsyncMessageModel]] = None


@dataclass
class ResultShippingModel:
    orderNumber: Optional[str] = None
    MessageModelList: Optional[list[OrderShippingMessageModel]] = None


@dataclass
class UpdateOrderShippingResultResponse:
    ResultShippingModelList: Optional[list[ResultShippingModel]] = None


@dataclass
class PaymentCardModel:
    cardName: Optional[str] = None
    cardYm: Optional[str] = None
    cardOwner: Optional[str] = None
    cardNumber: Optional[str] = None
    cardPayType: Optional[int] = None
    cardInstallmentDesc: Optional[str] = None


@dataclass
class PaymentMultiModel:
    eventDatetime: Optional[datetime] = None
    rcvgNumber: Optional[str] = None
    payInfoUrl: Optional[str] = None
    payStartUrl: Optional[str] = None


@dataclass
class PaymentBankModel:
    transferDate: Optional[datetime] = None
    transferNameKana: Optional[str] = None


@dataclass
class PaymentPayAfterModel:
    rcvgAgcyTypeName: Optional[str] = None
    rcvgNumber: Optional[str] = None


@dataclass
class PaymentPaypalModel:
    eventDate: Optional[datetime] = None
    billId: Optional[str] = None


@dataclass
class RefundModel:
    paymentAmount: Optional[int] = None
    paymentStatus: Optional[int] = None
    paymentProcCmplDatetime: Optional[datetime] = None
    paymentReqDatetime: Optional[datetime] = None
    paymentFixDatetime: Optional[datetime] = None
    payExpectDate: Optional[datetime] = None


@dataclass
class AdditionalFeeModel:
    additionalFeeId: Optional[int] = None
    additionalFeeType: Optional[int] = None
    payFrom: Optional[int] = None
    additionalFeeOccurDatetime: Optional[datetime] = None
    additionalFeeOccurAmount: Optional[int] = None
    additionalFeeTaxRate: Optional[float] = None


@dataclass
class PaymentModel:
    orderPaymentNumber: Optional[str] = None
    paymentMethod: Optional[int] = None
    paymentAmount: Optional[int] = None
    paymentCharge: Optional[int] = None
    paymentStatus: Optional[int] = None
    paymentProcReqDatetime: Optional[datetime] = None
    paymentProcNgDatetime: Optional[datetime] = None
    paymentProcCmplDatetime: Optional[datetime] = None
    paymentProcCancelNgDate: Optional[datetime] = None
    paymentProcCancelCmplDatetime: Optional[datetime] = None
    paymentReqDatetime: Optional[datetime] = None
    paymentNgDatetime: Optional[datetime] = None
    paymentFixDatetime: Optional[datetime] = None
    paymentCancelNgDatetime: Optional[datetime] = None
    paymentCancelCmplDatetime: Optional[datetime] = None
    paymentCancelFixDatetime: Optional[datetime] = None
    payExpectDate: Optional[datetime] = None
    minusPayExpectDate: Optional[datetime] = None
    paymentOrganizationLinkageNumberList: Optional[list[str]] = None
    PaymentCardModel: Optional[PaymentCardModel] = None
    PaymentMultiModel: Optional[PaymentMultiModel] = None
    PaymentBankModel: Optional[PaymentBankModel] = None
    PaymentPayAfterModel: Optional[PaymentPayAfterModel] = None
    RefundModelList: Optional[list[RefundModel]] = None
    AdditionalFeeModelList: Optional[list[AdditionalFeeModel]] = None
    PaymentPaypalModel: Optional[PaymentPaypalModel] = None


@dataclass
class OrderModelForPayment:
    orderNumber: Optional[str] = None
    PaymentModelList: Optional[list[PaymentModel]] = None


@dataclass
class GetPaymentResponse(OrderMessageResponse):
    OrderModel: Optional[OrderModel] = None
