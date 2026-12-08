from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView
from . import views
from .forms import SuperuserLoginForm

app_name = "shop"

urlpatterns = [
    path("", views.index, name="index"),
    path("model/<str:slug>/", views.detail, name="detail"),
    path("manage/", views.dashboard, name="dashboard"),
    path("upload/", views.upload, name="upload"),
    path("manage/upload/", RedirectView.as_view(pattern_name="shop:upload")),  # old address
    path("manage/edit/<int:pk>/", views.edit, name="edit"),
    path("manage/delete/<int:pk>/", views.delete, name="delete"),
    path("manage/order/<int:pk>/toggle/", views.toggle_order, name="toggle_order"),
    path("manage/login/", auth_views.LoginView.as_view(template_name="shop/login.html", authentication_form=SuperuserLoginForm), name="login"),
    path("manage/logout/", auth_views.LogoutView.as_view(), name="logout"),
]
