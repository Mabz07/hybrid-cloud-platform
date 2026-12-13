import hmac
import json
from typing import Optional
from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session
from app.config import get_settings
from app.database import get_db
from app.models import Deployment
from app.schemas import DeploymentCreate, DeploymentResponse, JenkinsCallbackEvent
from app.services.deployment_service import DeploymentService

router = APIRouter(prefix="/api", tags=["deployments"])


def _serialize(record: Deployment) -> DeploymentResponse:
    parsed_result = None
    if record.target_result:
        try:
            parsed_result = json.loads(record.target_result)
        except json.JSONDecodeError:
            parsed_result = record.target_result
    data = DeploymentResponse.model_validate(record)
    data.target_result = parsed_result
    return data


@router.get("/deployments", response_model=list[DeploymentResponse])
def list_deployments(db: Session = Depends(get_db)):
    records = db.query(Deployment).order_by(Deployment.created_at.desc()).all()
    return [_serialize(r) for r in records]


@router.post("/deployments", response_model=DeploymentResponse, status_code=status.HTTP_201_CREATED)
def create_deployment(payload: DeploymentCreate, db: Session = Depends(get_db)):
    svc = DeploymentService(get_settings())
    record = svc.create_deployment(db, payload)
    return _serialize(record)


@router.get("/deployments/{deployment_id}", response_model=DeploymentResponse)
def get_deployment(deployment_id: str, db: Session = Depends(get_db)):
    record = db.query(Deployment).filter(Deployment.id == deployment_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Deployment not found")
    return _serialize(record)


@router.post("/deployments/{deployment_id}/trigger", response_model=DeploymentResponse)
def trigger_deployment(deployment_id: str, db: Session = Depends(get_db)):
    record = db.query(Deployment).filter(Deployment.id == deployment_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Deployment not found")
    svc = DeploymentService(get_settings())
    updated = svc.trigger_deployment(db, record)
    return _serialize(updated)


@router.post("/internal/deployments/{deployment_id}/events", response_model=DeploymentResponse)
def receive_jenkins_callback(
    deployment_id: str,
    event: JenkinsCallbackEvent,
    x_callback_token: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    expected = settings.jenkins_callback_token
    if not expected or not x_callback_token or not hmac.compare_digest(expected, x_callback_token):
        raise HTTPException(status_code=401, detail="Invalid callback token")
    record = db.query(Deployment).filter(Deployment.id == deployment_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Deployment not found")
    svc = DeploymentService(settings)
    updated = svc.apply_callback(db, record, event)
    return _serialize(updated)