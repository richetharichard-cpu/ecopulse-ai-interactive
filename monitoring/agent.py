from datetime import timedelta
from django.utils import timezone
from .models import Reading, Alert

def evaluate_reading(reading):
    """Explainable starter rules. Replace/augment with trained models after collecting data."""
    device = reading.device
    resource = device.resource_type
    now = reading.recorded_at
    recent = list(Reading.objects.filter(
        device=device, recorded_at__lt=now,
        recorded_at__gte=now-timedelta(days=7)
    ).order_by("-recorded_at").values_list("value", flat=True)[:24])
    baseline = sum(recent)/len(recent) if recent else None
    title = message = recommendation = severity = None

    if resource == "electricity" and baseline and reading.value > baseline * 1.30:
        pct = (reading.value/baseline - 1)*100
        title, severity = "Unusual electricity consumption", "high"
        message = f"Latest reading {reading.value:.2f} {device.unit} is {pct:.0f}% above the recent average of {baseline:.2f} {device.unit}."
        recommendation = "Check machine schedules, idle equipment and recent production changes. Compare with machine-level meters before concluding there is a fault."
    elif resource == "water" and reading.value > 0 and baseline is not None and baseline > 0 and reading.value > baseline * 1.5:
        pct = (reading.value/baseline - 1)*100
        title, severity = "Possible abnormal water flow", "critical"
        message = f"Latest water reading is {pct:.0f}% above the recent average."
        recommendation = "Inspect visible pipes, valves and tanks. Confirm whether cleaning or production activity explains the increase."
    elif resource == "waste" and reading.value >= 85:
        title, severity = "Waste bin nearing capacity", "medium"
        message = f"Bin fill level is {reading.value:.0f}%."
        recommendation = "Schedule collection and check whether recyclable waste can be separated."
    if not title:
        return None
    # Avoid creating repeated open alerts for the same device and title within 2 hours.
    duplicate = Alert.objects.filter(device=device, title=title, acknowledged=False,
        created_at__gte=timezone.now()-timedelta(hours=2)).first()
    if duplicate:
        return duplicate
    return Alert.objects.create(site=device.site, device=device, resource_type=resource,
        severity=severity, title=title, message=message, recommendation=recommendation)
