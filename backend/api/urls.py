from django.urls import path
from . import views

app_name = 'api'

urlpatterns = [
    path('v1/login/', views.login_view, name='login'),
    path('v1/register/', views.register_view, name='register'),
    path('v1/logout/', views.logout_view, name='logout'),
    path('v1/ingest/', views.ingest_view, name='ingest'),
    path('v1/run-sim/', views.run_sim_view, name='run-sim'),
    path('v1/run-npv/', views.run_npv_view, name='run-npv'),
]
