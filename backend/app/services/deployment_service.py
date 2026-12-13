import json
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.adapters.aws_ec2 import EC2Target
from app.adapters.aws_lambda import LambdaTarget
from app.adapters.virtualbox import VirtualBoxTarget
from app.config import Settings
from app.models import Deployment
from app.schemas import DeploymentCreate, JenkinsCallbackEvent
from app.services.jenkins_service import JenkinsService


class DeploymentService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.ec2 = EC2Target(settings)
        self.vbox = VirtualBoxTarget(settings)
        self.lam = LambdaTarget(settings)
        self.jenkins = JenkinsService(settings)

    def get_all_targets_health(self) -> list[dict]:
        return [
            self.ec2.check_health(),
            self.vbox.check_health(),
            self.lam.check_health(),
        ]

    def create_deployment(self, db: Session, payload: DeploymentCreate) -> Deployment:
        record = Deployment(
            project_name=payload.project_name.strip(),
            repository_url=payload.repository_url.strip(),
            branch=payload.branch.strip(),
            deployment_mode=payload.deployment_mode,
            target=payload.target,
            status="queued",
            image_tag="pending",
        )
        db.add(record)
        db.flush()
        record.image_tag = f"bridgeops-{record.id[:8]}"
        db.commit()
        db.refresh(record)
        return record

    def trigger_deployment(self, db: Session, deployment: Deployment) -> Deployment:
        if deployment.status in ("running", "success"):
            return deployment

        if deployment.target in ("virtualbox", "both") and self.vbox.is_configured():
            ok, msg = self.vbox.ensure_vm_running()
            if not ok:
                deployment.status = "failed"
                deployment.error_message = msg
                deployment.completed_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(deployment)
                return deployment

        try:
            info = self.jenkins.trigger_deployment(deployment)
            deployment.status = "running"
            deployment.jenkins_queue_id = info.get("queue_id")
            deployment.jenkins_build_url = info.get("build_url")
            deployment.error_message = None
        except Exception as exc:
            deployment.status = "failed"
            deployment.error_message = str(exc)
            deployment.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(deployment)
        return deployment

    def apply_callback(self, db: Session, deployment: Deployment, event: JenkinsCallbackEvent) -> Deployment:
        deployment.status = event.status
        if event.jenkins_build_number is not None:
            deployment.jenkins_build_number = event.jenkins_build_number
        if event.jenkins_build_url:
            deployment.jenkins_build_url = event.jenkins_build_url
        if event.target_result is not None:
            deployment.target_result = json.dumps(event.target_result)
        if event.error_message is not None:
            deployment.error_message = event.error_message
        if event.status in ("success", "failed", "cancelled"):
            deployment.completed_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(deployment)
        return deployment