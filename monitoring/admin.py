from django.contrib import admin
from .models import Site, Device, Reading, Alert

@admin.register(Site)
class SiteAdmin(admin.ModelAdmin):
    list_display = ("name", "business_type", "electricity_rate", "water_rate")
    search_fields = ("name", "business_type")

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ("device_id", "site", "resource_type", "location", "active", "last_seen")
    list_filter = ("resource_type", "active", "site")
    search_fields = ("device_id", "location")

@admin.register(Reading)
class ReadingAdmin(admin.ModelAdmin):
    list_display = ("device", "value", "recorded_at")
    list_filter = ("device__resource_type",)
    date_hierarchy = "recorded_at"

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ("title", "site", "resource_type", "severity", "acknowledged", "created_at")
    list_filter = ("severity", "resource_type", "acknowledged")
    search_fields = ("title", "message")
