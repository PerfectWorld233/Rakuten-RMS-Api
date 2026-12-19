"""クーポン API 客户端（XML）。对应 C# CouponAPI.cs。

C# 版在 HandleResponse 中把 result.errors 转成 RakutenRMSApiException，这里对齐。
"""

from __future__ import annotations

from typing import Iterable, Optional

from .._serialization import to_payload
from ..exceptions import RakutenRMSApiException
from ..models import coupon as m
from ..xml_codec import from_xml, parse_xml, to_xml

BASE = "https://api.rms.rakuten.co.jp/es/1.0"


class CouponAPIClient:
    def __init__(self, provider):
        self._transport = provider.get_xml_transport()

    @staticmethod
    def _check_errors(data: dict) -> None:
        if not isinstance(data, dict):
            return
        errors = data.get("errors")
        if isinstance(errors, dict):
            errors = errors.get("error")
        if isinstance(errors, dict):
            errors = [errors]
        if errors:
            msg = ", ".join(f"{e.get('code')}:{e.get('message')}" for e in errors if isinstance(e, dict))
            raise RakutenRMSApiException(msg, error=errors)

    # ---- Coupon ----

    def issue(self, coupon: m.CouponToIssue | dict) -> m.IssuedCoupon:
        coupon_dict = coupon if isinstance(coupon, dict) else to_payload(coupon)
        body = {"__root__": "couponIssueRequest", "coupon": coupon_dict}
        data = parse_xml(self._transport.post(f"{BASE}/coupon/issue", xml_body=to_xml(body, root_tag="request"))).to_dict()
        self._check_errors(data)
        content = data.get("coupon") if isinstance(data, dict) else None
        return from_xml(m.IssuedCoupon, content)

    def update(self, coupon: m.Coupon | dict) -> None:
        coupon_dict = coupon if isinstance(coupon, dict) else to_payload(coupon)
        if not coupon_dict.get("couponCode"):
            raise ValueError("couponCode 为必填")
        body = {"__root__": "couponUpdateRequest", "coupon": coupon_dict}
        text = self._transport.post(f"{BASE}/coupon/update", xml_body=to_xml(body, root_tag="request"))
        self._check_errors(parse_xml(text).to_dict() if text else {})

    def delete(self, coupon_code: str) -> None:
        body = {"__root__": "couponDeleteRequest", "coupon": {"couponCode": coupon_code}}
        text = self._transport.post(f"{BASE}/coupon/delete", xml_body=to_xml(body, root_tag="request"))
        self._check_errors(parse_xml(text).to_dict() if text else {})

    def get(self, coupon_code: str) -> m.Coupon:
        data = parse_xml(self._transport.get(f"{BASE}/coupon/get", params={"couponCode": coupon_code})).to_dict()
        self._check_errors(data)
        return from_xml(m.Coupon, data.get("coupon"))

    def search(self, condition: m.SearchCondition | dict) -> list[m.Coupon]:
        params = condition.to_query_params() if isinstance(condition, m.SearchCondition) else dict(condition)
        data = parse_xml(self._transport.get(f"{BASE}/coupon/search", params=params)).to_dict()
        self._check_errors(data)
        coupons_node = data.get("coupons")
        coupons = coupons_node.get("coupon") if isinstance(coupons_node, dict) else None
        if isinstance(coupons, dict):
            coupons = [coupons]
        return [from_xml(m.Coupon, c) for c in (coupons or [])]

    def search_all(self, condition: m.SearchCondition) -> Iterable[m.Coupon]:
        cond = condition
        while True:
            data = parse_xml(
                self._transport.get(f"{BASE}/coupon/search", params=cond.to_query_params())
            ).to_dict()
            self._check_errors(data)
            coupons_node = data.get("coupons")
            coupons = coupons_node.get("coupon") if isinstance(coupons_node, dict) else None
            if isinstance(coupons, dict):
                coupons = [coupons]
            for c in coupons or []:
                yield from_xml(m.Coupon, c)
            all_count = int(data.get("allCount") or 0)
            hits = cond.hits or 30
            page = cond.page or 1
            if all_count <= hits * page:
                break
            cond.page = page + 1

    # ---- ThanksCoupon ----

    def issue_thanks_coupon(self, coupon: m.ThanksCouponToIssue | dict) -> Optional[int]:
        body = coupon if isinstance(coupon, dict) else to_payload(coupon)
        data = parse_xml(self._transport.post(f"{BASE}/thankscoupon", xml_body=to_xml(body, root_tag="thanksCoupon"))).to_dict()
        self._check_errors(data)
        return from_xml(m.ThanksCouponId, data).thanksCouponId

    def update_thanks_coupon(self, thanks_coupon_id: int, coupon: m.ThanksCouponToIssue | dict) -> Optional[int]:
        body = coupon if isinstance(coupon, dict) else to_payload(coupon)
        data = parse_xml(
            self._transport.request("PUT", f"{BASE}/thankscoupon/{thanks_coupon_id}", xml_body=to_xml(body, root_tag="thanksCoupon"))
        ).to_dict()
        self._check_errors(data)
        return from_xml(m.ThanksCouponId, data).thanksCouponId

    def stop_thanks_coupon(self, thanks_coupon_id: int) -> Optional[int]:
        data = parse_xml(
            self._transport.request("PUT", f"{BASE}/thankscoupon/{thanks_coupon_id}/issuestatus/stop")
        ).to_dict()
        self._check_errors(data)
        return from_xml(m.ThanksCouponId, data).thanksCouponId

    def get_thanks_coupon(self, thanks_coupon_id: int) -> m.ThanksCoupon:
        data = parse_xml(self._transport.get(f"{BASE}/thankscoupon/{thanks_coupon_id}")).to_dict()
        self._check_errors(data)
        return from_xml(m.ThanksCoupon, data.get("thanksCoupon"))

    def search_thanks_coupon(self, condition: Optional[m.SearchThanksCouponCondition | dict] = None) -> list[m.ThanksCoupon]:
        params = (
            condition.to_query_params()
            if isinstance(condition, m.SearchThanksCouponCondition)
            else dict(condition or {})
        )
        text = self._transport.get(f"{BASE}/thankscoupons", params=params)
        if not text:
            return []
        data = parse_xml(text).to_dict()
        self._check_errors(data)
        node = data.get("thanksCoupons")
        items = node.get("thanksCoupon") if isinstance(node, dict) else None
        if isinstance(items, dict):
            items = [items]
        return [from_xml(m.ThanksCoupon, c) for c in items or []]

    # ---- C# 原名别名 ----
    Issue = issue
    Update = update
    Delete = delete
    Get = get
    Search = search
    SearchAll = search_all
    IssueThanksCoupon = issue_thanks_coupon
    UpdateThanksCoupon = update_thanks_coupon
    StopThanksCoupon = stop_thanks_coupon
    GetThanksCoupon = get_thanks_coupon
    SearchThanksCoupon = search_thanks_coupon
