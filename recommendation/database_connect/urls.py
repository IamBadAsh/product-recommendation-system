
from django.urls import path
from . import views

urlpatterns = [
    path('connect/', views.db_connect, name='db_connect'),
    path("test-connection/", views.test_connection),
    path("schema/", views.fetch_schema),
    path("view-data/", views.fetch_view_data),  # NEW
    path("save-connection/", views.save_connection, name="save_connection"),
]
