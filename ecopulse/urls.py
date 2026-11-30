from django.contrib import admin
from django.urls import path
from monitoring import views
urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.dashboard, name="dashboard"),
    path("api/readings/", views.ingest_reading, name="ingest_reading"),
    path("api/summary/", views.summary_api, name="summary_api"),
    path("api/alerts/", views.alerts_api, name="alerts_api"),
    path("alerts/<int:alert_id>/acknowledge/", views.acknowledge_alert, name="acknowledge_alert"),
]
