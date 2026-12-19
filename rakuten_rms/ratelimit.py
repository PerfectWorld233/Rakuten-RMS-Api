"""进程级共享限流器。

RMS Web API 的硬约束（见 RMS_API接口文档整理.md 6.2）：
  - 每店铺 1 req/sec、3600 req/hour（**进程内所有任务共享**）
  - 超限不立即拒绝，而是静默排队约 30 秒后返回 503；429/503 带 Retry-After

因此限流器必须满足：
  1. 按「店铺」共享，而不是按 API client —— 同一 token 的多个 ServiceProvider /
     多个 client / JSON 与 XML 两类传输，共用同一个限流桶。
  2. 线程安全：令牌桶串行发放，避免多线程并发突破 1 rps。

模块级的 ``get_rate_limiter(token)`` 与 ``get_session(token, kind)`` 提供进程级
共享实例；``reset_registry()`` 供测试隔离使用。
"""

from __future__ import annotations

import datetime as _dt
import email.utils
import threading
import time
from collections import deque
from typing import Callable, Optional


class RateLimiter:
    """令牌桶 + 小时滑动窗口，线程安全。

    ``clock`` 与 ``sleep`` 可注入，便于离线测试用假时钟推进而不真的等待。
    """

    WINDOW_SECONDS = 3600.0

    def __init__(
        self,
        requests_per_second: float = 1.0,
        requests_per_hour: int = 3600,
        *,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ):
        if requests_per_second <= 0:
            raise ValueError("requests_per_second 必须 > 0")
        if requests_per_hour <= 0:
            raise ValueError("requests_per_hour 必须 > 0")
        self.requests_per_second = float(requests_per_second)
        self.requests_per_hour = int(requests_per_hour)
        self.min_interval = 1.0 / self.requests_per_second
        self._clock = clock
        self._sleep = sleep
        self._lock = threading.Lock()
        self._next_at = 0.0
        self._hits: deque[float] = deque()

    def acquire(self) -> float:
        """阻塞直到允许一次请求，返回本次实际等待的秒数。"""
        with self._lock:
            now = self._clock()
            self._prune(now)

            wait = 0.0
            if len(self._hits) >= self.requests_per_hour:
                wait = max(wait, self._hits[0] + self.WINDOW_SECONDS - now)
            wait = max(wait, self._next_at - now)

            if wait > 0:
                self._sleep(wait)
                now = self._clock()
                self._prune(now)

            self._next_at = now + self.min_interval
            self._hits.append(now)
            return wait

    def _prune(self, now: float) -> None:
        while self._hits and now - self._hits[0] >= self.WINDOW_SECONDS:
            self._hits.popleft()

    # 便于测试观察
    @property
    def hits(self) -> int:
        with self._lock:
            return len(self._hits)


def parse_retry_after(value: Optional[str], *, now: Optional[_dt.datetime] = None) -> Optional[float]:
    """解析 Retry-After 头（秒数或 HTTP-date），返回需要等待的秒数。

    无法解析时返回 None，调用方应改用指数退避。
    """
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    try:
        return max(0.0, float(s))
    except ValueError:
        pass
    try:
        when = email.utils.parsedate_to_datetime(s)
        if when.tzinfo is None:
            when = when.replace(tzinfo=_dt.timezone.utc)
        now = now or _dt.datetime.now(_dt.timezone.utc)
        return max(0.0, (when - now).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return None


# ---- 进程级共享注册表 ---------------------------------------------------

_REGISTRY_LOCK = threading.Lock()
_LIMITERS: dict[str, RateLimiter] = {}
_SESSIONS: dict[tuple[str, str], object] = {}


def get_rate_limiter(
    token: str,
    requests_per_second: float = 1.0,
    requests_per_hour: int = 3600,
) -> RateLimiter:
    """按 token（通常是 Authorization 头）取得进程内唯一的限流器。"""
    with _REGISTRY_LOCK:
        limiter = _LIMITERS.get(token)
        if limiter is None:
            limiter = RateLimiter(requests_per_second, requests_per_hour)
            _LIMITERS[token] = limiter
        return limiter


def get_session(token: str, kind: str):
    """按 (token, kind) 取得进程内唯一的 requests.Session。

    ``kind`` 为 ``"json"`` 或 ``"xml"`` —— 两者默认 Accept/Content-Type 不同，
    因此各用一个 Session，但同类型的所有 client 共享同一个连接池。
    """
    import requests

    key = (token, kind)
    with _REGISTRY_LOCK:
        session = _SESSIONS.get(key)
        if session is None:
            session = requests.Session()
            _SESSIONS[key] = session
        return session


def reset_registry() -> None:
    """清空共享注册表（仅供测试使用）。"""
    with _REGISTRY_LOCK:
        _LIMITERS.clear()
        _SESSIONS.clear()
