from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('chat/<int:user_id>/', views.home, name='chat_detail'),
    path('api/messages/<int:user_id>/', views.get_messages_api, name='get_messages_api'),
    path('api/messages/delete/<int:msg_id>/', views.delete_message_api, name='delete_message_api'),
    path('api/status/', views.update_status_api, name='update_status_api'),
    path('api/profile/', views.update_profile_api, name='update_profile_api'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='chat/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]