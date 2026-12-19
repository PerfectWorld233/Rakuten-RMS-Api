"""ショップ API 客户端（XML）。对应 C# ShopAPI.cs。

ShopAPI 有 30+ 个端点、大量 *BizModel。这些模型在 C# 里几乎都是简单字段容器，
这里统一用 XmlNode 动态承载响应（不丢字段），请求用 dict 直接构造 XML。
C# 的 HandleResponse 会在 resultCode != "N000" 时抛 ShopBizApiException，
这里对齐为 ShopApiException。
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from ..exceptions import RakutenRMSApiException
from ..xml_codec import XmlNode, parse_xml, to_xml

BASE = "https://api.rms.rakuten.co.jp/es/1.0/shop"


class ShopApiException(RakutenRMSApiException):
    """ShopAPI resultCode != N000 时抛出。"""

    def __init__(self, message: str = "", error=None):
        super().__init__(message=message, error=error)
        self.last_result = error


class ShopAPIClient:
    def __init__(self, provider):
        self._transport = provider.get_xml_transport()
        self.last_result: Optional[XmlNode] = None

    # ---- 内部工具 ----

    def _get(self, path: str, params: dict | None = None) -> XmlNode:
        text = self._transport.get(f"{BASE}/{path}", params=params)
        return self._handle(text)

    def _post(self, path: str, model=None, query: dict | None = None) -> XmlNode:
        body = None
        if model is not None:
            body = model if isinstance(model, dict) else _to_dict(model)
            xml_body = to_xml(body, root_tag=_root_of(model))
        else:
            xml_body = None
        text = self._transport.post(f"{BASE}/{path}", xml_body=xml_body, params=query)
        return self._handle(text)

    def _handle(self, text: str | None) -> XmlNode:
        data = parse_xml(text).to_dict() if text else {}
        node = XmlNode(data)
        self.last_result = node
        result_code = node.get("resultCode")
        if result_code is not None and str(result_code) != "N000":
            raise ShopApiException(
                f"ShopAPI resultCode={result_code} {node.get('message') or ''}".strip(),
                error=node,
            )
        return node

    @staticmethod
    def _extract(node: XmlNode, *keys: str):
        """从 biz 包装节点里逐层取值。"""
        cur = node
        for k in keys:
            cur = cur.get(k)
            if cur is None:
                return None
        return cur

    # ---- GET 方法（返回具体业务节点） ----

    def get_top_display(self):
        return self._get("topDisplay").get("result").get("topDisplay")

    def get_shop_layout_image(self):
        return self._get("shopLayoutImage").get("result").get("shopLayoutImage")

    def get_shop_layout_common(self, layout_common_id: Optional[int] = None):
        params = {"layoutCommonId": layout_common_id} if layout_common_id is not None else None
        return self._get("shopLayoutCommon", params).get("result").get("shopLayoutCommonList")

    def get_navi_button_info(self, navi_id: Optional[int] = None):
        params = {"naviId": navi_id} if navi_id is not None else None
        return self._get("naviButtonInfo", params).get("result").get("naviButtonInfoList")

    def get_navi_button(self):
        return self._get("naviButton").get("result").get("naviButton")

    def get_layout_text_small(self, text_small_id: Optional[int] = None):
        params = {"textSmallId": text_small_id} if text_small_id is not None else None
        return self._get("layoutTextSmall", params).get("result").get("layoutTextSmallList")

    def get_layout_loss_leader(self, loss_leader_id: Optional[int] = None):
        params = {"lossLeaderId": loss_leader_id} if loss_leader_id is not None else None
        return self._get("layoutLossLeader", params).get("result").get("layoutLossLeaderList")

    def get_layout_item_map(self, item_map_id: Optional[int] = None):
        params = {"itemMapId": item_map_id} if item_map_id is not None else None
        return self._get("layoutItemMap", params).get("result").get("layoutItemMapList")

    def get_layout_category_map(self, category_map_id: Optional[int] = None):
        params = {"categoryMapId": category_map_id} if category_map_id is not None else None
        return self._get("layoutCategoryMap", params).get("result").get("layoutCategoryMapList")

    def get_shop_calendar(self, from_date: Optional[date] = None, period: Optional[int] = None):
        params: dict = {}
        if from_date is not None:
            params["fromDate"] = from_date.strftime("%Y-%m-%d")
        if period is not None:
            params["period"] = period
        return self._get("shopCalendar", params or None).get("result").get("shopCalendar")

    def get_delvdate_master(self, delvdate_number: Optional[str] = None):
        params = {"delvdateNumber": delvdate_number} if delvdate_number else None
        return self._get("delvdateMaster", params).get("result").get("delvdateMasterList")

    def get_delivery_set_info(self, delivery_set_id: Optional[int] = None):
        params = {"deliverySetId": delivery_set_id} if delivery_set_id is not None else None
        return self._get("deliverySetInfo", params).get("result").get("deliverySetInfoList")

    def get_soryo_kbn(self, kbn_id: Optional[int] = None, id: Optional[int] = None):
        params: dict = {}
        if kbn_id is not None:
            params["kbnId"] = kbn_id
        if id is not None:
            params["id"] = id
        return self._get("soryoKbn", params or None).get("result")

    def get_shop_area_soryo(self, pattern_id: Optional[int] = None):
        params = {"patternId": pattern_id} if pattern_id is not None else None
        return self._get("shopAreaSoryo", params).get("result").get("shopAreaSoryoWrapper")

    def get_delv_area_master(self, delv_area_id: Optional[int] = None):
        params = {"delvAreaId": delv_area_id} if delv_area_id is not None else None
        return self._get("delvAreaMaster", params).get("result")

    def get_layout_text_large(self):
        return self._get("layoutTextLarge").get("result")

    def get_gold_top(self):
        return self._get("goldTop").get("result")

    def get_shop_master(self):
        return self._get("shopMaster").get("result").get("shopMaster")

    def get_shop_calendar_and_design(self):
        return self._get("shopCalendarAndDesign").get("result")

    def get_shop_holiday(self):
        return self._get("shopHoliday").get("result")

    def get_sp_big_banner(self):
        return self._get("spBigBanner").get("result")

    def get_sp_category_page(self):
        return self._get("spCategoryPage").get("result")

    def get_sp_item_page(self):
        return self._get("spItemPage").get("result")

    def get_sp_medama_category(self):
        return self._get("spMedamaCategory").get("result")

    def get_sp_medama_item(self):
        return self._get("spMedamaItem").get("result")

    def get_sp_small_banner(self):
        return self._get("spSmallBanner").get("result")

    def get_sp_top_page(self):
        return self._get("spTopPage").get("result")

    def get_sp_top_page_display(self) -> Optional[int]:
        node = self._get("spTopPageDisplay").get("result").get("spTopPageDisplay")
        return node.get("status") if node is not None else None

    def get_shop_status(self, status_key: str):
        return self._get(f"shopStatus/{status_key}").get("result")

    def get_operation_lead_time(self, id: Optional[int] = None):
        params = {"operationLeadTimeId": id} if id is not None else None
        return self._get("operationLeadTime", params).get("result").get("operationLeadTimeList")

    def get_ship_from(self, ship_from_id: Optional[int] = None):
        params = {"shipFromId": ship_from_id} if ship_from_id is not None else None
        return self._get("shipFrom", params).get("result")

    def get_signboard(self):
        return self._get("signboard")

    # ---- POST / Edit 方法 ----

    def edit_top_display(self, model):
        return self._post("topDisplay", {"updateModel": _to_dict(model)})

    def edit_shop_layout_image(self, model):
        return self._post("shopLayoutImage", {"insertModel": _to_dict(model)})

    def edit_shop_layout_common(self, request):
        return self._post("shopLayoutCommon", request)

    def edit_navi_button_info(self, request):
        return self._post("naviButtonInfo", request)

    def edit_navi_button(self, request):
        return self._post("naviButton", request)

    def edit_shop_area_soryo(self, model):
        return self._post("shopAreaSoryo", model)

    def edit_layout_text_large(self, model):
        return self._post("layoutTextLarge", model)

    def edit_gold_top(self, model):
        return self._post("goldTop", model)

    def edit_shop_calendar_and_design(self, model, clear_calendar: Optional[bool] = None):
        query = {"clearCalendar": str(clear_calendar).lower()} if clear_calendar is not None else None
        return self._post("shopCalendarAndDesign", model, query=query)

    def edit_shop_holiday(self, model):
        return self._post("shopHoliday", model)

    def edit_sp_big_banner(self, model):
        return self._post("spBigBanner", model)

    def edit_sp_category_page(self, model):
        return self._post("spCategoryPage", model)

    def edit_sp_item_page(self, model):
        return self._post("spItemPage", model)

    def edit_sp_medama_category(self, model):
        return self._post("spMedamaCategory", model)

    def edit_sp_medama_item(self, model):
        return self._post("spMedamaItem", model)

    def edit_sp_small_banner(self, model):
        return self._post("spSmallBanner", model)

    def edit_sp_top_page(self, model):
        return self._post("spTopPage", model)

    def edit_shop_status(self, status_key: str, status):
        return self._post(f"shopStatus/{status_key}", {"updateModel": _to_dict(status)})

    def edit_signboard(self, sp_signboard_url: str, pc_signboard_url: Optional[str] = None):
        inner = {"spSignboardUrl": sp_signboard_url}
        if pc_signboard_url is not None:
            inner["pcSignboardUrl"] = pc_signboard_url
        return self._post("signboard", {"inputModel": inner})

    # ---- C# 原名别名（Get*/Edit*） ----
    GetTopDisplay = get_top_display
    GetShopLayoutImage = get_shop_layout_image
    GetShopLayoutCommon = get_shop_layout_common
    GetNaviButtonInfo = get_navi_button_info
    GetNaviButton = get_navi_button
    GetLayoutTextSmall = get_layout_text_small
    GetLayoutLossLeader = get_layout_loss_leader
    GetLayoutItemMap = get_layout_item_map
    GetLayoutCategoryMap = get_layout_category_map
    GetShopCalendar = get_shop_calendar
    GetDelvdateMaster = get_delvdate_master
    GetDeliverySetInfo = get_delivery_set_info
    GetSoryoKbn = get_soryo_kbn
    GetShopAreaSoryo = get_shop_area_soryo
    GetDelvAreaMaster = get_delv_area_master
    GetLayoutTextLarge = get_layout_text_large
    GetGoldTop = get_gold_top
    GetShopMaster = get_shop_master
    GetShopCalendarAndDesign = get_shop_calendar_and_design
    GetShopHoliday = get_shop_holiday
    GetSpBigBanner = get_sp_big_banner
    GetSpCategoryPage = get_sp_category_page
    GetSpItemPage = get_sp_item_page
    GetSpMedamaCategory = get_sp_medama_category
    GetSpMedamaItem = get_sp_medama_item
    GetSpSmallBanner = get_sp_small_banner
    GetSpTopPage = get_sp_top_page
    GetSpTopPageDisplay = get_sp_top_page_display
    GetShopStatus = get_shop_status
    GetOperationLeadTime = get_operation_lead_time
    GetShipFrom = get_ship_from
    GetSignboard = get_signboard
    EditTopDisplay = edit_top_display
    EditShopLayoutImage = edit_shop_layout_image
    EditShopLayoutCommon = edit_shop_layout_common
    EditNaviButtonInfo = edit_navi_button_info
    EditNaviButton = edit_navi_button
    EditShopAreaSoryo = edit_shop_area_soryo
    EditLayoutTextLarge = edit_layout_text_large
    EditGoldTop = edit_gold_top
    EditShopCalendarAndDesign = edit_shop_calendar_and_design
    EditShopHoliday = edit_shop_holiday
    EditSpBigBanner = edit_sp_big_banner
    EditSpCategoryPage = edit_sp_category_page
    EditSpItemPage = edit_sp_item_page
    EditSpMedamaCategory = edit_sp_medama_category
    EditSpMedamaItem = edit_sp_medama_item
    EditSpSmallBanner = edit_sp_small_banner
    EditSpTopPage = edit_sp_top_page
    EditShopStatus = edit_shop_status
    EditSignboard = edit_signboard


def _to_dict(obj):
    if isinstance(obj, dict):
        return obj
    import dataclasses
    if dataclasses.is_dataclass(obj):
        from .._serialization import to_payload
        return to_payload(obj)
    return {"model": obj}


def _root_of(obj) -> str:
    """请求根元素名：C# 里各 BizModel 有各自的 XmlRoot。"""
    if isinstance(obj, dict):
        return "request"
    return obj.__class__.__name__
