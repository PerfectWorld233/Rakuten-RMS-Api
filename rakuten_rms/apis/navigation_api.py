"""ジャンル・商品属性検索 API 客户端（NavigationAPI20）。"""

from __future__ import annotations

from typing import Optional

from .._serialization import from_dict
from ..models.navigation import (
    AttributeResult,
    AttributeWithDictionaryResult,
    GenreResult,
    Version,
    VersionResult,
)

BASE = "https://api.rms.rakuten.co.jp/es/2.0/navigation"


class NavigationAPI20Client:
    def __init__(self, provider):
        self._transport = provider.get_json_transport()

    @staticmethod
    def _bool_params(show_ancestors, show_siblings, show_children) -> dict:
        params: dict = {}
        if show_ancestors is not None:
            params["showAncestors"] = str(show_ancestors).lower()
        if show_siblings is not None:
            params["showSiblings"] = str(show_siblings).lower()
        if show_children is not None:
            params["showChildren"] = str(show_children).lower()
        return params

    def get_version(self) -> Optional[Version]:
        return from_dict(VersionResult, self._transport.get(f"{BASE}/version")).version

    def get_genres(
        self,
        genre_id: int = 0,
        show_ancestors: Optional[bool] = None,
        show_siblings: Optional[bool] = None,
        show_children: Optional[bool] = None,
    ) -> GenreResult:
        params = self._bool_params(show_ancestors, show_siblings, show_children)
        return from_dict(GenreResult, self._transport.get(f"{BASE}/genres/{genre_id}", params=params))

    def get_genre_attributes(
        self,
        genre_id: int,
        attribute_id: Optional[int],
        show_ancestors: Optional[bool] = None,
        show_siblings: Optional[bool] = None,
        show_children: Optional[bool] = None,
    ) -> AttributeResult:
        params = self._bool_params(show_ancestors, show_siblings, show_children)
        return from_dict(
            AttributeResult,
            self._transport.get(f"{BASE}/genres/{genre_id}/attributes/{attribute_id}", params=params),
        )

    def get_attributes_dictionary_values(
        self,
        genre_id: int,
        attribute_id: int,
        show_ancestors: Optional[bool] = None,
        show_siblings: Optional[bool] = None,
        show_children: Optional[bool] = None,
        page: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> AttributeWithDictionaryResult:
        params = self._bool_params(show_ancestors, show_siblings, show_children)
        if page is not None:
            params["page"] = page
        if limit is not None:
            params["limit"] = limit
        return from_dict(
            AttributeWithDictionaryResult,
            self._transport.get(
                f"{BASE}/genres/{genre_id}/attributes/{attribute_id}/dictionaryValues", params=params
            ),
        )

    # ---- C# 原名别名 ----
    GetVersion = get_version
    GetGenres = get_genres
    GetGenreAttributes = get_genre_attributes
    GetAttributesDictionaryValues = get_attributes_dictionary_values
