from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_user, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('dashboard/', views.author_dashboard, name='author_dashboard'),
    path('editor/', views.editor_dashboard, name='editor_dashboard'),
    path('reviewer/', views.reviewer_dashboard, name='reviewer_dashboard'),
    path('browse/', views.browse_journals, name='browse_journals'),
]