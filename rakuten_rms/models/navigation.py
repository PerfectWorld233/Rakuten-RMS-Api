"""ジャンル・商品属性検索 API (NavigationAPI20) 模型。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from .common import ResultBase


@dataclass
class Version:
    id: Optional[int] = None
    fixedAt: Optional[datetime] = None


@dataclass
class VersionResult(ResultBase):
    version: Optional[Version] = None


@dataclass
class Property:
    itemRegisterFlg: Optional[bool] = None


@dataclass
class BaseGenre:
    genreId: Optional[int] = None
    genreIdPath: Optional[list[int]] = None
    nameJa: Optional[str] = None
    nameJaPath: Optional[list[str]] = None
    level: Optional[int] = None
    lowest: Optional[bool] = None
    properties: Optional[Property] = None


@dataclass
class Genre(BaseGenre):
    ancestors: Optional[list[BaseGenre]] = None
    siblings: Optional[list[BaseGenre]] = None
    children: Optional[list[BaseGenre]] = None


@dataclass
class AttributeProperty:
    rmsMandatoryFlg: Optional[bool] = None
    rmsMultiValueLimit: Optional[int] = None
    rmsInputMethod: Optional[str] = None
    rmsSkuUnifyFlg: Optional[bool] = None
    rmsRecommend: Optional[bool] = None


@dataclass
class Attribute:
    id: Optional[int] = None
    nameJa: Optional[str] = None
    dataType: Optional[str] = None
    minLength: Optional[int] = None
    maxLength: Optional[int] = None
    minValue: Optional[float] = None
    maxValue: Optional[float] = None
    dateFormat: Optional[str] = None
    unit: Optional[str] = None
    subUnits: Optional[list[str]] = None
    properties: Optional[AttributeProperty] = None


@dataclass
class DictionaryValue:
    id: Optional[int] = None
    nameJa: Optional[str] = None


@dataclass
class AttributeWithDictionaryValues(Attribute):
    dictionaryValues: Optional[list[DictionaryValue]] = None


@dataclass
class GenreWithAttributes(Genre):
    attributes: Optional[list[Attribute]] = None


@dataclass
class GenreWithAttributesAndDictionary(Genre):
    attributes: Optional[list[AttributeWithDictionaryValues]] = None


@dataclass
class GenreResult(ResultBase):
    version: Optional[Version] = None
    genre: Optional[Genre] = None


@dataclass
class AttributeResult(ResultBase):
    version: Optional[Version] = None
    genre: Optional[GenreWithAttributes] = None


@dataclass
class AttributeWithDictionaryResult(ResultBase):
    version: Optional[Version] = None
    genre: Optional[GenreWithAttributesAndDictionary] = None
