from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('menu/', views.menu_list, name='menu_list'),
    path('pos/', views.pos, name='pos'),
    path('pos/process/', views.process_transaction, name='process_transaction'),
    path('receipt/<int:transaction_id>/', views.receipt, name='receipt'),
    path('transactions/', views.transaction_history, name='transaction_history'),
    path('report/', views.report, name='report'),
]
