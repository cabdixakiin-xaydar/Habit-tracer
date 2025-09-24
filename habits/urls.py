from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'habits'
urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('registration/signup/', views.signup, name='signup'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('create_habit/', views.create_habit, name='create_habit'),
    path('toggle-completion/<int:completion_id>/', views.toggle_completion, name='toggle_completion'),
    path('history/', views.history, name='history'),
    path('history/<int:habit_id>/', views.history, name='habit_history'),
]