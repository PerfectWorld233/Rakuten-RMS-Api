"""商品API 2.0 使用示例。"""

import os

from rakuten_rms import ServiceProvider
from rakuten_rms.models.item import (
    ArticleNumber,
    ItemType,
    SearchCondition,
    UpsertItem,
    Variant,
)

sp = ServiceProvider(
    os.environ.get("RAKUTEN_SERVICE_SECRET", "SPxxxx"),
    os.environ.get("RAKUTEN_LICENSE_KEY", "SLxxxx"),
)
api = sp.get_item_api20()

# 1) 按管理番号取商品
item = api.get("MY-ITEM-001")
if item:
    print(item.title, item.itemType)

# 2) 搜索（自动分页）
for hit in api.search_all(SearchCondition(itemType=ItemType.NORMAL, hits=50)):
    if hit.item:
        print(hit.item.manageNumber, hit.item.title)

# 3) 注册/全量更新商品（Upsert）
new_item = UpsertItem(
    manageNumber="MY-ITEM-002",
    title="测试商品",
    itemType=ItemType.NORMAL,
    genreId="123456",
    variants={
        "sku-1": Variant(
            standardPrice="1980",
            articleNumber=ArticleNumber(value="4901234567890"),
        )
    },
)
result = api.upsert("MY-ITEM-002", new_item)
print("upsert errors:", result.errors)
