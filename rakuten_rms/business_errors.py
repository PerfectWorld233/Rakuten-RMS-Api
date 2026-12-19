"""统一的「HTTP 200 体内业务错误」检查。

背景（见 RMS_API接口文档整理.md 6.1 节）：
    RMS 的部分错误不体现在 HTTP 状态码，而是包在 200 响应体里。
    C# 原库对 2xx 直接反序列化返回、不抛异常（RakutenApiJsonClientBase.HandleResponse），
    由调用方自行检查 errors / MessageModelList。本模块把这件事收敛到一处，
    让所有 JSON client 都能一致地发现这类错误。

识别三种错误结构（家族间不统一，故全部覆盖）：
    1. {"errors": [{"code": ..., "message": ...}]}          —— JSON 通用 ResultBase
    2. {"MessageModelList": [{"messageType": "ERROR", ...}]} —— 楽天ペイ受注系
    3. {"Results": {"errorCode": ..., "message": ...}}       —— 受注通用错误体
                                                              （也接受小写 results）

设计原则：
    - 只把 messageType == "ERROR" 视为错误；INFO / WARNING 放行（对齐 C# MessageModel.isError）。
    - 纯函数、不依赖 dataclass：直接吃 transport 反序列化后的 dict/list，便于统一接入与单测。
    - 可被 transport 用开关关闭（check_business_errors=False），保持向后兼容。
"""

from __future__ import annotations

from typing import Any, Iterable

from .exceptions import RakutenRMSApiException

# 只有这些 messageType 视为业务错误；其余（INFO/WARNING/未知）放行
ERROR_TYPES = {"ERROR", "error", "Error"}


def _iter_errors(data: Any) -> Iterable[str]:
    """产出响应体中每条业务错误的描述字符串。"""
    if not isinstance(data, dict):
        return

    # 1) errors: [{code, message}] —— JSON 通用
    errors = data.get("errors")
    if isinstance(errors, list):
        for e in errors:
            if isinstance(e, dict):
                code = e.get("code") or e.get("errorCode") or ""
                msg = e.get("message") or ""
                yield f"{code} - {msg}".strip(" -") or "未知错误"
            elif e:
                yield str(e)
        # 空 errors: [] 不算错误（成功响应常带此字段）

    # 2) MessageModelList: [{messageType, messageCode, message}] —— 受注系
    messages = data.get("MessageModelList")
    if isinstance(messages, list):
        for msg in messages:
            if isinstance(msg, dict) and msg.get("messageType") in ERROR_TYPES:
                code = msg.get("messageCode") or ""
                text = msg.get("message") or ""
                order_no = msg.get("orderNumber") or ""
                prefix = f"[{order_no}] " if order_no else ""
                yield f"{prefix}{code} - {text}".strip(" -") or "订单业务错误"

    # 3) Results / results: {errorCode, message} —— 受注通用错误体
    result = data.get("Results")
    if result is None:
        result = data.get("results")
    if isinstance(result, dict):
        code = result.get("errorCode") or result.get("code")
        msg = result.get("message")
        # 仅当存在明确的错误码/消息时才算错误；空的 Results: {} 不算
        if code or msg:
            yield f"{code} - {msg}".strip(" -") or "业务错误"


def find_business_errors(data: Any) -> list[str]:
    """返回响应体中所有业务错误描述；无错误返回空列表。"""
    return list(_iter_errors(data))


def check_business_error(data: Any) -> None:
    """若响应体含业务错误则抛 RakutenRMSApiException，否则静默返回。

    :param data: transport 反序列化后的 dict/list
    :raises RakutenRMSApiException: 发现任一业务错误，error 属性保存原始响应体
    """
    errs = find_business_errors(data)
    if errs:
        raise RakutenRMSApiException("; ".join(errs), error=data)


__all__ = ["find_business_errors", "check_business_error", "ERROR_TYPES"]
