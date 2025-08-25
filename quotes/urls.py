from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_quote, name='add_quote'),
    path('top/', views.top_quotes, name='top_quotes'),
    path('quotes/', views.list_quotes, name='list_quotes'),
    path('vote/<int:quote_id>/<str:action>/', views.vote, name='vote'),
    path('edit/<int:quote_id>/', views.edit_weight, name='edit_weight'),
] 