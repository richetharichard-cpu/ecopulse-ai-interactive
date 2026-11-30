from django.db import models

class Site(models.Model):
    name = models.CharField(max_length=120)
    business_type = models.CharField(max_length=100, blank=True)
    electricity_rate = models.FloatField(default=8.0)  # INR per kWh
    water_rate = models.FloatField(default=25.0)       # INR per kL
    def __str__(self): return self.name

class Device(models.Model):
    RESOURCE_CHOICES = [("electricity","Electricity"),("water","Water"),("waste","Waste")]
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name="devices")
    device_id = models.CharField(max_length=80, unique=True)
    resource_type = models.CharField(max_length=20, choices=RESOURCE_CHOICES)
    location = models.CharField(max_length=120, blank=True)
    unit = models.CharField(max_length=20)
    active = models.BooleanField(default=True)
    last_seen = models.DateTimeField(null=True, blank=True)
    def __str__(self): return self.device_id

class Reading(models.Model):
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="readings")
    value = models.FloatField()
    recorded_at = models.DateTimeField()
    class Meta:
        ordering = ["-recorded_at"]
        indexes = [models.Index(fields=["device", "recorded_at"])]

class Alert(models.Model):
    SEVERITIES = [("critical","Critical"),("high","High"),("medium","Medium"),("low","Low")]
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name="alerts")
    device = models.ForeignKey(Device, on_delete=models.SET_NULL, null=True, blank=True)
    resource_type = models.CharField(max_length=20)
    severity = models.CharField(max_length=12, choices=SEVERITIES)
    title = models.CharField(max_length=180)
    message = models.TextField()
    recommendation = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    acknowledged = models.BooleanField(default=False)
    class Meta:
        ordering = ["-created_at"]
