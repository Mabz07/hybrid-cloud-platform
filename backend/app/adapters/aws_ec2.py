from typing import Any
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from app.adapters.base import BaseTargetAdapter
from app.config import Settings


class EC2Target(BaseTargetAdapter):
    target_key = "aws_ec2"
    display_name = "AWS EC2 (Public Cloud)"
    mode = "public"

    def __init__(self, settings: Settings):
        self.settings = settings

    def is_configured(self) -> bool:
        return bool(
            self.settings.aws_region
            and self.settings.aws_ec2_instance_id
            and self.settings.aws_ec2_host
        )

    def _client(self):
        kwargs = {"region_name": self.settings.aws_region}
        if self.settings.aws_access_key_id and self.settings.aws_secret_access_key:
            kwargs["aws_access_key_id"] = self.settings.aws_access_key_id
            kwargs["aws_secret_access_key"] = self.settings.aws_secret_access_key
        return boto3.client("ec2", **kwargs)

    def check_health(self) -> dict[str, Any]:
        if not self.is_configured():
            return {
                "target": self.target_key,
                "name": self.display_name,
                "mode": self.mode,
                "configured": False,
                "status": "unconfigured",
                "detail": "AWS_EC2_INSTANCE_ID or AWS_EC2_HOST not set",
            }
        try:
            ec2 = self._client()
            resp = ec2.describe_instances(InstanceIds=[self.settings.aws_ec2_instance_id])
            reservations = resp.get("Reservations", [])
            if not reservations or not reservations[0].get("Instances"):
                return {
                    "target": self.target_key,
                    "name": self.display_name,
                    "mode": self.mode,
                    "configured": True,
                    "status": "unavailable",
                    "detail": "Configured EC2 instance not found",
                }
            inst = reservations[0]["Instances"][0]
            state = inst.get("State", {}).get("Name", "unknown")
            return {
                "target": self.target_key,
                "name": self.display_name,
                "mode": self.mode,
                "configured": True,
                "status": "connected" if state == "running" else "unavailable",
                "detail": f"Instance {self.settings.aws_ec2_instance_id} is {state} ({self.settings.aws_ec2_host})",
            }
        except (ClientError, BotoCoreError) as exc:
            return {
                "target": self.target_key,
                "name": self.display_name,
                "mode": self.mode,
                "configured": True,
                "status": "unavailable",
                "detail": f"AWS API check failed: {exc.__class__.__name__}",
            }

    def apply_security_rule(self, rule, revoke: bool = False) -> tuple[bool, str]:
        if not (self.settings.aws_region and self.settings.aws_security_group_id):
            return False, "AWS_SECURITY_GROUP_ID or AWS_REGION is not configured"
        permission = {
            "IpProtocol": rule.protocol,
            "FromPort": rule.port,
            "ToPort": rule.port,
            "IpRanges": [{"CidrIp": rule.source_cidr, "Description": rule.description or rule.name}],
        }
        try:
            ec2 = self._client()
            if revoke:
                ec2.revoke_security_group_ingress(
                    GroupId=self.settings.aws_security_group_id,
                    IpPermissions=[permission],
                )
                return True, f"Revoked {rule.protocol.upper()} {rule.port} from {rule.source_cidr}"
            ec2.authorize_security_group_ingress(
                GroupId=self.settings.aws_security_group_id,
                IpPermissions=[permission],
            )
            return True, f"Authorized {rule.protocol.upper()} {rule.port} from {rule.source_cidr}"
        except ClientError as exc:
            code = exc.response.get("Error", {}).get("Code", "ClientError")
            if code == "InvalidPermission.Duplicate":
                return True, "Equivalent rule already exists in AWS Security Group"
            if revoke and code == "InvalidPermission.NotFound":
                return True, "Rule already absent in AWS Security Group"
            return False, f"AWS Security Group error: {code}"
        except BotoCoreError as exc:
            return False, f"AWS SDK error: {exc.__class__.__name__}"