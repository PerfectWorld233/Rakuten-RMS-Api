"""楽天ペイ受注API 使用示例。

运行前设置环境变量或在本文件填入密钥（切勿把真实密钥写进代码提交）：
    export RAKUTEN_SERVICE_SECRET=SPxxxx
    export RAKUTEN_LICENSE_KEY=SLxxxx
"""

import os
from datetime import datetime, timedelta

from rakuten_rms import ServiceProvider
from rakuten_rms.models.order import (
    MessageModel,
    PaginationRequestModel,
    SearchOrderRequest,
    SortModel,
    UpdateOrderMemoRequest,
)

sp = ServiceProvider(
    os.environ.get("RAKUTEN_SERVICE_SECRET", "SPxxxx"),
    os.environ.get("RAKUTEN_LICENSE_KEY", "SLxxxx"),
)
api = sp.get_rakuten_pay_order_api()

# 1) 搜索最近 7 天、発送待ち(300) 的订单
req = SearchOrderRequest(
    dateType=1,
    startDatetime=datetime.now() - timedelta(days=7),
    endDatetime=datetime.now(),
    orderProgressList=[300],
    PaginationRequestModel=PaginationRequestModel(
        requestRecordsAmount=50,
        requestPage=1,
        SortModelList=[SortModel(sortColumn=1, sortDirection=2)],
    ),
)
result = api.search_order(req)
print(f"命中 {result.PaginationResponseModel.totalRecordsAmount} 笔")
for number in (result.orderNumberList or [])[:5]:
    print(" ", number)

# 2) 获取订单详情（单个）
if result.orderNumberList:
    order = api.get_order_one(result.orderNumberList[0])
    if order:
        print(order.orderNumber, order.totalPrice, "日元")
        for pkg in order.PackageModelList or []:
            for item in pkg.ItemModelList or []:
                print(f"  - {item.itemName} x{item.units}")

# 3) 更新ひとことメモ
api.update_order_memo(UpdateOrderMemoRequest(
    orderNumber="367312-20260220-0413208662",
    memo="已备货，明日发货",
))

# 4) 発送完了報告（伝票番号登録）
# from rakuten_rms.models.order import BasketidModel, ShippingModelForUpdate
# api.update_order_shipping("367312-20260220-0413208662", [
#     BasketidModel(basketId=123, ShippingModelList=[
#         ShippingModelForUpdate(shippingNumber="1234567890", deliveryCompany="1001")
#     ])
# ])
