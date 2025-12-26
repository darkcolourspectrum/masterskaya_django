from django.urls import path
from . import views

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    
    path('clients/', views.ClientListView.as_view(), name='client_list'),
    path('clients/<int:pk>/', views.ClientDetailView.as_view(), name='client_detail'),
    path('clients/create/', views.ClientCreateView.as_view(), name='client_create'),
    path('clients/<int:pk>/update/', views.ClientUpdateView.as_view(), name='client_update'),
    
    path('appliances/create/', views.ApplianceCreateView.as_view(), name='appliance_create'),
    
    path('orders/<int:pk>/', views.RepairOrderDetailView.as_view(), name='repair_order_detail'),
    path('orders/create/', views.repair_order_create, name='repair_order_create'),
    path('orders/<int:pk>/update/', views.repair_order_update, name='repair_order_update'),
    path('orders/<int:pk>/generate-act/', views.generate_repair_act, name='generate_repair_act'),
    
    path('components/', views.ComponentListView.as_view(), name='component_list'),
    path('components/create/', views.ComponentCreateView.as_view(), name='component_create'),
    path('components/<int:pk>/update/', views.ComponentUpdateView.as_view(), name='component_update'),
    path('components/<int:pk>/purchase/', views.component_purchase, name='component_purchase'),
    
    path('api/client/<int:client_id>/appliances/', views.get_client_appliances, name='get_client_appliances'),
]
