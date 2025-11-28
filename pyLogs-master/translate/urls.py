from django.urls import path
from django.contrib.auth.decorators import login_required
from .views import TranslateView

app_name = "translate"
urlpatterns = [
    path("", login_required(TranslateView.as_view()), name="trans"),
]
