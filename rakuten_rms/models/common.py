"""通用结果模型。对应 C# JSON.ResultBase / ResultError。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class ResultError:
    code: Optional[str] = None
    message: Optional[str] = None


@dataclass
class ResultBase:
    errors: Optional[list[ResultError]] = None

    @property
    def ok(self) -> bool:
        return not self.errors
