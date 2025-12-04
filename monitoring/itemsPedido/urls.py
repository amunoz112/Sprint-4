from django.urls import path
from . import views

urlpatterns = [
    # JSON API endpoints
    path('api/', views.item_list, name='item-list'),
    path('api/<int:item_id>/', views.item_detail, name='item-detail'),
    path('api/create/', views.item_create, name='item-create'),
    path('api/<int:item_id>/delete/', views.item_delete, name='item-delete'),
    path('api/pedido/<int:pedido_id>/', views.item_list_by_pedido, name='item-list-by-pedido'),
    # HTML views
    path('', views.item_list_html, name='item-list-html'),
]

