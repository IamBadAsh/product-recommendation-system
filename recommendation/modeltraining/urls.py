from django.urls import path
from . import views

app_name = "modeltraining"

urlpatterns = [
    # Page
    path("training/", views.model_training, name="training"),

    # Data sources
    path("sources/", views.get_user_sources, name="sources"),

    # Load dataset from selected DB view
    path("load-source-data/", views.load_source_data, name="load_source_data"),

    # Start ML training
    path("start-training/", views.start_training, name="start_training"),
]