import ipaddress
import re
from datetime import datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator

DeploymentMode = Literal["public", "private", "hybrid", "lambda"]
DeploymentTarget = Literal["aws_ec2", "virtualbox", "both", "aws_lambda"]
RuleTarget = Literal["aws_ec2", "virtualbox"]
RuleProtocol = Literal["tcp", "udp"]

VALID_COMBINATIONS: dict[str, str] = {
    "public": "aws_ec2",
    "private": "virtualbox",
    "hybrid": "both",
    "lambda": "aws_lambda",
}


class DeploymentCreate(BaseModel):
    project_name: str = Field(..., min_length=2, max_length=120)
    repository_url: str = Field(..., min_length=8, max_length=500)
    branch: str = Field(default="main", min_length=1, max_length=120)
    deployment_mode: DeploymentMode
    target: DeploymentTarget

    @field_validator("repository_url")
    @classmethod
    def validate_repo_url(cls, v: str) -> str:
        val = v.strip()
        if not (val.startswith("https://") or val.startswith("git@")):
            raise ValueError("Repository URL must start with https:// or git@")
        lowered = val.lower()
        if any(bad in lowered for bad in ("localhost", "127.0.0.1", "169.254.169.254", "file://")):
            raise ValueError("Local or metadata repository URLs are blocked")
        return val

    @field_validator("branch")
    @classmethod
    def validate_branch(cls, v: str) -> str:
        val = v.strip()
        if not re.match(r"^[A-Za-z0-9._/-]+$", val):
            raise ValueError("Invalid branch name")
        return val

    @model_validator(mode="after")
    def check_mode_target_pair(self):
        expected = VALID_COMBINATIONS.get(self.deployment_mode)
        if expected != self.target:
            raise ValueError(
                f"Mode '{self.deployment_mode}' requires target '{expected}', got '{self.target}'"
            )
        return self


class DeploymentResponse(BaseModel):
    id: str
    project_name: str
    repository_url: str
    branch: str
    deployment_mode: str
    target: str
    status: str
    jenkins_queue_id: Optional[str] = None
    jenkins_build_number: Optional[int] = None
    jenkins_build_url: Optional[str] = None
    image_tag: str
    target_result: Optional[Any] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class JenkinsCallbackEvent(BaseModel):
    status: Literal["queued", "running", "success", "failed", "cancelled"]
    jenkins_build_number: Optional[int] = None
    jenkins_build_url: Optional[str] = None
    target_result: Optional[dict[str, Any]] = None
    error_message: Optional[str] = None


class SecurityRuleBase(BaseModel):
    target: RuleTarget
    name: str = Field(..., min_length=2, max_length=120)
    protocol: RuleProtocol
    port: int = Field(..., ge=1, le=65535)
    source_cidr: str = Field(..., min_length=7, max_length=64)
    description: Optional[str] = Field(default="", max_length=255)
    enabled: bool = True

    @field_validator("source_cidr")
    @classmethod
    def validate_cidr(cls, v: str) -> str:
        net = ipaddress.ip_network(v.strip(), strict=False)
        return str(net)

    @model_validator(mode="after")
    def enforce_safe_ssh_policy(self):
        if self.port == 22 and self.source_cidr in ("0.0.0.0/0", "::/0"):
            raise ValueError("Unsafe SSH policy: TCP/UDP port 22 cannot be opened to 0.0.0.0/0 or ::/0")
        return self


class SecurityRuleCreate(SecurityRuleBase):
    pass


class SecurityRuleUpdate(SecurityRuleBase):
    pass


class SecurityRuleResponse(SecurityRuleBase):
    id: str
    applied: bool
    last_apply_status: Optional[str] = None
    last_apply_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}