"""カテゴリ API 2.0 客户端（CategoryAPI20）。对应 C# CategoryAPI20.cs。"""

from __future__ import annotations

from typing import Iterable, Optional

from .._serialization import from_dict, to_payload
from ..exceptions import ErrorResponseException
from ..models.category20 import (
    Category,
    CategoryField,
    CategoryIdWithChildren,
    CategorySet,
    CategorySetField,
    CategorySetFieldsResult,
    CategorySetKeyListResult,
    CategoryTreeResult,
    CategoryWithBreadcrumbs,
    GetItemMappingResponse,
    GetItemMappingWithBreadcrumbResponse,
    InsertCategoryResult,
    NewCategory,
)
from ..models.common import ResultBase

BASE = "https://api.rms.rakuten.co.jp/es/2.0/categories"


class CategoryAPI20Client:
    def __init__(self, provider):
        self._transport = provider.get_json_transport()

    @staticmethod
    def _enum_names(values, enum_cls) -> str | None:
        if not values:
            return None
        out = []
        for v in values:
            out.append(v.value if isinstance(v, enum_cls) else str(v))
        return ",".join(out)

    def _fields_params(
        self,
        categorysetfields=None,
        categoryfields=None,
    ) -> dict:
        params: dict = {}
        csf = self._enum_names(categorysetfields, CategorySetField)
        cf = self._enum_names(categoryfields, CategoryField)
        if csf:
            params["categorysetfields"] = csf
        if cf:
            params["categoryfields"] = cf
        return params

    # ---- 分类 ----

    def get_shop_categories(
        self,
        category_id: str,
        breadcrumb: Optional[bool] = None,
        categorysetfields=None,
        categoryfields=None,
    ) -> CategoryWithBreadcrumbs:
        params = self._fields_params(categorysetfields, categoryfields)
        if breadcrumb is not None:
            params["breadcrumb"] = str(breadcrumb).lower()
        data = self._transport.get(f"{BASE}/shop-categories/category-ids/{category_id}", params=params)
        return from_dict(CategoryWithBreadcrumbs, data)

    def insert_shop_category(self, category: NewCategory | dict) -> str:
        body = category if isinstance(category, dict) else to_payload(category)
        data = self._transport.post(f"{BASE}/shop-categories", json_body=body)
        return from_dict(InsertCategoryResult, data).categoryId

    def update_shop_category(self, category_id: str, category: NewCategory | dict) -> ResultBase:
        body = category if isinstance(category, dict) else to_payload(category)
        return from_dict(
            ResultBase, self._transport.put(f"{BASE}/shop-categories/category-ids/{category_id}", json_body=body)
        ) or ResultBase()

    # ---- 商品映射 ----

    def get_item_mappings(
        self, manage_number: str, categorysetfields=None, categoryfields=None
    ) -> GetItemMappingResponse:
        params = self._fields_params(categorysetfields, categoryfields)
        return from_dict(
            GetItemMappingResponse,
            self._transport.get(f"{BASE}/item-mappings/manage-numbers/{manage_number}", params=params),
        )

    def get_item_mappings_with_breadcrumbs(
        self, manage_number: str, categorysetfields=None, categoryfields=None
    ) -> GetItemMappingWithBreadcrumbResponse:
        params = self._fields_params(categorysetfields, categoryfields)
        params["breadcrumb"] = "true"
        return from_dict(
            GetItemMappingWithBreadcrumbResponse,
            self._transport.get(f"{BASE}/item-mappings/manage-numbers/{manage_number}", params=params),
        )

    def upsert_item_mappings(
        self,
        manage_number: str,
        category_ids: Iterable[str],
        main_plural_category_id: Optional[str] = None,
    ) -> None:
        ids = list(category_ids)
        if not ids:
            raise ValueError("category_ids 不能为空")
        if len(ids) > 1 and (not main_plural_category_id or main_plural_category_id not in ids):
            raise ValueError("多分类映射时 main_plural_categoryId 必须包含在 categoryIds 中")
        body: dict = {"categoryIds": ids}
        if main_plural_category_id:
            body["mainPluralCategoryId"] = main_plural_category_id
        result = from_dict(
            ResultBase,
            self._transport.put(f"{BASE}/item-mappings/manage-numbers/{manage_number}", json_body=body),
        )
        if result is not None and result.errors:
            raise ErrorResponseException(error=to_payload(result))

    def upsert_item_mapping(self, manage_number: str, category_id: str) -> None:
        """1对1 模式。"""
        self.upsert_item_mappings(manage_number, [category_id])

    def delete_item_mappings(self, manage_number: str) -> None:
        result = from_dict(
            ResultBase,
            self._transport.delete(f"{BASE}/item-mappings/manage-numbers/{manage_number}", json_body={"manageNumber": manage_number}),
        )
        if result is not None and result.errors:
            raise ErrorResponseException(error=to_payload(result))

    # ---- 分类树 ----

    def get_category_trees(
        self, category_set_id: str, categorysetfields=None, categoryfields=None
    ) -> CategoryTreeResult:
        params = self._fields_params(categorysetfields, categoryfields)
        return from_dict(
            CategoryTreeResult,
            self._transport.get(f"{BASE}/shop-category-trees/category-set-ids/{category_set_id}", params=params),
        )

    def upsert_category_tree(
        self, category_set_id: str, tree: Iterable[CategoryIdWithChildren | dict]
    ) -> None:
        items = [t if isinstance(t, dict) else to_payload(t) for t in tree]
        result = from_dict(
            ResultBase,
            self._transport.put(
                f"{BASE}/shop-category-trees/category-set-ids/{category_set_id}", json_body={"children": items}
            ),
        )
        if result is not None and result.errors:
            raise ErrorResponseException(error=to_payload(result))

    def get_category_set_id_list(self) -> list[str]:
        data = self._transport.get(f"{BASE}/shop-category-set-lists")
        return from_dict(CategorySetKeyListResult, data).categorySetKeyList or []

    def get_category_set_list(self, categorysetfields=None) -> list[CategorySet]:
        csf = self._enum_names(categorysetfields, CategorySetField)
        if not csf:
            raise ValueError("categorysetfields 至少要有一个元素")
        result = from_dict(
            CategorySetFieldsResult,
            self._transport.get(f"{BASE}/shop-category-set-lists", params={"categorysetfields": csf}),
        )
        if result is not None and result.errors:
            raise ErrorResponseException(error=to_payload(result))
        return result.categorySetList or []

    # ---- 便捷方法（对应 C# 的重新设计版） ----

    def get_category_set(self, category_set_id: str) -> Optional[CategorySet]:
        return self.get_category_trees(
            category_set_id,
            categorysetfields=[
                CategorySetField.TITLE,
                CategorySetField.CATEGORY_SET_FEATURES,
                CategorySetField.CREATED,
                CategorySetField.UPDATED,
            ],
        ).categorySet

    def get_all_category_set(self) -> list[CategorySet]:
        return self.get_category_set_list(
            categorysetfields=[
                CategorySetField.TITLE,
                CategorySetField.CATEGORY_SET_FEATURES,
                CategorySetField.CREATED,
                CategorySetField.UPDATED,
            ]
        )

    # ---- C# 原名别名 ----
    GetShopCategories = get_shop_categories
    InsertShopCategory = insert_shop_category
    UpdateShopCategory = update_shop_category
    GetItemMappings = get_item_mappings
    GetItemMappingsWithBreadcrumbs = get_item_mappings_with_breadcrumbs
    UpsertItemMappings = upsert_item_mappings
    DeleteItemMappings = delete_item_mappings
    GetCategoryTrees = get_category_trees
    UpsertCategoryTree = upsert_category_tree
    GetCategorySetIdList = get_category_set_id_list
    GetCategorySetList = get_category_set_list
    GetCategorySet = get_category_set
    GetAllCategorySet = get_all_category_set
