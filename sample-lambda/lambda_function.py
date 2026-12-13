import json
import os
from datetime import datetime, timezone


def lambda_handler(event, context):
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(
            {
                "app": "BridgeOps Sample Lambda",
                "release_version": os.getenv("RELEASE_VERSION", "0.1.0"),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "received_event": event or {},
            }
        ),
    }