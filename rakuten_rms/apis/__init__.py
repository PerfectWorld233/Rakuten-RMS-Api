"""按 RMS WEB API 分类组织的客户端（覆盖原库全部 API 分类）。"""

from .bundle_api import ItemBundleClient
from .cabinet_api import CabinetAPIClient
from .category20_api import CategoryAPI20Client
from .category_v1_api import CategoryAPIClient
from .coupon_api import CouponAPIClient
from .inquiry_api import InquiryManagementClient
from .inventory_api import InventoryClient
from .item_api import ItemAPI20Client
from .item_v1_api import ItemAPIClient
from .license_api import LicenseManagementClient
from .navigation_api import NavigationAPI20Client
from .order_api import RakutenPayOrderClient
from .product_api import ProductAPIClient
from .purchase_api import PurchaseItemClient
from .reserve_api import ReserveAPIClient
from .shop_api import ShopAPIClient, ShopApiException
from .shop_page_api import ShopPageAPIClient

__all__ = [
    "ItemAPI20Client",
    "RakutenPayOrderClient",
    "CategoryAPI20Client",
    "InventoryClient",
    "ItemBundleClient",
    "LicenseManagementClient",
    "NavigationAPI20Client",
    "PurchaseItemClient",
    "ReserveAPIClient",
    "ShopPageAPIClient",
    "InquiryManagementClient",
    "CabinetAPIClient",
    "CategoryAPIClient",
    "CouponAPIClient",
    "ItemAPIClient",
    "ProductAPIClient",
    "ShopAPIClient",
    "ShopApiException",
]
