"""Rakuten RMS API 异常体系。

对应 C# 原库:
    RakutenRMSApiException  -> RakutenRMSApiException
    ErrorResponseException  -> ErrorResponseException (JSON 通用错误)
    CommonErrorResponse     -> 订单 API 使用的错误体，会通过 ErrorResponseException 携带
"""

from __future__ import annotations

from typing import Any, Optional


class RakutenRMSApiException(Exception):
    """所有 RMS API 业务异常的基类。

    ``error`` 保存 API 返回的原始错误对象（dict 或反序列化后的模型），
    与 C# 版 ``RakutenRMSApiException.Error`` 对应。
    """

    def __init__(self, message: str = "", error: Any = None):
        super().__init__(message)
        self.message = message
        self.error = error

    def __str__(self) -> str:
        if self.error is not None and self.message:
            return f"{self.message} | error={self.error!r}"
        return self.message or repr(self.error)


class ErrorResponseException(RakutenRMSApiException):
    """HTTP 非 2xx 时抛出，携带 HTTP 状态码与解析后的错误体。

    C# 版根据错误体类型分两种消息拼接方式，这里统一处理：
      - JSON 通用错误:  {"errors": [{"code":..., "message":...}]}
      - 订单通用错误:    {"Results": {"errorCode":..., "message":...}}
    """

    def __init__(
        self,
        message: str = "",
        error: Any = None,
        http_status: Optional[int] = None,
    ):
        super().__init__(message=message, error=error)
        self.http_status = http_status

    @property
    def errors(self) -> Optional[list]:
        if isinstance(self.error, dict):
            return self.error.get("errors")
        return None

    @property
    def result(self) -> Optional[dict]:
        """订单 API 的 CommonErrorResponse.Results。"""
        if isinstance(self.error, dict):
            return self.error.get("Results") or self.error.get("results")
        return None

    def __str__(self) -> str:
        parts = [f"HTTP {self.http_status}"] if self.http_status else []
        if self.message:
            parts.append(self.message)
        errs = self.errors
        if errs:
            parts.append(", ".join(f"{e.get('code')} - {e.get('message')}" for e in errs))
        result = self.result
        if result:
            parts.append(f"{result.get('errorCode')} : {result.get('message')}")
        if not parts and self.error is not None:
            parts.append(repr(self.error))
        return " | ".join(parts)


class ValidationError(ValueError):
    """请求模型本地校验失败（对应 C# 的 DataAnnotations Validator）。

    商品 API 的 Upsert/Patch 在 ``validation=True`` 时触发。
    """

    def __init__(self, message: str, member: Optional[str] = None):
        super().__init__(message)
        self.message = message
        self.member = member


class XmlStatusException(RakutenRMSApiException):
    """XML 系 API 的 status.systemStatus == NG 时抛出（对应 C# XmlStatusException）。"""

    def __init__(self, message: str = "", error: Any = None, status: Any = None):
        super().__init__(message=message, error=error)
        self.status = status
