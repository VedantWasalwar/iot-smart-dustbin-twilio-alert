from django.urls import path

from .views import DataIngestView, LatestStatusView

urlpatterns = [
    path("data/", DataIngestView.as_view(), name="api_data"),
    path("status/", LatestStatusView.as_view(), name="api_status"),
]

