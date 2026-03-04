from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    # Task URLs
    path('task/create/', views.create_task_view, name='create_task'),
    path('task/<int:task_id>/update/', views.update_task_view, name='update_task'),
    path('task/<int:task_id>/delete/', views.delete_task_view, name='delete_task'),
]
