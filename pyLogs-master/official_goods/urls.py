from django.urls import path
from django.contrib.auth.decorators import login_required
from .views import OfficialGoodsView, OfficialGoodsImportedCNWHView, OfficialGoodsExportedCNWHView, \
    OfficialGoodsImportedVNWHView, OfficialGoodsToDeliverView, OfficialGoodsLOCIView, PrintView
from invoice.views import InvoiceView

app_name = "official_goods"
urlpatterns = [
    path("", login_required(OfficialGoodsView.as_view()), name="create"),
    path("list/", login_required(OfficialGoodsView.get_list), name="list"),
    path("export/", login_required(OfficialGoodsView.get_export), name="export"),
    path("delete/<pk>/", login_required(OfficialGoodsView.orders_delete), name="delete"),
    path("search", login_required(OfficialGoodsView.get_search), name="search"),
    path("search-taobao", login_required(OfficialGoodsView.get_search), name="search_taobao"),
    path("search-list/", login_required(OfficialGoodsView.get_search_list), name="search_list"),
    path("imported-cnwh/", login_required(OfficialGoodsImportedCNWHView.as_view()), name="imported-cnwh"),
    path("create-cnwh/", login_required(OfficialGoodsImportedCNWHView.create_cnwh), name="create-cnwh"),
    path("update-cnwh/", login_required(OfficialGoodsImportedCNWHView.status_update), name="update-cnwh"),
    path("list-cnwh/", login_required(OfficialGoodsView.list_cnwh), name="list_cnwh"),
    path("get-cnwh-modal/", login_required(OfficialGoodsView.get_cnwh_modal), name="get_cnwh_modal"),
    path("update-cnwh-modal/", login_required(OfficialGoodsView.update_cnwh_modal), name="update_cnwh_modal"),
    path("cnwh-export/", login_required(OfficialGoodsView.cnwh_export), name="cnwh_export"),
    path("exported-cnwh/", login_required(OfficialGoodsExportedCNWHView.as_view()), name="exported-cnwh"),
    path("update-exported-cnwh/", login_required(OfficialGoodsExportedCNWHView.status_update),
         name="update-exported-cnwh"),
    path("imported-vnwh/", login_required(OfficialGoodsImportedVNWHView.as_view()), name="imported-vnwh"),
    path("update-imported-vnwh/", login_required(OfficialGoodsImportedVNWHView.status_update),
         name="update-imported-vnwh"),
    path("to-deliver/", login_required(OfficialGoodsToDeliverView.as_view()), name="to-deliver"),  # Xuất trả khách
    path("to-deliver-modal/", login_required(OfficialGoodsToDeliverView.get_modal), name="to-deliver-modal"),
    path("loci/", login_required(OfficialGoodsLOCIView.as_view()), name="loci"),
    path("print/", login_required(PrintView.as_view()), name="print"),
]
