"""XML 编解码器：对应 C# 的 XmlSerializer + XmlRoot/XmlElement/XmlArray 语义。

RMS 的 XML 系 API（Cabinet / Category / Coupon / Item / Product / Shop）用
``application/xml`` 传输，字段命名规则与 JSON 系不同，故单独实现。

设计约定（dataclass field.metadata）：
  - ``tag``    : XML 元素名（默认取字段名）
  - ``array``  : 数组容器元素名（对应 XmlArray）
  - ``item``   : 数组项元素名（对应 XmlArrayItem，默认取 array 的单数或字段名）
  - ``attr``   : True 表示作为 XML 属性输出（对应 XmlAttribute）
  - ``date_format``: 日期输出格式

类级属性 ``__xml_root__`` 指定根元素名（对应 XmlRoot）。

反序列化策略：ElementTree -> 嵌套 dict（同名兄弟元素合并为 list）-> dataclass。
对声明为 list[...] 的字段，即使 XML 中只有一个元素也会包装成 list。
未命中 dataclass 的字段会保留在 ``XmlNode`` 动态对象里，确保不丢数据。
"""

from __future__ import annotations

import dataclasses
import datetime as _dt
import enum
import re
import typing
import xml.etree.ElementTree as ET
from typing import Any


# ---------------------------------------------------------------------------
# XML -> dict
# ---------------------------------------------------------------------------

def _text_to_value(text: str | None) -> Any:
    """把元素文本尽量转成 int/float/bool，否则返回字符串。"""
    if text is None:
        return None
    s = text.strip()
    if s == "":
        return ""
    low = s.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if re.fullmatch(r"[+-]?\d+", s):
        try:
            return int(s)
        except ValueError:
            return s
    if re.fullmatch(r"[+-]?\d*\.\d+([eE][+-]?\d+)?", s):
        try:
            return float(s)
        except ValueError:
            return s
    return s


def element_to_dict(elem: ET.Element) -> Any:
    """把一个 XML 元素转成 dict/list/标量。

    - 同名子元素出现多次 -> list
    - 只有文本无子元素 -> 标量
    - 元素属性写入 dict，键名前缀 ``@``
    """
    children = list(elem)
    if not children:
        return _text_to_value(elem.text)
    result: dict[str, Any] = {}
    for k, v in elem.attrib.items():
        result["@" + k] = _text_to_value(v)
    for child in children:
        val = element_to_dict(child)
        if child.tag in result:
            existing = result[child.tag]
            if isinstance(existing, list):
                existing.append(val)
            else:
                result[child.tag] = [existing, val]
        else:
            result[child.tag] = val
    text = (elem.text or "").strip()
    if text:
        result["#text"] = text
    return result


class XmlNode:
    """通用动态 XML 结果对象：属性可点访问，也可当 dict 用。

    ShopAPI 这类字段极多的响应用它承载，避免逐个翻译 30+ 个模型，
    同时保证任何字段都不会丢失。
    """

    def __init__(self, data: dict | None = None):
        object.__setattr__(self, "_data", data if isinstance(data, dict) else {})

    def __getattr__(self, name: str) -> Any:
        data = object.__getattribute__(self, "_data")
        if name in data:
            return _wrap(data[name])
        raise AttributeError(name)

    def __setattr__(self, name: str, value: Any) -> None:
        self._data[name] = value

    def __getitem__(self, key: str) -> Any:
        return _wrap(self._data[key])

    def get(self, key: str, default: Any = None) -> Any:
        v = self._data.get(key, default)
        return _wrap(v)

    def keys(self):
        return self._data.keys()

    def items(self):
        return ((k, _wrap(v)) for k, v in self._data.items())

    def to_dict(self) -> dict:
        return _unwrap(self._data)

    def __repr__(self) -> str:
        return f"XmlNode({self._data!r})"

    def __bool__(self) -> bool:
        return bool(self._data)


def _wrap(value: Any) -> Any:
    if isinstance(value, dict):
        return XmlNode(value)
    if isinstance(value, list):
        return [_wrap(v) for v in value]
    return value


