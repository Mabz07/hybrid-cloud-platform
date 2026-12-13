from typing import Any
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from app.adapters.base import BaseTargetAdapter
from app.config import Settings


class LambdaTarget(BaseTargetAdapter):
    target_key = "aws_lambda"
    display_name = "AWS Lambda (Serverless)"
    mode = "lambda"

    def __init__(self, settings: Settings):
        self.settings = settings

    def is_configured(self) -> bool:
        return bool(self.settings.aws_region and self.settings.aws_lambda_function_name)

    def _client(self):
        kwargs = {"region_name": self.settings.aws_region}
        if self.settings.aws_access_key_id and self.settings.aws_secret_access_key:
            kwargs["aws_access_key_id"] = self.settings.aws_access_key_id
            kwargs["aws_secret_access_key"] = self.settings.aws_secret_access_key
        return boto3.client("lambda", **kwargs)

    def check_health(self) -> dict[str, Any]:
        if not self.is_configured():
            return {
                "target": self.target_key,
                "name": self.display_name,
                "mode": self.mode,
                "configured": False,
                "status": "unconfigured",
                "detail": "AWS_LAMBDA_FUNCTION_NAME not set",
            }
        try:
            lam = self._client()
            resp = lam.get_function_configuration(FunctionName=self.settings.aws_lambda_function_name)
            state = resp.get("State", "Active")
            return {
                "target": self.target_key,
                "name": self.display_name,
                "mode": self.mode,
                "configured": True,
                "status": "connected" if state == "Active" else "unavailable",
                "detail": f"Function '{self.settings.aws_lambda_function_name}' state: {state}",
            }
        except (ClientError, BotoCoreError) as exc:
            return {
                "target": self.target_key,
                "name": self.display_name,
                "mode": self.mode,
                "configured": True,
                "status": "unavailable",
                "detail": f"AWS Lambda check failed: {exc.__class__.__name__}",
            }