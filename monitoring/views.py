import json
from datetime import timedelta
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.db.models import Sum
from .models import Site, Device, Reading, Alert
from .agent import evaluate_reading

def dashboard(request):
    site = Site.objects.first()
    if not site:
        return render(request, "monitoring/dashboard.html", {"setup_needed": True})
    since = timezone.now()-timedelta(days=7)
    totals = {}
    for resource in ["electricity","water","waste"]:
        totals[resource] = Reading.objects.filter(device__site=site,
            device__resource_type=resource, recorded_at__gte=since).aggregate(v=Sum("value"))["v"] or 0
    readings = Reading.objects.filter(device__site=site).select_related("device")[:12]
    alerts = Alert.objects.filter(site=site, acknowledged=False)[:8]
    devices = Device.objects.filter(site=site)
    online_cutoff = timezone.now() - timedelta(minutes=15)
    return render(request, "monitoring/dashboard.html", {
        "site":site, "totals":totals, "readings":readings, "alerts":alerts,
        "alert_count":Alert.objects.filter(site=site, acknowledged=False).count(),
        "device_count":devices.count(),
        "online_count":devices.filter(active=True, last_seen__gte=online_cutoff).count(),
        "active_device_count":devices.filter(active=True).count(),
        "reading_count":Reading.objects.filter(device__site=site, recorded_at__gte=since).count(),
    })

@csrf_exempt
@require_POST
def ingest_reading(request):
    """POST JSON: {device_id, value, timestamp?}. Protect this endpoint with device API keys in production."""
    try:
        payload = json.loads(request.body or "{}")
        device = Device.objects.get(device_id=payload["device_id"], active=True)
        # If DEVICE_API_KEY is configured, require it on all ingestion requests.
        import os, secrets
        expected_key = os.environ.get("DEVICE_API_KEY", "")
        supplied_key = request.headers.get("X-Device-Key", "")
        if expected_key and not secrets.compare_digest(expected_key, supplied_key):
            return JsonResponse({"error": "Invalid device API key"}, status=401)
        value = float(payload["value"])
        if value < 0: raise ValueError("value must be non-negative")
        if device.resource_type == "waste" and value > 100:
            raise ValueError("waste fill percentage must be between 0 and 100")
        recorded_at = timezone.datetime.fromisoformat(payload["timestamp"].replace("Z","+00:00")) if payload.get("timestamp") else timezone.now()
        if timezone.is_naive(recorded_at): recorded_at = timezone.make_aware(recorded_at)
    except Device.DoesNotExist:
        return JsonResponse({"error":"Unknown or inactive device"}, status=404)
    except (KeyError, ValueError, TypeError, json.JSONDecodeError) as exc:
        return JsonResponse({"error":str(exc)}, status=400)
    reading = Reading.objects.create(device=device, value=value, recorded_at=recorded_at)
    device.last_seen = recorded_at
    device.save(update_fields=["last_seen"])
    alert = evaluate_reading(reading)
    return JsonResponse({"status":"accepted","reading_id":reading.id,
        "alert_id":alert.id if alert else None}, status=201)

def summary_api(request):
    """Return sensor samples for the selected dashboard period (7, 30 or 90 days)."""
    site = Site.objects.first()
    if not site:
        return JsonResponse({"error": "No site configured"}, status=404)
    try:
        days = int(request.GET.get("days", "7"))
    except (TypeError, ValueError):
        days = 7
    if days not in (7, 30, 90):
        days = 7
    since = timezone.now() - timedelta(days=days)
    data = {"period_days": days, "resources": {}}
    for resource in ("electricity", "water", "waste"):
        samples = Reading.objects.filter(
            device__site=site,
            device__resource_type=resource,
            recorded_at__gte=since
        ).order_by("recorded_at").values("value", "recorded_at")
        serialized = [
            {"value": row["value"], "recorded_at": row["recorded_at"].isoformat()}
            for row in samples
        ]
        data["resources"][resource] = serialized
        # Keep the original top-level keys for existing API consumers.
        data[resource] = serialized
    return JsonResponse(data)

def alerts_api(request):
    site = Site.objects.first()
    if not site: return JsonResponse({"alerts":[]})
    alerts = Alert.objects.filter(site=site, acknowledged=False)
    return JsonResponse({"alerts":[{"id":a.id,"resource":a.resource_type,"severity":a.severity,
        "title":a.title,"message":a.message,"recommendation":a.recommendation,
        "created_at":a.created_at.isoformat()} for a in alerts]})

@require_POST
def acknowledge_alert(request, alert_id):
    alert = get_object_or_404(Alert, id=alert_id)
    alert.acknowledged = True
    alert.save(update_fields=["acknowledged"])
    return redirect("dashboard")
