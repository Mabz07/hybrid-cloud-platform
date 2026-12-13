from fastapi import APIRouter
from app.config import get_settings
from app.services.deployment_service import DeploymentService

router = APIRouter(prefix="/api/targets", tags=["targets"])


@router.get("")
def list_targets():
    svc = DeploymentService(get_settings())
    return {"targets": svc.get_all_targets_health()}