def _unwrap(value: Any) -> Any:
    if isinstance(value, XmlNode):
        return value.to_dict()
    if isinstance(value, list):
        return [_unwrap(v) for v in value]
    if isinstance(value, dict):
        return {k: _unwrap(v) for k, v in value.items()}
    return value


def parse_xml(xml_text: str) -> XmlNode:
    """把任意 XML 文本解析成 XmlNode（根元素内容）。"""
    root = ET.fromstring(xml_text)
    return XmlNode(element_to_dict(root))


# ---------------------------------------------------------------------------
# XML -> dataclass
# ---------------------------------------------------------------------------

def _coerce_scalar(value: Any, tp: Any) -> Any:
    if value is None:
        return None
    origin = typing.get_origin(tp)
    args = typing.get_args(tp)
    if origin in (typing.Union, types_union_type()):
        for a in args:
            if a is type(None):
                continue
            return _coerce_scalar(value, a)
        return value
    if isinstance(tp, type):
        if issubclass(tp, bool):
            if isinstance(value, bool):
                return value
            return str(value).lower() in ("true", "1")
        if issubclass(tp, int) and not isinstance(value, bool):
            try:
                return int(value)
            except (ValueError, TypeError):
                return value
        if issubclass(tp, float):
            try:
                return float(value)
            except (ValueError, TypeError):
                return value
        if issubclass(tp, enum.Enum):
            try:
                return tp(value)
            except ValueError:
                return value
        if issubclass(tp, (_dt.datetime, _dt.date)):
            return _parse_dt(value, tp)
    return value


def types_union_type():
    import types
    return types.UnionType


def _parse_dt(value: Any, tp: type) -> Any:
    if isinstance(value, tp):
        return value
    if not isinstance(value, str):
        return value
    s = re.sub(r"([+-])(\d{2})(\d{2})$", r"\1\2:\3", value.strip())
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        return _dt.date.fromisoformat(s[:10]) if tp is _dt.date else _dt.datetime.fromisoformat(s)
    except ValueError:
        return value


def from_xml(cls: type, data: Any) -> Any:
    """把 element_to_dict 的结果（或 dict）映射到 dataclass cls。

    对 list[T] 字段：单值会被包装成 [值]；对嵌套 dataclass 字段递归。
    """
    if data is None or not dataclasses.is_dataclass(cls):
        return data
    if isinstance(data, cls):
        return data
    node = data if isinstance(data, dict) else {"#text": data}
    try:
        hints = typing.get_type_hints(cls)
    except Exception:
        hints = getattr(cls, "__annotations__", {})

    kwargs: dict = {}
    for f in dataclasses.fields(cls):
        meta = f.metadata or {}
        tag = meta.get("tag", f.name)
        if "array" in meta:
            # XmlArray(container) + XmlArrayItem(item)
            container = node.get(meta["array"])
            item_tag = meta.get("item") or _singular(meta["array"])
            if isinstance(container, dict):
                raw = container.get(item_tag)
            elif isinstance(container, list):
                raw = container
            else:
                raw = None
        elif tag in node:
            raw = node[tag]
        elif f.name in node:
            raw = node[f.name]
        else:
            continue
        kwargs[f.name] = _decode_field(raw, hints.get(f.name), meta)
    return cls(**kwargs)


def _decode_field(raw: Any, tp: Any, meta: dict) -> Any:
    origin = typing.get_origin(tp)
    args = typing.get_args(tp)

    # Optional[X]
    if origin in (typing.Union, types_union_type()):
        non_none = [a for a in args if a is not type(None)]
        if len(non_none) == 1:
            return _decode_field(raw, non_none[0], meta)
        return _coerce_scalar(raw, tp)

    # list[T]
    if origin in (list, tuple, set):
        item_tp = args[0] if args else Any
        seq = raw if isinstance(raw, list) else [raw]
        return [_decode_one(v, item_tp, meta) for v in seq if v is not None]

    return _decode_one(raw, tp, meta)


