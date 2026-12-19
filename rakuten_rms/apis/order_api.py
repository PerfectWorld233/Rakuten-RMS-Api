"""楽天ペイ受注API 客户端（RakutenPayOrderAPI）。

对应 C# RakutenPayOrderService.cs 的全部方法。
端点统一前缀：https://api.rms.rakuten.co.jp/es/2.0/order/
"""

from __future__ import annotations

from typing import Iterable, Optional

from .._serialization import from_dict, to_payload
from ..exceptions import RakutenRMSApiException
from ..models import order as m

BASE = "https://api.rms.rakuten.co.jp/es/2.0/order"


class RakutenPayOrderClient:
    """订单 API。所有方法名同时提供 snake_case 与 C# 原名别名。"""

    def __init__(self, provider):
        self._transport = provider.get_json_transport()

    # ---- 内部工具 ----

    def _post(self, endpoint: str, body: dict | None, model: type):
        data = self._transport.post(f"{BASE}/{endpoint}/", json_body=body)
        return from_dict(model, data)

    def _post_returns_messages(self, endpoint: str, body: dict | None):
        data = self._transport.post(f"{BASE}/{endpoint}/", json_body=body)
        resp = from_dict(m.OrderMessageResponse, data)
        self._raise_if_error(resp)
        return resp

    @staticmethod
    def _raise_if_error(resp) -> None:
        if hasattr(resp, "has_error") and resp.has_error():
            bad = [x for x in (resp.MessageModelList or []) if x.is_error()]
            raise RakutenRMSApiException(
                ", ".join(f"{x.messageCode}: {x.message}" for x in bad),
                error=resp,
            )

    # ---- 查询 ----

    def search_order(self, request: m.SearchOrderRequest | dict) -> m.SearchOrderResponse:
        body = request if isinstance(request, dict) else to_payload(request)
        resp = self._post("searchOrder", body, m.SearchOrderResponse)
        self._raise_if_error(resp)
        return resp

    def get_order(
        self,
        order_numbers: Iterable[str],
        version: int = 7,
        batch_size: int = 100,
    ) -> m.GetOrderResponse:
        """批量获取订单详情，自动按 ``batch_size``（默认 100）分批。

        文档 5.2 规定单次最多 100 个订单号；本方法把长列表切块分别请求，
        再合并每批的 ``OrderModelList`` / ``MessageModelList`` 返回一个整体响应。
        ``batch_size<=0`` 视为 1；空输入不发起请求，直接返回空响应。

        任一批出现业务错误（含 HTTP 200 体内的 ERROR）都会立即抛异常，
        不会静默返回部分结果。
        """
        numbers = list(order_numbers)
        if not numbers:
            return m.GetOrderResponse(MessageModelList=[], OrderModelList=[])

        size = max(1, int(batch_size))
        merged_orders: list[m.OrderModel] = []
        merged_messages: list[m.OrderMessageModel] = []

        for start in range(0, len(numbers), size):
            chunk = numbers[start : start + size]
            body = {"orderNumberList": chunk, "version": str(version)}
            resp = self._post("getOrder", body, m.GetOrderResponse)
            self._raise_if_error(resp)
            if resp.OrderModelList:
                merged_orders.extend(resp.OrderModelList)
            if resp.MessageModelList:
                merged_messages.extend(resp.MessageModelList)

        return m.GetOrderResponse(
            MessageModelList=merged_messages,
            OrderModelList=merged_orders,
        )

    def get_order_one(self, order_number: str, version: int = 7) -> Optional[m.OrderModel]:
        """单个订单详情，等价于 C# 的 GetOrder(string, version) 重载。"""
        resp = self.get_order([order_number], version)
        return resp.OrderModelList[0] if resp.OrderModelList else None

    def get_payment(self, order_number: str, version: int = 4) -> m.GetPaymentResponse:
        return self._post("getPayment", {"orderNumber": order_number, "version": version}, m.GetPaymentResponse)

    # ---- 确认 / 配送 ----

    def confirm_order(self, order_number_list: list[str]) -> list[m.OrderMessageModel]:
        if len(order_number_list) > 100:
            raise ValueError("一次最多确认 100 笔订单")
        resp = self._post_returns_messages("confirmOrder", {"orderNumberList": order_number_list})
        return resp.MessageModelList or []

    def update_order_shipping(
        self,
        order_number: str,
        basketid_model_list: Iterable[m.BasketidModel | dict],
    ) -> list[m.OrderShippingMessageModel]:
        baskets = [b if isinstance(b, dict) else to_payload(b) for b in basketid_model_list]
        data = self._transport.post(
            f"{BASE}/updateOrderShipping/",
            json_body={"orderNumber": order_number, "BasketidModelList": baskets},
        )
        resp = from_dict(m.UpdateOrderShippingResponse, data)
        return resp.MessageModelList or []

    def update_order_delivery(self, order_number: str, delivery_name: str) -> list[m.OrderMessageModel]:
        resp = self._post_returns_messages(
            "updateOrderDelivery", {"orderNumber": order_number, "deliveryName": delivery_name}
        )
        return resp.MessageModelList or []

    def update_order_shipping_async(
        self, message_model_list: Iterable[m.OrderMessageModel | dict]
    ) -> m.UpdateOrderShippingAsyncResponse:
        items = [x if isinstance(x, dict) else to_payload(x) for x in message_model_list]
        return self._post(
            "updateOrderShippingAsync", {"OrderShippingModelList": items}, m.UpdateOrderShippingAsyncResponse
        )

    def get_result_update_order_shipping_async(self, request_id: str) -> m.UpdateOrderShippingResultResponse:
        return self._post("getResultUpdateOrderShippingAsync", {"requestId": request_id}, m.UpdateOrderShippingResultResponse)

    # ---- 订单信息更新 ----

    def update_order_memo(self, request: m.UpdateOrderMemoRequest | dict) -> list[m.UpdateOrderMemoMessage]:
        body = request if isinstance(request, dict) else to_payload(request)
        if not body.get("orderNumber"):
            raise ValueError("orderNumber 为必填项")
        data = self._transport.post(f"{BASE}/updateOrderMemo/", json_body=body)
        resp = from_dict(m.UpdateOrderMemoResponse, data)
        return resp.MessageModelList or []

    def update_order_remarks(
        self,
        order_number: str,
        remarks: Optional[str] = None,
        gift_check: Optional[int] = None,
    ) -> list[m.UpdateOrderRemarksMessage]:
        body = {"orderNumber": order_number, "remarks": remarks, "giftCheck": gift_check}
        body = {k: v for k, v in body.items() if v is not None}
        data = self._transport.post(f"{BASE}/updateOrderRemarks/", json_body=body)
        resp = from_dict(m.UpdateOrderRemarksResponse, data)
        return resp.MessageModelList or []

    def update_order_orderer(
        self,
        order_number: str,
        orderer_model: m.OrdererModel | dict,
        reduction_reason: Optional[int] = None,
    ) -> list[m.OrderMessageModel]:
        orderer = orderer_model if isinstance(orderer_model, dict) else to_payload(orderer_model)
        body = {"orderNumber": order_number, "OrdererModel": orderer}
        if reduction_reason is not None:
            body["reductionReason"] = reduction_reason
        resp = self._post_returns_messages("updateOrderOrderer", body)
        return resp.MessageModelList or []

    def update_order_sender(self, request: m.OrderSenderRequest | dict) -> list[m.OrderMessageModel]:
        body = request if isinstance(request, dict) else to_payload(request)
        resp = self._post_returns_messages("updateOrderSender", body)
        return resp.MessageModelList or []

    def update_order_sender_after_shipping(self, request: m.OrderSenderRequest | dict) -> list[m.OrderMessageModel]:
        body = request if isinstance(request, dict) else to_payload(request)
        resp = self._post_returns_messages("updateOrderSenderAfterShipping", body)
        return resp.MessageModelList or []

    # ---- 子状态 / 取消 ----

    def get_sub_status_list(self) -> m.GetSubStatusListResponse:
        return self._post("getSubStatusList", None, m.GetSubStatusListResponse)

    def update_order_sub_status(
        self, sub_status_id: int, order_number_list: Iterable[str]
    ) -> list[m.OrderMessageModel]:
        resp = self._post_returns_messages(
            "updateOrderSubStatus",
            {"subStatusId": sub_status_id, "orderNumberList": list(order_number_list)},
        )
        return resp.MessageModelList or []

    def cancel_order(
        self, order_number: str, inventory_restore_type: int, change_reason_detail_apply: int
    ) -> list[m.OrderMessageModel]:
        resp = self._post_returns_messages(
            "cancelOrder",
            {
                "orderNumber": order_number,
                "inventoryRestoreType": inventory_restore_type,
                "changeReasonDetailApply": change_reason_detail_apply,
            },
        )
        return resp.MessageModelList or []

    def cancel_order_after_shipping(
        self, order_number: str, inventory_restore_type: int, change_reason_detail_apply: int
    ) -> list[m.OrderMessageModel]:
        resp = self._post_returns_messages(
            "cancelOrderAfterShipping",
            {
                "orderNumber": order_number,
                "inventoryRestoreType": inventory_restore_type,
                "changeReasonDetailApply": change_reason_detail_apply,
            },
        )
        return resp.MessageModelList or []

    # ---- C# 原名别名 ----
    SearchOrder = search_order
    GetOrder = get_order
    ConfirmOrder = confirm_order
    UpdateOrderShipping = update_order_shipping
    UpdateOrderDelivery = update_order_delivery
    UpdateOrderMemo = update_order_memo
    UpdateOrderRemarks = update_order_remarks
    UpdateOrderOrderer = update_order_orderer
    UpdateOrderSender = update_order_sender
    UpdateOrderSenderAfterShipping = update_order_sender_after_shipping
    GetSubStatusList = get_sub_status_list
    UpdateOrderSubStatus = update_order_sub_status
    CancelOrder = cancel_order
    CancelOrderAfterShipping = cancel_order_after_shipping
    GetPayment = get_payment
    UpdateOrderShippingAsync = update_order_shipping_async
    GetResultUpdateOrderShippingAsync = get_result_update_order_shipping_async
