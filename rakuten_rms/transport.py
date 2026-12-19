"""HTTP 传输层：基于 requests，对应 C# 的 REST 客户端基类。

提供：
  - JsonTransport：JSON 请求（GET/POST/PUT/PATCH/DELETE）+ multipart 文件上传
  - XmlTransport：XML 系 API（Cabinet/Category/Coupon/Item/Product/Shop）
  - 统一错误处理：非 2xx 抛 ErrorResponseException，携带解析后的错误体
  - 进程级共享限流（1 rps / 3600 req/hour）+ 429/5xx 退避重试

``session`` 与 ``limiter`` 可由外部注入：ServiceProvider 会为同店铺的所有 client
注入同一对共享实例，从而满足 RMS「进程内所有任务共享 1 rps」的约束。
直接 ``JsonTransport(auth)`` 仍可用（自建 session 与 limiter），保持向后兼容。
"""

from __future__ import annotations

import random
import time
from typing import Any, Callable, Optional

import requests

from .business_errors import check_business_error
from .exceptions import ErrorResponseException, RakutenRMSApiException
from .ratelimit import RateLimiter, get_rate_limiter, get_session, parse_retry_after

DEFAULT_TIMEOUT = 30

# 需要退避重试的 HTTP 状态码：429 限流、5xx 服务端错误
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class _RetryMixin:
    """限速 + 重试的公共实现，Json/Xml 两个 transport 复用。"""

    def _init_retry(
        self,
        limiter: Optional[RateLimiter],
        max_retries: int,
        backoff_base: float,
        backoff_cap: float,
        sleep: Callable[[float], None],
        token: str,
    ) -> None:
        self._limiter = limiter if limiter is not None else get_rate_limiter(token)
        self.max_retries = max_retries
        self.backoff_base = backoff_base
        self.backoff_cap = backoff_cap
        self._sleep = sleep

    def _backoff(self, attempt: int) -> float:
        """指数退避 + 抖动，封顶 backoff_cap。"""
        delay = min(self.backoff_base * (2 ** attempt), self.backoff_cap)
        jitter = random.uniform(0, delay * 0.1) if delay > 0 else 0.0
        return min(delay + jitter, self.backoff_cap)

    def _send(self, method: str, url: str, kwargs: dict) -> requests.Response:
        """带限速与重试地发出一次请求，返回最终 Response。"""
        attempt = 0
        while True:
            self._limiter.acquire()
            try:
                resp = self.session.request(method.upper(), url, **kwargs)
            except requests.RequestException as exc:
                if attempt >= self.max_retries:
                    raise RakutenRMSApiException(f"通信失败: {exc}") from exc
                self._sleep(self._backoff(attempt))
                attempt += 1
                continue

            if resp.status_code in RETRYABLE_STATUS:
                if attempt >= self.max_retries:
                    return resp  # 交给 _handle_response 抛，保留原始错误体
                retry_after = parse_retry_after(resp.headers.get("Retry-After"))
                delay = retry_after if retry_after is not None else self._backoff(attempt)
                self._sleep(min(delay, self.backoff_cap))
                attempt += 1
                continue
            return resp


