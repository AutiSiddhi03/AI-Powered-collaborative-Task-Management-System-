from django.urls import path 
from . import views
from .views import dashboard
from .api_views import TodoListCreateAPI, TodoDetailAPI

urlpatterns = [
    path('',views.home,name="home"),
    path('dashboard/', dashboard, name='dashboard'),
    path("register/",views.register_user,name="register"),
    path("login/",views.login_user,name="login"),
    path("logout/",views.logout_user,name="logout"),
    path("todo/add/", views.add_todo, name="add_todo"),
    path("todo/edit/<int:id>/", views.edit_todo, name="edit_todo"),
    path("todo/delete/<int:id>/", views.delete_todo, name="delete_todo"),
    path('toggle/<int:id>/', views.toggle_task, name='toggle_task'),
    path('api/todos/', TodoListCreateAPI.as_view(), name='api_todos'),
    path('api/todos/<int:id>/', TodoDetailAPI.as_view(), name='api_todo_detail'),
    path('task/<int:id>/', views.task_detail, name='task_detail'),
    path('todo/status/<int:id>/<str:new_status>/', views.change_status, name='change_status'),
    path("analytics/", views.analytics_dashboard, name="analytics"),

]