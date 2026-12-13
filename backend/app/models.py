import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Deployment(Base):
    __tablename__ = "deployments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_name = Column(String(120), nullable=False)
    repository_url = Column(String(500), nullable=False)
    branch = Column(String(120), nullable=False, default="main")
    deployment_mode = Column(String(32), nullable=False)
    target = Column(String(32), nullable=False)
    status = Column(String(32), nullable=False, default="queued")
    jenkins_queue_id = Column(String(64), nullable=True)
    jenkins_build_number = Column(Integer, nullable=True)
    jenkins_build_url = Column(String(500), nullable=True)
    image_tag = Column(String(120), nullable=False)
    target_result = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)


class SecurityRule(Base):
    __tablename__ = "security_rules"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    target = Column(String(32), nullable=False)
    name = Column(String(120), nullable=False)
    protocol = Column(String(10), nullable=False)
    port = Column(Integer, nullable=False)
    source_cidr = Column(String(64), nullable=False)
    description = Column(String(255), nullable=True)
    enabled = Column(Boolean, default=True, nullable=False)
    applied = Column(Boolean, default=False, nullable=False)
    last_apply_status = Column(String(64), nullable=True)
    last_apply_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)