def _decode_one(raw: Any, tp: Any, meta: dict) -> Any:
    if dataclasses.is_dataclass(tp) and isinstance(raw, dict):
        return from_xml(tp, raw)
    if isinstance(tp, type) and issubclass(tp, XmlNode):
        return XmlNode(raw) if isinstance(raw, dict) else raw
    return _coerce_scalar(raw, tp)


def from_xml_text(cls: type, xml_text: str) -> Any:
    """一步解析：XML 文本 -> dataclass。会自动剥掉根元素。"""
    root = ET.fromstring(xml_text)
    return from_xml(cls, element_to_dict(root))


# ---------------------------------------------------------------------------
# dataclass -> XML
# ---------------------------------------------------------------------------

def _scalar_to_text(value: Any, meta: dict) -> str:
    if isinstance(value, enum.Enum):
        value = value.value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (_dt.datetime, _dt.date)):
        fmt = meta.get("date_format")
        return value.strftime(fmt) if fmt else value.isoformat()
    return str(value)


def _append_field(parent: ET.Element, f: dataclasses.Field, value: Any) -> None:
    meta = f.metadata or {}
    tag = meta.get("tag", f.name)
    origin = typing.get_origin(f.type)
    args = typing.get_args(f.type)

    if meta.get("attr"):
        parent.set(tag, _scalar_to_text(value, meta))
        return

    if origin in (list, tuple, set):
        item_tag = meta.get("item", _singular(tag))
        container_tag = meta.get("array")
        container = parent
        if container_tag:
            container = ET.SubElement(parent, container_tag)
        for item in value:
            _append_value(container, item_tag, item, meta)
        return

    if dataclasses.is_dataclass(value):
        child = ET.SubElement(parent, tag)
        for sf in dataclasses.fields(value):
            sv = getattr(value, sf.name, None)
            if sv is not None:
                _append_field(child, sf, sv)
        return

    if isinstance(value, dict):
        child = ET.SubElement(parent, tag)
        _dict_to_element(child, value)
        return

    ET.SubElement(parent, tag).text = _scalar_to_text(value, meta)


def _append_value(parent: ET.Element, tag: str, value: Any, meta: dict) -> None:
    if dataclasses.is_dataclass(value):
        child = ET.SubElement(parent, tag)
        for sf in dataclasses.fields(value):
            sv = getattr(value, sf.name, None)
            if sv is not None:
                _append_field(child, sf, sv)
    elif isinstance(value, dict):
        child = ET.SubElement(parent, tag)
        _dict_to_element(child, value)
    else:
        ET.SubElement(parent, tag).text = _scalar_to_text(value, meta)


def _dict_to_element(parent: ET.Element, data: dict) -> None:
    for k, v in data.items():
        if v is None:
            continue
        if k.startswith("@"):
            parent.set(k[1:], str(v))
        elif isinstance(v, list):
            for item in v:
                _append_value(parent, _singular(k), item, {})
        elif isinstance(v, dict):
            child = ET.SubElement(parent, k)
            _dict_to_element(child, v)
        else:
            ET.SubElement(parent, k).text = _scalar_to_text(v, {})


def _singular(tag: str) -> str:
    if tag.endswith("ies"):
        return tag[:-3] + "y"
    if tag.endswith("ses"):
        return tag[:-2]
    if tag.endswith("s"):
        return tag[:-1]
    return tag


def to_xml(obj: Any, root_tag: str | None = None, *, xml_declaration: bool = True) -> str:
    """把 dataclass / dict 序列化成 XML 字符串。"""
    if root_tag is None:
        root_tag = getattr(obj, "__xml_root__", None) or type(obj).__name__

    root = ET.Element(root_tag)
    if dataclasses.is_dataclass(obj):
        for f in dataclasses.fields(obj):
            v = getattr(obj, f.name, None)
            if v is not None:
                _append_field(root, f, v)
    elif isinstance(obj, dict):
        _dict_to_element(root, obj)
    else:
        raise TypeError(f"to_xml 需要 dataclass 或 dict，收到 {type(obj)!r}")

    ET.indent(root, space="  ")
    body = ET.tostring(root, encoding="unicode")
    if xml_declaration:
        return '<?xml version="1.0" encoding="UTF-8"?>\n' + body
    return body
