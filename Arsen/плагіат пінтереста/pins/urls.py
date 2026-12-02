from django.urls import path

from . import views

urlpatterns = [
    path("", views.pin_list, name="pin_list"),
    path("new/", views.pin_create, name="pin_create"),
    path("<int:pk>/", views.pin_detail, name="pin_detail"),
    path("<int:pk>/edit/", views.pin_edit, name="pin_edit"),
]