class JsonTransport(_RetryMixin):
    """持有认证头与 requests.Session 的 JSON 传输器。

    一个 ServiceProvider 可以有多个 API client，但共享同一个 transport 实例更省连接；
    ServiceProvider 会注入共享的 session/limiter。单独构造时自建，保持兼容。
    """

    def __init__(
        self,
        authorization_header: str,
        timeout: int = DEFAULT_TIMEOUT,
        *,
        session: Optional[requests.Session] = None,
        limiter: Optional[RateLimiter] = None,
        max_retries: int = 3,
        backoff_base: float = 1.0,
        backoff_cap: float = 30.0,
        sleep: Optional[Callable[[float], None]] = None,
        check_business_errors: bool = True,
    ):
        self.authorization_header = authorization_header
        self.timeout = timeout
        self.check_business_errors = check_business_errors
        self.session = session if session is not None else get_session(authorization_header, "json")
        # header 幂等设置：共享 session 被多个 client 注入时，值相同、无副作用
        self.session.headers.update(
            {
                "Authorization": authorization_header,
                "Content-Type": "application/json; charset=utf-8",
            }
        )
        self._init_retry(
            limiter, max_retries, backoff_base, backoff_cap,
            sleep or time.sleep, authorization_header,
        )

    def _headers(self, extra: dict | None = None) -> dict:
        headers = dict(self.session.headers)
        if extra:
            headers.update(extra)
        return headers

    # ---- 请求原语 ----

    def request(
        self,
        method: str,
        url: str,
        *,
        params: dict | None = None,
        json_body: Any = None,
        raw_json: Any = None,
        files: dict | None = None,
        data: dict | None = None,
        expect: str = "json",
    ) -> Any:
        """发起请求并返回解析后的响应。

        :param params: URL query 参数（值为 None/空串会被过滤）
        :param json_body: dataclass/dict，会被 to_payload 规整后作为 JSON body
        :param raw_json: 已经是最终形态的 dict，直接作为 JSON body（不经过序列化）
        :param files: requests 的 files 参数，用于 multipart 上传
        :param data: multipart 的普通表单字段
        :param expect: "json" 返回 dict；"bytes" 返回二进制；"none" 返回 None
        """
        clean_params = None
        if params:
            clean_params = {k: v for k, v in params.items() if v is not None and v != ""}

        extra_headers = {"Accept": "application/json"} if expect != "bytes" else None
        headers = self._headers(extra_headers)
        if files is not None:
            # multipart 时由 requests 自动生成 Content-Type（含 boundary）
            headers.pop("Content-Type", None)
        kwargs: dict = {"headers": headers, "timeout": self.timeout}
        if clean_params:
            kwargs["params"] = clean_params
        if files is not None:
            if data is not None:
                kwargs["data"] = data
            kwargs["files"] = files
        else:
            body = raw_json if raw_json is not None else json_body
            if body is not None:
                kwargs["json"] = body

        resp = self._send(method, url, kwargs)
        return self._handle_response(resp, expect)

    def _handle_response(self, resp: requests.Response, expect: str) -> Any:
        content_type = (resp.headers.get("Content-Type") or "").split(";")[0].strip()

        if 200 <= resp.status_code < 300:
            if expect == "none":
                return None
            if expect == "bytes":
                return resp.content
            if "json" in content_type or not resp.content:
                try:
                    data = resp.json() if resp.content else None
                except ValueError:
                    return resp.text
                # 统一检查 HTTP 200 体内业务错误（errors / MessageModelList / Results）。
                # 可用 check_business_errors=False 关闭；expect=bytes/none 不进入此分支。
                if self.check_business_errors:
                    check_business_error(data)
                return data
            return resp.text

        # 非 2xx：优先解析错误体
        error_payload: Any = None
        if "json" in content_type:
            try:
                error_payload = resp.json()
            except ValueError:
                error_payload = resp.text
        else:
            error_payload = resp.text

        raise ErrorResponseException(
            message=f"RMS API 返回 {resp.status_code}",
            error=error_payload,
            http_status=resp.status_code,
        )

    def get(self, url: str, **kwargs) -> Any:
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs) -> Any:
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs) -> Any:
        return self.request("PUT", url, **kwargs)

    def patch(self, url: str, **kwargs) -> Any:
        return self.request("PATCH", url, **kwargs)

    def delete(self, url: str, **kwargs) -> Any:
        return self.request("DELETE", url, **kwargs)


class XmlTransport(_RetryMixin):
    """XML 系 RMS API 的传输器（Cabinet/Category/Coupon/Item/Product/Shop）。

    - Accept / Content-Type 为 application/xml
    - 请求体为 XML 字符串（由 xml_codec.to_xml 生成）
    - 响应始终返回原始 XML 文本（由各客户端自行解析）
    - 非 2xx 抛 ErrorResponseException，携带 XML 错误文本
    """

    def __init__(
        self,
        authorization_header: str,
        timeout: int = DEFAULT_TIMEOUT,
        *,
        session: Optional[requests.Session] = None,
        limiter: Optional[RateLimiter] = None,
        max_retries: int = 3,
        backoff_base: float = 1.0,
        backoff_cap: float = 30.0,
        sleep: Optional[Callable[[float], None]] = None,
    ):
        self.authorization_header = authorization_header
        self.timeout = timeout
        self.session = session if session is not None else get_session(authorization_header, "xml")
        self.session.headers.update(
            {
                "Authorization": authorization_header,
                "Accept": "application/xml",
                "Content-Type": "application/xml; charset=utf-8",
            }
        )
        self._init_retry(
            limiter, max_retries, backoff_base, backoff_cap,
            sleep or time.sleep, authorization_header,
        )

    def request(
        self,
        method: str,
        url: str,
        *,
        params: dict | None = None,
        xml_body: str | None = None,
        files: dict | None = None,
        data: dict | None = None,
    ) -> str | None:
        clean_params = None
        if params:
            clean_params = {k: str(v) for k, v in params.items() if v is not None and v != ""}
        headers = dict(self.session.headers)
        kwargs: dict = {"headers": headers, "timeout": self.timeout}
        if clean_params:
            kwargs["params"] = clean_params
        if files is not None:
            headers.pop("Content-Type", None)
            if data is not None:
                kwargs["data"] = data
            kwargs["files"] = files
        elif xml_body is not None:
            kwargs["data"] = xml_body.encode("utf-8")

        resp = self._send(method, url, kwargs)

        if 200 <= resp.status_code < 300:
            if not resp.content:
                return None
            return resp.content.decode("utf-8", errors="replace")
        raise ErrorResponseException(
            message=f"RMS API 返回 {resp.status_code}",
            error=resp.text,
            http_status=resp.status_code,
        )

    def get(self, url: str, **kwargs) -> str | None:
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs) -> str | None:
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs) -> str | None:
        return self.request("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs) -> str | None:
        return self.request("DELETE", url, **kwargs)

    @staticmethod
    def check_status(data: Any) -> None:
        """检查 XML 响应的 status.systemStatus；NG 时抛异常。

        :param data: element_to_dict 后的 dict（含 status 节点）
        """
        if not isinstance(data, dict):
            return
        status = data.get("status")
        if isinstance(status, dict):
            sys_status = status.get("systemStatus")
            if str(sys_status).upper() == "NG":
                from .exceptions import XmlStatusException

                raise XmlStatusException(
                    str(status.get("message") or "XML API 返回 NG"),
                    error=status,
                )
