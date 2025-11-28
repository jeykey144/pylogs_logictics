from django.urls import path
from django.contrib.auth.decorators import login_required
from .views import CashView, AmountView, TransactionView, WarehouseView, InventoryView, ConsignmentView, SaleView, \
    WHStaffView, OfficialGoodsConsignmentView

app_name = "statistic"
urlpatterns = [
    path("", login_required(CashView.as_view()), name="cash"),
    path("amount", login_required(AmountView.as_view()), name="amount"),
    path("transaction", login_required(TransactionView.as_view()), name="transaction"),
    path("warehouse", login_required(WarehouseView.as_view()), name="warehouse"),
    path("inventory", login_required(InventoryView.as_view()), name="inventory"),
    path('consignment', login_required(ConsignmentView.as_view()), name="consignment"),
    path('official-goods-consignment', login_required(OfficialGoodsConsignmentView.as_view()),
         name="official-goods-consignment"),
    path('sale', login_required(SaleView.as_view()), name="sale"),
    path('wh-staff', login_required(WHStaffView.as_view()), name="wh_staff"),
]
