from django.urls import path
from . import views

urlpatterns = [
    # HTML views (default)
    path('', views.pedido_list_html, name='pedido-list-html'),
    path('<int:pedido_id>/', views.pedido_detail_html, name='pedido-detail-html'),
    # JSON API endpoints
    path('api/', views.pedido_list, name='pedido-list'),
    path('api/<int:pedido_id>/', views.pedido_detail, name='pedido-detail'),
    path('api/create/', views.pedido_create, name='pedido-create'),
    path('api/<int:pedido_id>/delete/', views.pedido_delete, name='pedido-delete'),
]
