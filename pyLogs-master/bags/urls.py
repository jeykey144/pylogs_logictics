from django.urls import path
from django.contrib.auth.decorators import login_required
from .views import BagView, PrintView, ExportView

app_name = "bags"
urlpatterns = [
    path("", login_required(BagView.as_view()), name="list"),
    path("delete/<pk>/", login_required(BagView.bag_delete), name="delete"),
    path("detail/", login_required(BagView.bag_detail), name="detail"),
    path("update/", login_required(BagView.bag_update), name="update"),
    path("print/", login_required(PrintView.as_view()), name="print"),
    path("export/", login_required(ExportView.as_view()), name="export"),
    path("updates/<bag_status>/", login_required(BagView.status_update), name="updates"),
]
