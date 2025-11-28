from django.urls import path
from django.contrib.auth.decorators import login_required
from .views import (ConfigView, WarehouseView, WarehouseCreateView, DeliveryView, PurchaseFeeView,
                    TallyFeeView, PayOnBehalfFeeView, BankView, CashInView, CashOutView)

app_name = "config"
urlpatterns = [
    path("", login_required(ConfigView.as_view()), name="index"),
    path("warehouse/", login_required(WarehouseView.as_view()), name="warehouse"),
    path("warehouse-create/", login_required(WarehouseCreateView.as_view()), name="warehouse-create"),
    path("delivery/", login_required(DeliveryView.as_view()), name="delivery"),
    path("delivery-update/", login_required(DeliveryView.update), name="delivery-update"),
    path("delivery-delete/<pk>/", login_required(DeliveryView.delete), name="delivery-delete"),
    path("delivery-modal/", login_required(DeliveryView.get_delivery_modal), name="delivery-modal"),
    path("purchasefee/", login_required(PurchaseFeeView.as_view()), name="purchasefee"),
    path("tallyfee/", login_required(TallyFeeView.as_view()), name="tallyfee"),
    path("tallyfee-edit/", login_required(TallyFeeView.edit), name="tallyfee-edit"),
    path("tallyfee-delete/<pk>/", login_required(TallyFeeView.delete), name="tallyfee-delete"),
    path("payonbehalffee/", login_required(PayOnBehalfFeeView.as_view()), name="payonbehalffee"),
    path("payonbehalffee-edit/", login_required(PayOnBehalfFeeView.edit), name="payonbehalffee-edit"),
    path("payonbehalffee-delete/<pk>/", login_required(PayOnBehalfFeeView.delete), name="payonbehalffee-delete"),
    path("bank/", login_required(BankView.as_view()), name="bank"),
    path("bank-update/", login_required(BankView.update), name="bank-update"),
    path("bank-delete/<pk>/", login_required(BankView.delete), name="bank-delete"),
    path("cash-in/", login_required(CashInView.as_view()), name="cash_in"),
    path("cash-in-export/", login_required(CashInView.export), name="cash_in_export"),
    path("cash-in-print/<pk>/", login_required(CashInView.print), name="cash_in_print"),
    path("cash-out/", login_required(CashOutView.as_view()), name="cash_out"),
    path("cash-out-export/", login_required(CashOutView.export), name="cash_out_export"),
    path("cash-out-print/<pk>/", login_required(CashOutView.print), name="cash_out_print"),
]
