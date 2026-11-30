from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random
from monitoring.models import Site, Device, Reading

class Command(BaseCommand):
    help = "Create a demo SME site, devices and 7 days of sample readings."
    def handle(self, *args, **kwargs):
        site, _ = Site.objects.get_or_create(name="Demo Manufacturing SME",
            defaults={"business_type":"Light manufacturing","electricity_rate":8.0,"water_rate":25.0})
        specs = [
            ("ELEC_MAIN","electricity","Main panel","kWh"),
            ("WATER_MAIN","water","Main inlet","litres"),
            ("WASTE_BIN_1","waste","Dry waste bin","percent"),
        ]
        devices=[]
        for did, resource, loc, unit in specs:
            d,_=Device.objects.get_or_create(device_id=did,defaults={"site":site,
                "resource_type":resource,"location":loc,"unit":unit})
            devices.append(d)
        Reading.objects.filter(device__in=devices).delete()
        now=timezone.now()
        for i in range(7*24):
            t=now-timedelta(hours=7*24-i)
            # Hourly interval readings; electricity kWh, water litres per hour, waste bin fill %.
            elec=10+random.uniform(-1.4,1.4)
            water=110+random.uniform(-18,18)
            waste=min(100, 18+i*0.38+random.uniform(-3,3))
            if i==145: elec=18.5
            if i==155: water=260
            if i==165: waste=91
            for d,val in zip(devices,[elec,water,waste]):
                Reading.objects.create(device=d,value=round(val,2),recorded_at=t)
        self.stdout.write(self.style.SUCCESS("Demo data created. Open http://127.0.0.1:8000/"))
