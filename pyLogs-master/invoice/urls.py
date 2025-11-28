from django.urls import path
from django.contrib.auth.decorators import login_required
from .views import InvoiceView, ExportView, OfficialGoodsInvoiceView, OfficialGoodsExportView

app_name = "invoice"
urlpatterns = [
    path("", login_required(InvoiceView.as_view()), name="list"),
    path("detail/", login_required(InvoiceView.detail), name="detail"),
    path("print/", login_required(InvoiceView.print), name="print"),
    path("export/", login_required(ExportView.as_view()), name="export"),
    path("invoice-delete/<pk>/", login_required(InvoiceView.invoice_delete), name="invoice_delete"),
    path("order-delete/<pk>/", login_required(InvoiceView.order_delete), name="order_delete"),
    path("order-add/", login_required(InvoiceView.order_add), name="order_add"),
    path("get-modal/<pk>/", login_required(InvoiceView.get_modal), name="get_modal"),
    path("update-modal/", login_required(InvoiceView.update_modal), name="update_modal"),

    # Official Goods Invoice
    path("official-goods", login_required(OfficialGoodsInvoiceView.as_view()), name="official_goods_list"),
    path("official-goods-invoice-delete/<pk>/", login_required(OfficialGoodsInvoiceView.invoice_delete),
         name="official_goods_invoice_delete"),
    path("official-goods-get-modal/<pk>/", login_required(OfficialGoodsInvoiceView.get_modal), name="official_goods_get_modal"),
    path("official-goods-update-modal/", login_required(OfficialGoodsInvoiceView.update_modal), name="official_goods_update_modal"),
    path("official-goods-detail/", login_required(OfficialGoodsInvoiceView.detail), name="official_goods_detail"),
    path("official-goods-order-delete/<pk>/", login_required(OfficialGoodsInvoiceView.order_delete), name="official_goods_order_delete"),
    path("official-goods-order-add/", login_required(OfficialGoodsInvoiceView.order_add), name="official_goods_order_add"),
    path("official-goods-print/", login_required(OfficialGoodsInvoiceView.print), name="official_goods_print"),
    path("official-goods-export/", login_required(OfficialGoodsExportView.as_view()), name="official_goods_export"),
]
