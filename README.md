# Rakuten RMS API — Python 版

楽天 RMS WEB API 的**纯 Python 客户端**，从 .NET 库 [Rakuten.RMS.Api](https://github.com/JakeJP/Rakuten.RMS.Api) 重写而来，去掉了 `pythonnet` 依赖，只用 `requests` + 标准库。

> 本项目与乐天公司无关，仅供有正式契约的开发者使用。API 端点、认证方式与 C# 原库完全一致。

## 实现范围

覆盖 C# 原库**全部 18 个 API 客户端**（15+ 个分类）。JSON 系与 XML 系都支持。

### JSON 系

| API | ServiceProvider 方法 | 客户端类 |
|---|---|---|
| 楽天ペイ受注API 2.0 | `get_rakuten_pay_order_api()` | `RakutenPayOrderClient` |
| 商品API 2.0 | `get_item_api20()` | `ItemAPI20Client` |
| 在庫API 2.0 / 2.1 | `get_inventory_api20()` / `get_inventory_api21()` | `InventoryClient` |
| カテゴリAPI 2.0 | `get_category_api20()` | `CategoryAPI20Client` |
| 組み合わせ商品(BTO) | `get_item_bundle_api()` | `ItemBundleClient` |
| ジャンル・属性検索 2.0 | `get_navigation_api20()` | `NavigationAPI20Client` |
| ライセンス管理 | `get_license_management_api()` | `LicenseManagementClient` |
| 購入商品API | `get_purchase_item_api()` | `PurchaseItemClient` |
| 予約・定期購入 | `get_reserve_api()` | `ReserveAPIClient` |
| ショップページ | `get_shop_page_api()` | `ShopPageAPIClient` |
| 問い合わせ管理 | `get_inquiry_management_api()` | `InquiryManagementClient` |

### XML 系

| API | ServiceProvider 方法 | 客户端类 |
|---|---|---|
| R-Cabinet（画像管理） | `get_cabinet_api()` | `CabinetAPIClient` |
| カテゴリAPI 1.0 | `get_category_api()` | `CategoryAPIClient` |
| クーポンAPI | `get_coupon_api()` | `CouponAPIClient` |
| 商品API 1.0 | `get_item_api()` | `ItemAPIClient` |
| 商品検索API 2.0 | `get_product_api()` | `ProductAPIClient` |
| ショップAPI（店舗装修） | `get_shop_api()` | `ShopAPIClient` |

## 安装

从 PyPI 安装：

```bash
pip install rms-web-api
```

从源码安装：

```bash
pip install -r requirements.txt
```

## 快速开始

```python
from rakuten_rms import ServiceProvider

sp = ServiceProvider("SPxxxxxxxx", "SLxxxxxxxx")
# 也支持单参数 "SPxxxxxxxx:SLxxxxxxxx"

# 订单
orders = sp.get_rakuten_pay_order_api().get_order(["367312-20260220-0413208662"])

# 商品
item = sp.get_item_api20().get("MY-ITEM-001")

# 库存（2.0 / 2.1 用同一个类，仅端点版本不同）
inv = sp.get_inventory_api20().get("MY-ITEM-001", "sku-001")

# 分类树
cats = sp.get_category_api20().get_all_category_set()

# 图片上传（XML API，multipart）
fid = sp.get_cabinet_api().insert_file(123, "photo", open("a.png", "rb").read())
```

认证头与原生写法一致：`ESA {base64(serviceSecret:licenseKey)}`。

## 命名约定

每个 API 方法都提供两种命名，**功能完全相同**：

- Pythonic：`get_order()` / `search_all()`
- C# 原名兼容：`GetOrder()` / `SearchAll()`（方便从 pythonnet 版本迁移）

## 模型层

- **JSON 系**：所有请求/响应模型都是 `dataclass`，字段与 RMS API 的 JSON 键一一对应（保留驼峰/帕塞尔原名）。`None` 自动忽略、枚举输出字符串、日期按字段格式输出、响应递归还原为强类型对象。
- **XML 系**：通过 `xml_codec` 提供 C# `XmlSerializer` 等价语义（`XmlRoot`/`XmlElement`/`XmlArray`/`XmlArrayItem`）。响应既能映射成 dataclass，也能用 `XmlNode` 动态对象点访问任意字段（ShopAPI 等字段极多的场景不丢数据）。

传参既可用 dataclass，也可用裸 `dict`：

```python
api.search_order({"dateType": 1, "orderProgressList": [300]})
```

XML 系的分页方法（`search_all` / `get_all_folders` 等）是生成器，直接迭代即可：

```python
for f in sp.get_cabinet_api().get_all_folders(page_size=100):
    print(f.FolderId, f.FolderName)
```

## 错误处理

```python
from rakuten_rms import (
    RakutenRMSApiException, ErrorResponseException,
    XmlStatusException, ValidationError,
)

try:
    api.get_order(["..."])
except ErrorResponseException as e:
    print(e.http_status, e.errors)       # HTTP 4xx/5xx
except XmlStatusException as e:
    print(e.status)                       # XML API status=NG
except (RakutenRMSApiException, ValidationError) as e:
    print(e.message, e.error)             # 业务错误 / 通信失败 / 本地校验
```

ShopAPI 另有 `ShopApiException`（`resultCode != N000` 时抛出，含 `last_result`）。

### HTTP 200 体内的业务错误（v0.4 新增）

RMS 有些错误不体现在 HTTP 状态码，而是包在 **200 响应体**里（见接口文档 6.1 节）：C# 原库对 2xx 直接反序列化、不抛异常，由调用方自己检查。这类错误极易被当成"没有数据"。v0.4 起由传输层统一检查，所有 JSON client 自动覆盖：

| 错误结构 | 家族 | 触发条件 |
|---|---|---|
| `{"errors": [{"code","message"}]}` | JSON 通用（ResultBase） | `errors` 非空 |
| `{"MessageModelList": [...]}` | 楽天ペイ受注系 | 某条 `messageType == "ERROR"` |
| `{"Results": {"errorCode","message"}}` | 受注通用错误体 | 有 `errorCode` 或 `message` |

- 只把 `ERROR` 当错误；`INFO` / `WARNING` 放行（`errors: []` 也不报）。
- 命中即抛 `RakutenRMSApiException`，`e.error` 保存原始响应体，`e.message` 汇总所有错误。
- **关闭方式**：`ServiceProvider(..., check_business_errors=False)`。关闭后 2xx 原样返回，行为与 C# 原库一致，由你自己检查（可用 `find_business_errors(data)` 判断）。

```python
from rakuten_rms import ServiceProvider, find_business_errors

sp = ServiceProvider("SPxxxx", "SLxxxx", check_business_errors=False)
data = sp.get_rakuten_pay_order_api().search_order({...})
errs = find_business_errors(data)   # 手动检查
```

> XML 系 API（Cabinet/Coupon/Product/Shop 等）的 `systemStatus=NG` / `resultCode!=N000` 检查在各自 client 中完成，不受此开关影响。

### get_order 自动分批（v0.4 新增）

文档 5.2 规定单次最多 100 个订单号。`get_order()` 现在自动按 100 切块请求并合并结果，超长列表不再需要手动分批：

```python
orders = sp.get_rakuten_pay_order_api()
resp = orders.get_order(order_numbers)          # 250 单 → 自动 3 次请求
print(len(resp.OrderModelList))                 # 合并后的全部订单
resp = orders.get_order(order_numbers, batch_size=50)  # 自定义批大小
```

空列表不发请求、直接返回空响应；任一批出现业务错误立即抛异常，不会静默返回部分结果。

## 限流与重试（v0.3 新增）

RMS 的硬约束是**每店铺 1 req/sec、3600 req/hour，且进程内所有任务共享**。超限不会立即拒绝，而是静默排队约 30 秒后返回 503。客户端默认已内置：

- **进程级共享限流**：同一店铺（认证 token）下的所有 `ServiceProvider`、所有 API client、JSON 与 XML 两类请求，共用同一个令牌桶（1 rps + 小时滑动窗口）。同一 provider 下所有 client 还复用同一个 `requests.Session` 连接池。
- **自动退避重试**：429 / 5xx（500/502/503/504）自动重试，优先按响应的 `Retry-After` 头等待，否则指数退避（`base × 2^n` + 抖动，默认基数 1s、上限 30s、最多重试 3 次）。4xx（除 429）不重试。
- **网络异常重试**：连接超时、连接中断等 `ConnectionError` 也按指数退避重试。

可调参数（构造 `ServiceProvider` 时传入）：

```python
sp = ServiceProvider(
    "SPxxxx", "SLxxxx",
    requests_per_second=1.0,   # 每秒请求数，默认 1
    requests_per_hour=3600,    # 每小时请求数，默认 3600
    max_retries=3,             # 429/5xx 最大重试次数
    backoff_base=1.0,          # 指数退避基数（秒）
    backoff_cap=30.0,          # 单次退避上限（秒）
)
```

> 注意：默认参数严格对齐 RMS 官方约束，**除非你确认该店铺已申请更高配额，否则不要调高 `requests_per_second`**，否则仍会被服务端限流。

## 示例与测试

```bash
# 离线自检（无需密钥、不联网）—— 81 个测试
python -m unittest tests/test_offline.py tests/test_extended.py tests/test_ratelimit.py tests/test_p1_optimizations.py -v

# 使用示例（需填密钥）
python examples/order_example.py
python examples/item_example.py
```

## 目录结构

```
rakuten_rms/
├── __init__.py            # ServiceProvider / 异常 / 传输导出
├── service_provider.py    # 认证入口 + 18 个客户端工厂
├── transport.py           # JsonTransport + XmlTransport + 限速 + 退避重试 + 错误处理
├── ratelimit.py           # 进程级共享令牌桶（1 rps / 3600 h）+ Retry-After 解析
├── business_errors.py     # 200-body 业务错误统一识别（errors/MessageModelList/Results）
├── exceptions.py          # 异常体系（含 XmlStatusException）
├── _serialization.py      # dataclass <-> JSON 通用转换
├── xml_codec.py           # XML <-> dataclass/XmlNode 通用转换
├── models/
│   ├── common.py order.py item.py          # 原有
│   ├── inventory.py category20.py bundle.py navigation.py
│   ├── license.py reserve.py shippage.py inquiry.py
│   ├── cabinet.py coupon.py category_v1.py item_v1.py product.py
└── apis/
    ├── order_api.py item_api.py            # 原有
    ├── inventory_api.py category20_api.py bundle_api.py navigation_api.py
    ├── license_api.py purchase_api.py reserve_api.py shop_page_api.py inquiry_api.py
    ├── cabinet_api.py coupon_api.py category_v1_api.py item_v1_api.py
    └── product_api.py shop_api.py
```

## 说明

1. **未联网实测**：没有真实密钥，未对 RMS 服务器发过实际请求。端点 URL、HTTP 方法、请求体结构逐行对照 C# 源码编写，建议拿到密钥后先跑 `examples/` 里的示例验证。
2. **ShopAPI**：30+ 个端点用 `XmlNode` 动态承载响应（不逐字翻译 30+ 个 BizModel），字段不丢失但无静态类型提示；请求用 dict 直接构造 XML。
3. **XML 的 multipart 上传**（Cabinet 的 `insert_file`/`update_file`、Inquiry 的 `post_attachment`）已实现，但 C# 用 XmlSerializer 生成 xml 字段，边界细节建议实测微调。
