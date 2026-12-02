
from django.urls import path
from . import views

urlpatterns = [
    path("new/", views.board_create, name="board_create"),
    path("save/<int:pk>/", views.save_pin, name="save_pin"),
    path("u/<str:username>/", views.board_list, name="board_list"),
    path(
        "u/<str:username>/<slug:slug>/",
        views.board_detail,
        name="board_detail"
    ),
]
