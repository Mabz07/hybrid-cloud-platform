from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config import get_settings
from app.database import get_db
from app.models import SecurityRule
from app.schemas import SecurityRuleCreate, SecurityRuleResponse, SecurityRuleUpdate
from app.services.security_service import SecurityService

router = APIRouter(prefix="/api/security/rules", tags=["security"])


@router.get("", response_model=list[SecurityRuleResponse])
def list_rules(db: Session = Depends(get_db)):
    return db.query(SecurityRule).order_by(SecurityRule.created_at.desc()).all()


@router.post("", response_model=SecurityRuleResponse, status_code=status.HTTP_201_CREATED)
def create_rule(payload: SecurityRuleCreate, db: Session = Depends(get_db)):
    svc = SecurityService(get_settings())
    return svc.create_rule(db, payload)


@router.put("/{rule_id}", response_model=SecurityRuleResponse)
def update_rule(rule_id: str, payload: SecurityRuleUpdate, db: Session = Depends(get_db)):
    rule = db.query(SecurityRule).filter(SecurityRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Security rule not found")
    svc = SecurityService(get_settings())
    return svc.update_rule(db, rule, payload)


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule(rule_id: str, db: Session = Depends(get_db)):
    rule = db.query(SecurityRule).filter(SecurityRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Security rule not found")
    svc = SecurityService(get_settings())
    svc.delete_rule(db, rule)


@router.post("/{rule_id}/apply", response_model=SecurityRuleResponse)
def apply_rule(rule_id: str, db: Session = Depends(get_db)):
    rule = db.query(SecurityRule).filter(SecurityRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Security rule not found")
    svc = SecurityService(get_settings())
    return svc.apply_rule(db, rule)