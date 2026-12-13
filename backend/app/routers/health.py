from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.config import get_settings
from app.database import get_db
from app.services.deployment_service import DeploymentService
from app.services.jenkins_service import JenkinsService

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@router.get("/config")
def get_config_readiness():
    settings = get_settings()
    svc = DeploymentService(settings)
    jenkins = JenkinsService(settings)
    return {
        "app_env": settings.app_env,
        "jenkins_configured": jenkins.is_configured(),
        "jenkins_job": settings.jenkins_job,
        "aws_region": settings.aws_region,
        "aws_ec2_configured": svc.ec2.is_configured(),
        "aws_security_group_configured": bool(settings.aws_security_group_id),
        "aws_lambda_configured": svc.lam.is_configured(),
        "virtualbox_configured": svc.vbox.is_configured(),
        "virtualbox_vm_name": settings.virtualbox_vm_name or None,
    }