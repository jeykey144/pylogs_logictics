from django.urls import path
from django.contrib.auth.decorators import login_required
from .views import OrderView, ContainerOrderView, OrderBagView, PrintView, OrderUpdateCustomerView, \
    OrderImportedCNWHView, OrderImportedVNWHView, OrderListView, OrderLOCIView, OrderToDeliverView

app_name = "orders"
urlpatterns = [
    path("default", login_required(OrderView.index), name="default"),
    path("", login_required(OrderView.as_view()), name="create"),
    path("list/", login_required(OrderListView.as_view()), name="list"),
    path("loci/", login_required(OrderLOCIView.as_view()), name="loci"),  # Bưu kiện không tên
    path("cont/", login_required(ContainerOrderView.as_view()), name="cont-create"),
    path("bag/", login_required(OrderBagView.as_view()), name="bag-create"),
    path("print/", login_required(PrintView.as_view()), name="print"),
    path("orders-delete/", login_required(OrderBagView.orders_delete), name="delete"),
    path("customer-update/", login_required(OrderUpdateCustomerView.as_view()), name="customer-update"),
    path("imported-cnwh/", login_required(OrderImportedCNWHView.as_view()), name="imported-cnwh"),
    path("update-cnwh/", login_required(OrderImportedCNWHView.status_update), name="update-cnwh"),
    path("imported-vnwh/", login_required(OrderImportedVNWHView.as_view()), name="imported-vnwh"),
    path("update-vnwh/", login_required(OrderImportedVNWHView.status_update), name="update-vnwh"),
    path("to-deliver/", login_required(OrderToDeliverView.as_view()), name="to-deliver"),  # Xuất trả khách
    path("to-deliver-modal/", login_required(OrderToDeliverView.get_modal), name="to-deliver-modal"),
]
