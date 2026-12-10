import json
import os
import uuid
from datetime import datetime, timezone
import boto3

dynamodb = boto3.resource("dynamodb")
TABLE_NAME = os.environ.get("TABLE_NAME", "TariffSimulations")


def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
        bcd_pct = float(body.get("bcd_pct", 15.0))
        cpo_usd = float(body.get("cpo_usd_per_mt", 920.0))
        usd_inr = float(body.get("usd_inr", 84.5))
        base_demand_mt = float(body.get("base_demand_mt", 742500.0))

        landed_inr_mt = round(cpo_usd * usd_inr * (1 + bcd_pct / 100.0), 2)
        retail_inr_kg = round((landed_inr_mt / 1000.0) * 1.17, 2)
        tariff_shift = (bcd_pct - 15.0) / 100.0
        projected_demand = max(250000, round(base_demand_mt * (1 - 0.52 * tariff_shift)))
        revenue_crores = round((projected_demand * cpo_usd * usd_inr * (bcd_pct / 100.0)) / 1e7, 2)

        record = {
            "simulation_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "bcd_pct": str(bcd_pct),
            "landed_inr_mt": str(landed_inr_mt),
            "retail_inr_kg": str(retail_inr_kg),
            "projected_demand_mt": projected_demand,
            "revenue_crores": str(revenue_crores),
        }

        table = dynamodb.Table(TABLE_NAME)
        table.put_item(Item=record)

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"status": "success", "simulation": record}),
        }
    except Exception as exc:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"status": "error", "message": str(exc)}),
        }
