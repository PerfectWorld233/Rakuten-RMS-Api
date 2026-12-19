"""dataclass 与 JSON 之间的通用转换。

职责对应 C# 原库里 Newtonsoft.Json 的行为：
  - NullValueHandling.Ignore：序列化时忽略所有 None 字段
  - StringEnumConverter：枚举输出为字符串名字
  - DateTimeFormatConverter：按字段指定日期格式（+0900 / +09:00 / yyyy-MM-dd 等）
  - JsonProperty 别名：用 field(metadata={"alias": "..."}) 指定

反序列化时按类型注解递归把 dict 还原成 dataclass，让调用方拿到强类型对象。
"""

from __future__ import annotations

import dataclasses
import datetime as _dt
import enum
import re
import types
import typing
from typing import Any


def _is_dataclass_instance(obj: Any) -> bool:
    return dataclasses.is_dataclass(obj) and not isinstance(obj, type)


def _serialize_value(value: Any, field_meta: dict | None = None) -> Any:
    if value is None:
        return None
    if isinstance(value, enum.Enum):
        return value.value
    if isinstance(value, _dt.datetime):
        fmt = (field_meta or {}).get("date_format")
        return value.strftime(fmt) if fmt else value.isoformat()
    if isinstance(value, _dt.date):
        fmt = (field_meta or {}).get("date_format")
        return value.strftime(fmt) if fmt else value.isoformat()
    if _is_dataclass_instance(value):
        return to_payload(value)
    if isinstance(value, dict):
        return {k: _serialize_value(v) for k, v in value.items() if v is not None}
    if isinstance(value, (list, tuple, set)):
        return [_serialize_value(v) for v in value if v is not None]
    return value


def to_payload(obj: Any) -> dict:
    """把 dataclass 实例转成 JSON-ready dict，忽略所有 None 字段。"""
    if not _is_dataclass_instance(obj):
        raise TypeError(f"to_payload 需要 dataclass 实例，收到 {type(obj)!r}")
    out: dict = {}
    for f in dataclasses.fields(obj):
        value = getattr(obj, f.name, None)
        if value is None:
            continue
        key = f.metadata.get("alias", f.name)
        out[key] = _serialize_value(value, f.metadata)
    return out


def to_payload_list(items: Any) -> list:
    """dataclass 序列 -> list[dict]，忽略 None 元素。"""
    if items is None:
        return []
    return [_serialize_value(i) for i in items if i is not None]


_TZ_COMPACT = re.compile(r"([+-])(\d{2})(\d{2})$")


def _parse_datetime(value: Any, tp: type) -> Any:
    if isinstance(value, tp):
        return value
    if not isinstance(value, str):
        return value
    s = value.strip()
    # +0900 -> +09:00，兼容各版本 fromisoformat
    s = _TZ_COMPACT.sub(r"\1\2:\3", s)
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        if tp is _dt.date:
            return _dt.date.fromisoformat(s[:10])
        return _dt.datetime.fromisoformat(s)
    except ValueError:
        return value


def _deserialize_value(value: Any, tp: Any) -> Any:
    if value is None or tp is None or tp is Any:
        return value
    origin = typing.get_origin(tp)
    args = typing.get_args(tp)
    if origin in (typing.Union, types.UnionType):
        for arg in args:
            if arg is type(None):
                continue
            return _deserialize_value(value, arg)
        return value
    if origin in (list, tuple, set):
        item_tp = args[0] if args else Any
        if isinstance(value, (list, tuple)):
            return [_deserialize_value(v, item_tp) for v in value]
        return value
    if origin is dict:
        val_tp = args[1] if len(args) == 2 else Any
        if isinstance(value, dict):
            return {k: _deserialize_value(v, val_tp) for k, v in value.items()}
        return value
    if isinstance(tp, type):
        if issubclass(tp, enum.Enum):
            try:
                return tp(value)
            except ValueError:
                return value
        if issubclass(tp, (_dt.datetime, _dt.date)):
            return _parse_datetime(value, tp)
        if dataclasses.is_dataclass(tp) and isinstance(value, dict):
            return from_dict(tp, value)
    return value


def from_dict(cls: type, data: Any) -> Any:
    """把 dict 递归还原成 cls 的 dataclass 实例；未知字段忽略。"""
    if data is None or not dataclasses.is_dataclass(cls):
        return data
    if isinstance(data, cls):
        return data
    if not isinstance(data, dict):
        return data
    try:
        hints = typing.get_type_hints(cls)
    except Exception:
        hints = getattr(cls, "__annotations__", {})
    alias_map: dict[str, str] = {}
    for f in dataclasses.fields(cls):
        alias_map[f.name] = f.name
        if "alias" in f.metadata:
            alias_map[f.metadata["alias"]] = f.name
    kwargs: dict = {}
    for key, value in data.items():
        fname = alias_map.get(key)
        if fname is None:
            continue
        kwargs[fname] = _deserialize_value(value, hints.get(fname))
    return cls(**kwargs)


def from_dict_list(cls: type, data: Any) -> list:
    """把 list[dict] 递归还原成 list[dataclass]。"""
    if not isinstance(data, list):
        return []
    return [from_dict(cls, item) for item in data]
