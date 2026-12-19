"""扩展 API 使用示例（库存 / 分类 / Cabinet / 商品検索 / Shop）。

用前请设置环境变量 RMS_SERVICE_SECRET / RMS_LICENSE_KEY，
或直接改下面的 ServiceProvider 参数。切勿把密钥写进代码库。
"""

import os

from rakuten_rms import ServiceProvider

sp = ServiceProvider(
    os.environ.get("RMS_SERVICE_SECRET", "SPxxxxxxxx"),
    os.environ.get("RMS_LICENSE_KEY", "SLxxxxxxxx"),
)


def example_inventory():
    inv = sp.get_inventory_api20()
    # 查单个 SKU 库存
    status = inv.get("manage-001", "sku-001")
    print("库存:", status.quantity)
    # 更新为绝对值
    inv.upsert("manage-001", "sku-001", "ABSOLUTE", 100)
    # 批量更新（2.1 支持 operationLeadTime / shipFromIds）
    inv21 = sp.get_inventory_api21()
    inv21.bulk_upsert([
        {"manageNumber": "manage-001", "variantId": "sku-001", "mode": "ABSOLUTE", "quantity": 50},
    ])


def example_category():
    cat = sp.get_category_api20()
    # 全部分类集
    for cs in cat.get_all_category_set():
        print("分类集:", cs.categorySetId, cs.title)
    # 某商品的分类映射
    mapping = cat.get_item_mappings("manage-001")
    print("映射:", mapping.categoryIds)


def example_cabinet():
    cab = sp.get_cabinet_api()
    # 分页枚举所有文件夹
    for folder in cab.get_all_folders(page_size=100):
        print("文件夹:", folder.FolderId, folder.FolderName)
    # 上传图片
    with open("image.png", "rb") as f:
        file_id = cab.insert_file(folder_id=1, file_name="photo.png", file_bytes=f.read())
    print("上传文件ID:", file_id)


def example_product_search():
    prod = sp.get_product_api()
    for p in prod.search_all("keyword"):  # 内置分页
        print("商品:", p.productId, p.productName)


def example_shop():
    shop = sp.get_shop_api()
    top = shop.get_top_display()
    print("TOP页:", top.get("title") if top else None)
    # 出错时 last_result 保留最后一次响应
    print("resultCode:", shop.last_result.get("resultCode") if shop.last_result else None)


if __name__ == "__main__":
    # 按需取消注释；默认不执行任何联网调用
    # example_inventory()
    # example_category()
    # example_cabinet()
    # example_product_search()
    # example_shop()
    print("示例已加载，取消 main 中对应函数的注释即可运行（需真实密钥）。")
