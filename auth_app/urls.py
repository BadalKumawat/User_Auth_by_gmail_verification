from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('adminnn/', views.signup_view, name='signup'),
    path('login', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),
]