# EcoPulse AI — Django SME Resource Monitoring MVP

A runnable Django application for monitoring electricity, water and waste readings from SME sites. Includes a dashboard, device/site administration, recent readings, explainable rule-based alerts, acknowledgement workflow, JSON ingestion API, summary API, alerts API and demo-data generator.

## Features
- Site and sensor/device records managed through Django Admin.
- Electricity (kWh), water (litres per interval) and waste-bin fill percentage (0–100%).
- Dashboard with last-seven-day totals, recent readings and open alerts.
- Baseline-based alert rules with human-readable recommendations.
- HTTP JSON ingestion endpoint and read-only summary/alerts endpoints.
- Optional shared device key (`X-Device-Key`) to protect ingestion.
- SQLite by default; optional PostgreSQL configuration through `DATABASE_URL`.

## Run on Windows (PowerShell)
```powershell
cd ecopulse_ai_mvp
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```
Open `http://127.0.0.1:8000/` for the dashboard and `/admin/` to manage sites/devices. The demo command creates a sample SME, three devices and seven days of synthetic data.

## Run on Linux/macOS
```bash
cd ecopulse_ai_mvp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

## API
### Submit a reading
`POST /api/readings/` with `Content-Type: application/json`:
```json
{"device_id":"ELEC_MAIN","value":19.5}
```
Optional timestamp: ISO-8601 string, e.g. `2026-11-16T15:30:00+05:30`.

If `DEVICE_API_KEY` is configured, include `X-Device-Key: <same-secret>`.

Example water and waste payloads:
```json
{"device_id":"WATER_MAIN","value":250}
{"device_id":"WASTE_BIN_1","value":92}
```
Other endpoints: `GET /api/summary/`, `GET /api/alerts/`.

## Configuration
Copy `.env.example` to `.env` and export the variables in your shell (Django does not automatically load `.env`). Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, and a restrictive `DJANGO_ALLOWED_HOSTS` before deployment. Set `DEVICE_API_KEY` to a long random secret. For PostgreSQL, install `psycopg[binary]` and set `DATABASE_URL` to a PostgreSQL connection URL.

## Important interpretation notes
- Electricity values are interval energy in kWh; water values are litres per reporting interval.
- Waste values are bin fill percentages, not kilograms or waste volume.
- The demo generator creates synthetic values and artificial spikes.
- The current alert engine is a transparent threshold/baseline demonstration, not a trained AI model and not a validated fault detector. Validate thresholds against actual operating data before relying on alerts.
- The prototype is single-site oriented in its dashboard and is not yet a multi-tenant SaaS product with per-user data isolation.

## Production checklist
Before exposing this system to the public internet: implement organization/user roles and tenant isolation; use per-device credentials (preferably HMAC signatures and rotation); enable HTTPS, throttling and replay protection; validate timestamps and duplicate readings; add audit logs, backups and retention; move alert processing to a background worker; and configure real notification channels. Use certified energy/water meters and qualified technicians for installations. Never connect a microcontroller directly to mains voltage.


## Dashboard UI upgrade
The dashboard now uses Bootstrap 5 and Chart.js for a responsive SME resource-monitoring interface.
It includes daily trend charts, resource distribution, a selectable 7/30/90-day analytics period,
sensor reading tables, device status indicators, and AI alert acknowledgement. The charts refresh
automatically every 60 seconds and can be refreshed manually.

Analytics endpoint:
- `GET /api/summary/?days=7`
- Supported periods: `7`, `30`, `90`
- Response groups sensor samples under `resources.electricity`, `resources.water`, and `resources.waste`.

The graph displays sums of recorded sensor samples per day. Confirm that your sensor sends interval
consumption readings if you intend to interpret these sums as consumption. Waste readings are treated
as bin-fill percentages, not mass/weight.
