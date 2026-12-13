import os
import tempfile
from fastapi.testclient import TestClient

_tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
_tmp.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp.name}"
os.environ["JENKINS_CALLBACK_TOKEN"] = "test-secret-token"

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402

Base.metadata.create_all(bind=engine)
client = TestClient(app)


def test_health_and_config():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "database": "connected"}

    cfg = client.get("/api/config")
    assert cfg.status_code == 200
    assert "jenkins_configured" in cfg.json()


def test_deployment_creation_and_validation():
    bad = client.post(
        "/api/deployments",
        json={
            "project_name": "demo",
            "repository_url": "https://github.com/Mabz07/hybridcloud-platform.git",
            "branch": "main",
            "deployment_mode": "public",
            "target": "virtualbox",
        },
    )
    assert bad.status_code == 422

    ok = client.post(
        "/api/deployments",
        json={
            "project_name": "demo",
            "repository_url": "https://github.com/Mabz07/hybridcloud-platform.git",
            "branch": "main",
            "deployment_mode": "public",
            "target": "aws_ec2",
        },
    )
    assert ok.status_code == 201
    body = ok.json()
    assert body["status"] == "queued"
    assert body["image_tag"].startswith("bridgeops-")


def test_security_rule_blocks_public_ssh():
    bad_ssh = client.post(
        "/api/security/rules",
        json={
            "target": "aws_ec2",
            "name": "Bad SSH",
            "protocol": "tcp",
            "port": 22,
            "source_cidr": "0.0.0.0/0",
        },
    )
    assert bad_ssh.status_code == 422

    valid_http = client.post(
        "/api/security/rules",
        json={
            "target": "aws_ec2",
            "name": "Allow App HTTP",
            "protocol": "tcp",
            "port": 8000,
            "source_cidr": "0.0.0.0/0",
        },
    )
    assert valid_http.status_code == 201