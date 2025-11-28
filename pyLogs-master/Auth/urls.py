from django.urls import path
from django.contrib.auth.decorators import login_required
from . import views

urlpatterns = [
    path("login", views.sign_in, name="sign_in"),
    path("logout", views.sign_out, name="sign_out"),
    path("register", views.get_register, name="register"),
    path("post-register", views.post_register, name="post_register"),
    path("forgotpassword", views.get_forgotpassword, name="get_forgotpassword"),
    path("post-forgotpassword", views.post_forgotpassword, name="post_forgotpassword"),
    path("modal-user", login_required(views.get_user_modal), name="modal_user"),
    path("users/", login_required(views.UserView.as_view()), name="users"),
    path("customers/", login_required(views.CustomerView.as_view()), name="customers"),
    path("modal-customer/", login_required(views.CustomerView.get_customer_modal), name="modal_customer"),
    path("profile/", login_required(views.ProfileView.as_view()), name="profile"),
]
